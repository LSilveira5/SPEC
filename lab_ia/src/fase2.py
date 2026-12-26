"""Etapa B: teste fora da amostra, a partir de 2013 (D55 a D59). Uso: python lab_ia/src/fase2.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import RAIZ, carregar  # noqa: E402
from episodios import Regras, desfecho, frequencia, identificar, medidas  # noqa: E402
from fase1 import CENARIOS, FIM_A  # noqa: E402

INICIO_B, FIM_B = "2013-01", "2024-10"
MINIMO_EPISODIOS = 10
REPLICAS, SEMENTE = 5000, 20261226
SAIDA = RAIZ / "lab_ia" / "reports"


def setores_meses(ret: pd.DataFrame, mercado: pd.Series, empresas: pd.DataFrame, regras: Regras,
                  de: str | None, ate: str | None) -> pd.DataFrame:
    """Todos os pares setor-mês em que a condição de alta pode ser avaliada, com o desfecho (D56)."""
    med = medidas(ret, mercado, regras)
    avaliavel = med["exc24"].notna() & med["r60"].notna() & (empresas >= regras.min_empresas)
    ini = pd.Period(de, "M") if de else ret.index[0]
    fim = pd.Period(ate, "M") if ate else ret.index[-1]
    linhas = []
    for s in ret:
        valores, ok = ret[s].to_numpy(), avaliavel[s].to_numpy()
        for i, mes in enumerate(ret.index):
            if ok[i] and ini <= mes <= fim:
                d = desfecho(valores[i + 1:], regras)
                linhas.append((s, mes, d["aberto"], d["queda"]))
    return pd.DataFrame(linhas, columns=["setor", "mes", "aberto", "queda"])


def ic_exato(quedas: int, n: int, nivel: float = 0.90) -> tuple[float, float]:
    """Clopper-Pearson, como se os episódios fossem independentes."""
    if n == 0:
        return np.nan, np.nan
    a = (1 - nivel) / 2
    return (0.0 if quedas == 0 else float(beta.ppf(a, quedas, n - quedas + 1)),
            1.0 if quedas == n else float(beta.ppf(1 - a, quedas + 1, n - quedas)))


def ic_diferenca(ep: pd.DataFrame, base: pd.DataFrame, replicas: int = REPLICAS, semente: int = SEMENTE,
                 nivel: float = 0.90) -> tuple[float, float, int]:
    """IC da diferença de frequências, reamostrando anos inteiros nas duas tabelas (D57).

    Devolve também o número de réplicas sem episódio, que são descartadas.
    """
    def por_ano(t):
        t = t[~t["aberto"].astype(bool)]
        g = t["queda"].astype(bool).groupby(t["mes"].map(lambda m: m.year))
        return g.sum(), g.size()
    qe, ne = por_ano(ep)
    qb, nb = por_ano(base)
    anos = nb.index
    if not ne.index.isin(anos).all():
        raise ValueError("ano com episódio e sem setor-mês")
    qe, ne = (x.reindex(anos, fill_value=0).to_numpy() for x in (qe, ne))
    qb, nb = qb.to_numpy(), nb.to_numpy()
    sorteio = np.random.default_rng(semente).integers(0, len(anos), (replicas, len(anos)))
    n = ne[sorteio].sum(axis=1)
    ok = n > 0
    if not ok.any():
        return np.nan, np.nan, replicas
    dif = qe[sorteio].sum(axis=1)[ok] / n[ok] - qb[sorteio].sum(axis=1)[ok] / nb[sorteio].sum(axis=1)[ok]
    a = (1 - nivel) / 2
    return float(np.quantile(dif, a)), float(np.quantile(dif, 1 - a)), int((~ok).sum())


def mesmos_meses(ep: pd.DataFrame, base: pd.DataFrame) -> float:
    """Frequência dos demais setores no mês de cada episódio encerrado, média entre episódios (D58)."""
    enc = base[~base["aberto"].astype(bool)]
    valores = []
    for _, e in ep[~ep["aberto"].astype(bool)].iterrows():
        outros = enc[(enc["mes"] == e["mes"]) & (enc["setor"] != e["setor"])]
        valores.append(outros["queda"].astype(bool).mean())
    return float(np.mean(valores)) if valores else np.nan


def conclusao(encerrados: int, inferior: float) -> str:
    """Leitura fixada antes do cálculo (D57)."""
    if encerrados < MINIMO_EPISODIOS:
        return "inconclusivo: menos de 10 episódios encerrados"
    if inferior > 0:
        return "queda mais frequente após altas fortes"
    return "diferença não distinguível de zero ou de sinal contrário"


def main() -> None:
    ret, mercado, empresas = carregar()
    resumo = []
    for nome, regras in CENARIOS.items():
        for etapa, de, ate in (("A", None, FIM_A), ("B", INICIO_B, FIM_B)):
            # Etapa A com a mesma leitura até 2014-12 da Fase 1.
            corte = "2014-12" if etapa == "A" else None
            r, m, e = ret.loc[:corte], mercado.loc[:corte], empresas.loc[:corte]
            ep = identificar(r, m, e, regras, de=de, ate=ate)
            base = setores_meses(r, m, e, regras, de, ate)
            f, fb = frequencia(ep), frequencia(base)
            exato = ic_exato(f["quedas"], f["encerrados"])
            lo, hi, vazias = ic_diferenca(ep, base)
            resumo.append({"cenario": nome, "etapa": etapa, **f, "ic90_exato_inf": exato[0], "ic90_exato_sup": exato[1],
                           "setores_meses": fb["encerrados"], "freq_base": fb["frequencia"],
                           "freq_mesmos_meses": mesmos_meses(ep, base),
                           "diferenca": f["frequencia"] - fb["frequencia"], "ic90_dif_inf": lo, "ic90_dif_sup": hi,
                           "replicas_vazias": vazias,
                           "leitura": conclusao(f["encerrados"], lo) if etapa == "B" else "contexto"})
            if nome == "Caso base" and etapa == "B":
                ep.to_csv(SAIDA / "fase2_episodios.csv", index=False, float_format="%.4f", lineterminator="\n")
                print(ep.to_string())
    tab = pd.DataFrame(resumo)
    tab.to_csv(SAIDA / "fase2_resumo.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(tab.T.to_string())


if __name__ == "__main__":
    main()
