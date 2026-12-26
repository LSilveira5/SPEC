"""Condição de alta, episódios e queda forte (SPEC_LAB_IA, seções 2 e 4; D47 a D52).

Retornos em fração, índice mensal (PeriodIndex) sem lacunas, setores nas colunas.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Regras:
    alta_2a: float = 1.0        # retorno bruto e acima do mercado em 24 meses
    alta_5a: float = 0.5        # retorno bruto em 60 meses
    exigir_60: bool = False     # True: exige os 60 meses completos (sensibilidade da D48)
    min_empresas: int = 10
    queda: float = 0.40
    janela_pico: int = 24       # meses após t em que o pico pode ocorrer
    janela_queda: int = 24      # meses após t em que a perda precisa se completar
    intervalo: int = 24         # meses mínimos entre inícios de episódios do setor


FOLGA = 1e-9  # erro de ponto flutuante nas comparações com os limites


def retorno_composto(ret: pd.DataFrame, meses: int) -> pd.DataFrame:
    """Retorno composto dos últimos `meses`; ausente se faltar algum mês."""
    log = np.log1p(ret)
    return np.expm1(log.rolling(meses, min_periods=meses).sum())


def retorno_da_sequencia(ret: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorno composto e número de meses desde o último mês ausente."""
    acum, tam = {}, {}
    for s in ret:
        grupo = ret[s].isna().cumsum()
        acum[s] = np.expm1(np.log1p(ret[s]).groupby(grupo).cumsum())
        tam[s] = ret[s].notna().groupby(grupo).cumsum()
    return pd.DataFrame(acum), pd.DataFrame(tam)


def medidas(ret: pd.DataFrame, mercado: pd.Series, regras: Regras) -> dict:
    """Retornos passados em cada mês, só com dados até aquele mês."""
    r24 = retorno_composto(ret, 24)
    m24 = retorno_composto(mercado.to_frame("m"), 24)["m"]
    r60 = retorno_composto(ret, 60)
    if not regras.exigir_60:
        seq, tam = retorno_da_sequencia(ret)
        r60 = r60.where(tam >= 60, seq.where(tam >= 24))
    return {"r24": r24, "exc24": r24.sub(m24, axis=0), "r60": r60}


def condicao(med: dict, empresas: pd.DataFrame, regras: Regras) -> pd.DataFrame:
    """True onde a alta forte vale no fim do mês. Ausente conta como não satisfeito."""
    return ((med["r24"] >= regras.alta_2a - FOLGA)
            & (med["exc24"] >= regras.alta_2a - FOLGA)
            & (med["r60"] >= regras.alta_5a - FOLGA)
            & (empresas >= regras.min_empresas))


def inicios(cond: pd.Series, intervalo: int) -> list[int]:
    """Posições em que começa um episódio do setor."""
    saida: list[int] = []
    for i in np.flatnonzero(cond.to_numpy()):
        if not saida or i - saida[-1] >= intervalo:
            saida.append(int(i))
    return saida


def desfecho(futuro: np.ndarray, regras: Regras) -> dict:
    """Perda máxima nos meses t+1, t+2, ... a partir de um pico em t..t+janela_pico.

    Aberto se faltar algum mês da janela, mesmo que a queda já tenha ocorrido (D52).
    """
    f = np.asarray(futuro, dtype=float)[: regras.janela_queda]
    if len(f) < regras.janela_queda or np.isnan(f).any():
        return {"aberto": True, "queda": None, "perda_max": np.nan, "meses_ate_40": np.nan}
    indice = np.concatenate([[1.0], np.cumprod(1 + f)])
    pos = np.arange(len(indice))
    pico = np.maximum.accumulate(np.where(pos <= regras.janela_pico, indice, -np.inf))
    perda = 1 - indice / pico
    caiu = perda >= regras.queda - FOLGA
    return {"aberto": False, "queda": bool(caiu.any()), "perda_max": float(perda.max()),
            "meses_ate_40": int(np.argmax(caiu)) if caiu.any() else np.nan}


def identificar(ret: pd.DataFrame, mercado: pd.Series, empresas: pd.DataFrame,
                regras: Regras = Regras(), de: str | None = None, ate: str | None = None) -> pd.DataFrame:
    """Lista de episódios identificados entre `de` e `ate`, com o desfecho de cada um.

    O intervalo entre episódios considera também os identificados antes de `de`.
    """
    if not (ret.index.equals(mercado.index) and ret.index.equals(empresas.index)
            and list(ret.columns) == list(empresas.columns)):
        raise ValueError("tabelas desalinhadas")
    med = medidas(ret, mercado, regras)
    cond = condicao(med, empresas, regras)
    linhas = []
    for s in ret:
        for i in inicios(cond[s], regras.intervalo):
            mes = ret.index[i]
            if (de and mes < pd.Period(de, "M")) or (ate and mes > pd.Period(ate, "M")):
                continue
            linhas.append({"setor": s, "mes": mes, "empresas": int(empresas[s].iloc[i]),
                           "ret_24m": med["r24"][s].iloc[i], "acima_mercado_24m": med["exc24"][s].iloc[i],
                           "ret_60m": med["r60"][s].iloc[i], **desfecho(ret[s].to_numpy()[i + 1:], regras)})
    colunas = ["setor", "mes", "empresas", "ret_24m", "acima_mercado_24m", "ret_60m",
               "aberto", "queda", "perda_max", "meses_ate_40"]
    return pd.DataFrame(linhas, columns=colunas).sort_values(["mes", "setor"], ignore_index=True)


def frequencia(ep: pd.DataFrame) -> dict:
    """Contagens e frequência de queda, só com episódios encerrados."""
    enc = ep[~ep["aberto"].astype(bool)]
    quedas = int(enc["queda"].astype(bool).sum())
    return {"episodios": len(ep), "abertos": len(ep) - len(enc), "encerrados": len(enc), "quedas": quedas,
            "frequencia": quedas / len(enc) if len(enc) else np.nan}
