"""Modelos, validacao em janela expansiva, metricas e criterios da v2 (SPEC_v2 secoes 5 a 7; D42 a D44).

Nao tem execucao propria: o script da Fase 3 e src/v2/fase3.py. Carregue por caminho: `evaluate`
importado por nome e o modulo da v1, de onde vem o logit (D15), as metricas (D20) e o recorte da D19.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

if __name__ == "evaluate":
    raise ImportError("`evaluate` e o modulo da v1; carregue src/v2/evaluate.py por caminho, com outro nome")

V2 = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p).resolve() != V2]
if str(V2.parent) not in sys.path:
    sys.path.append(str(V2.parent))

from evaluate import (BLOCO, REPLICAS, SEMENTE, calibration_table, drop_gfc, pre_gfc, scores,  # noqa: E402,F401
                      scores_rapido, training_window)
from models import fit_logit, limites_winsor, winsorizar  # noqa: E402

ORIGENS = range(1988, 2024)
X = "d2_credito"
MODELOS = ["ingenuo", "A", "B", "C"]

# Lista fechada (Q22, D44): o que muda em relacao ao caso base.
ROBUSTEZES = {
    "r_lim_como_crise": {"emergentes": {"borderline_as_crisis": True}},
    "r_inflacao_25": {"emergentes": {"max_inflation": 0.25}},
    "r_sem_siria": {"excl": {"sem_siria": True}},
    "r_mantem_zimbabue": {"excl": {"manter_zimbabue": True}},
    "r_sem_quebras": {"excl": {"sem_quebras": True}},
    "r_sem_nicaragua": {"excl": {"sem_nicaragua": True}},
    "r_sem_alta_renda": {"emergentes": {"sem_alta_renda": True}},
    "r_h3": {"emergentes": {"h": 3}, "avancadas": {"h": 3}, "previsao": {"h": 3, "origins": range(1988, 2023)}},
    "r_pos2": {"emergentes": {"post": 2}, "avancadas": {"post": 2}},
    "r_winsor": {"previsao": {"winsor": True}},
    "r_bootstrap_pais": {"bootstrap": "pais"},
}


# ---------------------------------------------------------------- janela expansiva

def expanding_forecasts(em: pd.DataFrame, av: pd.DataFrame, origins=ORIGENS, h: int = 2,
                        winsor: bool = False) -> pd.DataFrame:
    """Previsao para os emergentes de t = T em cada origem T, com tudo reajustado em t <= T-h.

    ingenuo: frequencia nos emergentes. A: avancadas. B: emergentes. C: os dois, com inclinacao
    comum e intercepto proprio. `coef_*`: inclinacao de d2_credito, sem padronizacao.
    """
    em, av = em.assign(emergente=1.0), av.assign(emergente=0.0)
    partes = []
    for T in origins:
        teste = em[em["year"] == T].reset_index(drop=True)
        t_em, t_av = training_window(em, T, h), training_window(av, T, h)
        if teste.empty or t_em.empty or t_av.empty:
            raise ValueError(f"origem {T}: sem observacoes no treino ou na avaliacao")
        fc = teste[["iso", "year", "y"]].copy()
        fc["p_ingenuo"] = t_em["y"].mean()
        for nome, treino, variaveis in (("A", t_av, [X]), ("B", t_em, [X]),
                                        ("C", pd.concat([t_em, t_av], ignore_index=True), [X, "emergente"])):
            novo = teste
            if winsor:
                lim = limites_winsor(treino, [X])
                treino, novo = winsorizar(treino, lim), winsorizar(teste, lim)
            try:
                f = fit_logit(treino, variaveis)
            except ValueError as e:
                raise ValueError(f"origem {T}, modelo {nome}: {e}") from e
            fc["p_" + nome] = f.predict_proba1(novo)
            fc["coef_" + nome] = f.coef_[0] / f.scale_[X]
            fc["conv_" + nome], fc["sep_" + nome] = f.converged_, f.separated_
        for g, treino in (("em", t_em), ("av", t_av)):
            fc["train_end_" + g] = int(treino["year"].max())
            fc["n_train_" + g], fc["n_pos_train_" + g] = len(treino), int(treino["y"].sum())
        partes.append(fc)
    return pd.concat(partes, ignore_index=True)


def drop_asia(fc: pd.DataFrame, h: int = 2) -> pd.DataFrame:
    """Sem os anos cuja janela alcanca o episodio asiatico: t = 1995 a 1997 (h=3: 1994 a 1997)."""
    return fc[~fc["year"].between(1997 - h, 1997)]


# ---------------------------------------------------------------- metricas

def pares_por_ano(y, year) -> pd.Series:
    """Pares (y=1, y=0) em cada ano."""
    g = pd.Series(np.asarray(y, dtype=float)).groupby(np.asarray(year))
    return (g.sum() * (g.size() - g.sum())).astype(int)


def within_year_auroc(y, p, year) -> float:
    """Pares concordantes sobre o total, so com pares do mesmo ano, somados todos os anos. Empate vale 1/2.
    NaN se nenhum ano tem as duas classes."""
    y, p, year = np.asarray(y, dtype=float), np.asarray(p, dtype=float), np.asarray(year)
    ordem = np.lexsort((p, year))
    y, p, year = y[ordem], p[ordem], year[ordem]
    novo_ano = np.r_[True, year[1:] != year[:-1]]
    ini = np.flatnonzero(novo_ano | np.r_[True, p[1:] != p[:-1]])      # grupos (ano, p) empatados
    pos, neg = np.add.reduceat(y, ini), np.add.reduceat(1 - y, ini)
    ano = np.cumsum(novo_ano[ini]) - 1
    neg_ano = np.bincount(ano, neg)
    antes = np.cumsum(neg) - neg - (np.cumsum(neg_ano) - neg_ano)[ano]  # y=0 do mesmo ano com p menor
    total = (pos * neg_ano[ano]).sum()
    return float((pos * (antes + neg / 2)).sum() / total) if total else float("nan")


def crises_avaliadas(fc: pd.DataFrame, onsets: dict, h: int = 2) -> list:
    """Crises (iso, ano) com ao menos uma linha nos h anos anteriores."""
    obs = set(zip(fc["iso"], fc["year"]))
    return [(i, a) for i, anos in onsets.items() for a in anos if any((i, a - k) in obs for k in range(1, h + 1))]


def alert_table(fc: pd.DataFrame, col: str, cutoff: float, onsets: dict, h: int = 2) -> dict:
    """Alerta: probabilidade >= corte. Crise captada: ao menos um alerta nos h anos anteriores."""
    a = fc[fc[col] >= cutoff]
    crises, captadas = len(crises_avaliadas(fc, onsets, h)), len(crises_avaliadas(a, onsets, h))
    acertos = int(a["y"].sum())
    return {"alertas": len(a), "acertos": acertos, "falsos": len(a) - acertos,
            "crises": crises, "captadas": captadas, "perdidas": crises - captadas}


# ---------------------------------------------------------------- bootstrap

def _bootstrap(d: pd.DataFrame, stat, reps: int, sorteia) -> tuple[np.ndarray, int]:
    """`sorteia()` devolve (linhas, copia do ano). Replica sem nenhum par do mesmo ano e sorteada de novo."""
    if not pares_por_ano(d["y"], d["year"]).any():
        raise ValueError("nenhum ano tem as duas classes de y")
    y = d["y"].to_numpy(dtype=float)
    saida, descartes = [], 0
    while len(saida) < reps:
        idx, copia = sorteia()
        n = np.bincount(copia)
        pos = np.bincount(copia, y[idx])
        if not (pos * (n - pos)).any():
            descartes += 1
            continue
        r = d.iloc[idx]
        r["copia_ano"] = copia
        saida.append(stat(r))
    return np.asarray(saida, dtype=float), descartes


def _ordenado(fc: pd.DataFrame) -> pd.DataFrame:
    return fc.sort_values(["year", "iso"], kind="stable").reset_index(drop=True)


def block_bootstrap(fc: pd.DataFrame, stat, block: int = BLOCO, reps: int = REPLICAS,
                    seed: int = SEMENTE) -> tuple[np.ndarray, int]:
    """Blocos moveis de anos com todas as linhas do ano (D18), na sequencia dos anos presentes.

    `stat` recebe o painel reamostrado, com `copia_ano` identificando cada copia sorteada de um ano.
    Devolve as replicas e o numero de descartes.
    """
    d = _ordenado(fc)
    linhas = [np.flatnonzero(d["year"] == a) for a in sorted(d["year"].unique())]
    n = len(linhas)
    if not 1 <= block <= n:
        raise ValueError(f"bloco de {block} anos com {n} anos disponiveis")
    rng = np.random.default_rng(seed)

    def sorteia():
        inicio = rng.integers(0, n - block + 1, size=-(-n // block))
        anos = [linhas[a] for a in (inicio[:, None] + np.arange(block)).ravel()[:n]]
        return np.concatenate(anos), np.repeat(np.arange(n), [len(a) for a in anos])

    return _bootstrap(d, stat, reps, sorteia)


def country_bootstrap(fc: pd.DataFrame, stat, reps: int = REPLICAS, seed: int = SEMENTE) -> tuple[np.ndarray, int]:
    """Sorteio de paises inteiros, com reposicao. `copia_ano` e o proprio ano."""
    d = _ordenado(fc)
    linhas = [np.flatnonzero(d["iso"] == i) for i in sorted(d["iso"].unique())]
    ano = d["year"].to_numpy()
    rng = np.random.default_rng(seed)

    def sorteia():
        idx = np.concatenate([linhas[k] for k in rng.integers(0, len(linhas), size=len(linhas))])
        return idx, ano[idx]

    return _bootstrap(d, stat, reps, sorteia)


# ---------------------------------------------------------------- criterios da secao 7

def success_criteria(fc: pd.DataFrame, block: int = BLOCO, reps: int = REPLICAS, seed: int = SEMENTE) -> dict:
    """Os tres criterios. IC percentil de 90%; nas duas comparacoes com A, de 95%.

    O melhor e A, salvo se B ou C passar no teste de 95%; se os dois passarem, o de menor Brier.
    """
    cols = ["p_" + m for m in MODELOS]

    def stat(d):
        y = d["y"].to_numpy(dtype=float)
        brier = ((d[cols].to_numpy(dtype=float) - y[:, None]) ** 2).mean(axis=0)
        return np.r_[within_year_auroc(y, d["p_A"], d["copia_ano"]), brier]

    rep, descartes = block_bootstrap(fc[["iso", "year", "y"] + cols], stat, block, reps, seed)
    ponto = stat(fc.assign(copia_ano=fc["year"]))
    pos = {m: i + 1 for i, m in enumerate(MODELOS)}

    def dif(a, b, nivel):
        cauda = (100 - nivel) / 2
        ic = np.percentile(rep[:, pos[a]] - rep[:, pos[b]], [cauda, 100 - cauda])
        d = float(ponto[pos[a]] - ponto[pos[b]])
        return d, tuple(map(float, ic)), bool(d < 0 and ic[1] < 0)

    r = {"auroc_dentro_A": float(ponto[0]), "ic_transfere": tuple(map(float, np.percentile(rep[:, 0], [5, 95]))),
         "descartes": descartes}
    r["transfere"] = r["ic_transfere"][0] > .5
    passam = []
    for m in "BC":
        r[f"dif_{m}_A"], r[f"ic_{m}_A"], ok = dif(m, "A", 95)
        if ok:
            passam.append(m)
    r["emergentes_ajuda"] = bool(passam)
    r["melhor"] = min(passam, key=lambda m: ponto[pos[m]]) if passam else "A"
    r["dif_melhor_ingenuo"], r["ic_melhor_ingenuo"], r["probabilidades_uteis"] = dif(r["melhor"], "ingenuo", 90)
    return r


def choose_best(fc: pd.DataFrame, block: int = BLOCO, reps: int = REPLICAS, seed: int = SEMENTE) -> str:
    return success_criteria(fc, block, reps, seed)["melhor"]
