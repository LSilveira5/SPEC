"""Alvo e amostra (SPEC secoes 3 e 9; D2 a D6). Valores calculados a mao."""

import numpy as np
import pandas as pd
import pytest

from conftest import confere, embaralha, pais, painel, valor

N = np.nan


def serie_crises(anos, crises=(), ausentes=()):
    return [N if a in ausentes else float(a in crises) for a in anos]


def um_pais(anos, crises=(), ausentes=(), iso="AAA"):
    anos = list(anos)
    return pais(iso, anos, crisisJST=serie_crises(anos, crises, ausentes))


def anos_na_amostra(df, mask, iso="AAA"):
    return sorted(df.loc[mask & (df.iso == iso), "year"].tolist())


# ---------------------------------------------------------------- make_target

def test_alvo_retorna_float_alinhado_ao_indice(target):
    df = embaralha(um_pais(range(2000, 2011), crises=[2005]))
    y = target.make_target(df)
    assert isinstance(y, pd.Series)
    assert y.index.equals(df.index)
    assert y.dtype.kind == "f"


def test_alvo_t1_t2_sim_t3_nao(target):
    df = um_pais(range(2000, 2011), crises=[2005])
    y = target.make_target(df, h=2)
    confere(df, y, "AAA", {
        2000: 0, 2001: 0,
        2002: 0,          # crise em t+3
        2003: 1,          # crise em t+2
        2004: 1,          # crise em t+1
        2005: 0,          # o ano da propria crise nao conta
        2006: 0, 2007: 0, 2008: 0,
        2009: N, 2010: N,  # futuro nao observado
    })


def test_alvo_h_padrao_e_2(target):
    df = um_pais(range(2000, 2011), crises=[2005])
    pd.testing.assert_series_equal(target.make_target(df), target.make_target(df, h=2))


def test_alvo_h3(target):
    df = um_pais(range(2000, 2011), crises=[2005])
    y = target.make_target(df, h=3)
    confere(df, y, "AAA", {2001: 0, 2002: 1, 2003: 1, 2004: 1, 2005: 0, 2007: 0,
                           2008: N, 2009: N, 2010: N})


def test_alvo_crises_proximas(target):
    df = um_pais(range(2000, 2011), crises=[2004, 2006])
    y = target.make_target(df)
    confere(df, y, "AAA", {2001: 0, 2002: 1, 2003: 1, 2004: 1, 2005: 1, 2006: 0})


def test_alvo_crise_no_primeiro_ano(target):
    df = um_pais(range(2000, 2008), crises=[2000])
    y = target.make_target(df)
    confere(df, y, "AAA", {a: 0 for a in range(2000, 2006)})


def test_alvo_crise_no_ultimo_ano_rotula_1_mesmo_com_janela_incompleta_d6(target):
    df = um_pais(range(2000, 2011), crises=[2010])
    y = target.make_target(df)
    confere(df, y, "AAA", {2007: 0, 2008: 1, 2009: 1, 2010: N})


def test_alvo_sem_contaminacao_entre_paises(target):
    anos = range(2000, 2011)
    df = painel(um_pais(anos, crises=[2003, 2010], iso="AAA"),
                um_pais(anos, crises=[2000], iso="BBB"))
    y = target.make_target(df)
    # AAA 2010 nao enxerga a crise de BBB na linha seguinte.
    confere(df, y, "AAA", {2001: 1, 2002: 1, 2010: N})
    confere(df, y, "BBB", {a: 0 for a in range(2000, 2009)})
    confere(df, y, "BBB", {2009: N, 2010: N})


def test_alvo_ano_ausente_usa_calendario(target):
    df = um_pais([2000, 2001, 2002, 2003, 2005, 2006, 2007, 2008])
    y = target.make_target(df)
    confere(df, y, "AAA", {2001: 0, 2002: N, 2003: N, 2005: 0, 2006: 0})


def test_alvo_ano_ausente_com_crise_observada_d6(target):
    df = um_pais([2000, 2001, 2002, 2003, 2005, 2006, 2007, 2008], crises=[2005])
    y = target.make_target(df)
    confere(df, y, "AAA", {2001: 0, 2002: N, 2003: 1, 2005: 0})


def test_alvo_crisisjst_ausente_nao_vira_zero(target):
    df = um_pais(range(2000, 2011), ausentes=[2004])
    y = target.make_target(df)
    confere(df, y, "AAA", {2001: 0, 2002: N, 2003: N, 2004: 0, 2005: 0})


def test_alvo_crisisjst_ausente_com_crise_observada_d6(target):
    df = um_pais(range(2000, 2011), crises=[2005], ausentes=[2004])
    y = target.make_target(df)
    confere(df, y, "AAA", {2002: N, 2003: 1, 2004: 1})


def test_alvo_bloco_inicial_ausente(target):
    df = um_pais(range(2000, 2011), ausentes=range(2000, 2005))
    y = target.make_target(df)
    confere(df, y, "AAA", {2000: N, 2001: N, 2002: N, 2003: N, 2004: 0, 2005: 0})


def test_alvo_indice_fora_de_ordem(target):
    df = painel(um_pais(range(2000, 2011), crises=[2005]),
                um_pais(range(2000, 2011), crises=[2008], iso="BBB"))
    s = embaralha(df)
    y = target.make_target(s)
    assert y.index.equals(s.index)
    confere(s, y, "AAA", {2002: 0, 2003: 1, 2004: 1, 2009: N})
    confere(s, y, "BBB", {2005: 0, 2006: 1, 2007: 1, 2008: 0})


# ---------------------------------------------------------------- sample_mask

def test_mask_retorna_bool_alinhada_ao_indice(target):
    df = embaralha(um_pais(range(1990, 2021), crises=[2000]))
    m = target.sample_mask(df)
    assert m.index.equals(df.index)
    assert m.dtype == bool


@pytest.mark.parametrize("post", [4, 2])
def test_mask_pos_crise(target, post):
    df = um_pais(range(1990, 2021), crises=[2000])
    m = target.sample_mask(df, h=2, post=post)
    fora = set(range(2000, 2000 + post + 1)) | {2019, 2020}
    assert anos_na_amostra(df, m) == [a for a in range(1990, 2021) if a not in fora]


def test_mask_padrao_e_h2_post4(target):
    df = um_pais(range(1990, 2021), crises=[2000])
    pd.testing.assert_series_equal(target.sample_mask(df),
                                   target.sample_mask(df, h=2, post=4))


@pytest.mark.parametrize("post, fora", [(4, range(2000, 2008)), (2, range(2000, 2006))])
def test_mask_crises_proximas(target, post, fora):
    df = um_pais(range(1995, 2016), crises=[2000, 2003])
    m = target.sample_mask(df, post=post)
    assert anos_na_amostra(df, m) == [a for a in range(1995, 2014) if a not in fora]


def test_mask_crise_no_primeiro_ano(target):
    df = um_pais(range(2000, 2013), crises=[2000])
    m = target.sample_mask(df)
    assert anos_na_amostra(df, m) == list(range(2005, 2011))


def test_mask_pos_crise_conta_anos_de_calendario(target):
    df = um_pais([a for a in range(1995, 2016) if a not in (2001, 2002)], crises=[2000])
    m = target.sample_mask(df)
    assert not any(valor(df, m, "AAA", a) for a in (2000, 2003, 2004))
    assert valor(df, m, "AAA", 2005)


def test_mask_pos_crise_nao_contamina_outro_pais(target):
    anos = range(1990, 2021)
    df = painel(um_pais(anos, crises=[2000], iso="AAA"), um_pais(anos, iso="BBB"))
    m = target.sample_mask(df)
    assert anos_na_amostra(df, m, "BBB") == list(range(1990, 2019))


def test_mask_guerras_com_bordas_d3(target):
    df = um_pais(range(1905, 1951))
    m = target.sample_mask(df)
    fora = set(range(1914, 1919)) | set(range(1939, 1946)) | {1949, 1950}
    # 1912, 1913, 1937 e 1938 ficam: D3 exclui so t dentro da guerra.
    assert anos_na_amostra(df, m) == [a for a in range(1905, 1951) if a not in fora]


@pytest.mark.parametrize("h, ultimo", [(2, 2018), (3, 2017)])
def test_mask_ultimos_h_anos(target, h, ultimo):
    df = um_pais(range(2000, 2021))
    m = target.sample_mask(df, h=h)
    assert anos_na_amostra(df, m) == list(range(2000, ultimo + 1))


@pytest.mark.parametrize("h", [2, 3])
def test_mask_ultimos_h_anos_saem_mesmo_com_y1(target, h):
    df = um_pais(range(2000, 2021), crises=[2020])
    y = target.make_target(df, h=h)
    m = target.sample_mask(df, h=h)
    assert valor(df, y, "AAA", 2019) == 1
    assert anos_na_amostra(df, m) == list(range(2000, 2021 - h))


def test_mask_rotulo_nao_observavel_d5(target):
    df = um_pais(range(2000, 2016), ausentes=range(2000, 2005))
    m = target.sample_mask(df)
    # 2004 tem crisisJST ausente em t, mas a janela 2005-2006 e observada.
    assert anos_na_amostra(df, m) == list(range(2004, 2014))


def test_mask_ano_ausente_sem_crise_observada(target):
    df = um_pais([2000, 2001, 2002, 2003, 2005, 2006, 2007, 2008, 2009, 2010])
    m = target.sample_mask(df)
    assert anos_na_amostra(df, m) == [2000, 2001, 2005, 2006, 2007, 2008]


def test_mask_indice_fora_de_ordem(target):
    df = painel(um_pais(range(1990, 2021), crises=[2000]),
                um_pais(range(1990, 2021), iso="BBB"))
    s = embaralha(df)
    m = target.sample_mask(s)
    assert m.index.equals(s.index)
    assert anos_na_amostra(s, m, "AAA") == [*range(1990, 2000), *range(2005, 2019)]
    assert anos_na_amostra(s, m, "BBB") == list(range(1990, 2019))


def test_alvo_e_mask_nao_alteram_entrada(target):
    df = embaralha(um_pais(range(1990, 2021), crises=[2000], ausentes=[2010]))
    antes = df.copy(deep=True)
    target.make_target(df)
    target.sample_mask(df)
    pd.testing.assert_frame_equal(df, antes)
