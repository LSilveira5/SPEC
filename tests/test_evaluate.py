"""Validacao, metricas e bootstrap (SPEC secoes 6 e 7; D14, D17 a D20). Paineis ficticios."""

from collections import Counter
from itertools import product

import numpy as np
import pandas as pd
import pytest

from conftest import embaralha

F = ["x1", "x2"]
ISOS = ["AAA", "BBB", "CCC", "DDD"]


def painel_av(anos=range(1955, 1986), semente=0):
    rng = np.random.default_rng(semente)
    df = pd.DataFrame([(i, a) for i in ISOS for a in anos], columns=["iso", "year"])
    df["x1"], df["x2"] = rng.normal(size=len(df)), rng.normal(size=len(df))
    df["y"] = (rng.random(len(df)) < 1 / (1 + np.exp(1.2 - df.x1))).astype(float)
    return df[["iso", "year", "y"] + F]


def chaves(df):
    return set(zip(df.iso, df.year.astype(int)))


def ordena(df):
    return df.sort_values(["iso", "year"]).reset_index(drop=True)


class Espiao:
    def __init__(self):
        self.chamadas = []

    def __call__(self, train, test):
        self.chamadas.append((train.copy(), test.copy()))
        return (test.year + test.iso.map({i: k / 10 for k, i in enumerate(ISOS)})
                ).to_numpy() / 10000


def modelos_reais(models):
    return {"ingenuo": models.naive_model, "logit": models.logit_model(F),
            "winsor": models.logit_model(F, winsor=True)}


# ---------------------------------------------------------------- janela

@pytest.mark.parametrize("h", [2, 3])
@pytest.mark.parametrize("T", [1970, 1978, 1985])
def test_training_window(evaluate, h, T):
    df = embaralha(painel_av())
    t = evaluate.training_window(df, T, h=h)
    assert chaves(t) == chaves(df[df.year <= T - h])
    assert len(t) == (df.year <= T - h).sum()
    assert set(df.columns) <= set(t.columns)


def test_training_window_h_padrao(evaluate):
    assert evaluate.training_window(painel_av(), 1970).year.max() == 1968


@pytest.mark.parametrize("h", [2, 3])
def test_nenhum_treino_depois_de_t_menos_h_e_teste_sem_y(evaluate, h):
    df = embaralha(painel_av())
    esp = Espiao()
    origens = range(1970, 1986)
    fc = evaluate.expanding_forecasts(df, {"e": esp}, h=h, origins=origens)
    vistos = []
    for train, test in esp.chamadas:
        assert test.year.nunique() == 1
        T = int(test.year.iloc[0])
        vistos.append(T)
        assert train.year.max() == T - h
        assert chaves(train) == chaves(df[df.year <= T - h])
        assert len(train) == (df.year <= T - h).sum()
        assert "y" not in test.columns
        assert chaves(test) == chaves(df[df.year == T])
        a = ordena(train)[["iso", "year", "y"] + F]
        pd.testing.assert_frame_equal(a, ordena(df[df.year <= T - h])[a.columns],
                                      check_dtype=False)
    assert sorted(vistos) == list(origens)
    assert len(fc) == df.year.isin(origens).sum()


def test_colunas_alinhamento_e_resumo_do_treino(evaluate):
    df = embaralha(painel_av())
    fc = evaluate.expanding_forecasts(df, {"a": Espiao(), "b": Espiao()},
                                      origins=range(1970, 1976))
    assert {"iso", "year", "y", "p_a", "p_b", "train_end", "n_train", "n_pos_train",
            "n_crises_train"} <= set(fc.columns)
    assert chaves(fc) == chaves(df[df.year.between(1970, 1975)])
    assert len(fc) == 24
    juntos = fc.merge(df, on=["iso", "year"], suffixes=("", "_orig"))
    np.testing.assert_array_equal(juntos.y, juntos.y_orig)
    esperado = (fc.year + fc.iso.map({i: k / 10 for k, i in enumerate(ISOS)})) / 10000
    np.testing.assert_allclose(fc.p_a, esperado)
    np.testing.assert_allclose(fc.p_b, esperado)
    for linha in fc.itertuples():
        treino = df[df.year <= linha.year - 2]
        assert (linha.train_end, linha.n_train, linha.n_pos_train) == (
            linha.year - 2, len(treino), treino.y.sum())
    assert fc.n_crises_train.isna().all()


def test_origens_padrao_1970_a_2018(evaluate, models):
    df = painel_av(range(1960, 2021))
    fc = evaluate.expanding_forecasts(df, {"n": models.naive_model})
    assert sorted(fc.year.unique()) == list(range(1970, 2019))
    assert (fc.train_end == fc.year - 2).all()


def test_train_end_e_o_ultimo_ano_efetivo(evaluate, models):
    df = painel_av()
    df = df[~df.year.isin([1972, 1973])]
    fc = evaluate.expanding_forecasts(df, {"n": models.naive_model}, origins=range(1970, 1977))
    fim = dict(zip(fc.year, fc.train_end))
    assert fim == {1970: 1968, 1971: 1969, 1974: 1971, 1975: 1971, 1976: 1974}


@pytest.mark.parametrize("h, esperado", [(2, {1970: 3, 1973: 4}), (3, {1970: 3, 1973: 4})])
def test_n_crises_distintas_no_treino(evaluate, models, h, esperado):
    onsets = {"AAA": [1960, 1972], "BBB": [1960], "CCC": [1965, 1990]}
    df = painel_av()
    df["y"] = [float(any(1 <= c - a <= h for c in onsets.get(i, [])))
               for i, a in zip(df.iso, df.year)]
    fc = evaluate.expanding_forecasts(df, {"n": models.naive_model}, h=h,
                                      origins=[1970, 1973], onsets=onsets)
    assert dict(zip(fc.year, fc.n_crises_train)) == esperado
    assert (fc.n_pos_train > fc.n_crises_train).all()


# ---------------------------------------------------------------- vazamento

@pytest.mark.parametrize("h", [2, 3])
def test_parametros_ignoram_anos_depois_de_t_menos_h(evaluate, models, h):
    df = painel_av()
    T = 1978
    outro = df.copy()
    depois = outro.year > T - h
    outro.loc[depois, "y"] = 1 - outro.loc[depois, "y"]
    outro.loc[depois, F] = 1e6
    a = models.fit_logit(evaluate.training_window(df, T, h=h), F)
    b = models.fit_logit(evaluate.training_window(outro, T, h=h), F)
    for attr in ("mean_", "scale_"):
        pd.testing.assert_series_equal(getattr(a, attr), getattr(b, attr))
    np.testing.assert_allclose(np.ravel(a.coef_), np.ravel(b.coef_), atol=1e-12)
    np.testing.assert_allclose(np.ravel(a.intercept_), np.ravel(b.intercept_), atol=1e-12)


@pytest.mark.parametrize("T", [1973, 1980])
def test_dados_depois_de_t_nao_mudam_previsoes_ate_t(evaluate, models, T):
    df = painel_av()
    outro = df.copy()
    depois = outro.year > T
    outro.loc[depois, "y"] = 1 - outro.loc[depois, "y"]
    outro.loc[depois, F] = 1e4
    origens = range(1970, T + 1)
    m = modelos_reais(models)
    a = ordena(evaluate.expanding_forecasts(df, m, origins=origens))
    for base in (outro, df[~depois]):
        b = ordena(evaluate.expanding_forecasts(base, m, origins=origens))
        for c in ("p_ingenuo", "p_logit", "p_winsor"):
            np.testing.assert_allclose(a[c], b[c], atol=1e-10, err_msg=c)


@pytest.mark.parametrize("h", [2, 3])
def test_y_nao_observavel_em_t_nao_muda_previsao_de_t(evaluate, models, h):
    df = painel_av()
    T = 1979
    outro = df.copy()
    outro.loc[outro.year > T - h, "y"] = 1 - outro.loc[outro.year > T - h, "y"]
    outro.loc[outro.year.between(T - h + 1, T - 1), F] = -1e4
    m = modelos_reais(models)
    a = ordena(evaluate.expanding_forecasts(df, m, h=h, origins=[T]))
    b = ordena(evaluate.expanding_forecasts(outro, m, h=h, origins=[T]))
    for c in ("p_ingenuo", "p_logit", "p_winsor"):
        np.testing.assert_allclose(a[c], b[c], atol=1e-10, err_msg=c)


def test_previsao_e_reajustada_a_cada_origem_d14(evaluate, models):
    df = painel_av()
    fc = evaluate.expanding_forecasts(df, modelos_reais(models), origins=[1970, 1980])
    for T in (1970, 1980):
        treino, teste = df[df.year <= T - 2], df[df.year == T].drop(columns="y")
        obtido = fc[fc.year == T].set_index("iso").loc[ISOS]
        for nome, modelo in modelos_reais(models).items():
            np.testing.assert_allclose(obtido["p_" + nome], modelo(treino, teste), atol=1e-6)


def test_separacao_nao_apaga_a_origem_d15(evaluate, models):
    df = painel_av()
    df["y"] = (df.x1 > 0).astype(float)
    fc = evaluate.expanding_forecasts(df, {"l": models.logit_model(F)},
                                      origins=range(1970, 1975))
    assert len(fc) == 20
    assert fc.p_l.between(0, 1).all()


# ---------------------------------------------------------------- amostra comum e recortes

def test_common_sample_por_par_de_chaves(evaluate):
    main = embaralha(painel_av(range(2000, 2004)))
    ext = main[~(((main.iso == "AAA") & (main.year == 2001)) |
                 ((main.iso == "BBB") & (main.year == 2002)))].assign(x1=99.0, z=1.0)
    ext = pd.concat([ext, ext.iloc[[0]].assign(iso="ZZZ")], ignore_index=True)
    antes = main.copy()
    c = evaluate.common_sample(main, ext)
    pd.testing.assert_frame_equal(main, antes)
    assert list(c.columns) == list(main.columns)
    assert len(c) == 14
    assert chaves(c) == chaves(main) - {("AAA", 2001), ("BBB", 2002)}
    pd.testing.assert_frame_equal(ordena(c), ordena(main.merge(c[["iso", "year"]])))


@pytest.mark.parametrize("h, fora, fim", [(2, {2005, 2006, 2007}, 2004),
                                          (3, {2004, 2005, 2006, 2007}, 2003)])
def test_recortes_sem_2007_2008_d19(evaluate, h, fora, fim):
    fc = embaralha(painel_av(range(2000, 2013)))
    assert set(evaluate.drop_gfc(fc, h=h).year) == set(range(2000, 2013)) - fora
    assert len(evaluate.drop_gfc(fc, h=h)) == 4 * (13 - len(fora))
    assert set(evaluate.pre_gfc(fc, h=h).year) == set(range(2000, fim + 1))
    assert len(evaluate.pre_gfc(fc, h=h)) == 4 * (fim - 1999)


def test_recortes_h_padrao(evaluate):
    fc = painel_av(range(2000, 2013))
    assert 2004 in set(evaluate.drop_gfc(fc).year) and 2005 not in set(evaluate.drop_gfc(fc).year)
    assert evaluate.pre_gfc(fc).year.max() == 2004


# ---------------------------------------------------------------- metricas

def test_scores_a_mao_com_empate(evaluate):
    s = evaluate.scores(np.array([1, 0, 1, 1, 0]), np.array([.9, .8, .7, .7, .1]))
    assert set(s) == {"auroc", "pr_auc", "brier"}
    assert s["auroc"] == pytest.approx(4 / 6)
    assert s["pr_auc"] == pytest.approx(5 / 6)  # precisao media; trapezio daria .75
    assert s["brier"] == pytest.approx(.168)


def test_scores_empate_entre_classes_e_series(evaluate):
    y = pd.Series([1.0, 0, 1, 0, 0, 0], index=[9, 3, 7, 1, 5, 2])
    p = pd.Series([.9, .8, .7, .7, .6, .1], index=y.index)
    s = evaluate.scores(y, p)
    assert (s["auroc"], s["pr_auc"], s["brier"]) == pytest.approx((.8125, .75, 1.6 / 6))


def test_scores_previsao_constante(evaluate):
    s = evaluate.scores(np.array([1, 0, 0, 0]), np.full(4, .25))
    assert (s["auroc"], s["pr_auc"], s["brier"]) == pytest.approx((.5, .25, .1875))


# ---------------------------------------------------------------- calibracao

def test_calibracao_cinco_grupos(evaluate):
    p = np.array([.05, .95, .15, .85, .25, .75, .35, .65, .45, .55])
    y = np.array([0, 1, 0, 1, 1, 0, 0, 1, 0, 0])
    t = evaluate.calibration_table(y, p).sort_values("p_mean")
    assert {"n", "p_mean", "y_rate"} <= set(t.columns)
    assert list(t.n) == [2] * 5
    np.testing.assert_allclose(t.p_mean, [.1, .3, .5, .7, .9])
    np.testing.assert_allclose(t.y_rate, [0, .5, 0, .5, 1])


def test_calibracao_parametro_bins(evaluate):
    p = np.arange(1, 9) / 10
    t = evaluate.calibration_table(np.array([0, 0, 0, 1, 0, 1, 1, 1]), p, bins=2).sort_values("p_mean")
    assert list(t.n) == [4, 4]
    np.testing.assert_allclose(t.y_rate, [.25, .75])


def test_calibracao_por_quantis_e_nao_por_largura_d20(evaluate):
    p = np.arange(1, 11) / 100  # probabilidades baixas e concentradas
    y = np.array([0.0] * 8 + [1, 1])
    t = evaluate.calibration_table(y, p).sort_values("p_mean")
    assert list(t.n) == [2] * 5
    np.testing.assert_allclose(t.p_mean, [.015, .035, .055, .075, .095])
    np.testing.assert_allclose(t.y_rate, [0, 0, 0, 0, 1])


def particoes(y, p):
    """Todas as tabelas possiveis que nao separam valores empatados."""
    valores = np.unique(p)
    for cortes in product([False, True], repeat=len(valores) - 1):
        grupo = np.concatenate([[0], np.cumsum(cortes)]).astype(int)
        g = grupo[np.searchsorted(valores, p)]
        yield [(int((g == k).sum()), p[g == k].mean(), y[g == k].mean()) for k in range(g.max() + 1)]


@pytest.mark.parametrize("p", [
    [.1, .2, .3, .3, .3, .3, .3, .3, .4, .5],
    [.1] * 7 + [.9] * 3,
    [.2] * 10,
])
def test_calibracao_empates_no_mesmo_grupo_d20(evaluate, p):
    p, y = np.array(p), np.array([0.0, 1, 0, 0, 1, 1, 0, 1, 0, 1])
    t = evaluate.calibration_table(y, p).sort_values("p_mean")
    t = t[t.n > 0]
    obtido = list(zip(t.n.astype(int), t.p_mean, t.y_rate))
    assert len(obtido) <= min(5, len(np.unique(p)))
    assert any(len(c) == len(obtido) and np.allclose(c, obtido) for c in particoes(y, p)), obtido


# ---------------------------------------------------------------- bootstrap

def fc_boot(anos, linhas=3):
    """`linhas` paises por ano; o primeiro tem y=1 em todos os anos."""
    anos = list(anos)
    df = pd.DataFrame([(i, a) for a in anos for i in ISOS[:linhas]], columns=["iso", "year"])
    df["y"] = (df.iso == "AAA").astype(float)
    return df


class Registro:
    def __init__(self):
        self.amostras = []

    def __call__(self, d):
        self.amostras.append(Counter(zip(d.iso.to_numpy().tolist(), d.year.to_numpy().tolist())))
        return float(d.year.mean())


def anos_da_replica(amostra, linhas_por_ano):
    """Contagem de anos; exige que as linhas de cada ano venham sempre juntas."""
    anos = {}
    for ano in {a for _, a in amostra}:
        m = {amostra[(i, ano)] for i in linhas_por_ano[ano]}
        assert len(m) == 1 and 0 not in m, "linhas do mesmo ano separadas"
        anos[ano] = m.pop()
    assert sum(amostra.values()) == sum(anos[a] * len(linhas_por_ano[a]) for a in anos)
    return frozenset(anos.items())


def possiveis(anos, bloco, inicios=None):
    n = len(anos)
    k = -(-n // bloco)
    inicios = range(n - bloco + 1) if inicios is None else inicios
    saida = set()
    for comb in product(inicios, repeat=k):
        idx = [s + j for s in comb for j in range(bloco)][:n]
        saida.add(frozenset(Counter(anos[i] for i in idx).items()))
    return saida


@pytest.mark.parametrize("anos, bloco", [
    (list(range(2000, 2012)), 5),
    (list(range(2000, 2012)), 3),
    (list(range(2000, 2005)) + list(range(2008, 2015)), 5),  # anos retirados (D18)
])
def test_bootstrap_blocos_moveis_de_anos(evaluate, anos, bloco):
    fc = fc_boot(anos)
    fc = fc[~((fc.iso == "CCC") & (fc.year % 2 == 0))]  # anos com numeros de linhas diferentes
    linhas = {a: list(g.iso) for a, g in fc.groupby("year")}
    reg = Registro()
    out, descartes = evaluate.block_bootstrap(fc, reg, block=bloco, reps=300)
    assert isinstance(out, np.ndarray) and out.shape == (300,)
    assert descartes == 0
    vistos = {anos_da_replica(a, linhas) for a in reg.amostras}
    assert all(sum(n for _, n in v) == len(anos) for v in vistos)
    assert vistos <= possiveis(anos, bloco)
    assert len(vistos) > 20
    # Blocos moveis: nem todo inicio e multiplo do tamanho do bloco.
    assert not vistos <= possiveis(anos, bloco, range(0, len(anos) - bloco + 1, bloco))


def test_bootstrap_reprodutivel_e_semente_padrao(evaluate):
    fc = fc_boot(range(2000, 2012))
    antes = fc.copy()

    def stat(d):
        return float(d.year.to_numpy().mean())

    a, _ = evaluate.block_bootstrap(fc, stat, reps=200, seed=1)
    b, _ = evaluate.block_bootstrap(fc, stat, reps=200, seed=1)
    c, _ = evaluate.block_bootstrap(fc, stat, reps=200, seed=2)
    d, _ = evaluate.block_bootstrap(embaralha(fc), stat, reps=200, seed=1)
    np.testing.assert_array_equal(a, b)
    np.testing.assert_allclose(a, d)
    assert not np.array_equal(a, c)
    pd.testing.assert_frame_equal(fc, antes)
    e, _ = evaluate.block_bootstrap(fc, stat)
    f, _ = evaluate.block_bootstrap(fc, stat, block=5, reps=2000, seed=20261224)
    assert e.shape == (2000,)
    np.testing.assert_array_equal(e, f)


def test_bootstrap_pareado_entre_modelos(evaluate):
    fc = fc_boot(range(2000, 2012))
    fc["p_a"] = np.linspace(0, .8, len(fc))
    fc["p_b"] = fc.p_a + .1
    a, _ = evaluate.block_bootstrap(fc, lambda d: float(d.p_a.mean()), reps=200)
    b, _ = evaluate.block_bootstrap(fc, lambda d: float(d.p_b.mean()), reps=200)
    dif, _ = evaluate.block_bootstrap(fc, lambda d: float((d.p_b - d.p_a).mean()), reps=200)
    np.testing.assert_allclose(b - a, .1)
    np.testing.assert_allclose(dif, .1)
    assert a.std() > 0


@pytest.mark.parametrize("raro", [1.0, 0.0])
def test_bootstrap_sorteia_de_novo_e_conta_descartes(evaluate, raro):
    fc = fc_boot(range(2000, 2010))
    fc["y"] = 1 - raro
    fc.loc[(fc.year == 2000) & (fc.iso == "AAA"), "y"] = raro

    def stat(d):
        assert d.y.nunique() == 2
        return float((d.y == raro).sum())

    out, descartes = evaluate.block_bootstrap(fc, stat, block=5, reps=1000, seed=3)
    assert out.shape == (1000,) and (out >= 1).all()
    assert isinstance(descartes, (int, np.integer))
    # Sem o ano raro com probabilidade (5/6)^2: esperado 1000 * 25/11 = 2273 descartes.
    assert 1900 < descartes < 2650
