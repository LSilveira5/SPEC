"""Ingenuo e logit (SPEC secoes 5 e 6; D15, D16, D21). Paineis ficticios."""

import numpy as np
import pandas as pd
import pytest

F = ["x1", "x2"]


def expit(z):
    return 1 / (1 + np.exp(-z))


def dados(n=300, semente=0, ano=2000):
    rng = np.random.default_rng(semente)
    x1 = rng.normal(5, 3, n)
    x2 = rng.normal(-2, .5, n)
    y = (rng.random(n) < expit(-1.5 + .5 * (x1 - 5) - 1.2 * (x2 + 2))).astype(float)
    return pd.DataFrame({"iso": "AAA", "year": ano, "y": y, "x1": x1, "x2": x2})


def binaria():
    """x=0: 2 em 20; x=1: 6 em 10. MLE: intercepto logit(.1), inclinacao log(13.5)."""
    x = [0.0] * 20 + [1.0] * 10
    y = [1.0] * 2 + [0.0] * 18 + [1.0] * 6 + [0.0] * 4
    return pd.DataFrame({"x1": x, "y": y})


def num(v):
    return np.asarray(v, dtype=float).ravel()


# ---------------------------------------------------------------- padronizacao e ajuste

def test_padronizacao_so_do_treino_com_ddof0(models):
    train = pd.DataFrame({"x1": [1.0, 2, 3, 4, 10, 6], "x2": [2.0, 2, 4, 4, 6, 6],
                          "y": [0.0, 1, 0, 1, 0, 1], "outra": 9.0})
    m = models.fit_logit(train, F)
    assert isinstance(m.mean_, pd.Series) and isinstance(m.scale_, pd.Series)
    np.testing.assert_allclose(m.mean_[F], [26 / 6, 4])
    np.testing.assert_allclose(m.scale_[F], [np.sqrt(166 / 6 - (26 / 6) ** 2), np.sqrt(8 / 3)])
    assert len(num(m.coef_)) == 2


def test_sem_penalizacao_solucao_fechada(models):
    m = models.fit_logit(binaria(), ["x1"])
    media, desvio = 1 / 3, np.sqrt(2) / 3
    beta, alfa = np.log(13.5), np.log(1 / 9)
    assert num(m.coef_)[0] == pytest.approx(beta * desvio, abs=2e-3)
    assert num(m.intercept_)[0] == pytest.approx(alfa + beta * media, abs=2e-3)
    p = m.predict_proba1(pd.DataFrame({"x1": [0.0, 1.0]}))
    assert isinstance(p, np.ndarray) and p.shape == (2,)
    np.testing.assert_allclose(p, [.1, .6], atol=5e-4)
    assert m.converged_ is True or m.converged_ is np.True_
    assert not m.separated_


def test_equacoes_de_verossimilhanca_e_predicao(models):
    train = dados()
    m = models.fit_logit(train, F)
    z = (train[F] - m.mean_[F]) / m.scale_[F]
    p = expit(num(m.intercept_)[0] + z.to_numpy() @ num(m.coef_))
    np.testing.assert_allclose(m.predict_proba1(train), p, atol=1e-10)
    X = np.column_stack([np.ones(len(z)), z])
    np.testing.assert_allclose(X.T @ (train.y - p) / len(z), 0, atol=5e-4)


def test_coeficientes_na_ordem_das_variaveis_pedidas(models):
    train = dados()
    a, b = models.fit_logit(train, F), models.fit_logit(train, F[::-1])
    np.testing.assert_allclose(num(a.coef_), num(b.coef_)[::-1], atol=1e-3)
    assert num(a.coef_)[0] > 0 > num(a.coef_)[1]


def test_predicao_usa_parametros_do_treino_e_nao_exige_y(models):
    m = models.fit_logit(dados(), F)
    teste = dados(20, 5).drop(columns="y")
    teste["x1"] += 4
    junto = m.predict_proba1(teste)
    um = np.concatenate([m.predict_proba1(teste.iloc[[i]]) for i in range(len(teste))])
    np.testing.assert_allclose(junto, um, atol=1e-12)


def test_separacao_perfeita_e_sinalizada(models):
    train = pd.DataFrame({"x1": [-3.0, -2, -1, 1, 2, 3], "y": [0.0, 0, 0, 1, 1, 1]})
    m = models.fit_logit(train, ["x1"])
    assert m.separated_
    assert np.isfinite(m.predict_proba1(train)).all()


def test_separacao_por_combinacao_linear_e_sinalizada(models):
    # y = 1 se x1 + x2 > 0; nenhuma variavel separa sozinha.
    train = pd.DataFrame({"x1": [3.0, -1, 2, -3, 1, -2], "x2": [-2.0, 2, -1, 2, -.5, 1]})
    train["y"] = (train.x1 + train.x2 > 0).astype(float)
    assert models.fit_logit(train, F).separated_


def test_sobreposicao_minima_nao_e_separacao(models):
    train = pd.DataFrame({"x1": [-3.0, -2, -1, 1, 2, 3], "y": [0.0, 0, 1, 0, 1, 1]})
    m = models.fit_logit(train, ["x1"])
    assert not m.separated_
    assert m.converged_


def test_coeficiente_grande_sem_separacao_nao_e_sinalizado(models):
    x = np.concatenate([np.arange(-50, 0), np.arange(1, 51)]).astype(float)
    y = (x > 0).astype(float)
    y[x == -1], y[x == 1] = 1, 0  # um par trocado: a MLE existe, com inclinacao alta
    m = models.fit_logit(pd.DataFrame({"x1": x, "y": y}), ["x1"])
    assert num(m.coef_)[0] > 5
    assert not m.separated_


# ---------------------------------------------------------------- callables

def test_ingenuo_e_a_proporcao_do_treino_d16(models):
    train, teste = binaria(), pd.DataFrame({"x1": [0.0, 1, 2]})
    p = models.naive_model(train, teste)
    assert isinstance(p, np.ndarray)
    np.testing.assert_allclose(p, [8 / 30] * 3)


def test_logit_model_igual_a_fit_logit(models):
    train, teste = dados(), dados(30, 1).drop(columns="y")
    np.testing.assert_allclose(models.logit_model(F)(train, teste),
                               models.fit_logit(train, F).predict_proba1(teste), atol=1e-8)
    np.testing.assert_allclose(models.logit_model(["x1"])(train, teste),
                               models.fit_logit(train, ["x1"]).predict_proba1(teste), atol=1e-8)


def com_extremos():
    train = dados(400, 2)
    train.loc[:3, "x1"] = [500.0, -400, 300, 250]
    train.loc[4:6, "x2"] = [90.0, -90, 60]
    teste = dados(30, 3).drop(columns="y")
    teste.loc[0, "x1"] = 1e4
    teste.loc[1, "x2"] = -1e4
    return train, teste


def test_winsor_usa_limites_do_treino_em_treino_e_teste(models):
    train, teste = com_extremos()
    lim = {v: np.quantile(train[v], [.01, .99]) for v in F}
    tc, ec = train.copy(), teste.copy()
    for v in F:
        tc[v], ec[v] = train[v].clip(*lim[v]), teste[v].clip(*lim[v])
    obtido = models.logit_model(F, winsor=True)(train, teste)
    np.testing.assert_allclose(obtido, models.logit_model(F)(tc, ec), atol=1e-6)
    assert np.abs(obtido - models.logit_model(F)(train, teste)).max() > 1e-2


@pytest.mark.parametrize("winsor", [False, True])
def test_outras_linhas_de_teste_nao_mudam_a_previsao(models, winsor):
    train, teste = com_extremos()
    modelo = models.logit_model(F, winsor=winsor)
    outro = teste.copy()
    outro.loc[5:, F] = 1e6
    np.testing.assert_allclose(modelo(train, teste)[:5], modelo(train, outro)[:5], atol=1e-10)
    np.testing.assert_allclose(modelo(train, teste)[:5], modelo(train, teste.iloc[:5]), atol=1e-10)


@pytest.mark.parametrize("winsor", [False, True])
def test_modelos_nao_alteram_entradas(models, winsor):
    train, teste = com_extremos()
    a, b = train.copy(deep=True), teste.copy(deep=True)
    models.logit_model(F, winsor=winsor)(train, teste)
    models.naive_model(train, teste)
    models.fit_logit(train, F).predict_proba1(teste)
    pd.testing.assert_frame_equal(train, a)
    pd.testing.assert_frame_equal(teste, b)
