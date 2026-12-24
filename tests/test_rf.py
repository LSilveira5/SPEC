"""Fase 4: Random Forest e criterio "ML agrega valor" (SPEC secoes 5 a 7; D22 e D23).

Interface exigida alem da pedida: `models` importa RandomForestClassifier no modulo,
`scores` de select_rf tem as colunas min_samples_leaf, max_features e brier, e
rf_model recusa teste com mais de um ano (ValueError).
"""

from itertools import product

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier

ISOS = ["AAA", "BBB", "CCC"]
F = ["x1", "x2"]
GRADE = list(product([5, 20, 50], [1, 2]))


def painel(anos=range(1930, 2001), semente=0, isos=ISOS):
    rng = np.random.default_rng(semente)
    df = pd.DataFrame([(i, a) for i in isos for a in anos], columns=["iso", "year"])
    df["x1"], df["x2"] = rng.normal(size=len(df)), rng.normal(size=len(df))
    df["y"] = (rng.random(len(df)) < 1 / (1 + np.exp(1.2 - df.x1))).astype(float)
    return df


def blocos(end):
    return [(end - 29, end - 20), (end - 19, end - 10), (end - 9, end)]


def chaves(df):
    return set(zip(df.iso, df.year.astype(int)))


def par(params):
    return params["min_samples_leaf"], params["max_features"]


class FitFalso:
    """Substitui o ajuste: registra treino e validacao e preve por `regra(par, df)`."""

    def __init__(self, regra=None):
        self.regra = regra or (lambda p, df: np.full(len(df), .5))
        self.ajustes, self.previsoes = [], []

    def __call__(self, train, features, params, seed, n_estimators, winsor):
        fit, treino, chave = self, train.copy(), par(params)
        fit.ajustes.append((treino, list(features), chave, seed, n_estimators, winsor))

        class Modelo:
            def predict_proba1(self, df):
                fit.previsoes.append((chave, treino, df.copy()))
                return np.asarray(fit.regra(chave, df), dtype=float)

        return Modelo()


def brier_de(res):
    s = res["scores"]
    return {(int(r.min_samples_leaf), int(r.max_features)): r.brier for r in s.itertuples()}


# ---------------------------------------------------------------- blocos internos

@pytest.mark.parametrize("h", [2, 3])
def test_inner_splits_tres_blocos_de_calendario(models, h):
    df = painel(range(1930, 2001))
    df = df[~df.year.isin([1975, 1976])].sample(frac=1, random_state=1)
    saida = models.inner_splits(df, 1990, h=h)
    assert len(saida) == 3
    for (treino, val), (ini, fim) in zip(saida, blocos(1990)):
        assert chaves(val) == chaves(df[df.year.between(ini, fim)])
        assert chaves(treino) == chaves(df[df.year <= ini - h])
        assert len(val) == df.year.between(ini, fim).sum()
        assert len(treino) == (df.year <= ini - h).sum()


def test_inner_splits_h_padrao(models):
    saida = models.inner_splits(painel(), 1990)
    assert [t.year.max() for t, _ in saida] == [1959, 1969, 1979]


# ---------------------------------------------------------------- selecao

@pytest.mark.parametrize("h", [2, 3])
def test_selecao_nao_treina_depois_do_inicio_do_bloco_menos_h(models, h):
    df, end = painel(), 1996
    fit = FitFalso()
    models.select_rf(df, end, F, h=h, winsor=True, seed=7, n_estimators=11, fit=fit)
    vistos = set()
    for chave, treino, val in fit.previsoes:
        ini, fim = next((a, b) for a, b in blocos(end) if a <= val.year.min() <= b)
        assert chaves(val) == chaves(df[df.year.between(ini, fim)])
        assert chaves(treino) == chaves(df[df.year <= ini - h])
        vistos.add((chave, ini))
    assert vistos == {(g, a) for g in GRADE for a, _ in blocos(end)}
    for treino, features, chave, seed, arvores, winsor in fit.ajustes:
        assert (features, seed, arvores, winsor) == (F, 7, 11, True)
        # winsorizacao e do ajuste, com o treino do bloco: os dados chegam intactos.
        original = df.loc[treino.index, F]
        np.testing.assert_array_equal(treino[F], original)


def test_selecao_ignora_linhas_depois_de_end(models):
    df, end = painel(), 1990
    outro = df.copy()
    depois = outro.year > end
    outro.loc[depois, "y"] = 1 - outro.loc[depois, "y"]
    outro.loc[depois, F] = 1e6
    a = models.select_rf(df, end, F, n_estimators=10)
    for base in (outro, df[~depois]):
        b = models.select_rf(base, end, F, n_estimators=10)
        assert a["params"] == b["params"] and a["n_pos_val"] == b["n_pos_val"]
        np.testing.assert_allclose(a["scores"].brier, b["scores"].brier)


def test_formato_e_contagem_de_positivos(models):
    df = painel()
    antes = df.copy()
    res = models.select_rf(df, 1998, F, fit=FitFalso())
    assert set(res) >= {"params", "fallback", "n_pos_val", "scores"}
    assert set(res["params"]) == {"min_samples_leaf", "max_features"}
    assert sorted(brier_de(res)) == GRADE and len(res["scores"]) == 6
    assert res["n_pos_val"] == df[df.year.between(1969, 1998)].y.sum()
    assert res["fallback"] is False or res["fallback"] is np.False_
    pd.testing.assert_frame_equal(df, antes)


def test_brier_e_agregado_nas_observacoes_e_nao_media_dos_blocos(models):
    linhas = [("AAA", a, 0.0) for a in range(1940, 1961)]
    linhas += [("AAA", 1975, 0.0), ("AAA", 1985, 0.0)]
    linhas += [(f"P{i}", a, float(i == 0)) for a in range(1991, 2001) for i in range(10)]
    df = pd.DataFrame(linhas, columns=["iso", "year", "y"])
    df["x1"], df["x2"] = df.y, 0.0

    def regra(chave, v):
        if chave == (5, 1):   # otimo no bloco grande, pessimo nos pequenos
            return np.where(v.year < 1991, 1.0, v.x1)
        if chave == (50, 2):  # venceria pela media dos Brier por bloco
            return np.full(len(v), .25)
        return np.ones(len(v))

    res = models.select_rf(df, 2000, F, fit=FitFalso(regra))
    b = brier_de(res)
    assert b[(5, 1)] == pytest.approx(2 / 102)
    assert b[(50, 2)] == pytest.approx((10 * .75 ** 2 + 92 * .25 ** 2) / 102)
    assert par(res["params"]) == (5, 1)


def com_positivos(n):
    """end=2000: muitos y=1 antes da validacao (1971-2000) e exatamente n dentro dela."""
    df = painel()
    df["y"] = (df.year < 1960).astype(float)
    idx = df.index[df.year.between(1971, 2000)]
    df.loc[idx[np.linspace(0, len(idx) - 1, n).astype(int)], "y"] = 1.0
    df["x1"] = df.y
    return df


def perfeito_em(bons):
    return lambda chave, v: v.x1.to_numpy() if chave in bons else np.full(len(v), .5)


@pytest.mark.parametrize("n, fallback, escolhido", [(0, True, (20, 2)), (4, True, (20, 2)),
                                                   (5, False, (5, 1))])
def test_fallback_com_menos_de_5_positivos_na_validacao(models, n, fallback, escolhido):
    res = models.select_rf(com_positivos(n), 2000, F, fit=FitFalso(perfeito_em({(5, 1)})))
    assert res["n_pos_val"] == n
    assert bool(res["fallback"]) is fallback
    assert par(res["params"]) == escolhido


@pytest.mark.parametrize("bons, escolhido", [
    (set(GRADE), (50, 1)),
    ({(5, 1), (5, 2)}, (5, 1)),
    ({(5, 2), (50, 2)}, (50, 2)),
    ({(5, 1), (20, 2)}, (20, 2)),
    ({(20, 1), (20, 2), (5, 1)}, (20, 1)),
])
def test_empate_maior_folha_depois_menor_max_features(models, bons, escolhido):
    res = models.select_rf(com_positivos(20), 2000, F, fit=FitFalso(perfeito_em(bons)))
    assert par(res["params"]) == escolhido


@pytest.mark.parametrize("classe", [0.0, 1.0])
def test_treino_de_bloco_com_uma_classe_preve_a_frequencia(models, classe):
    df, end = painel(), 1998
    antes = df.year < 1990  # treinos dos tres blocos terminam ate 1987
    df.loc[antes, "y"] = classe
    val = df[df.year.between(end - 29, end)]
    res = models.select_rf(df, end, F, n_estimators=5)
    esperado = ((classe - val.y) ** 2).mean()
    np.testing.assert_allclose(res["scores"].brier, esperado)
    assert not res["fallback"] and par(res["params"]) == (50, 1)


def test_bloco_sem_dados_de_treino_nao_quebra(models):
    df = painel(range(1975, 2001))
    res = models.select_rf(df, 1998, F, n_estimators=5)
    assert par(res["params"]) in GRADE


# ---------------------------------------------------------------- rf_model

def origem(df, T, h=2):
    return df[df.year <= T - h], df[df.year == T].drop(columns="y")


@pytest.mark.parametrize("classe", [0.0, 1.0])
def test_treino_final_com_uma_classe(models, classe):
    df = painel()
    df["y"] = classe
    treino, teste = origem(df, 2000)
    np.testing.assert_allclose(models.rf_model(F, n_estimators=5)(treino, teste), [classe] * 3)


@pytest.mark.parametrize("h", [2, 3])
def test_selecao_usa_end_igual_ao_ano_de_teste_menos_h(models, h):
    df, T = painel(), 1999
    df = df[df.year != T - h]  # o ultimo ano do treino nao define o end
    treino, teste = origem(df, T, h)
    modelo = models.rf_model(F, h=h, seed=2, n_estimators=10)
    p = modelo(treino, teste)
    assert isinstance(p, np.ndarray) and p.shape == (3,)
    esperado = models.select_rf(treino, T - h, F, h=h, seed=2, n_estimators=10)
    sel = modelo.last_selection_
    assert sel["params"] == esperado["params"] and sel["n_pos_val"] == esperado["n_pos_val"]
    assert sel["n_pos_val"] == treino[treino.year.between(T - h - 29, T - h)].y.sum()
    np.testing.assert_allclose(sel["scores"].brier, esperado["scores"].brier)


def test_probabilidade_e_a_media_das_folhas_do_sklearn(models):
    treino, teste = origem(painel(), 2000)
    modelo = models.rf_model(F, seed=3, n_estimators=25)
    p = modelo(treino, teste)
    floresta = RandomForestClassifier(n_estimators=25, random_state=3,
                                      **modelo.last_selection_["params"])
    floresta.fit(treino[F].to_numpy(), treino.y.to_numpy())
    np.testing.assert_allclose(p, floresta.predict_proba(teste[F].to_numpy())[:, 1])


def test_reprodutivel_por_semente_e_sem_alterar_entradas(models):
    treino, teste = origem(painel(), 2000)
    a, b = treino.copy(), teste.copy()
    p = [models.rf_model(F, seed=s, n_estimators=10)(treino, teste) for s in (0, 0, 1)]
    np.testing.assert_array_equal(p[0], p[1])
    assert not np.array_equal(p[0], p[2])
    pd.testing.assert_frame_equal(treino, a)
    pd.testing.assert_frame_equal(teste, b)


def test_y_do_teste_nao_importa_e_um_ano_por_chamada(models):
    df = painel()
    treino, teste = origem(df, 2000)
    modelo = models.rf_model(F, n_estimators=10)
    np.testing.assert_array_equal(modelo(treino, teste), modelo(treino, teste.assign(y=1.0)))
    with pytest.raises(ValueError):
        modelo(treino, df[df.year.isin([1999, 2000])])


@pytest.mark.parametrize("h", [2, 3])
def test_dados_depois_de_t_menos_h_nao_mudam_escolha_nem_previsao(evaluate, models, h):
    df, T = painel(), 1997
    outro = df.copy()
    outro.loc[outro.year > T - h, "y"] = 1 - outro.loc[outro.year > T - h, "y"]
    outro.loc[(outro.year > T - h) & (outro.year != T), F] = 1e6
    saidas = []
    for base in (df, outro):
        modelo = models.rf_model(F, h=h, n_estimators=10)
        fc = evaluate.expanding_forecasts(base, {"rf": modelo}, h=h, origins=[T])
        saidas.append((fc.p_rf.to_numpy(), modelo.last_selection_))
    np.testing.assert_array_equal(saidas[0][0], saidas[1][0])
    assert saidas[0][1]["params"] == saidas[1][1]["params"]
    np.testing.assert_allclose(saidas[0][1]["scores"].brier, saidas[1][1]["scores"].brier)


def gravador(models, monkeypatch):
    registro = []

    class Gravador(RandomForestClassifier):
        def fit(self, X, y, sample_weight=None):
            self.reg_ = {"params": self.get_params(), "X": np.array(X, dtype=float),
                         "y": np.array(y, dtype=float), "peso": sample_weight, "pred": []}
            registro.append(self.reg_)
            self.n_estimators = 3  # acelera o teste; o valor pedido ja foi registrado
            return super().fit(X, y)

        def predict_proba(self, X):
            self.reg_["pred"].append(np.array(X, dtype=float))
            return super().predict_proba(X)

    monkeypatch.setattr(models, "RandomForestClassifier", Gravador)
    return registro


def extremos():
    df = painel(range(1900, 2001))
    rng = np.random.default_rng(5)
    for v in F:
        idx = rng.choice(len(df), 40, replace=False)
        df.loc[idx, v] = rng.choice([-1, 1], 40) * rng.uniform(50, 100, 40)
    return df


@pytest.mark.parametrize("winsor", [False, True])
def test_floresta_sem_reponderacao_e_winsor_com_limites_de_cada_treino(models, monkeypatch, winsor):
    registro = gravador(models, monkeypatch)
    treino, teste = origem(extremos(), 2000)
    teste = teste.assign(x1=1e4, x2=-1e4)
    models.rf_model(F, winsor=winsor, seed=4)(treino, teste)
    # Treinos possiveis: os tres blocos internos e o final, todos de tamanhos distintos.
    casos = {}
    for t, v in [*models.inner_splits(treino, 1998), (treino, teste)]:
        limites = {c: np.quantile(t[c], [.01, .99]) for c in F}
        X = [(d[F].clip(pd.Series({c: limites[c][0] for c in F}),
                        pd.Series({c: limites[c][1] for c in F}), axis=1)
              if winsor else d[F]).to_numpy() for d in (t, v)]
        casos[len(t)] = (X[0], X[1], t.y.to_numpy())
    assert len(casos) == 4
    assert {len(r["X"]) for r in registro} == set(casos)
    for r in registro:
        Xt, Xv, y = casos[len(r["X"])]
        np.testing.assert_allclose(r["X"], Xt)  # sem SMOTE nem reamostragem previa
        np.testing.assert_array_equal(r["y"], y)
        assert r["pred"]
        for x in r["pred"]:
            np.testing.assert_allclose(x, Xv)
        p = r["params"]
        assert r["peso"] is None and p["class_weight"] is None
        assert (p["n_estimators"], p["random_state"]) == (500, 4)
        assert (p["min_samples_leaf"], p["max_features"]) in GRADE
        assert (p["criterion"], p["max_depth"], p["bootstrap"], p["min_samples_split"],
                p["max_leaf_nodes"], p["max_samples"], p["ccp_alpha"]) == (
                    "gini", None, True, 2, None, None, 0.0)


# ---------------------------------------------------------------- criterio "ML agrega valor"

def fc_base():
    rng = np.random.default_rng(11)
    df = pd.DataFrame([(i, a) for i in ["A", "B", "C", "D"] for a in range(1970, 2010)],
                      columns=["iso", "year"])
    df["y"] = (rng.random(len(df)) < .2).astype(float)
    ruido = rng.random(len(df))
    fraco = .15 + .05 * df.y + .1 * ruido
    bom_descalibrado = .6 + .3 * df.y + .001 * ruido
    return df, fraco, bom_descalibrado


def um_ano(df, fraco):
    """Melhora so os y=1 de um ano: a maioria das replicas empata com a referencia ou quase."""
    p = fraco.copy()
    p[(df.year == 1990) & (df.y == 1)] = .9
    return p


def casos(df, fraco, descal):
    otimo = .05 + .8 * df.y
    return {
        # nome: (p_ml, p_ref, auroc_maior, brier_menor, ic_acima_de_zero)
        "atende": (otimo, fraco, True, True, True),
        "brier_pior": (descal, fraco, True, False, True),
        "auroc_pior": (fraco, descal, False, True, False),
        "ic_toca_zero": (um_ano(df, fraco), fraco, True, True, False),
        "tudo_pior": (fraco, otimo, False, False, False),
        "iguais": (fraco, fraco, False, False, False),
    }


def ic_referencia(evaluate, fc, **kw):
    def dif(d):
        y = d.y.to_numpy()
        a, b = (evaluate.scores_rapido(y, d[c].to_numpy()) for c in ("p_rf", "p_principal"))
        return float(np.asarray(a)[0] - np.asarray(b)[0])

    reps, _ = evaluate.block_bootstrap(fc, dif, **kw)
    return tuple(np.percentile(reps, [5, 95]))


@pytest.mark.parametrize("nome", ["atende", "brier_pior", "auroc_pior", "ic_toca_zero",
                                  "tudo_pior", "iguais"])
def test_criterio_ml_exige_as_tres_condicoes(evaluate, nome):
    df, fraco, descal = fc_base()
    ml, ref, auroc, brier, ic = casos(df, fraco, descal)[nome]
    fc = df.assign(p_rf=ml, p_principal=ref)
    r = evaluate.criterio_ml(fc, reps=400)
    assert (bool(r["auroc_maior"]), bool(r["brier_menor"]), bool(r["ic_acima_de_zero"])) == (
        auroc, brier, ic)
    assert bool(r["atendido"]) == (auroc and brier and ic)
    assert isinstance(r["ic_dif_auroc"], tuple)
    assert r["ic_dif_auroc"] == pytest.approx(ic_referencia(evaluate, fc, reps=400), abs=1e-9)


def test_criterio_ml_parametros_do_bootstrap_e_nomes_das_colunas(evaluate):
    df, fraco, _ = fc_base()
    ruido = np.random.default_rng(2).normal(0, .05, len(df))
    fc = df.assign(p_rf=fraco + .08 * df.y + ruido, p_principal=fraco)
    padrao = evaluate.criterio_ml(fc)["ic_dif_auroc"]
    assert padrao == pytest.approx(
        ic_referencia(evaluate, fc, block=5, reps=2000, seed=20261224), abs=1e-9)
    outro = evaluate.criterio_ml(fc, block=3, reps=200, seed=7)["ic_dif_auroc"]
    assert outro == pytest.approx(ic_referencia(evaluate, fc, block=3, reps=200, seed=7), abs=1e-9)
    renomeado = fc.rename(columns={"p_rf": "p_a", "p_principal": "p_b"})
    r = evaluate.criterio_ml(renomeado, p_ml="p_a", p_ref="p_b", reps=200)
    assert r["ic_dif_auroc"] == pytest.approx(ic_referencia(evaluate, fc, reps=200), abs=1e-9)
