"""Regras de amostra dos emergentes (SPEC_v2 secao 4; D26 a D28, D31 a D33). A mao.

Nos paineis abaixo, os dois primeiros anos de um pais saem por falta de inflacao em
t-1 ou t-2. Ex.: painel 2000-2012 sem nenhum problema => amostra 2002-2012.
"""

import numpy as np
import pytest

from ajuda_v2 import (N, anos, confere, crises, embaralha, faixa, fv2, muda, pais,  # noqa: F401
                      painel, sem_linha)

LIMPO = faixa(2000, 2012)


def base(iso="AAA", a=2000, b=2012, **colunas):
    return pais(iso, faixa(a, b), **colunas)


def test_sem_problemas(fv2):
    df = base()
    assert anos(df, fv2.sample_mask(df, crises())) == faixa(2002, 2012)


# ---------------------------------------------------------------- bordas do calendario

def test_primeira_janela(fv2):
    df = base(a=1965, b=1973)
    assert anos(df, fv2.sample_mask(df, crises())) == faixa(1969, 1973)


def test_ultimo_t_e_2023(fv2):
    df = base(a=2018, b=2025)
    assert anos(df, fv2.sample_mask(df, crises())) == faixa(2020, 2023)


def test_t_2024_sai_mesmo_com_crise_em_2025(fv2):
    df = base(a=2018, b=2025)
    cr = crises(("AAA", 2025))
    confere(df, fv2.make_target(df, cr), "AAA", {2024: 1})
    assert anos(df, fv2.sample_mask(df, cr)) == faixa(2020, 2023)


def test_ultimo_t_com_h3_e_2022(fv2):
    df = base(a=2018, b=2025)
    assert anos(df, fv2.sample_mask(df, crises(), h=3)) == faixa(2020, 2022)


def test_fim_do_painel_nao_censura(fv2):
    """As datas vao ate 2025: um painel que acaba em 2012 nao perde os ultimos anos."""
    df = base()
    assert anos(df, fv2.sample_mask(df, crises()))[-1] == 2012


# ---------------------------------------------------------------- pos-crise

def test_quatro_anos_fora_e_quinto_dentro(fv2):
    df = base(b=2014)
    m = fv2.sample_mask(df, crises(("AAA", 2005)))
    # Fora 2005 (inicio) a 2009 (quarto seguinte); 2010 e o quinto.
    assert anos(df, m) == [2002, 2003, 2004] + faixa(2010, 2014)


def test_post_2(fv2):
    df = base(b=2014)
    m = fv2.sample_mask(df, crises(("AAA", 2005)), post=2)
    assert anos(df, m) == [2002, 2003, 2004] + faixa(2008, 2014)


def test_duas_crises_proximas(fv2):
    df = base(b=2015)
    cr = crises(("AAA", 2005), ("AAA", 2007))
    m = fv2.sample_mask(df, cr)
    assert anos(df, m) == [2002, 2003, 2004] + faixa(2012, 2015)
    confere(df, fv2.make_target(df, cr), "AAA", {2002: 0, 2003: 1, 2004: 1})


def test_crise_anterior_ao_painel_conta(fv2):
    df = base()
    m = fv2.sample_mask(df, crises(("AAA", 1999)))
    assert anos(df, m) == faixa(2004, 2012)


def test_crises_nao_contaminam_outro_pais(fv2):
    df = embaralha(painel(base("AAA", b=2015), base("BBB", b=2015)))
    m = fv2.sample_mask(df, crises(("AAA", 2005), ("ZZZ", 2012)))
    assert anos(df, m, "AAA") == [2002, 2003, 2004] + faixa(2010, 2015)
    assert anos(df, m, "BBB") == faixa(2002, 2015)


# ---------------------------------------------------------------- limitrofes

def test_limitrofe_na_janela_e_como_gatilho(fv2):
    df = base(b=2015)
    m = fv2.sample_mask(df, crises(("AAA", 2008, 1)))
    # 2006 e 2007: janela contem 2008. 2008-2012: inicio e quatro seguintes (D28).
    assert anos(df, m) == faixa(2002, 2005) + faixa(2013, 2015)


def test_limitrofe_como_gatilho_com_post_2(fv2):
    df = base(b=2015)
    m = fv2.sample_mask(df, crises(("AAA", 2008, 1)), post=2)
    assert anos(df, m) == faixa(2002, 2005) + faixa(2011, 2015)


def test_limitrofe_robustez_conta_como_crise(fv2):
    df = base(b=2015)
    cr = crises(("AAA", 2008, 1))
    m = fv2.sample_mask(df, cr, borderline_as_crisis=True)
    assert anos(df, m) == faixa(2002, 2007) + faixa(2013, 2015)
    confere(df, fv2.make_target(df, cr, borderline_as_crisis=True), "AAA",
            {2005: 0, 2006: 1, 2007: 1})


def test_limitrofe_depois_de_sistemica(fv2):
    df = base(b=2018)
    cr = crises(("AAA", 2005), ("AAA", 2011, 1))
    # 2005-2009 pos-crise; 2009-2010 janela com limitrofe; 2011-2015 pos-limitrofe.
    assert anos(df, fv2.sample_mask(df, cr)) == [2002, 2003, 2004, 2016, 2017, 2018]
    m = fv2.sample_mask(df, cr, borderline_as_crisis=True)
    assert anos(df, m) == [2002, 2003, 2004, 2010, 2016, 2017, 2018]


def test_janela_com_sistemica_e_limitrofe_sai(fv2):
    df = base(b=2015)
    cr = crises(("AAA", 2006), ("AAA", 2007, 1))
    # t=2005 tem as duas na janela: sai, pois a janela contem uma limitrofe.
    assert anos(df, fv2.sample_mask(df, cr)) == [2002, 2003, 2004] + faixa(2012, 2015)
    m = fv2.sample_mask(df, cr, borderline_as_crisis=True)
    assert anos(df, m) == faixa(2002, 2005) + faixa(2012, 2015)


# ---------------------------------------------------------------- inflacao

def sem(*fora):
    return [a for a in faixa(2002, 2012) if a not in fora]


@pytest.mark.parametrize("valor, extra, fora", [
    (40.0, {}, ()),                                    # exatamente no limite fica
    (40.001, {}, (2005, 2006, 2007)),                  # t, t-1 e t-2
    (30.0, {}, ()),
    (30.0, {"max_inflation": 0.25}, (2005, 2006, 2007)),
    (25.0, {"max_inflation": 0.25}, ()),
    (25.001, {"max_inflation": 0.25}, (2005, 2006, 2007)),
    (0.5, {}, ()),                                     # 0,5%, e nao 50%
    (0.5, {"max_inflation": 0.25}, ()),
    (50.0, {}, (2005, 2006, 2007)),
    (-60.0, {}, ()),                                   # a regra e "acima de"
    (N, {}, (2005, 2006, 2007)),                       # ausente exclui (D28)
])
def test_inflacao_em_2005(fv2, valor, extra, fora):
    df = muda(base(), "AAA", 2005, "deflator_pct", valor)
    assert anos(df, fv2.sample_mask(df, crises(), **extra)) == sem(*fora)


def test_inflacao_antes_de_t_menos_2_nao_importa(fv2):
    df = muda(base(), "AAA", 2000, "deflator_pct", 900.0)
    # 2000 so alcanca t=2002.
    assert anos(df, fv2.sample_mask(df, crises())) == sem(2002)


def test_inflacao_com_ano_ausente_usa_calendario(fv2):
    df = sem_linha(base(), "AAA", 2005)
    # 2006 nao tem t-1 e 2007 nao tem t-2, ainda que haja duas linhas acima.
    assert anos(df, fv2.sample_mask(df, crises())) == sem(2005, 2006, 2007)


def test_inflacao_nao_contamina_outro_pais(fv2):
    df = painel(base("AAA", defl=100.0), base("BBB"))
    m = fv2.sample_mask(df, crises())
    assert anos(df, m, "AAA") == []
    assert anos(df, m, "BBB") == faixa(2002, 2012)


# ---------------------------------------------------------------- populacao, classe, listas

@pytest.mark.parametrize("pop, fica", [
    (1_000_000, True), (999_999, False), (N, False)])
def test_populacao_no_limite(fv2, pop, fica):
    df = base(pop=float(pop))
    assert anos(df, fv2.sample_mask(df, crises())) == (faixa(2002, 2012) if fica else [])


def test_populacao_e_a_do_ano_t(fv2):
    pop = [900_000.0] * 5 + [1_200_000.0] * 4 + [950_000.0] * 4     # 2000-04, 05-08, 09-12
    df = base(pop=pop)
    assert anos(df, fv2.sample_mask(df, crises())) == faixa(2005, 2008)


@pytest.mark.parametrize("classe, fica", [
    ("L", False), ("LM", True), ("UM", True), ("H", True), (np.nan, False)])
def test_classe_de_renda(fv2, classe, fica):
    df = base(classe=classe)
    assert anos(df, fv2.sample_mask(df, crises())) == (faixa(2002, 2012) if fica else [])


def test_paises_da_jst_saem(fv2):
    df = painel(base("AAA"), base("BBB"))
    m = fv2.sample_mask(df, crises(), jst=["AAA"])
    assert anos(df, m, "AAA") == []
    assert anos(df, m, "BBB") == faixa(2002, 2012)


def test_exclusao_de_pais_inteiro(fv2):
    df = painel(base("AAA"), base("BBB"))
    m = fv2.sample_mask(df, crises(), exclusions=[{"iso": "AAA", "anos": None}])
    assert anos(df, m, "AAA") == []
    assert anos(df, m, "BBB") == faixa(2002, 2012)


def test_exclusao_por_anos_de_t(fv2):
    df = painel(base("AAA"), base("BBB"))
    m = fv2.sample_mask(df, crises(), exclusions=[
        {"iso": "AAA", "anos": [2005, 2006]}, {"iso": "ZZZ", "anos": None}])
    # So esses t saem; 2007 e 2008 continuam, mesmo com 2005-2006 como defasagem.
    assert anos(df, m, "AAA") == sem(2005, 2006)
    assert anos(df, m, "BBB") == faixa(2002, 2012)


def test_mascara_nao_depende_do_credito(fv2):
    df = base()
    sem_credito = df.assign(credito_pct=N)
    assert anos(sem_credito, fv2.sample_mask(sem_credito, crises())) == faixa(2002, 2012)


def test_linhas_fora_de_ordem_e_indice_nao_padrao(fv2):
    df = embaralha(painel(base("AAA", b=2015), base("BBB", b=2015)))
    df = muda(df, "BBB", 2008, "deflator_pct", 80.0)
    m = fv2.sample_mask(df, crises(("AAA", 2005)))
    assert anos(df, m, "AAA") == [2002, 2003, 2004] + faixa(2010, 2015)
    assert anos(df, m, "BBB") == faixa(2002, 2007) + faixa(2011, 2015)


def test_crises_depois_da_janela_nao_mudam_nada_em_t(fv2):
    df = base(b=2015)
    antes = crises()
    depois = crises(("AAA", 2011), ("AAA", 2014, 1))
    ate = df.year <= 2008                       # janela de 2008 termina em 2010
    for f in (fv2.make_target, fv2.sample_mask):
        a, b = f(df, antes), f(df, depois)
        assert a[ate].equals(b[ate])


# ---------------------------------------------------------------- janela coberta (etapa E4)

@pytest.mark.parametrize("h", [2, 3])
def test_crise_em_1970_nao_traz_janela_que_comeca_antes(fv2, h):
    """A janela t+1..t+h precisa estar inteira em 1970-2025, ainda que y=1 seja conhecido."""
    df = base(a=1964, b=1976)
    cr = crises(("AAA", 1970))
    confere(df, fv2.make_target(df, cr, h=h), "AAA", {1968: 1, 1969: 1})
    # 1968 sai; 1969 fica; 1970-1974 pos-crise.
    assert anos(df, fv2.sample_mask(df, cr, h=h)) == [1969, 1975, 1976]


@pytest.mark.parametrize("com_crise", [False, True])
def test_com_h1_t_2024_fica(fv2, com_crise):
    df = base(a=2018, b=2025)
    cr = crises(("AAA", 2025)) if com_crise else crises()
    assert anos(df, fv2.sample_mask(df, cr, h=1)) == faixa(2020, 2024)


# ---------------------------------------------------------------- sem exclusoes por padrao

@pytest.mark.parametrize("extra", [{}, {"exclusions": None}, {"exclusions": []}],
                         ids=["omitido", "None", "lista_vazia"])
def test_sem_exclusoes_o_chamador_nao_perde_nada(fv2, extra):
    """D31 a D33 nao sao padrao: o chamador as passa de forma explicita."""
    faixas = {"IRN": (2000, 2012), "ZWE": (2000, 2012), "ECU": (1986, 1995), "KWT": (2016, 2023)}
    df = painel(*[base(iso, a, b) for iso, (a, b) in faixas.items()])
    m = fv2.sample_mask(df, crises(), **extra)
    for iso, (a, b) in faixas.items():
        assert anos(df, m, iso) == faixa(a + 2, b), iso
    p = fv2.build_panel(df, crises(), **extra)
    assert len(p) == sum(b - a - 1 for a, b in faixas.values())
