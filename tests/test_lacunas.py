"""Lacunas da auditoria da Fase 2: preenchimento de series e validacoes de entrada."""

import numpy as np
import pytest

from conftest import pais, painel, valor

ANOS = list(range(2000, 2007))
# Serie bruta -> {variavel: anos (>= 2002) que ficam ausentes com a lacuna em 2002}.
EFEITO = {
    "tloans": {"d2_credito": {2002, 2004}},
    "gdp": {"d2_credito": {2002, 2004}, "ca_pib": {2002}},
    "stir": {"inclinacao": {2002}},
    "ltrate": {"inclinacao": {2002}},
    "hpnom": {"d2_imoveis_real": {2002, 2004}},
    "cpi": {"d2_imoveis_real": {2002, 2004}, "inflacao": {2002, 2003}},
    "ca": {"ca_pib": {2002}},
}
PROPRIAS = ["d2_credito", "inclinacao", "d2_imoveis_real", "ca_pib", "inflacao"]


def tres():
    """Series nao lineares: qualquer preenchimento produz um numero, nunca ausente."""
    n = np.arange(len(ANOS), dtype=float)
    return painel(*[
        pais(iso, ANOS, tloans=50 + k * n ** 2, gdp=100 + k * n ** 3, stir=1 + k * n ** 2 / 10,
             ltrate=3 + k * n / 3, hpnom=100 + k * n ** 2, cpi=100 + k * n ** 1.5,
             ca=k * n ** 2 - 3)
        for iso, k in [("AAA", 1.0), ("BBB", 2.0), ("CCC", 3.0)]])


@pytest.mark.parametrize("serie", list(EFEITO))
def test_lacuna_no_meio_da_serie_nao_e_preenchida(features, serie):
    df = tres()
    df.loc[(df.iso == "AAA") & (df.year == 2002), serie] = np.nan
    f = features.make_features(df, exclusions=[])
    for variavel in PROPRIAS:
        ausentes = {a for a in ANOS
                    if a >= 2002 and np.isnan(valor(df, f[variavel], "AAA", a))}
        assert ausentes == EFEITO[serie].get(variavel, set()), (serie, variavel)
    # A media dos outros usa so quem tem dado (nada preenchido para AAA).
    for variavel in ("d2_credito", "inclinacao"):
        if 2002 in EFEITO[serie].get(variavel, set()):
            assert valor(df, f[variavel + "_outros"], "BBB", 2002) == pytest.approx(
                valor(df, f[variavel], "CCC", 2002))


def chamadas(target, features):
    return {
        "make_target": target.make_target,
        "sample_mask": target.sample_mask,
        "make_features": lambda d: features.make_features(d, exclusions=[]),
        "build_panel": lambda d: features.build_panel(d, exclusions=[]),
    }


@pytest.mark.parametrize("funcao", ["make_target", "sample_mask", "make_features", "build_panel"])
@pytest.mark.parametrize("identica", [True, False])
def test_par_iso_year_duplicado_da_erro(target, features, funcao, identica):
    df = tres()
    extra = df.iloc[[2]].copy()
    if not identica:
        extra["tloans"] = 999.0
    with pytest.raises(ValueError):
        chamadas(target, features)[funcao](painel(df, extra))


@pytest.mark.parametrize("funcao", ["make_target", "sample_mask", "build_panel"])
@pytest.mark.parametrize("ruim", [2.0, -1.0, 0.5])
def test_crisisjst_fora_de_0_1_da_erro(target, features, funcao, ruim):
    df = tres()
    df.loc[3, "crisisJST"] = ruim
    with pytest.raises(ValueError):
        chamadas(target, features)[funcao](df)


@pytest.mark.parametrize("funcao", ["make_features", "build_panel"])
@pytest.mark.parametrize("variavel", ["nao_existe", "stir", "d2_credit"])
def test_exclusao_de_variavel_desconhecida_da_erro(features, funcao, variavel):
    ex = [{"iso": "AAA", "variavel": variavel, "origem": "stir", "anos": (2002,)}]
    with pytest.raises((ValueError, KeyError)):
        getattr(features, funcao)(tres(), exclusions=ex)
