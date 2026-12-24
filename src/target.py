"""Alvo e regras de amostra (SPEC secao 3; D2 a D6 de DECISIONS.md).

As contas sao feitas em matrizes ano x pais com todos os anos do calendario, de
modo que defasagens e janelas seguem o ano, e nao a posicao da linha.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

GUERRAS = ((1914, 1918), (1939, 1945))


def para_matriz(df: pd.DataFrame, coluna: str) -> pd.DataFrame:
    """Matriz ano x pais de `coluna`. Ano sem linha vira NaN; par (iso, year) repetido da erro."""
    anos = pd.RangeIndex(int(df["year"].min()), int(df["year"].max()) + 1, name="year")
    return df.pivot(index="year", columns="iso", values=coluna).reindex(anos)


def para_linhas(matriz: pd.DataFrame, df: pd.DataFrame) -> pd.Series:
    """Valores da matriz nas linhas (iso, year) de `df`, com o indice de `df`."""
    lin = matriz.index.get_indexer(df["year"])
    col = matriz.columns.get_indexer(df["iso"])
    return pd.Series(matriz.to_numpy()[lin, col], index=df.index)


def _crises(df: pd.DataFrame) -> pd.DataFrame:
    c = para_matriz(df, "crisisJST").astype(float)
    if not (c.isna() | c.isin([0.0, 1.0])).all(axis=None):
        raise ValueError("crisisJST deve conter somente 0, 1 ou ausente")
    return c


def make_target(df: pd.DataFrame, h: int = 2) -> pd.Series:
    """1 se uma crise comeca entre t+1 e t+h; 0 se todos esses anos sao observados sem crise.

    NaN se nao ha crise observada e falta algum ano da janela (D5, D6).
    """
    if h < 1:
        raise ValueError("h deve ser pelo menos 1")
    c = _crises(df)
    janela = np.stack([c.shift(-k).to_numpy() for k in range(1, h + 1)])
    tem_crise = (janela == 1).any(axis=0)
    completa = ~np.isnan(janela).any(axis=0)
    y = pd.DataFrame(np.select([tem_crise, completa], [1.0, 0.0], np.nan), c.index, c.columns)
    return para_linhas(y, df).rename("y")


def sample_mask(df: pd.DataFrame, h: int = 2, post: int = 4) -> pd.Series:
    """True se t esta fora da crise e dos `post` anos seguintes, fora das guerras (D3),
    fora dos ultimos h anos da base (D4) e tem rotulo observavel (D5)."""
    if post < 0:
        raise ValueError("post nao pode ser negativo")
    inicio = _crises(df) == 1
    recuperacao = inicio.astype(int).rolling(post + 1, min_periods=1).max() == 1
    ano = df["year"]
    guerra = pd.Series(False, index=df.index)
    for a, b in GUERRAS:
        guerra |= ano.between(a, b)
    return (~para_linhas(recuperacao, df) & ~guerra & (ano <= ano.max() - h)
            & make_target(df, h).notna()).astype(bool).rename("na_amostra")
