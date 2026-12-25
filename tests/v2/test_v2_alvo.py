"""Alvo da v2 (SPEC_v2 secao 4; SPEC secao 3). Valores calculados a mao.

Datas de crise cobrem 1970-2025 e vem em tabela separada do painel.
"""

import pandas as pd
import pytest

from ajuda_v2 import (N, confere, crises, embaralha, faixa, fv2, pais, painel,  # noqa: F401
                      sem_linha)


def test_formato_e_indice(fv2):
    df = embaralha(pais("AAA", faixa(2000, 2010)))
    y = fv2.make_target(df, crises(("AAA", 2005)))
    assert isinstance(y, pd.Series)
    assert y.index.equals(df.index)


def test_crise_em_t1_t2_e_t3(fv2):
    df = pais("AAA", faixa(2000, 2010))
    y = fv2.make_target(df, crises(("AAA", 2005)))
    # t=2002 ve a crise em t+3; 2003 em t+2; 2004 em t+1; 2005 e o proprio inicio.
    confere(df, y, "AAA", {2001: 0, 2002: 0, 2003: 1, 2004: 1, 2005: 0, 2006: 0})


def test_horizonte_3(fv2):
    df = pais("AAA", faixa(2000, 2025))
    y = fv2.make_target(df, crises(("AAA", 2005)), h=3)
    confere(df, y, "AAA", {2001: 0, 2002: 1, 2003: 1, 2004: 1, 2005: 0,
                           2022: 0, 2023: N, 2024: N, 2025: N})


def test_duas_crises_proximas(fv2):
    df = pais("AAA", faixa(2000, 2010))
    y = fv2.make_target(df, crises(("AAA", 2005), ("AAA", 2007)))
    confere(df, y, "AAA", {2002: 0, 2003: 1, 2004: 1, 2005: 1, 2006: 1, 2007: 0, 2008: 0})


def test_primeira_janela_sem_crise(fv2):
    df = pais("AAA", faixa(1965, 1972))
    y = fv2.make_target(df, crises())
    # A primeira janela toda coberta e 1970-1971, em t=1969.
    confere(df, y, "AAA", {1965: N, 1967: N, 1968: N, 1969: 0, 1970: 0, 1972: 0})


def test_crise_em_1970(fv2):
    df = pais("AAA", faixa(1966, 1971))
    y = fv2.make_target(df, crises(("AAA", 1970)))
    # 1968 e 1969 tem a crise na janela; a de 1967 (1968-1969) nao e observavel.
    confere(df, y, "AAA", {1967: N, 1968: 1, 1969: 1, 1970: 0})


def test_ultima_janela_sem_crise(fv2):
    df = pais("AAA", faixa(2020, 2025))
    y = fv2.make_target(df, crises())
    confere(df, y, "AAA", {2022: 0, 2023: 0, 2024: N, 2025: N})


def test_crise_em_2025(fv2):
    df = pais("AAA", faixa(2020, 2025))
    y = fv2.make_target(df, crises(("AAA", 2025)))
    # 2024 tem janela incompleta (2026 fora), mas a crise observada basta.
    confere(df, y, "AAA", {2022: 0, 2023: 1, 2024: 1, 2025: N})


def test_cobertura_vem_das_datas_e_nao_do_painel(fv2):
    """O painel acaba em 2005, mas as datas vao ate 2025: nao ha janela censurada,
    e uma crise posterior ao fim do painel conta."""
    df = pais("AAA", faixa(2000, 2005))
    y = fv2.make_target(df, crises(("AAA", 2007)))
    confere(df, y, "AAA", {2003: 0, 2004: 0, 2005: 1})


def test_paises_nao_se_contaminam(fv2):
    df = embaralha(painel(pais("AAA", faixa(2000, 2010)), pais("BBB", faixa(2000, 2010)),
                          pais("CCC", faixa(2000, 2010))))
    y = fv2.make_target(df, crises(("AAA", 2005), ("BBB", 2008), ("ZZZ", 2003)))
    confere(df, y, "AAA", {2003: 1, 2004: 1, 2006: 0, 2007: 0})
    confere(df, y, "BBB", {2003: 0, 2004: 0, 2006: 1, 2007: 1})
    assert (y[df.iso == "CCC"] == 0).all()


def test_ano_ausente_no_painel_segue_o_calendario(fv2):
    df = sem_linha(pais("AAA", faixa(2000, 2010)), "AAA", 2004)
    y = fv2.make_target(df, crises(("AAA", 2005)))
    # 2002: janela 2003-2004, sem crise (duas linhas abaixo estaria 2005).
    confere(df, y, "AAA", {2002: 0, 2003: 1})


@pytest.mark.parametrize("extra", [{}, {"borderline_as_crisis": False}])
def test_limitrofe_sozinha_nao_vale_1(fv2, extra):
    df = pais("AAA", faixa(2000, 2010))
    y = fv2.make_target(df, crises(("AAA", 2005, 1)), **extra)
    # A spec nao diz se aqui o valor e 0 ou ausente (a mascara retira a linha).
    assert not (y == 1).any()


def test_limitrofe_contada_como_crise_na_robustez(fv2):
    df = pais("AAA", faixa(2000, 2010))
    y = fv2.make_target(df, crises(("AAA", 2005, 1)), borderline_as_crisis=True)
    confere(df, y, "AAA", {2002: 0, 2003: 1, 2004: 1, 2005: 0})


def test_sistemica_e_limitrofe_na_mesma_janela(fv2):
    df = pais("AAA", faixa(2000, 2010))
    y = fv2.make_target(df, crises(("AAA", 2006), ("AAA", 2007, 1)))
    confere(df, y, "AAA", {2004: 1, 2005: 1, 2006: 0})
