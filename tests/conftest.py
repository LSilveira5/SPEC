"""Caminhos e utilitarios comuns. Somente paineis ficticios; a base real nunca e lida."""

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
for _p in (str(RAIZ), str(RAIZ / "src")):
    if _p not in sys.path:
        sys.path.append(_p)

COLUNAS = ["iso", "year", "crisisJST", "tloans", "gdp", "stir", "ltrate", "hpnom", "cpi", "ca"]


# Importacao dentro da fixture: enquanto o modulo nao existir, cada teste falha
# individualmente com ModuleNotFoundError.
@pytest.fixture
def target():
    return importlib.import_module("target")


@pytest.fixture
def features():
    return importlib.import_module("features")


def pais(iso, anos, **colunas):
    """Linhas de um pais. Cada coluna e um escalar ou uma lista do tamanho de `anos`."""
    anos = list(anos)
    base = dict(crisisJST=0.0, tloans=50.0, gdp=100.0, stir=2.0, ltrate=3.0,
                hpnom=100.0, cpi=100.0, ca=0.0)
    base.update(colunas)
    return pd.DataFrame({"iso": iso, "year": anos, **base}, columns=COLUNAS)


def painel(*paises):
    return pd.concat(paises, ignore_index=True)


def valor(df, serie, iso, ano):
    """Valor de `serie` (alinhada a df) na linha (iso, ano)."""
    linha = df.index[(df.iso == iso) & (df.year == ano)]
    assert len(linha) == 1, (iso, ano)
    return serie.loc[linha[0]]


def confere(df, serie, iso, esperado):
    """`esperado`: {ano: valor}; np.nan exige ausente."""
    obtido = [valor(df, serie, iso, ano) for ano in esperado]
    np.testing.assert_allclose(
        np.array(obtido, dtype=float), np.array(list(esperado.values()), dtype=float),
        rtol=0, atol=1e-9, equal_nan=True, err_msg=f"{iso} {list(esperado)}")


def embaralha(df, semente=7):
    """Ordem aleatoria e indice nao sequencial."""
    s = df.sample(frac=1, random_state=semente)
    s.index = [1000 + 3 * i for i in np.random.default_rng(semente).permutation(len(s))]
    return s


@pytest.fixture
def models():
    return importlib.import_module("models")


@pytest.fixture
def evaluate():
    return importlib.import_module("evaluate")


@pytest.fixture
def fase3():
    return importlib.import_module("fase3")
