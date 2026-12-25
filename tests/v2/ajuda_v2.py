"""Apoio aos testes da v2. Somente paineis ficticios; a base real nunca e lida.

Nao ha conftest.py em tests/v2: os testes da v1 fazem `from conftest import ...`,
e um segundo modulo chamado `conftest` disputaria o mesmo nome.

`src/v2/features.py` tem o mesmo nome do modulo da v1 (`src/features.py`), por isso
e carregado por caminho, com o nome `features_v2`.
"""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[2]
CAMINHO = RAIZ / "src" / "v2" / "features.py"
for _p in (str(RAIZ), str(RAIZ / "src")):
    if _p not in sys.path:
        sys.path.append(_p)

N = np.nan


@pytest.fixture
def fv2():
    """Modulo src/v2/features.py. Enquanto nao existir, cada teste falha sozinho."""
    nome = "features_v2"
    if nome not in sys.modules:
        if not CAMINHO.exists():
            raise ModuleNotFoundError(f"modulo ainda inexistente: {CAMINHO}", name=nome)
        spec = importlib.util.spec_from_file_location(nome, CAMINHO)
        modulo = importlib.util.module_from_spec(spec)
        sys.modules[nome] = modulo
        try:
            spec.loader.exec_module(modulo)
        except BaseException:
            del sys.modules[nome]
            raise
    return sys.modules[nome]


def pais(iso, anos, credito=50.0, defl=2.0, pop=5_000_000.0, classe="UM"):
    """Linhas de um pais emergente. Cada coluna e um escalar ou uma lista do tamanho de `anos`.

    `credito` e `defl` em percentual, como na fonte.
    """
    return pd.DataFrame({"iso": iso, "year": list(anos), "credito_pct": credito,
                         "deflator_pct": defl, "pop": pop, "classe": classe})


def painel(*paises):
    return pd.concat(paises, ignore_index=True)


def crises(*linhas):
    """Cada linha: (iso, ano de inicio) para sistemica ou (iso, ano, 1) para limitrofe."""
    t = [(l[0], l[1], l[2] if len(l) > 2 else 0) for l in linhas]
    return pd.DataFrame(t, columns=["iso", "year", "limitrofe"]).astype(
        {"year": "int64", "limitrofe": "int64"})


def muda(df, iso, ano, coluna, v):
    df = df.copy()
    linha = (df.iso == iso) & (df.year == ano)
    assert linha.sum() == 1, (iso, ano)
    df.loc[linha, coluna] = v
    return df


def sem_linha(df, iso, ano):
    return df[~((df.iso == iso) & (df.year == ano))]


def anos(df, mask, iso="AAA"):
    """Anos de `iso` em que a mascara e verdadeira."""
    assert mask.index.equals(df.index)
    assert mask.dtype == bool
    return sorted(df.loc[mask & (df.iso == iso), "year"].tolist())


def confere(df, serie, iso, esperado):
    """`esperado`: {ano: valor}; N exige ausente."""
    obtido = []
    for ano in esperado:
        linha = df.index[(df.iso == iso) & (df.year == ano)]
        assert len(linha) == 1, (iso, ano)
        obtido.append(serie.loc[linha[0]])
    np.testing.assert_allclose(
        np.array(obtido, dtype=float), np.array(list(esperado.values()), dtype=float),
        rtol=0, atol=1e-9, equal_nan=True, err_msg=f"{iso} {list(esperado)}")


def embaralha(df, semente=7):
    """Ordem aleatoria e indice nao sequencial."""
    s = df.sample(frac=1, random_state=semente)
    s.index = [1000 + 3 * int(i) for i in np.random.default_rng(semente).permutation(len(s))]
    return s


def faixa(a, b):
    """Anos de a ate b, inclusive."""
    return list(range(a, b + 1))
