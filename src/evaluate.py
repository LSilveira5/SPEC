"""Validacao em janela expansiva, metricas e bootstrap (SPEC secoes 6 e 7; D14 a D21).

Uso (na raiz do projeto):  .venv/Scripts/python src/evaluate.py
Roda a Fase 3 (ver src/fase3.py) e grava reports/fase3_*.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

sys.path.append(str(Path(__file__).resolve().parent))

ORIGENS = range(1970, 2019)
BLOCO, REPLICAS, SEMENTE = 5, 2000, 20261224


# ---------------------------------------------------------------- janela expansiva

def training_window(panel: pd.DataFrame, T: int, h: int = 2) -> pd.DataFrame:
    """Observacoes cujo rotulo ja e conhecido em T: t <= T-h."""
    return panel[panel["year"] <= T - h]


def _n_crises(train: pd.DataFrame, onsets: dict | None, h: int) -> float:
    """Crises distintas antecedidas, em ate h anos, por alguma observacao do treino."""
    if onsets is None:
        return np.nan
    tem = set(zip(train["iso"], train["year"]))
    return sum(any((iso, c - k) in tem for k in range(1, h + 1)) for iso, cs in onsets.items() for c in set(cs))


def expanding_forecasts(panel: pd.DataFrame, models: dict, h: int = 2, origins=ORIGENS,
                        onsets: dict | None = None, coefs: list | None = None) -> pd.DataFrame:
    """Previsao para t = T em cada origem T, com tudo reajustado em t <= T-h (D14).

    Colunas: iso, year, y, p_<nome>, resumo do treino e, por modelo, conv_<nome>,
    sep_<nome> e tipo_sep_<nome> (NaN se o modelo nao tem essa nocao). Se `coefs` for
    uma lista, recebe os coeficientes padronizados de cada ajuste.
    """
    partes = []
    for T in origins:
        teste = panel[panel["year"] == T].reset_index(drop=True)
        if teste.empty:
            continue
        treino = training_window(panel, T, h)
        if treino.empty:
            raise ValueError(f"origem {T}: treino vazio")
        fc = teste[["iso", "year", "y"]].copy()
        x = teste.drop(columns="y")
        for nome, modelo in models.items():
            fc["p_" + nome] = np.asarray(modelo(treino.copy(), x.copy()), dtype=float)
            fc["conv_" + nome] = getattr(modelo, "converged_", np.nan)
            fc["sep_" + nome] = getattr(modelo, "separated_", np.nan)
            fc["tipo_sep_" + nome] = getattr(modelo, "separation_", np.nan)
            f = getattr(modelo, "fit_", None)
            if coefs is not None and f is not None:
                base = {"origem": T, "modelo": nome}
                coefs.append({**base, "variavel": "intercepto", "coef_padronizado": f.intercept_})
                coefs += [{**base, "variavel": v, "coef_padronizado": c, "media_treino": f.mean_[v],
                           "desvio_treino": f.scale_[v]} for v, c in zip(f.features, f.coef_)]
        fc["train_end"] = int(treino["year"].max())
        fc["n_train"], fc["n_pos_train"] = len(treino), int(treino["y"].sum())
        fc["n_crises_train"] = _n_crises(treino, onsets, h)
        partes.append(fc)
    if not partes:
        raise ValueError("nenhuma origem tem observacoes para prever")
    return pd.concat(partes, ignore_index=True)


# ---------------------------------------------------------------- amostras e recortes

def common_sample(main: pd.DataFrame, ext: pd.DataFrame) -> pd.DataFrame:
    """Linhas de `main` cujo par (iso, year) tambem esta em `ext`."""
    chave = ["iso", "year"]
    return main[pd.MultiIndex.from_frame(main[chave]).isin(pd.MultiIndex.from_frame(ext[chave]))]


def drop_gfc(fc: pd.DataFrame, h: int = 2) -> pd.DataFrame:
    """Sem os anos cuja janela t+1..t+h inclui 2007 ou 2008 (D19)."""
    return fc[~fc["year"].between(2007 - h, 2007)]


def pre_gfc(fc: pd.DataFrame, h: int = 2) -> pd.DataFrame:
    """So origens T <= 2006-h (D19)."""
    return fc[fc["year"] <= 2006 - h]


# ---------------------------------------------------------------- metricas

def scores(y, p) -> dict:
    """AUROC, precisao media (D20) e Brier."""
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    return {"auroc": float(roc_auc_score(y, p)), "pr_auc": float(average_precision_score(y, p)),
            "brier": float(brier_score_loss(y, p))}


def scores_rapido(y: np.ndarray, p: np.ndarray) -> tuple[float, float, float]:
    """As mesmas tres metricas em numpy, para o bootstrap. Conferida contra `scores` em cada execucao."""
    ordem = np.argsort(-p, kind="stable")
    ps, ys = p[ordem], y[ordem]
    fim = np.r_[np.flatnonzero(ps[1:] != ps[:-1]), len(ps) - 1]  # ultimo item de cada grupo empatado
    tp = np.cumsum(ys)[fim]
    fp = fim + 1 - tp
    dtp, dfp = np.diff(tp, prepend=0), np.diff(fp, prepend=0)
    auroc = (dfp * (tp - dtp / 2)).sum() / (tp[-1] * fp[-1])
    return auroc, (dtp * tp / (fim + 1)).sum() / tp[-1], ((y - p) ** 2).mean()


def calibration_table(y, p, bins: int = 5) -> pd.DataFrame:
    """Grupos por quantis de p. Empatados vao juntos, pelo posto medio, e podem restar menos grupos (D20)."""
    d = pd.DataFrame({"y": np.asarray(y, dtype=float), "p": np.asarray(p, dtype=float)})
    grupo = np.floor((d["p"].rank(method="average") - .5) * bins / len(d)).astype(int)
    t = d.groupby(grupo).agg(n=("y", "size"), y1=("y", "sum"), p_min=("p", "min"), p_max=("p", "max"),
                             p_mean=("p", "mean"), y_rate=("y", "mean"))
    return t.reset_index(drop=True)


# ---------------------------------------------------------------- bootstrap

def block_bootstrap(fc: pd.DataFrame, stat, block: int = BLOCO, reps: int = REPLICAS,
                    seed: int = SEMENTE) -> tuple[np.ndarray, int]:
    """Blocos moveis de anos, com todas as linhas do ano (D18).

    `stat` recebe o painel reamostrado e devolve um numero (saida de tamanho reps) ou um
    vetor (saida reps x k). Replica com uma so classe de y e sorteada de novo e contada.
    """
    d = fc.sort_values([c for c in ("year", "iso") if c in fc], kind="stable").reset_index(drop=True)
    if d["y"].nunique() < 2:
        raise ValueError("bootstrap exige as duas classes de y")
    y = d["y"].to_numpy()
    linhas = list(d.groupby("year").indices.items())
    linhas = [i for _, i in sorted(linhas, key=lambda par: par[0])]
    n = len(linhas)
    if not 1 <= block <= n:
        raise ValueError(f"bloco de {block} anos com {n} anos disponiveis")
    rng = np.random.default_rng(seed)
    saida, descartes = [], 0
    while len(saida) < reps:
        inicio = rng.integers(0, n - block + 1, size=-(-n // block))
        anos = (inicio[:, None] + np.arange(block)).ravel()[:n]
        idx = np.concatenate([linhas[a] for a in anos])
        if y[idx].min() == y[idx].max():
            descartes += 1
            continue
        saida.append(stat(d.iloc[idx]))
    return np.asarray(saida, dtype=float), descartes


def criterio_ml(fc: pd.DataFrame, p_ml: str = "p_rf", p_ref: str = "p_principal", block: int = BLOCO,
                reps: int = REPLICAS, seed: int = SEMENTE) -> dict:
    """"ML agrega valor" (SPEC, secao 7): AUROC maior, Brier menor e IC de 90% da diferenca de AUROC
    inteiramente acima de zero."""
    ml, ref = scores(fc["y"], fc[p_ml]), scores(fc["y"], fc[p_ref])

    def dif(d):
        y = d["y"].to_numpy()
        return scores_rapido(y, d[p_ml].to_numpy())[0] - scores_rapido(y, d[p_ref].to_numpy())[0]

    rep, _ = block_bootstrap(fc, dif, block=block, reps=reps, seed=seed)
    ic = tuple(float(v) for v in np.percentile(rep, [5, 95]))
    r = {"auroc_maior": ml["auroc"] > ref["auroc"], "brier_menor": ml["brier"] < ref["brier"],
         "ic_acima_de_zero": ic[0] > 0}
    return {**r, "atendido": all(r.values()), "ic_dif_auroc": ic}


if __name__ == "__main__":
    import fase3

    fase3.main()
