"""Janela expansiva e modelos (SPEC_v2 secoes 5 e 6; D15, D16, D42, D43).

Nos paineis por celulas, x so assume dois valores, e a maxima verossimilhanca tem
solucao fechada: a probabilidade prevista em cada valor e a frequencia observada.
"""

import numpy as np
import pandas as pd
import pytest

from ajuda_f3 import (P, aleatorio, celula, ev2, junta, logistica, newton, ordenado)  # noqa: F401

LOG4 = np.log(4)
COLUNAS = (["iso", "year", "y"] + P
           + [f"{c}_{m}" for c in ("coef", "conv", "sep") for m in "ABC"]
           + ["train_end_em", "train_end_av", "n_train_em", "n_train_av",
              "n_pos_train_em", "n_pos_train_av"])


def emergentes_exatos():
    """Treino (1980): x=0, 1 em 9 (chance 1/8); x=0,1, 1 em 3 (chance 1/2). Razao 4."""
    teste = junta(celula("Ta", 1988, 0.0, 1, 0), celula("Tb", 1988, 0.1, 1, 1),
                  celula("Tc", 1988, 0.05, 1, 0))
    return junta(celula("E", 1980, 0.0, 9, 1), celula("F", 1980, 0.1, 3, 1), teste)


def avancadas_exatas():
    """Treino (1980): x=0, 1 em 5 (chance 1/4); x=0,1, 1 em 2 (chance 1). Razao 4."""
    return junta(celula("A", 1980, 0.0, 5, 1), celula("B", 1980, 0.1, 2, 1))


def preve(ev2, em, av, origins=(1988,), **kw):
    return ordenado(ev2.expanding_forecasts(em, av, origins=list(origins), **kw))


# ---------------------------------------------------------------- formato e solucoes fechadas

def test_formato_uma_linha_por_emergente_nas_origens(ev2):
    fc = preve(ev2, emergentes_exatos(), avancadas_exatas())
    assert set(COLUNAS) <= set(fc.columns)
    assert fc.iso.tolist() == ["Ta000", "Tb000", "Tc000"]
    assert fc.year.tolist() == [1988] * 3
    assert fc.y.tolist() == [0, 1, 0]


def test_quatro_modelos_com_solucao_fechada(ev2):
    fc = preve(ev2, emergentes_exatos(), avancadas_exatas())
    meio_a = logistica((np.log(1 / 4) + np.log(1)) / 2)       # = 1/3
    meio_b = logistica((np.log(1 / 8) + np.log(1 / 2)) / 2)   # = 0,2
    esperado = {"p_ingenuo": [2 / 12] * 3,
                "p_A": [1 / 5, 1 / 2, meio_a],
                "p_B": [1 / 9, 1 / 3, meio_b],
                # As quatro celulas seguem um logit aditivo: C ajusta todas exatamente.
                "p_C": [1 / 9, 1 / 3, meio_b]}
    for col, v in esperado.items():
        np.testing.assert_allclose(fc[col], v, rtol=0, atol=1e-5, err_msg=col)
    for m in "ABC":
        np.testing.assert_allclose(fc[f"coef_{m}"], LOG4 / 0.1, rtol=1e-4, err_msg=m)
        assert fc[f"conv_{m}"].eq(True).all()
        assert fc[f"sep_{m}"].eq(False).all()


def test_resumo_do_treino(ev2):
    linha = preve(ev2, emergentes_exatos(), avancadas_exatas()).iloc[0]
    assert (linha.train_end_em, linha.train_end_av) == (1980, 1980)
    assert (linha.n_train_em, linha.n_train_av) == (12, 7)
    assert (linha.n_pos_train_em, linha.n_pos_train_av) == (2, 2)


def test_C_inclinacao_comum_intercepto_proprio_sem_pesos(ev2):
    """Contra um Newton proprio com colunas [1, x, emergente], grupos de tamanhos diferentes."""
    em = junta(aleatorio("E", range(1975, 1987), 6, 0.3, a=-2.5, b=1.0, semente=1),
               aleatorio("T", [1988], 8, 0.3, semente=2))
    av = aleatorio("A", range(1950, 1987), 18, 0.3, a=-1.0, b=8.0, semente=3)
    fc = preve(ev2, em, av)
    tr, te = em[em.year <= 1986], ordenado(em[em.year == 1988])
    x = np.column_stack([np.ones(len(tr) + len(av)), np.r_[tr.d2_credito, av.d2_credito],
                         np.r_[np.ones(len(tr)), np.zeros(len(av))]])
    b = newton(x, np.r_[tr.y, av.y])
    np.testing.assert_allclose(fc.coef_C, b[1], rtol=1e-4)
    np.testing.assert_allclose(fc.p_C, logistica(b[0] + b[2] + b[1] * te.d2_credito), atol=1e-5)
    for nome, treino in (("A", av), ("B", tr)):
        b = newton(np.column_stack([np.ones(len(treino)), treino.d2_credito]), treino.y.to_numpy())
        np.testing.assert_allclose(fc[f"coef_{nome}"], b[1], rtol=1e-4)
        np.testing.assert_allclose(fc[f"p_{nome}"], logistica(b[0] + b[1] * te.d2_credito), atol=1e-5)


def test_separacao_e_sinalizada_e_a_previsao_fica(ev2):
    em = junta(celula("E", 1980, 0.0, 6, 0), celula("F", 1980, 0.1, 4, 4),
               celula("T", 1988, 0.1, 1, 1))
    fc = preve(ev2, em, avancadas_exatas())
    assert fc.sep_B.eq(True).all()
    assert fc.sep_A.eq(False).all() and fc.sep_C.eq(False).all()
    assert fc[P].notna().all(axis=None)


def test_origens_padrao_1988_a_2023(ev2):
    em = aleatorio("E", range(1975, 2025), 6, 0.3, semente=4)
    av = aleatorio("A", range(1950, 2019), 6, 0.3, semente=5)
    fc = ev2.expanding_forecasts(em, av)
    assert sorted(fc.year.unique()) == list(range(1988, 2024))
    assert len(fc) == 36 * 6
    assert (fc.train_end_em == fc.year - 2).all()
    # As avancadas acabam em 2018: o treino delas para de crescer em T = 2020.
    assert (fc.train_end_av == np.minimum(fc.year - 2, 2018)).all()


@pytest.mark.parametrize("h", [2, 3])
def test_h_corta_o_treino_dos_dois_grupos(ev2, h):
    em = aleatorio("E", range(1975, 1996), 8, 0.3, semente=6)
    av = aleatorio("A", range(1970, 1996), 8, 0.3, semente=7)
    fc = preve(ev2, em, av, origins=[1992], h=h)
    assert (fc.train_end_em == 1992 - h).all() and (fc.train_end_av == 1992 - h).all()
    for grupo, d in (("em", em), ("av", av)):
        tr = d[d.year <= 1992 - h]
        assert (fc[f"n_train_{grupo}"] == len(tr)).all()
        assert (fc[f"n_pos_train_{grupo}"] == tr.y.sum()).all()


# ---------------------------------------------------------------- vazamento e separacao dos grupos

def dois_grupos():
    return (aleatorio("E", range(1975, 1996), 8, 0.3, semente=8),
            aleatorio("A", range(1970, 1996), 8, 0.3, semente=9))


def modelo_cols():
    return P + ["coef_A", "coef_B", "coef_C", "train_end_em", "train_end_av", "n_train_em",
                "n_train_av", "n_pos_train_em", "n_pos_train_av"]


@pytest.mark.parametrize("winsor", [False, True])
@pytest.mark.parametrize("h", [2, 3])
def test_nada_depois_de_T_menos_h_muda_a_previsao(ev2, h, winsor):
    em, av = dois_grupos()
    rng = np.random.default_rng(10)
    for T in (1988, 1992):
        ref = preve(ev2, em, av, [T], h=h, winsor=winsor)
        novos = []
        for d, emergente in ((em, True), (av, False)):
            o = d.copy()
            fut = o.year > T - h
            o.loc[fut, "y"] = 1 - o.loc[fut, "y"]      # inclui os rotulos da avaliacao
            x_muda = fut & ~(emergente & (o.year == T))
            o.loc[x_muda, "d2_credito"] = rng.uniform(5, 50, int(x_muda.sum()))
            novos.append(o)
        fc = preve(ev2, *novos, [T], h=h, winsor=winsor)
        pd.testing.assert_frame_equal(fc[modelo_cols()], ref[modelo_cols()])
        # sem as linhas posteriores ao corte (menos as previstas) o resultado e o mesmo
        fc = preve(ev2, em[(em.year <= T - h) | (em.year == T)], av[av.year <= T - h], [T],
                   h=h, winsor=winsor)
        pd.testing.assert_frame_equal(fc[modelo_cols()], ref[modelo_cols()])


def test_o_ano_T_menos_h_entra_no_treino(ev2):
    """Controle do teste de vazamento: mudar o ultimo ano do treino muda a previsao."""
    em, av = dois_grupos()
    ref = preve(ev2, em, av, [1990])
    for d in (em, av):
        d.loc[d.year == 1988, "y"] = 1 - d.loc[d.year == 1988, "y"]
    fc = preve(ev2, em, av, [1990])
    for col in P:
        assert not np.allclose(fc[col], ref[col], atol=1e-6), col


def test_A_nao_depende_do_treino_emergente(ev2):
    em, av = dois_grupos()
    ref = preve(ev2, em, av, [1990])
    o = em.copy()
    tr = o.year <= 1988
    o.loc[tr, "y"] = 1 - o.loc[tr, "y"]
    o.loc[tr, "d2_credito"] *= 3
    fc = preve(ev2, o, av, [1990])
    np.testing.assert_allclose(fc.p_A, ref.p_A, atol=1e-10)
    np.testing.assert_allclose(fc.coef_A, ref.coef_A, rtol=1e-10)
    assert not np.allclose(fc.p_B, ref.p_B)


def test_ingenuo_e_B_nao_dependem_das_avancadas(ev2):
    em, av = dois_grupos()
    ref = preve(ev2, em, av, [1990])
    fc = preve(ev2, em, aleatorio("A", range(1970, 1996), 11, 0.1, a=0.0, semente=11), [1990])
    for col in ("p_ingenuo", "p_B", "coef_B"):
        np.testing.assert_allclose(fc[col], ref[col], rtol=0, atol=1e-10, err_msg=col)
    assert not np.allclose(fc.p_A, ref.p_A)


def test_coeficientes_positivos_dao_a_mesma_ordem_no_ano(ev2):
    em = aleatorio("E", range(1975, 1996), 12, 0.3, a=-2.0, b=5.0, semente=12)
    av = aleatorio("A", range(1970, 1996), 12, 0.3, a=-1.0, b=9.0, semente=13)
    fc = preve(ev2, em, av, range(1988, 1996))
    assert (fc[["coef_A", "coef_B", "coef_C"]] > 0).all(axis=None)
    for _, g in fc.groupby("year"):
        ordem = [g[c].rank().tolist() for c in ("p_A", "p_B", "p_C")]
        assert ordem[0] == ordem[1] == ordem[2]


def test_nao_altera_as_entradas(ev2):
    em, av = dois_grupos()
    a, b = em.copy(), av.copy()
    preve(ev2, em, av, [1990], winsor=True)
    pd.testing.assert_frame_equal(em, a)
    pd.testing.assert_frame_equal(av, b)


# ---------------------------------------------------------------- winsorizacao

def test_winsor_limites_do_treino_de_cada_modelo(ev2):
    """1% e 99% (interpolacao linear, como na v1): A nas avancadas, B nos emergentes e C
    nos dois juntos; aplicados ao treino e as observacoes previstas."""
    teste = junta(*[celula(f"T{i}", 1988, v, 1, 0) for i, v in enumerate([-30.0, 0.01, 30.0])])
    base = aleatorio("E", range(1975, 1987), 20, 0.5, b=2.0, semente=14)
    base.loc[[0, 1], "d2_credito"] = [6.0, -5.0]
    em = junta(base, teste)
    av = aleatorio("A", range(1950, 1987), 18, 0.05, b=15.0, semente=15)
    av.loc[[0, 1], "d2_credito"] = [2.0, -1.0]
    fc, te = preve(ev2, em, av, winsor=True), ordenado(teste)

    todos = pd.concat([base, av], ignore_index=True)
    grupo = np.r_[np.ones(len(base)), np.zeros(len(av))]
    for nome, treino in (("A", av), ("B", base), ("C", todos)):
        lo, hi = np.quantile(treino.d2_credito, [0.01, 0.99])
        x, novo = np.clip(treino.d2_credito, lo, hi), np.clip(te.d2_credito, lo, hi)
        colunas = [np.ones(len(x)), x] + ([grupo] if nome == "C" else [])
        b = newton(np.column_stack(colunas), treino.y.to_numpy())
        eta = b[0] + b[1] * novo + (b[2] if nome == "C" else 0)
        np.testing.assert_allclose(fc[f"p_{nome}"], logistica(eta), atol=1e-5, err_msg=nome)
        np.testing.assert_allclose(fc[f"coef_{nome}"], b[1], rtol=1e-4, err_msg=nome)
    np.testing.assert_allclose(fc.p_ingenuo, base.y.mean())

    sem = preve(ev2, em, av)
    assert not np.allclose(sem.p_B, fc.p_B, atol=1e-4)
