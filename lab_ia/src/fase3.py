"""Etapas C e D: situação atual e probabilidade (D60 a D66). Uso: python lab_ia/src/fase3.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import RAIZ, carregar  # noqa: E402
from diarios import carregar_diario  # noqa: E402
from episodios import Regras, condicao, frequencia, identificar, medidas, retorno_composto  # noqa: E402
from fase1 import CENARIOS  # noqa: E402
from fase2 import FIM_B, ic_exato, setores_meses  # noqa: E402

T = "2026-10"
SETORES_IA = ("Chips", "Hardw", "Softw")
MIN_TREINO = 15
REPLICAS, SEMENTE, NIVEL = 5000, 20261226, 0.90
VARIAVEIS = ("mudanca_volatilidade", "aceleracao")
SAIDA = RAIZ / "lab_ia" / "reports"


# Etapa C ----------------------------------------------------------------------

def situacao(ret, mercado, empresas, regras: Regras, mes: str) -> pd.DataFrame:
    """Medidas de cada setor no mês e se a condição de alta vale, só com dados até o mês (D60)."""
    ret, mercado, empresas = ret.loc[:mes], mercado.loc[:mes], empresas.loc[:mes]
    med = medidas(ret, mercado, regras)
    t = pd.Period(mes, "M")
    tab = pd.DataFrame({"empresas": empresas.loc[t], "ret_24m": med["r24"].loc[t],
                        "acima_mercado_24m": med["exc24"].loc[t], "ret_60m": med["r60"].loc[t],
                        "condicao": condicao(med, empresas, regras).loc[t]})
    tab["ligado_a_ia"] = tab.index.isin(SETORES_IA)
    tab.index.name = "setor"
    return tab.sort_values("acima_mercado_24m", ascending=False)


# Variáveis do logit -----------------------------------------------------------

def aceleracao(ret: pd.DataFrame) -> pd.DataFrame:
    """Retorno de 24 meses menos o dos primeiros 12 desses 24 meses."""
    return retorno_composto(ret, 24) - retorno_composto(ret, 12).shift(12)


def mudanca_volatilidade(diario: pd.DataFrame, setores_por_mes: pd.DataFrame) -> pd.DataFrame:
    """Mudança em 12 meses do posto percentual, entre setores, do desvio-padrão diário de 12 meses.

    `setores_por_mes`: retornos mensais, usados para exigir os 12 meses sem lacuna.
    """
    meses = diario.index.to_period("M")
    vol = {}
    for m in setores_por_mes.index[11:]:
        bloco = diario[(meses >= m - 11) & (meses <= m)]
        ok = setores_por_mes.loc[m - 11: m].notna().all() & bloco.notna().all()
        vol[m] = bloco.std(ddof=1).where(ok)
    vol = pd.DataFrame(vol).T.reindex(index=setores_por_mes.index, columns=setores_por_mes.columns)
    vol.index = setores_por_mes.index
    posto = vol.astype(float).rank(axis=1, pct=True)
    return posto - posto.shift(12)


# Etapa D ----------------------------------------------------------------------

def ajustar(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float, float]:
    """Logit com uma variável padronizada no treino e penalidade L2 fixa (C = 1) na inclinação."""
    m, s = float(np.mean(x)), float(np.std(x))
    z = (x - m) / s if s > 0 else np.zeros_like(x, dtype=float)
    X = np.column_stack([np.ones(len(z)), z])
    pen = np.diag([0.0, 1.0])
    b = np.array([np.log(y.mean() / (1 - y.mean())), 0.0])
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b))
        passo = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + pen, X.T @ (y - p) - pen @ b)
        b = b + passo
        if np.abs(passo).max() < 1e-10:
            return float(b[0]), float(b[1]), m, s
    raise RuntimeError("logit não convergiu")


def prever(par: tuple[float, float, float, float], x):
    a, b, m, s = par
    z = (np.asarray(x, dtype=float) - m) / s if s > 0 else np.zeros_like(np.asarray(x, dtype=float))
    return 1 / (1 + np.exp(-(a + b * z)))


def validacao_temporal(ep: pd.DataFrame, minimo: int = MIN_TREINO) -> pd.DataFrame:
    """Previsão de cada episódio só com os que já tinham desfecho conhecido (mês + 24 <= t)."""
    ep = ep[~ep["aberto"].astype(bool)].dropna(subset=list(VARIAVEIS)).sort_values(["mes", "setor"])
    y = ep["queda"].astype(bool).astype(float).to_numpy()
    linhas = []
    for i, (_, e) in enumerate(ep.iterrows()):
        treino = (ep["mes"].map(lambda m: m + 24) <= e["mes"]).to_numpy()
        if treino.sum() < minimo or y[treino].min() == y[treino].max():
            continue
        linha = {"setor": e["setor"], "mes": e["mes"], "queda": y[i], "n_treino": int(treino.sum()),
                 "frequencia": y[treino].mean()}
        for v in VARIAVEIS:
            linha[v] = float(prever(ajustar(ep[v].to_numpy(dtype=float)[treino], y[treino]), e[v]))
        linhas.append(linha)
    return pd.DataFrame(linhas)


def brier(val: pd.DataFrame) -> dict:
    return {k: float(((val[k] - val["queda"]) ** 2).mean()) for k in ("frequencia", *VARIAVEIS)}


def escolher(b: dict) -> str:
    """Frequência, salvo se algum logit tiver Brier estritamente menor (D64)."""
    melhor = min(VARIAVEIS, key=lambda v: b[v])
    return melhor if b[melhor] < b["frequencia"] else "frequencia"


def grupos_por_ano(meses: pd.Series) -> np.ndarray:
    return meses.map(lambda m: m.year).to_numpy()


def grupos_encadeados(meses: pd.Series, folga: int = 12) -> np.ndarray:
    """Episódios a até `folga` meses do anterior ficam no mesmo grupo."""
    ordem = np.array([m.ordinal for m in meses])
    idx = np.argsort(ordem, kind="stable")
    g = np.empty(len(ordem), dtype=int)
    g[idx] = np.concatenate([[0], np.cumsum(np.diff(ordem[idx]) > folga)])
    return g


def _amostras(grupos: np.ndarray, replicas: int, semente: int):
    unicos = np.unique(grupos)
    membros = [np.flatnonzero(grupos == u) for u in unicos]
    rng = np.random.default_rng(semente)
    for _ in range(replicas):
        yield np.concatenate([membros[j] for j in rng.integers(0, len(unicos), len(unicos))])


def _quantis(v) -> tuple[float, float]:
    a = (1 - NIVEL) / 2
    return float(np.quantile(v, a)), float(np.quantile(v, 1 - a))


def ic_frequencia(queda, grupos, replicas: int = REPLICAS, semente: int = SEMENTE) -> tuple[float, float]:
    """IC de 90% da frequência, reamostrando grupos inteiros de episódios (D62)."""
    y = np.asarray(queda, dtype=float)
    return _quantis([y[a].mean() for a in _amostras(np.asarray(grupos), replicas, semente)])


def ic_logit(x, queda, grupos, alvo: float, replicas: int = REPLICAS, semente: int = SEMENTE):
    """IC de 90% da probabilidade do logit, reajustado em cada réplica com as duas classes."""
    x, y = np.asarray(x, dtype=float), np.asarray(queda, dtype=float)
    v = [float(prever(ajustar(x[a], y[a]), alvo)) for a in _amostras(np.asarray(grupos), replicas, semente)
         if 0 < y[a].mean() < 1]
    return _quantis(v)


def main() -> None:
    ret, mercado, empresas = carregar(ate=T)
    if str(ret.index[-1]) != T:
        raise ValueError("último mês diferente do fixado na D60")
    regras = Regras()
    atual = situacao(ret, mercado, empresas, regras, T)

    # Etapa C
    recentes = identificar(ret, mercado, empresas, regras, de=str(pd.Period(FIM_B, "M") + 1), ate=T)
    recentes["ainda_em_alta"] = [bool(atual.loc[s, "condicao"]) for s in recentes["setor"]]
    recentes = recentes.drop(columns=["aberto", "queda", "perda_max", "meses_ate_40"])
    em_alta = atual[atual["condicao"]].index.tolist()
    ia_em_alta = [s for s in em_alta if s in SETORES_IA]
    atual.to_csv(SAIDA / "fase3_situacao.csv", float_format="%.4f", lineterminator="\n")
    recentes.to_csv(SAIDA / "fase3_episodios_abertos.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(atual.head(12).to_string(), "\n", atual[atual["ligado_a_ia"]].to_string(), "\n", recentes.to_string())
    print("Em alta:", em_alta, "| ligados a IA:", ia_em_alta)
    if not ia_em_alta:
        print("Nenhum setor ligado a IA satisfaz a condição: a etapa D não é executada (D61).")
        return

    # Etapa D
    ep = identificar(ret, mercado, empresas, regras, ate=FIM_B)
    acel, dvol = aceleracao(ret), mudanca_volatilidade(carregar_diario(), ret)
    ep["aceleracao"] = [acel.loc[m, s] for s, m in zip(ep["setor"], ep["mes"])]
    ep["mudanca_volatilidade"] = [dvol.loc[m, s] for s, m in zip(ep["setor"], ep["mes"])]
    ep.to_csv(SAIDA / "fase3_episodios_historicos.csv", index=False, float_format="%.4f", lineterminator="\n")
    val = validacao_temporal(ep)
    val.to_csv(SAIDA / "fase3_validacao.csv", index=False, float_format="%.4f", lineterminator="\n")
    b = brier(val)
    escolhido = escolher(b)
    print("Validação:", len(val), "episódios; Brier:", b, "| escolhido:", escolhido)

    enc = ep[~ep["aberto"].astype(bool)]
    y, anos = enc["queda"].astype(bool).to_numpy(), grupos_por_ano(enc["mes"])
    linhas = []

    def registrar(nome, freq, n, quedas, ic):
        linhas.append({"calculo": nome, "encerrados": n, "quedas": quedas, "probabilidade": freq,
                       "ic90_inf": ic[0], "ic90_sup": ic[1]})

    registrar("Principal: frequência histórica, IC por ano", y.mean(), len(y), int(y.sum()), ic_frequencia(y, anos))
    registrar("IC por episódios encadeados (até 12 meses)", y.mean(), len(y), int(y.sum()),
              ic_frequencia(y, grupos_encadeados(enc["mes"])))
    registrar("IC exato, como se independentes", y.mean(), len(y), int(y.sum()), ic_exato(int(y.sum()), len(y)))
    for nome, r in list(CENARIOS.items())[1:]:
        e = identificar(ret, mercado, empresas, r, ate=FIM_B)
        e = e[~e["aberto"].astype(bool)]
        q = e["queda"].astype(bool).to_numpy()
        registrar(nome, frequencia(e)["frequencia"], len(q), int(q.sum()), ic_frequencia(q, grupos_por_ano(e["mes"])))
    # Contexto: todos os meses em alta forte, e não só o primeiro de cada episódio.
    sm = setores_meses(ret, mercado, empresas, regras, None, FIM_B)
    cond = condicao(medidas(ret, mercado, regras), empresas, regras)
    em_condicao = np.array([bool(cond.loc[m, s]) for s, m in zip(sm["setor"], sm["mes"])])
    sm = sm[em_condicao & ~sm["aberto"].astype(bool).to_numpy()]
    q = sm["queda"].astype(bool).to_numpy()
    registrar("Todos os meses em alta forte", q.mean(), len(q), int(q.sum()), ic_frequencia(q, grupos_por_ano(sm["mes"])))
    t = pd.Period(T, "M")
    completos = enc.dropna(subset=list(VARIAVEIS))
    yc, gc = completos["queda"].astype(bool).to_numpy().astype(float), grupos_por_ano(completos["mes"])
    for v, valores in (("mudanca_volatilidade", dvol), ("aceleracao", acel)):
        x = completos[v].to_numpy(dtype=float)
        par = ajustar(x, yc)
        for s in em_alta:
            alvo = float(valores.loc[t, s])
            registrar(f"Logit {v}: {s} (x = {alvo:.3f})", float(prever(par, alvo)), len(yc), int(yc.sum()),
                      ic_logit(x, yc, gc, alvo))
    tab = pd.DataFrame(linhas)
    tab.to_csv(SAIDA / "fase3_probabilidades.csv", index=False, float_format="%.4f", lineterminator="\n")
    pd.DataFrame([{"modelo": k, "brier": v, "n": len(val), "escolhido": k == escolhido} for k, v in b.items()]).to_csv(
        SAIDA / "fase3_brier.csv", index=False, float_format="%.5f", lineterminator="\n")
    print(tab.to_string())


if __name__ == "__main__":
    main()
