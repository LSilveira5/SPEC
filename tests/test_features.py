"""Variaveis e painel final (SPEC secoes 3 e 4; D7 a D9, D12, D13). Valores calculados a mao."""

import numpy as np
import pandas as pd
import pytest

from conftest import COLUNAS, confere, embaralha, pais, painel, valor

N = np.nan
PRINCIPAL = ["d2_credito", "inclinacao", "d2_credito_outros", "inclinacao_outros"]
EXTRAS = ["d2_imoveis_real", "ca_pib", "inflacao"]
ANOS = list(range(2000, 2005))


def tres_paises():
    """Credito/PIB: AAA .5 .6 .4 .6 .6 | BBB .1 .2 .4 .5 .9 | CCC .2 .3 .8 .9 1.5."""
    return painel(
        pais("AAA", ANOS, tloans=[50, 60, 80, 90, 120], gdp=[100, 100, 200, 150, 200],
             stir=[1, 2, 3, 4, 5], ltrate=[3, 3, 3, 7, 4],
             hpnom=[100, 121, 151.25, 145.2, 242], cpi=[100, 110, 121, 121, 133.1],
             ca=[5, -10, 4, 3, -8]),
        pais("BBB", ANOS, tloans=[10, 20, 40, 50, 90], gdp=100,
             stir=2, ltrate=[6, 7, 8, 9, 10]),
        pais("CCC", ANOS, tloans=[200, 300, 800, 900, 1500], gdp=1000,
             stir=5, ltrate=[5.5, 4, 6, 5, 7]),
    )


def marca(df, iso, anos, coluna, v=N):
    df = df.copy()
    df[coluna] = df[coluna].astype(float)
    df.loc[(df.iso == iso) & df.year.isin(list(anos)), coluna] = v
    return df


def sem_linha(df, iso, ano):
    return df[~((df.iso == iso) & (df.year == ano))]


def por_chave(df, saida):
    return saida.set_axis(pd.MultiIndex.from_frame(df[["iso", "year"]])).sort_index()


# ---------------------------------------------------------------- formato e formulas

def test_constantes(features):
    assert list(features.MAIN) == PRINCIPAL
    assert list(features.EXTRA) == EXTRAS


def test_formato_da_saida(features):
    df = embaralha(tres_paises())
    f = features.make_features(df, exclusions=[])
    assert f.index.equals(df.index)
    assert list(f.columns) == PRINCIPAL + EXTRAS


def test_variacao_credito_pib_e_diferenca_simples_d8(features):
    df = tres_paises()
    f = features.make_features(df, exclusions=[])
    confere(df, f.d2_credito, "AAA", {2000: N, 2001: N, 2002: -.1, 2003: 0, 2004: .2})
    confere(df, f.d2_credito, "BBB", {2000: N, 2001: N, 2002: .3, 2003: .3, 2004: .5})
    confere(df, f.d2_credito, "CCC", {2000: N, 2001: N, 2002: .6, 2003: .6, 2004: .7})


def test_inclinacao_em_pontos_percentuais(features):
    df = tres_paises()
    f = features.make_features(df, exclusions=[])
    confere(df, f.inclinacao, "AAA", dict(zip(ANOS, [2, 1, 0, 3, -1])))
    confere(df, f.inclinacao, "CCC", dict(zip(ANOS, [.5, -1, 1, 0, 2])))


def test_variaveis_ampliadas_d8_d9(features):
    df = tres_paises()
    f = features.make_features(df, exclusions=[])
    # hpnom/cpi de AAA: 1, 1.1, 1.25, 1.2, 20/11.
    confere(df, f.d2_imoveis_real, "AAA", {2000: N, 2001: N, 2002: .25, 2003: 1 / 11, 2004: 5 / 11})
    confere(df, f.ca_pib, "AAA", dict(zip(ANOS, [.05, -.1, .02, .02, -.04])))
    confere(df, f.inflacao, "AAA", {2000: N, 2001: .1, 2002: .1, 2003: 0, 2004: .1})


# ---------------------------------------------------------------- medias dos outros

def test_medias_excluem_o_proprio_pais(features):
    df = tres_paises()
    f = features.make_features(df, exclusions=[])
    confere(df, f.d2_credito_outros, "AAA", {2000: N, 2001: N, 2002: .45, 2003: .45, 2004: .6})
    confere(df, f.d2_credito_outros, "BBB", {2002: .25, 2003: .3, 2004: .45})
    confere(df, f.d2_credito_outros, "CCC", {2002: .1, 2003: .15, 2004: .35})
    confere(df, f.inclinacao_outros, "AAA", dict(zip(ANOS, [2.25, 2, 3.5, 3.5, 5])))
    confere(df, f.inclinacao_outros, "BBB", dict(zip(ANOS, [1.25, 0, .5, 1.5, .5])))
    confere(df, f.inclinacao_outros, "CCC", dict(zip(ANOS, [3, 3, 3, 5, 3.5])))


def test_medias_ignoram_ausente_sem_preencher(features):
    df = marca(tres_paises(), "BBB", [2002], "tloans")
    df = marca(df, "CCC", [2001], "stir")
    f = features.make_features(df, exclusions=[])
    confere(df, f.d2_credito, "BBB", {2002: N, 2004: N})
    confere(df, f.d2_credito_outros, "AAA", {2002: .6, 2004: .7})
    # O pais sem dado proprio continua recebendo a media dos outros.
    confere(df, f.d2_credito_outros, "BBB", {2002: .25, 2004: .45})
    confere(df, f.inclinacao, "CCC", {2001: N})
    confere(df, f.inclinacao_outros, "AAA", {2001: 5})


def test_medias_nan_quando_nenhum_outro_tem_dado(features):
    df = marca(tres_paises(), "BBB", ANOS, "tloans")
    df = marca(df, "CCC", ANOS, "tloans")
    f = features.make_features(df, exclusions=[])
    confere(df, f.d2_credito_outros, "AAA", {a: N for a in ANOS})
    so = pais("AAA", ANOS)
    g = features.make_features(so, exclusions=[])
    assert g.d2_credito_outros.isna().all() and g.inclinacao_outros.isna().all()


def test_medias_com_linha_ausente_no_ano(features):
    df = sem_linha(tres_paises(), "CCC", 2002)
    f = features.make_features(df, exclusions=[])
    confere(df, f.d2_credito_outros, "AAA", {2002: .3, 2003: .45, 2004: .5})
    confere(df, f.inclinacao_outros, "AAA", {2002: 6})


def test_medias_incluem_paises_fora_da_amostra_d7(features):
    df = marca(tres_paises(), "CCC", [2001, 2002], "crisisJST", 1.0)
    df = marca(df, "BBB", ANOS, "crisisJST")
    f = features.make_features(df, exclusions=[])
    confere(df, f.d2_credito_outros, "AAA", {2002: .45, 2003: .45, 2004: .6})


# ---------------------------------------------------------------- calendario, ordem, entrada

def test_defasagem_por_ano_calendario_e_nao_por_linha(features):
    df = sem_linha(tres_paises(), "AAA", 2002)
    f = features.make_features(df, exclusions=[])
    # 2003 usa 2001 (.6 - .6); duas linhas acima seria 2000.
    confere(df, f.d2_credito, "AAA", {2001: N, 2003: 0, 2004: N})
    confere(df, f.d2_imoveis_real, "AAA", {2003: 1 / 11, 2004: N})
    confere(df, f.inflacao, "AAA", {2003: N, 2004: .1})


def test_ausente_em_t_menos_2_nao_e_preenchido(features):
    df = marca(tres_paises(), "AAA", [2002], "tloans")
    df = marca(df, "AAA", [2002], "cpi")
    df = marca(df, "AAA", [2002], "hpnom")
    f = features.make_features(df, exclusions=[])
    confere(df, f.d2_credito, "AAA", {2002: N, 2003: 0, 2004: N})
    confere(df, f.inflacao, "AAA", {2002: N, 2003: N, 2004: .1})
    confere(df, f.d2_imoveis_real, "AAA", {2002: N, 2004: N})


def test_indice_fora_de_ordem(features):
    df = tres_paises()
    s = embaralha(df)
    a = features.make_features(df, exclusions=[])
    b = features.make_features(s, exclusions=[])
    assert b.index.equals(s.index)
    pd.testing.assert_frame_equal(por_chave(df, a), por_chave(s, b), rtol=0, atol=1e-9)


def test_nao_altera_entrada(features):
    df = embaralha(tres_paises())
    antes = df.copy(deep=True)
    features.make_features(df, exclusions=None)
    features.make_features(df, exclusions=[
        {"iso": "AAA", "variavel": "inclinacao", "origem": "stir", "anos": (2002,)}])
    features.build_panel(df, features="extended")
    pd.testing.assert_frame_equal(df, antes)


# ---------------------------------------------------------------- vazamento

def aleatorio(semente, isos=("AAA", "BBB", "CCC", "DDD"), anos=range(1980, 2001)):
    rng = np.random.default_rng(semente)
    anos = list(anos)
    n = len(anos)
    return painel(*[
        pais(iso, anos, tloans=rng.uniform(20, 200, n), gdp=rng.uniform(100, 300, n),
             stir=rng.uniform(0, 10, n), ltrate=rng.uniform(0, 10, n),
             hpnom=rng.uniform(50, 200, n), cpi=rng.uniform(50, 200, n),
             ca=rng.uniform(-20, 20, n)) for iso in isos])


@pytest.mark.parametrize("corte", [1982, 1985, 1990, 1995, 1999])
@pytest.mark.parametrize("modo", ["altera", "ausente", "remove"])
def test_dados_posteriores_a_t_nao_mudam_variaveis_ate_t(features, corte, modo):
    df = aleatorio(1)
    futuro = df.year > corte
    outro = df.copy()
    numericas = [c for c in COLUNAS if c not in ("iso", "year")]
    if modo == "altera":
        novo = aleatorio(2)
        novo["crisisJST"] = 1.0
        outro.loc[futuro, numericas] = novo.loc[futuro, numericas]
    elif modo == "ausente":
        outro.loc[futuro, numericas] = N
    else:
        outro = outro[~futuro]
    a = features.make_features(df, exclusions=[])
    b = features.make_features(outro, exclusions=[])
    passado = df.index[~futuro]
    pd.testing.assert_frame_equal(a.loc[passado], b.loc[passado], rtol=0, atol=1e-12)


# ---------------------------------------------------------------- D12 e D13

def painel_d12(anos=range(1965, 2018)):
    """tloans = k*(ano-1960)^2 e gdp = 1000, logo d2 = k*(4*(ano-1960)-4)/1000.
    k: FIN 1, ITA 2, IRL 3, XXX 4. Inclinacao constante: FIN 1, ITA 2, IRL 3, XXX 6."""
    anos = list(anos)
    return painel(*[
        pais(iso, anos, tloans=[k * (a - 1960) ** 2 for a in anos], gdp=1000,
             stir=2, ltrate=2 + s)
        for iso, k, s in [("FIN", 1, 1), ("ITA", 2, 2), ("IRL", 3, 3), ("XXX", 4, 6)]])


def test_d12_finlandia_inclinacao_ausente_1987_2013(features):
    df = painel_d12()
    f = features.make_features(df)
    confere(df, f.inclinacao, "FIN", {1986: 1, **{a: N for a in range(1987, 2014)}, 2014: 1})
    # Some da media dos outros somente nesses anos.
    confere(df, f.inclinacao_outros, "ITA", {1986: 10 / 3, 1987: 4.5, 2013: 4.5, 2014: 10 / 3})
    # So a variavel derivada indicada e afetada, e so no pais indicado.
    confere(df, f.d2_credito, "FIN", {1990: .116})
    confere(df, f.inclinacao, "ITA", {1990: 2})
    confere(df, f.inclinacao_outros, "FIN", {1990: 11 / 3})


def test_d12_italia_1989_e_irlanda_1970(features):
    df = painel_d12()
    f = features.make_features(df)
    confere(df, f.d2_credito, "ITA", {1988: .216, 1989: N, 1990: .232})
    confere(df, f.d2_credito, "IRL", {1969: .096, 1970: N, 1971: .12})
    # Media dos outros sem o valor atingido: (IRL .336 + XXX .448)/2.
    confere(df, f.d2_credito_outros, "FIN", {1989: .392, 1970: .108})
    confere(df, f.inclinacao, "ITA", {1989: 2})
    confere(df, f.inclinacao, "IRL", {1970: 3})


def test_d13_variavel_em_t_mais_2_continua_calculavel(features):
    df = painel_d12()
    f = features.make_features(df)
    confere(df, f.d2_credito, "ITA", {1991: .24})
    confere(df, f.d2_credito, "IRL", {1972: .132})
    # E entra na media dos outros: (ITA .24 + IRL .36 + XXX .48)/3.
    confere(df, f.d2_credito_outros, "FIN", {1991: .36})


def test_exclusions_none_usa_load_exclusoes_e_lista_vazia_nao_exclui(features):
    import load

    df = painel_d12()
    pd.testing.assert_frame_equal(features.make_features(df),
                                  features.make_features(df, exclusions=load.EXCLUSOES))
    f = features.make_features(df, exclusions=[])
    assert f.inclinacao.notna().all()
    confere(df, f.d2_credito, "ITA", {1989: .224})
    confere(df, f.d2_credito, "IRL", {1970: .108})
    confere(df, f.inclinacao_outros, "ITA", {1990: 10 / 3})


def test_exclusions_personalizada(features):
    df = tres_paises()
    ex = [{"iso": "CCC", "variavel": "d2_credito", "origem": "tloans", "anos": (2002,)}]
    f = features.make_features(df, exclusions=ex)
    confere(df, f.d2_credito, "CCC", {2002: N, 2004: .7})
    confere(df, f.d2_credito_outros, "AAA", {2002: .3, 2004: .6})


# ---------------------------------------------------------------- build_panel

def chaves(p):
    return set(zip(p.iso, p.year.astype(int)))


def esperado_chaves(anos_por_pais):
    return {(iso, a) for iso, anos in anos_por_pais.items() for a in anos}


def painel_final():
    """2000-2012, crise em CCC em 2005, hpnom de BBB ausente em 2006."""
    df = aleatorio(3, anos=range(2000, 2013))
    df = marca(df, "CCC", [2005], "crisisJST", 1.0)
    return marca(df, "BBB", [2006], "hpnom")


BASE = range(2002, 2011)  # d2 comeca em 2002; 2011 e 2012 sem rotulo
CCC = [2002, 2003, 2004, 2010]


@pytest.mark.parametrize("conjunto, colunas", [("main", PRINCIPAL),
                                               ("extended", PRINCIPAL + EXTRAS)])
def test_build_panel_colunas_sem_ausentes_e_chaves(features, conjunto, colunas):
    p = features.build_panel(painel_final(), features=conjunto, exclusions=[])
    assert sorted(p.columns) == sorted(["iso", "year", "y"] + colunas)
    assert not p.isna().any().any()
    bbb = [a for a in BASE if conjunto == "main" or a not in (2006, 2008)]
    assert chaves(p) == esperado_chaves({"AAA": BASE, "BBB": bbb, "CCC": CCC, "DDD": BASE})
    assert len(p) == len(chaves(p))


def test_build_panel_padrao_e_main_h2_post4(features):
    df = painel_final()
    pd.testing.assert_frame_equal(
        features.build_panel(df),
        features.build_panel(df, h=2, post=4, features="main", exclusions=None))


def test_build_panel_y_e_variaveis_calculadas_no_painel_inteiro_d7(features):
    df = painel_final()
    p = features.build_panel(df, features="extended", exclusions=[]).set_index(["iso", "year"])
    assert p.loc[("CCC", 2002), "y"] == 0
    assert p.loc[("CCC", 2003), "y"] == 1
    assert p.loc[("CCC", 2004), "y"] == 1
    assert p.y.sum() == 2
    # CCC 2006 esta fora da amostra (pos-crise) e ainda assim entra na media de AAA.
    f = por_chave(df, features.make_features(df, exclusions=[]))
    esperado = np.mean([f.loc[(i, 2006), "d2_credito"] for i in ("BBB", "CCC", "DDD")])
    assert p.loc[("AAA", 2006), "d2_credito_outros"] == pytest.approx(esperado)
    pd.testing.assert_frame_equal(p[PRINCIPAL + EXTRAS].sort_index(),
                                  f.loc[p.sort_index().index, PRINCIPAL + EXTRAS],
                                  check_names=False, rtol=0, atol=1e-12)


def test_build_panel_repassa_h_e_post(features):
    p = features.build_panel(painel_final(), h=3, post=2, exclusions=[])
    base = range(2002, 2010)
    assert chaves(p) == esperado_chaves(
        {"AAA": base, "BBB": base, "CCC": [2002, 2003, 2004, 2008, 2009], "DDD": base})
    assert p.set_index(["iso", "year"]).loc[("CCC", 2002), "y"] == 1


def test_build_panel_defasagem_usa_anos_fora_da_amostra(features):
    df = aleatorio(4, anos=range(1910, 1925))
    p = features.build_panel(df, exclusions=[])
    anos = [1912, 1913, 1919, 1920, 1921, 1922]
    assert chaves(p) == esperado_chaves({i: anos for i in ("AAA", "BBB", "CCC", "DDD")})


@pytest.mark.parametrize("conjunto", ["main", "extended"])
def test_build_panel_d12_sai_dos_dois_conjuntos(features, conjunto):
    df = painel_d12()
    p = features.build_panel(df, features=conjunto)
    k = chaves(p)
    assert not {("FIN", a) for a in range(1987, 2014)} & k
    assert ("ITA", 1989) not in k and ("IRL", 1970) not in k
    assert {("FIN", 1986), ("FIN", 2014), ("ITA", 1988), ("ITA", 1990), ("ITA", 1991),
            ("IRL", 1971), ("IRL", 1972), ("XXX", 1989)} <= k
    sem = chaves(features.build_panel(df, features=conjunto, exclusions=[]))
    assert len(sem - k) == 27 + 1 + 1
    assert k <= sem


def test_build_panel_indice_fora_de_ordem(features):
    df = painel_final()
    ordem = ["iso", "year"]
    a = features.build_panel(df, features="extended").sort_values(ordem).reset_index(drop=True)
    b = features.build_panel(embaralha(df), features="extended")
    b = b.sort_values(ordem).reset_index(drop=True)
    pd.testing.assert_frame_equal(a[sorted(a.columns)], b[sorted(b.columns)], rtol=0, atol=1e-9)
