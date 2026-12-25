"""Variavel de credito, painel final, avancadas, vazamento e entradas (SPEC_v2 secoes 5 e 9).

Credito de AAA nos paineis principais: credito_pct = 20 + k^2, com k = ano - 2000.
Logo d2_credito = (k^2 - (k-2)^2)/100 = (4k - 4)/100:
2002 .04, 2003 .08, 2004 .12, 2005 .16, 2006 .20, 2007 .24, 2008 .28.
BBB: credito_pct = 30 + 5k, logo d2_credito = .10 sempre.
"""

import numpy as np
import pandas as pd
import pytest

from ajuda_v2 import (N, anos, confere, crises, embaralha, faixa, fv2, muda, pais,  # noqa: F401
                      painel, sem_linha)

COLUNAS = ["iso", "year", "y", "d2_credito"]


def quad(iso="AAA", a=2000, b=2012, **colunas):
    colunas.setdefault("credito", [20.0 + (t - 2000) ** 2 for t in faixa(a, b)])
    return pais(iso, faixa(a, b), **colunas)


def linear(iso="BBB", a=2000, b=2012, **colunas):
    colunas.setdefault("credito", [30.0 + 5 * (t - 2000) for t in faixa(a, b)])
    return pais(iso, faixa(a, b), **colunas)


def esperado(linhas):
    """linhas: (iso, ano, y, d2)."""
    return pd.DataFrame(linhas, columns=COLUNAS)


def confere_painel(obtido, linhas):
    assert list(obtido.columns) == COLUNAS
    pd.testing.assert_frame_equal(obtido.reset_index(drop=True), esperado(linhas),
                                  check_dtype=False, rtol=0, atol=1e-9)


# ---------------------------------------------------------------- make_features

def test_formato(fv2):
    df = embaralha(quad())
    f = fv2.make_features(df)
    assert list(f.columns) == ["d2_credito"]
    assert f.index.equals(df.index)


def test_10_pontos_percentuais_viram_010(fv2):
    df = pais("AAA", faixa(2000, 2003), credito=[30.0, 90.0, 40.0, 70.0])
    f = fv2.make_features(df)
    confere(df, f.d2_credito, "AAA", {2000: N, 2001: N, 2002: 0.10, 2003: -0.20})


def test_nao_reaplica_correcao_da_siria(fv2):
    """credito_pct ja chega corrigido (D30)."""
    df = pais("SYR", faixa(2000, 2002), credito=[10.0, 15.0, 25.0])
    confere(df, fv2.make_features(df).d2_credito, "SYR", {2002: 0.15})


def test_falta_em_t_ou_t_menos_2(fv2):
    df = muda(quad(b=2008), "AAA", 2004, "credito_pct", N)
    f = fv2.make_features(df)
    confere(df, f.d2_credito, "AAA",
            {2003: .08, 2004: N, 2005: .16, 2006: N, 2007: .24})


def test_ano_ausente_usa_calendario(fv2):
    df = sem_linha(quad(b=2008), "AAA", 2005)
    f = fv2.make_features(df)
    # 2006 = 2006 - 2004 (t-1 ausente nao importa); 2007 precisa de 2005.
    confere(df, f.d2_credito, "AAA", {2004: .12, 2006: .20, 2007: N, 2008: .28})


def test_paises_fora_de_ordem_nao_se_contaminam(fv2):
    df = embaralha(painel(quad(b=2004), linear(b=2004)))
    f = fv2.make_features(df)
    confere(df, f.d2_credito, "AAA", {2000: N, 2001: N, 2002: .04, 2004: .12})
    confere(df, f.d2_credito, "BBB", {2000: N, 2001: N, 2002: .10, 2004: .10})


# ---------------------------------------------------------------- build_panel

def test_painel_completo(fv2):
    df = embaralha(painel(linear(), quad()))
    p = fv2.build_panel(df, crises(("AAA", 2008)))
    aaa = [("AAA", a, y, d) for a, y, d in zip(
        faixa(2002, 2007), [0, 0, 0, 0, 1, 1], [.04, .08, .12, .16, .20, .24])]
    bbb = [("BBB", a, 0, .10) for a in faixa(2002, 2012)]
    confere_painel(p, aaa + bbb)


def test_painel_retira_variavel_ausente(fv2):
    df = muda(quad(b=2007), "AAA", 2004, "credito_pct", N)
    p = fv2.build_panel(df, crises())
    confere_painel(p, [("AAA", a, 0, d) for a, d in
                       [(2002, .04), (2003, .08), (2005, .16), (2007, .24)]])


def test_variavel_calculada_antes_do_filtro(fv2):
    # 2000-2001 fora por populacao e 1999-2003 por pos-crise: ainda servem de t-2.
    df = quad(b=2006, pop=[500_000.0] * 2 + [5_000_000.0] * 5)
    confere_painel(fv2.build_panel(df, crises()),
                   [("AAA", a, 0, d) for a, d in zip(faixa(2002, 2006),
                                                     [.04, .08, .12, .16, .20])])
    confere_painel(fv2.build_panel(quad(b=2006), crises(("AAA", 1999))),
                   [("AAA", 2004, 0, .12), ("AAA", 2005, 0, .16), ("AAA", 2006, 0, .20)])


def test_painel_repassa_os_parametros(fv2):
    df = painel(quad(b=2008), linear(b=2008, classe="H"))
    df = muda(df, "AAA", 2002, "deflator_pct", 30.0)        # tira 2002-2004 com limite 25%
    p = fv2.build_panel(df, crises(("AAA", 2008, 1)), h=3, post=4, max_inflation=0.25,
                        borderline_as_crisis=True, jst=["BBB"],
                        exclusions=[{"iso": "AAA", "anos": [2006]}])
    # h=3: y=1 em 2005-2007; 2008 e o inicio; 2006 excluido por lista.
    confere_painel(p, [("AAA", 2005, 1, .16), ("AAA", 2007, 1, .24)])


def test_painel_sem_limitrofe_no_caso_base(fv2):
    p = fv2.build_panel(quad(b=2008), crises(("AAA", 2008, 1)))
    confere_painel(p, [("AAA", a, 0, d) for a, d in zip(faixa(2002, 2005),
                                                        [.04, .08, .12, .16])])


# ---------------------------------------------------------------- vazamento

def aleatorio():
    rng = np.random.default_rng(1)
    blocos = []
    for iso in ("AAA", "BBB", "CCC"):
        n = 20
        blocos.append(pais(iso, faixa(2000, 2019), credito=rng.uniform(10, 90, n),
                           defl=rng.uniform(-5, 45, n), pop=rng.uniform(0.9e6, 3e6, n)))
    return painel(*blocos)


@pytest.mark.parametrize("modo", ["altera", "apaga", "remove"])
def test_dados_posteriores_a_t_nao_mudam_nada_ate_t(fv2, modo):
    df = aleatorio()
    cr = crises(("AAA", 2010), ("BBB", 2015, 1))
    dados = ["credito_pct", "deflator_pct", "pop"]
    f, m, y = fv2.make_features(df), fv2.sample_mask(df, cr), fv2.make_target(df, cr)
    assert m.any() and not m.all()
    rng = np.random.default_rng(2)
    for t in range(2000, 2019):
        futuro = df.year > t
        o = df.copy()
        if modo == "altera":
            o.loc[futuro, dados] = rng.uniform(100, 500, (int(futuro.sum()), len(dados)))
        elif modo == "apaga":
            o.loc[futuro, dados] = N
        else:
            o = o[~futuro]
        ate = df.index[~futuro]
        pd.testing.assert_frame_equal(fv2.make_features(o).loc[ate], f.loc[ate])
        assert fv2.sample_mask(o, cr).loc[ate].tolist() == m.loc[ate].tolist(), t
        np.testing.assert_array_equal(fv2.make_target(o, cr).loc[ate], y.loc[ate])


# ---------------------------------------------------------------- entradas

def test_nao_altera_as_entradas(fv2):
    df = embaralha(painel(quad(), linear()))
    cr = crises(("BBB", 2009, 1), ("AAA", 2008))
    jst, exc = ["ZZZ"], [{"iso": "AAA", "anos": [2003]}]
    antes_df, antes_cr = df.copy(deep=True), cr.copy(deep=True)
    fv2.make_target(df, cr, borderline_as_crisis=True)
    fv2.sample_mask(df, cr, jst=jst, exclusions=exc)
    fv2.make_features(df)
    fv2.build_panel(df, cr, borderline_as_crisis=True, jst=jst, exclusions=exc)
    pd.testing.assert_frame_equal(df, antes_df)
    pd.testing.assert_frame_equal(cr, antes_cr)
    assert jst == ["ZZZ"] and exc == [{"iso": "AAA", "anos": [2003]}]


@pytest.mark.parametrize("chamada", [
    lambda m, df: m.make_target(df, crises()),
    lambda m, df: m.sample_mask(df, crises()),
    lambda m, df: m.make_features(df),
    lambda m, df: m.build_panel(df, crises()),
], ids=["make_target", "sample_mask", "make_features", "build_panel"])
def test_par_iso_ano_duplicado_da_erro(fv2, chamada):
    df = quad(b=2005)
    df = pd.concat([df, df.iloc[[2]]], ignore_index=True)
    with pytest.raises(ValueError):
        chamada(fv2, df)


# ---------------------------------------------------------------- avancadas (JST)

def jst(iso, a, b, tloans, **colunas):
    base = dict(crisisJST=0.0, gdp=100.0, stir=2.0, ltrate=3.0, hpnom=100.0, cpi=100.0, ca=0.0)
    base.update(colunas)
    return pd.DataFrame({"iso": iso, "year": faixa(a, b),
                         "tloans": [float(tloans(t - a)) for t in faixa(a, b)], **base})


def tres_avancadas():
    """2000-2012. tloans/gdp: AAA k^2/100; BBB e CCC (50+5k)/100, d2 = .10.

    AAA tem crise em 2008 e nao tem juro longo em 2004.
    """
    return painel(
        jst("AAA", 2000, 2012, lambda k: k ** 2,
            crisisJST=[float(t == 2008) for t in faixa(2000, 2012)],
            ltrate=[N if t == 2004 else 3.0 for t in faixa(2000, 2012)]),
        jst("BBB", 2000, 2012, lambda k: 50 + 5 * k),
        jst("CCC", 2000, 2012, lambda k: 50 + 5 * k))


def test_avancadas_amostra_principal_da_v1(fv2):
    p = fv2.advanced_panel(embaralha(tres_avancadas()))
    # v1: ultimos dois anos da base fora (t <= 2010); 2008+ de AAA e pos-crise;
    # AAA 2004 sai por inclinacao ausente, embora d2_credito exista.
    aaa = [("AAA", 2002, 0, .04), ("AAA", 2003, 0, .08), ("AAA", 2005, 0, .16),
           ("AAA", 2006, 1, .20), ("AAA", 2007, 1, .24)]
    outros = [(i, a, 0, .10) for i in ("BBB", "CCC") for a in faixa(2002, 2010)]
    confere_painel(p, aaa + outros)


def test_avancadas_mantem_as_exclusoes_da_v1_d12(fv2):
    df = painel(jst("FIN", 1984, 1992, lambda k: 50 + 5 * k),
                jst("AAA", 1984, 1992, lambda k: 50 + 5 * k),
                jst("BBB", 1984, 1992, lambda k: 50 + 5 * k))
    p = fv2.advanced_panel(df)
    # D12: stir da FIN nao vale de 1987 a 2013.
    assert p.loc[p.iso == "FIN", "year"].tolist() == [1986]
    assert p.loc[p.iso == "AAA", "year"].tolist() == faixa(1986, 1990)


def test_avancadas_iguais_a_v1_e_nao_alteram_entrada(fv2):
    import features as v1

    df = embaralha(tres_avancadas())
    antes = df.copy(deep=True)
    ref = v1.build_panel(df, 2, 4, "main")[COLUNAS]
    p = fv2.advanced_panel(df)
    assert list(p.columns) == COLUNAS
    pd.testing.assert_frame_equal(p.reset_index(drop=True), ref, check_dtype=False)
    pd.testing.assert_frame_equal(df, antes)


def test_avancadas_par_duplicado_da_erro(fv2):
    df = tres_avancadas()
    with pytest.raises(ValueError):
        fv2.advanced_panel(pd.concat([df, df.iloc[[2]]], ignore_index=True))


def test_mesma_unidade_e_colunas_nos_dois_grupos(fv2):
    """O mesmo credito, em nivel/PIB (JST) e em % do PIB (Banco Mundial)."""
    av = fv2.advanced_panel(tres_avancadas())
    em = fv2.build_panel(
        painel(*[pais(i, faixa(2000, 2012),
                      credito=[float(t - 2000) ** 2 if i == "AAA" else 50.0 + 5 * (t - 2000)
                               for t in faixa(2000, 2012)])
                 for i in ("AAA", "BBB", "CCC")]),
        crises(("AAA", 2008)))
    assert list(av.columns) == list(em.columns) == COLUNAS
    junto = av.merge(em, on=["iso", "year"], suffixes=("_av", "_em"))
    assert len(junto) == len(av)
    np.testing.assert_allclose(junto.d2_credito_av, junto.d2_credito_em, rtol=0, atol=1e-9)
    np.testing.assert_array_equal(junto.y_av, junto.y_em)
