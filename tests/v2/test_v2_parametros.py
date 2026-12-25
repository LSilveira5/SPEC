"""Repasse de parametros e configuracao do painel real. Sem a base real.

Valores esperados de SPEC_v2 secao 4 e de DECISIONS.md (D26 a D41).
"""

import types

import numpy as np
import pandas as pd
import pytest

from ajuda_v2 import (N, anos, confere, crises, faixa, fv2, pais, painel)  # noqa: F401

COLUNAS = ["iso", "year", "y", "d2_credito"]


def anos_de(p, iso):
    return p.loc[p.iso == iso, "year"].tolist()


# ---------------------------------------------------------------- limitrofe com h != 2

@pytest.mark.parametrize("h, amostra", [
    (1, faixa(2002, 2006) + faixa(2013, 2016)),
    (3, faixa(2002, 2004) + faixa(2013, 2016)),
])
def test_janela_da_limitrofe_acompanha_h(fv2, h, amostra):
    df = pais("AAA", faixa(2000, 2016))
    assert anos(df, fv2.sample_mask(df, crises(("AAA", 2008, 1)), h=h)) == amostra


# ---------------------------------------------------------------- build_panel

@pytest.mark.parametrize("post, amostra", [
    (0, faixa(2002, 2004) + faixa(2006, 2012)),
    (2, faixa(2002, 2004) + faixa(2008, 2012)),
])
def test_build_panel_repassa_post(fv2, post, amostra):
    p = fv2.build_panel(pais("AAA", faixa(2000, 2012)), crises(("AAA", 2005)), post=post)
    assert anos_de(p, "AAA") == amostra


def test_build_panel_repassa_h_a_mascara_na_limitrofe(fv2):
    p = fv2.build_panel(pais("AAA", faixa(2000, 2012)), crises(("AAA", 2008, 1)), h=3)
    # t=2005 so sai se a mascara tambem olhar t+3.
    assert anos_de(p, "AAA") == faixa(2002, 2004)


@pytest.mark.parametrize("h, ultimo", [(1, 2024), (3, 2022)])
def test_build_panel_repassa_h_a_mascara_no_fim(fv2, h, ultimo):
    p = fv2.build_panel(pais("AAA", faixa(2018, 2025)), crises(), h=h)
    assert anos_de(p, "AAA") == faixa(2020, ultimo)
    assert p.y.notna().all()


# ---------------------------------------------------------------- advanced_panel

def jst_quatro():
    """2000-2015, quatro paises. AAA: tloans k^2, crise em 2006. Aos demais falta uma
    variavel que so o conjunto ampliado usa: BBB sem ca, CCC sem hpnom, DDD sem cpi."""
    anos_ = faixa(2000, 2015)

    def um(iso, tloans, **colunas):
        base = dict(crisisJST=0.0, gdp=100.0, stir=2.0, ltrate=3.0, hpnom=100.0, cpi=100.0, ca=0.0)
        base.update(colunas)
        return pd.DataFrame({"iso": iso, "year": anos_,
                             "tloans": [float(tloans(t - 2000)) for t in anos_], **base})

    linear = lambda k: 50 + 5 * k  # noqa: E731
    return painel(um("AAA", lambda k: k ** 2, crisisJST=[float(t == 2006) for t in anos_]),
                  um("BBB", linear, ca=N), um("CCC", linear, hpnom=N), um("DDD", linear, cpi=N))


def test_avancadas_usam_o_conjunto_principal(fv2):
    p = fv2.advanced_panel(jst_quatro())
    assert anos_de(p, "AAA") == faixa(2002, 2005) + faixa(2011, 2013)
    for iso in ("BBB", "CCC", "DDD"):
        assert anos_de(p, iso) == faixa(2002, 2013), iso


@pytest.mark.parametrize("h, post, aaa, positivos, ultimo", [
    (3, 4, faixa(2002, 2005) + faixa(2011, 2012), [2003, 2004, 2005], 2012),
    (2, 2, faixa(2002, 2005) + faixa(2009, 2013), [2004, 2005], 2013),
    (3, 2, faixa(2002, 2005) + faixa(2009, 2012), [2003, 2004, 2005], 2012),
])
def test_avancadas_repassam_h_e_post(fv2, h, post, aaa, positivos, ultimo):
    import features as v1

    df = jst_quatro()
    p = fv2.advanced_panel(df, h=h, post=post)
    assert anos_de(p, "AAA") == aaa
    assert p.loc[p.y == 1, "year"].tolist() == positivos
    assert anos_de(p, "BBB") == faixa(2002, ultimo)
    pd.testing.assert_frame_equal(p.reset_index(drop=True),
                                  v1.build_panel(df, h, post, "main")[COLUNAS], check_dtype=False)


# ---------------------------------------------------------------- configuracao do painel real

D34 = {"KOR": (2001,), "MYS": (1990, 1992), "NZL": (1988,), "HUN": (1987,), "ZAF": (2002,),
       "TTO": (2001,), "POL": (2002, 2004), "TJK": (2004, 2006), "KGZ": (2007,), "JOR": (2008,)}  # D34 e D39
ISOS = ["AAA", "IRN", "ZWE", "ECU", "KWT", "SYR", "USA", "SLV", "NIC", *D34]
# Sem crises e com inflacao baixa em 1960-2025: t de 1969 (janela coberta) a 2023.
TUDO = faixa(1969, 2023)


def esperado_base():
    e = {iso: set(TUDO) for iso in ISOS}
    e["USA"] = set()                              # pais da JST
    e["IRN"] = set()                              # D31
    e["ZWE"] -= set(faixa(1960, 2005))            # D32
    e["ECU"] -= set(faixa(1988, 1995))            # D32
    e["KWT"] -= {2020, 2021}                      # D33; 2022 e 2023 ficam (D38)
    e["SLV"] -= {1986, 1987}                      # D37
    return e


def dados_ficticios(fv2):
    df = painel(*[pais(iso, faixa(1960, 2025)) for iso in ISOS])
    return {"load": fv2.carregar_load_v2(), "emergentes": df, "crises": crises(), "jst": ["USA"]}


def confere_amostra(p, esperado):
    for iso, anos_ in esperado.items():
        assert anos_de(p, iso) == sorted(anos_), iso


def test_painel_real_caso_base(fv2):
    """D31 a D33, D37 e paises da JST saem; quebras (D34, D39), Siria e Nicaragua (D41) ficam."""
    confere_amostra(fv2.painel_emergentes(dados_ficticios(fv2)), esperado_base())


def test_painel_real_sem_quebras_d34(fv2):
    e = esperado_base()
    for iso, quebras in D34.items():
        for a in quebras:
            e[iso] -= {a, a + 1}
    confere_amostra(fv2.painel_emergentes(dados_ficticios(fv2), excl={"sem_quebras": True}), e)


@pytest.mark.parametrize("opcao, iso, anos_", [
    ({"manter_zimbabue": True}, "ZWE", TUDO),             # D32
    ({"sem_siria": True}, "SYR", []),                     # D30
    ({"sem_nicaragua": True}, "NIC", sorted(set(TUDO) - {1979, 1980, 1983, 1984})),  # D41
])
def test_painel_real_robustezes(fv2, opcao, iso, anos_):
    e = esperado_base()
    e[iso] = set(anos_)
    confere_amostra(fv2.painel_emergentes(dados_ficticios(fv2), excl=opcao), e)


def test_painel_real_sem_alta_renda_d44(fv2):
    """Sai so quem e de alta renda (H) na primeira classificacao; UM e LM ficam."""
    dados = dados_ficticios(fv2)
    df = dados["emergentes"].copy()
    df.loc[df.iso == "KOR", "classe"] = "H"
    df.loc[df.iso == "MYS", "classe"] = "LM"
    dados["emergentes"] = df
    confere_amostra(fv2.painel_emergentes(dados), esperado_base())
    e = esperado_base()
    e["KOR"] = set()
    confere_amostra(fv2.painel_emergentes(dados, sem_alta_renda=True), e)


def test_painel_real_sem_exclusoes_da_fonte(fv2):
    e = {iso: set(TUDO) for iso in ISOS}
    e["USA"] = set()
    confere_amostra(fv2.painel_emergentes(dados_ficticios(fv2), excl={"fonte": False}), e)


def wdi_falso(L):
    """Substitui a leitura do zip do WDI. Credito: SYR 2000 + 500k, AAA 20 + 5k, k = ano - 2000."""
    anos_ = [str(a) for a in range(1960, 2026)]
    paises = pd.DataFrame({"Country Code": ["AAA", "SYR"], "Region": "x",
                           "Special Notes": ["", "Syria redenominated its currency at a rate of 100 old "
                                                 "Syrian pounds to one new Syrian pound."]})
    valores = {"AAA": {"FD.AST.PRVT.GD.ZS": lambda a: 20.0 + 5 * (a - 2000),
                       "NY.GDP.DEFL.KD.ZG": lambda a: 2.0, "SP.POP.TOTL": lambda a: 5e6}}
    valores["SYR"] = {**valores["AAA"], "FD.AST.PRVT.GD.ZS": lambda a: 2000.0 + 500 * (a - 2000)}
    longo = pd.DataFrame([{"Country Code": iso, "Indicator Code": cod,
                           **{a: f(int(a)) for a in anos_}}
                          for iso, v in valores.items() for cod, f in v.items()])
    codigos = list(valores["AAA"])
    tabelas = {"WDICountry.csv": paises, "WDICSV.csv": longo,
               "WDISeries.csv": pd.DataFrame({"Series Code": codigos}),
               "WDIcountry-series.csv": pd.DataFrame({"SeriesCode": []}),
               "WDIfootnote.csv": pd.DataFrame({"CountryCode": ["AAA"], "SeriesCode": [codigos[0]],
                                                "Year": ["YR2000"], "DESCRIPTION": ["x"]})}

    class ZipFalso:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def getinfo(self, nome):
            return types.SimpleNamespace(date_time=(2026, 1, 1, 0, 0, 0))

    return {"ler_zip": lambda nome, membro, **kw: tabelas[membro].copy(),
            "sha256": lambda caminho: L.FONTES.get(caminho.name, (None, None))[1],
            "zipfile": types.SimpleNamespace(ZipFile=ZipFalso)}


def test_dados_reais_aplicam_a_correcao_da_siria_e_os_paises_da_jst(fv2, monkeypatch):
    """`carregar_dados` com as leituras de arquivo trocadas por dados ficticios."""
    import load as load_v1

    L = fv2.carregar_load_v2()
    assert L.FATOR_SIRIA == 100
    for nome, falso in wdi_falso(L).items():
        monkeypatch.setattr(L, nome, falso)
    cr = pd.DataFrame(columns=["iso3", "ano_inicio", "limitrofe"]).astype(
        {"ano_inicio": "int64", "limitrofe": "int64"})
    monkeypatch.setattr(L, "carregar_renda",
                        lambda: {"primeira": {i: ("UM", 1987, "FY89") for i in ("AAA", "SYR")}})
    monkeypatch.setattr(L, "extrair_crises", lambda: cr)
    monkeypatch.setattr(L, "conferir_extracao_b", lambda c: 0)
    monkeypatch.setattr(L, "conferir_jst", lambda: {"paises": ["USA", "GBR"]})
    monkeypatch.setattr(fv2, "carregar_load_v2", lambda: L)
    monkeypatch.setattr(load_v1, "carregar_bruto", lambda: pd.DataFrame())

    dados = fv2.carregar_dados()
    assert list(dados["jst"]) == ["USA", "GBR"]
    p = fv2.painel_emergentes(dados)
    # d2: AAA 10 p.p. = .10; SYR 1000 p.p. na fonte, dividido por 100 = .10.
    for iso in ("AAA", "SYR"):
        d2 = p.loc[p.iso == iso, "d2_credito"]
        assert len(d2) == len(TUDO)
        np.testing.assert_allclose(d2, 0.10, rtol=0, atol=1e-9, err_msg=iso)


# ---------------------------------------------------------------- cenarios de load.py

@pytest.mark.parametrize("cenario, mudanca", [
    ("base", {}),
    ("r_sem_quebras", {iso: {t for a in q for t in (a, a + 1)} for iso, q in D34.items()}),      # D34 e D39
    ("r_sem_nicaragua", {"NIC": {1979, 1980, 1983, 1984}}),                                      # D41
])
def test_load_exclui_os_mesmos_anos(fv2, cenario, mudanca):
    L = fv2.carregar_load_v2()
    cfg = {**L.CASO_BASE, **{c[0]: c[3] for c in L.CENARIOS}[cenario]}
    obtido = {}
    for iso, a, b, *_ in L.exclusoes(cfg):
        obtido.setdefault(iso, set()).update(range(a, b + 1))
    esperado = {iso: set(TUDO) - s for iso, s in esperado_base().items() if iso != "USA"}
    for iso, s in mudanca.items():
        esperado[iso] |= s
    for iso, s in esperado.items():
        assert obtido.pop(iso, set()) & set(TUDO) == s, iso
    assert not obtido
