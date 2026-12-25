"""Apoio aos testes da Fase 3 (src/v2/evaluate.py). Somente paineis ficticios.

O modulo da v2 tem o mesmo nome do da v1 (`src/evaluate.py`): e carregado por caminho,
com o nome `evaluate_v2`. A maxima verossimilhanca de referencia e um Newton proprio.
"""

import importlib.util
import sys

import numpy as np
import pandas as pd
import pytest

from ajuda_v2 import RAIZ

CAMINHO = RAIZ / "src" / "v2" / "evaluate.py"
P = ["p_ingenuo", "p_A", "p_B", "p_C"]


@pytest.fixture
def ev2():
    """Modulo src/v2/evaluate.py. Enquanto nao existir, cada teste falha sozinho."""
    nome = "evaluate_v2"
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


def celula(prefixo, ano, x, n, k):
    """n paises distintos no ano, todos com d2_credito = x, k deles com y = 1."""
    return pd.DataFrame({"iso": [f"{prefixo}{i:03d}" for i in range(n)], "year": ano,
                         "y": [1.0] * k + [0.0] * (n - k), "d2_credito": float(x)})


def junta(*partes):
    return pd.concat(partes, ignore_index=True)


def aleatorio(prefixo, anos, n, escala, a=-1.5, b=4.0, semente=0):
    """Painel de n paises por ano, com y sorteado de um logit em x."""
    rng = np.random.default_rng(semente)
    anos = list(anos)
    x = rng.uniform(-escala, escala, n * len(anos))
    y = (rng.random(len(x)) < 1 / (1 + np.exp(-(a + b * x)))).astype(float)
    return pd.DataFrame({"iso": [f"{prefixo}{i:02d}" for i in range(n)] * len(anos),
                         "year": np.repeat(anos, n), "y": y, "d2_credito": x})


def newton(x, y):
    """Coeficientes de um logit sem penalizacao; a primeira coluna de `x` e o intercepto."""
    b = np.zeros(x.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-x @ b))
        passo = np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x, x.T @ (y - p))
        b = b + passo
        if np.abs(passo).max() < 1e-12:
            return b
    raise AssertionError("Newton de referencia nao convergiu")


def logistica(eta):
    return 1 / (1 + np.exp(-np.asarray(eta, dtype=float)))


def ordenado(fc):
    return fc.sort_values(["year", "iso"]).reset_index(drop=True)
