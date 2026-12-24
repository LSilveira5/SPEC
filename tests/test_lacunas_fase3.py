"""Lacunas da auditoria da Fase 3 (D15, D18 a D21; SPEC secao 7). Paineis ficticios."""

import importlib
from collections import Counter

import numpy as np
import pandas as pd
import pytest

from conftest import pais, painel

ISOS = ["AAA", "BBB", "CCC", "DDD"]
F = ["x1", "x2"]


def painel_av(anos=range(1955, 1986), semente=0):
    rng = np.random.default_rng(semente)
    df = pd.DataFrame([(i, a) for i in ISOS for a in anos], columns=["iso", "year"])
    df["x1"], df["x2"] = rng.normal(size=len(df)), rng.normal(size=len(df))
    df["y"] = (rng.random(len(df)) < 1 / (1 + np.exp(1.2 - df.x1))).astype(float)
    return df


# ---------------------------------------------------------------- sinalizacao no expanding_forecasts

class Falso:
    """Callable com as marcas de um logit, diferentes a cada origem."""

    def __init__(self, desloca):
        self.desloca = desloca

    def __call__(self, train, test):
        k = int(test.year.iloc[0]) + self.desloca
        self.converged_ = k % 2 == 0
        self.separation_ = ["nao", "quase", "completa"][k % 3]
        self.separated_ = self.separation_ != "nao"
        return np.full(len(test), .5)


def test_marcas_por_origem_e_por_modelo(evaluate, models):
    mods = {"a": Falso(0), "b": Falso(1), "n": models.naive_model}
    fc = evaluate.expanding_forecasts(painel_av(), mods, origins=range(1970, 1980))
    for nome, desloca in [("a", 0), ("b", 1)]:
        k = fc.year + desloca
        tipo = k.map(lambda v: ["nao", "quase", "completa"][v % 3])
        assert list(fc["conv_" + nome].astype(bool)) == list(k % 2 == 0)
        assert list(fc["tipo_sep_" + nome]) == list(tipo)
        assert list(fc["sep_" + nome].astype(bool)) == list(tipo != "nao")
    for c in ("conv_n", "sep_n", "tipo_sep_n"):
        assert fc[c].isna().all()


def test_nao_convergencia_e_sinalizada_e_nao_apaga_a_origem(evaluate, models, monkeypatch):
    class UmaIteracao(models.LogisticRegression):
        def fit(self, X, y, **k):
            self.max_iter = 1
            return super().fit(X, y, **k)

    df = painel_av()
    assert models.fit_logit(df, F).converged_
    monkeypatch.setattr(models, "LogisticRegression", UmaIteracao)
    assert not models.fit_logit(df, F).converged_
    fc = evaluate.expanding_forecasts(df, {"l": models.logit_model(F)}, origins=range(1970, 1974))
    assert len(fc) == 16
    assert not fc.conv_l.astype(bool).any()
    assert fc.p_l.between(0, 1).all()


@pytest.mark.parametrize("x, y, tipo", [
    ([0.0] * 10 + [1.0] * 10, [0.0] * 10 + [1.0] * 4 + [0.0] * 6, "quase"),
    ([-2.0, -1, 0, 0, 1, 2], [0.0, 0, 0, 1, 1, 1], "quase"),
    ([-3.0, -2, -1, 1, 2, 3], [0.0, 0, 0, 1, 1, 1], "completa"),
    ([-3.0, -2, -1, 1, 2, 3], [0.0, 1, 0, 1, 0, 1], "nao"),
])
def test_separacao_completa_e_quase_completa(models, x, y, tipo):
    train = pd.DataFrame({"x1": x, "y": y})
    z = ((train.x1 - train.x1.mean()) / train.x1.std(ddof=0)).to_numpy()[:, None]
    assert models.separation(z, train.y.to_numpy()) == tipo
    assert bool(models.fit_logit(train, ["x1"]).separated_) == (tipo != "nao")
    modelo = models.logit_model(["x1"])
    modelo(train, train)
    assert modelo.separation_ == tipo


def test_coefs_com_intercepto_por_origem(evaluate, models):
    df = painel_av()
    coefs = []
    evaluate.expanding_forecasts(df, {"l": models.logit_model(F), "n": models.naive_model},
                                 origins=[1970, 1980], coefs=coefs)
    tab = pd.DataFrame(coefs).set_index(["origem", "modelo", "variavel"])
    assert len(tab) == 6
    for T in (1970, 1980):
        m = models.fit_logit(evaluate.training_window(df, T), F)
        assert tab.loc[(T, "l", "intercepto"), "coef_padronizado"] == pytest.approx(
            float(np.ravel(m.intercept_)[0]))
        for v, c in zip(F, np.ravel(m.coef_)):
            linha = tab.loc[(T, "l", v)]
            assert linha.coef_padronizado == pytest.approx(c)
            assert linha.media_treino == pytest.approx(m.mean_[v])
            assert linha.desvio_treino == pytest.approx(m.scale_[v])


@pytest.mark.parametrize("h", [2, 3])
def test_crise_do_proprio_ano_t_nao_conta(evaluate, fase3, models, h):
    # 1955 e o primeiro ano do painel: nenhuma linha a antecede, so a propria (t = c).
    # 1971 e posterior a T: nenhuma linha do treino a antecede em ate h anos.
    onsets = {"AAA": [1955, 1963, 1971]}
    df = painel_av()
    df["y"] = [float(i == "AAA" and any(a < c <= a + h for c in onsets["AAA"]))
               for i, a in zip(df.iso, df.year)]
    fc = evaluate.expanding_forecasts(df, {"n": models.naive_model}, h=h,
                                      origins=[1970], onsets=onsets)
    assert fc.n_crises_train.tolist() == [1] * 4
    avaliados = pd.DataFrame({"iso": ["AAA", "AAA"], "year": [1955, 1962], "y": [0.0, 1.0]})
    assert fase3.n_crises(avaliados, {"AAA": [1955, 1962, 1963]}, h) == 1


# ---------------------------------------------------------------- metricas e calibracao

@pytest.mark.parametrize("y, p, esperado", [
    ([1, 0, 1, 1, 0], [.9, .8, .7, .7, .1], (4 / 6, 5 / 6, .168)),
    ([1, 0, 1, 0, 0, 0], [.9, .8, .7, .7, .6, .1], (.8125, .75, 1.6 / 6)),
    ([0, 1, 0, 0], [.25] * 4, (.5, .25, .1875)),
])
def test_scores_rapido_com_empates(evaluate, y, p, esperado):
    r = evaluate.scores_rapido(np.array(y, dtype=float), np.array(p))
    if isinstance(r, dict):
        r = [r["auroc"], r["pr_auc"], r["brier"]]
    np.testing.assert_allclose(np.asarray(r, dtype=float), esperado)


def test_calibracao_assimetrica_nao_usa_grupos_de_largura_igual(evaluate):
    p = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 100]) / 100
    y = np.array([0.0] * 9 + [1.0])
    t = evaluate.calibration_table(y, p).sort_values("p_mean")
    assert list(t.n) == [2] * 5
    np.testing.assert_allclose(t.p_mean, [.015, .035, .055, .075, .545])
    np.testing.assert_allclose(t.y_rate, [0, 0, 0, 0, .5])


# ---------------------------------------------------------------- fase3: avaliar e sinalizadas

def fc_modelos():
    df = painel_av(range(1990, 2011), 4)[["iso", "year", "y"]]
    rng = np.random.default_rng(9)
    df["p_ingenuo"] = .2 + .001 * (df.year - 1990)
    df["p_credito"] = np.clip(.2 + .2 * df.y + rng.normal(0, .15, len(df)), .01, .99).round(2)
    df["p_principal"] = np.clip(.2 + .3 * df.y + rng.normal(0, .15, len(df)), .01, .99).round(2)
    return df


def test_avaliar_ic_de_90_por_cento_e_diferencas_pareadas(evaluate, fase3):
    fc = fc_modelos()
    res = pd.DataFrame(fase3.avaliar(fc, {}, 2, 5, {"cenario": "base"}))
    assert (res.cenario == "base").all()

    def stat(d):
        y = d.y.to_numpy()
        a, b = (np.asarray(evaluate.scores_rapido(y, d[c].to_numpy()))
                for c in ("p_principal", "p_credito"))
        return np.concatenate([a, b, a - b])

    reps, _ = evaluate.block_bootstrap(fc, stat, block=5)
    baixo, alto = np.percentile(reps, [5, 95], axis=0)
    nomes = [("nivel", "principal"), ("nivel", "credito"), ("diferenca", "principal - credito")]
    for i, (tipo, modelo) in enumerate(nomes):
        for j, metrica in enumerate(["auroc", "pr_auc", "brier"]):
            r = res[(res.tipo == tipo) & (res.modelo == modelo) & (res.metrica == metrica)]
            assert len(r) == 1
            assert (r.ic90_inf.iloc[0], r.ic90_sup.iloc[0]) == pytest.approx(
                (baixo[3 * i + j], alto[3 * i + j]), abs=1e-9), (modelo, metrica)
            y = fc.y.to_numpy()
            pontual = stat(fc)[3 * i + j]
            assert r.valor.iloc[0] == pytest.approx(pontual), (modelo, metrica, y.sum())


def marcado():
    fc = fc_modelos()
    for m in ("credito", "principal"):
        fc["conv_" + m], fc["sep_" + m], fc["tipo_sep_" + m] = True, False, "nao"
    fc["conv_ingenuo"] = fc["sep_ingenuo"] = fc["tipo_sep_ingenuo"] = np.nan
    return fc


def test_sinalizada_considera_separacao_e_convergencia_de_qualquer_modelo(fase3):
    fc = marcado()
    assert not fase3.sinalizada(fc).any()
    fc.loc[fc.year == 1995, "sep_principal"] = True
    fc.loc[fc.year == 2001, "conv_credito"] = False
    np.testing.assert_array_equal(np.asarray(fase3.sinalizada(fc), dtype=bool),
                                  fc.year.isin([1995, 2001]).to_numpy())
    r = fase3.recortar(fc, "sem_sinalizadas", 2)
    assert Counter(r.year) == Counter(fc.year[~fc.year.isin([1995, 2001])])


@pytest.mark.parametrize("h, sem, pre", [(2, {2005, 2006, 2007}, 2004),
                                         (3, {2004, 2005, 2006, 2007}, 2003)])
def test_recortar_repassa_h(fase3, h, sem, pre):
    fc = marcado()
    assert set(fase3.recortar(fc, "sem_2007_08", h).year) == set(fc.year) - sem
    assert fase3.recortar(fc, "pre_2007", h).year.max() == pre
    assert len(fase3.recortar(fc, "todas", h)) == len(fc)


# ---------------------------------------------------------------- fase3: criterio literal

def linhas_res(brier_p, brier_i, inf_auroc, dif_brier_sup=.01):
    """Resultados ficticios. So (base, principal, bloco 5, todas) deve decidir o criterio;
    as demais combinacoes trazem o resultado oposto."""
    linhas = []
    pares = [("principal", "ingenuo"), ("credito", "ingenuo"), ("principal", "credito"),
             ("ampliado", "ingenuo"), ("ampliado", "principal")]
    for cen in ["base", "h3", "pos2", "fin", "winsor"]:
        for amostra in ["principal", "ampliada"]:
            for recorte in ["todas", "sem_2007_08", "pre_2007"]:
                for bloco in [3, 5, 10]:
                    certo = (cen, amostra, recorte, bloco) == ("base", "principal", "todas", 5)
                    oposto_sim = not (brier_p < brier_i and inf_auroc > .5)
                    bp, bi, inf = ((brier_p, brier_i, inf_auroc) if certo else
                                   (.01, .09, .8) if oposto_sim else (.09, .01, .2))
                    comum = dict(cenario=cen, amostra=amostra, recorte=recorte, bloco=bloco,
                                 obs=100, y1=10, crises=5, anos=40, descartes=0)

                    def add(tipo, modelo, metrica, valor, lo, hi):
                        linhas.append(dict(comum, tipo=tipo, modelo=modelo, metrica=metrica,
                                           valor=valor, ic90_inf=lo, ic90_sup=hi))

                    for m in ["ingenuo", "credito", "principal", "ampliado"]:
                        add("nivel", m, "auroc", .7, inf if m == "principal" else .1, .9)
                        add("nivel", m, "pr_auc", .2, .1, .3)
                        brier = bp if m == "principal" else bi
                        add("nivel", m, "brier", brier, brier - .005, brier + .005)
                    for a, b in pares:
                        for metrica in ["auroc", "pr_auc", "brier"]:
                            add("diferenca", f"{a} - {b}", metrica, bp - bi, -.02, dif_brier_sup)
    return pd.DataFrame(linhas)


@pytest.mark.parametrize("brier_p, inf_auroc, atende", [
    (.04, .55, True),    # IC da diferenca de Brier inclui zero: a SPEC nao exige o contrario
    (.04, .45, False),   # AUROC pontual .7, mas limite inferior abaixo de .5
    (.04, .50, False),   # "acima de 0,5"
    (.06, .55, False),
    (.05, .55, False),   # empate em Brier nao e superar
    (.06, .45, False),
])
def test_criterio_ha_sinal_literal(fase3, brier_p, inf_auroc, atende):
    saida = fase3.criterio(linhas_res(brier_p, .05, inf_auroc))
    texto = saida if isinstance(saida, str) else "\n".join(saida)
    linha = [l for l in texto.splitlines() if l.startswith("3.")]
    assert len(linha) == 1
    assert ("não atendido" not in linha[0]) == atende, linha[0]
    assert "atendido" in linha[0]


# ---------------------------------------------------------------- fase3: main em dados ficticios

ORIGENS = range(1990, 2013)


def bruto():
    rng = np.random.default_rng(0)
    anos = range(1950, 2021)
    n = len(anos)
    paises = []
    for k, iso in enumerate(["FIN", "ITA", "IRL", "AAA", "BBB", "CCC"]):
        crise = np.zeros(n)
        crise[8 + 2 * k::13] = 1
        tloans = rng.uniform(20, 200, n)
        tloans[30 + k] = 5000.0  # extremo para a winsorizacao
        paises.append(pais(iso, anos, crisisJST=crise, tloans=tloans,
                           gdp=rng.uniform(100, 300, n), stir=rng.uniform(0, 10, n),
                           ltrate=rng.uniform(0, 10, n), hpnom=rng.uniform(50, 200, n),
                           cpi=rng.uniform(50, 200, n), ca=rng.uniform(-20, 20, n)))
    return painel(*paises)


@pytest.fixture(scope="module")
def rodada(tmp_path_factory):
    """fase3.main() sobre a base ficticia, gravando em pasta temporaria."""
    fase3 = importlib.import_module("fase3")
    evaluate = importlib.import_module("evaluate")
    load = importlib.import_module("load")
    df, cap = bruto(), {}
    prever, sortear = fase3.expanding_forecasts, fase3.block_bootstrap

    def relatorio(res, coef, paineis, previsoes, vaz, sci):
        cap.update(res=res, previsoes=previsoes)
        return ""

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(load, "carregar_bruto", lambda: df.copy())
        mp.setattr(fase3, "RELATORIOS", tmp_path_factory.mktemp("reports"))
        mp.setattr(fase3, "relatorio", relatorio)
        mp.setattr(fase3, "figura", lambda *a: None)
        for nome in ("verificar_vazamento", "verificar_scipy"):
            mp.setattr(fase3, nome, lambda *a: pd.DataFrame({"ok": []}))
        mp.setattr(fase3, "expanding_forecasts",
                   lambda *a, **k: prever(*a, **{**k, "origins": ORIGENS}))
        mp.setattr(fase3, "block_bootstrap",
                   lambda fc, stat, block=5, **k: sortear(fc, stat, block=block, reps=10))
        fase3.main()
    cap["df"] = df
    cap["evaluate"] = evaluate
    return cap


def refaz(cenario, amostra):
    features = importlib.import_module("features")
    models = importlib.import_module("models")
    evaluate = importlib.import_module("evaluate")
    df = bruto()
    h = 3 if cenario == "h3" else 2
    post = 2 if cenario == "pos2" else 4
    exclusoes = None
    if cenario == "fin":
        df, exclusoes = features.realign_fin(df)
    conjunto = "main" if amostra == "principal" else "extended"
    p = features.build_panel(df, h=h, post=post, features=conjunto, exclusions=exclusoes)
    w = cenario == "winsor"
    mods = {"ingenuo": models.naive_model,
            "credito": models.logit_model(["d2_credito"], winsor=w),
            "principal": models.logit_model(features.MAIN, winsor=w)}
    if amostra == "ampliada":
        mods["ampliado"] = models.logit_model(features.MAIN + features.EXTRA, winsor=w)
    return evaluate.expanding_forecasts(p, mods, h=h, origins=ORIGENS)


@pytest.mark.parametrize("cenario", ["base", "h3", "pos2", "fin", "winsor"])
@pytest.mark.parametrize("amostra", ["principal", "ampliada"])
def test_main_aplica_cada_cenario(rodada, cenario, amostra):
    obtido = rodada["previsoes"][(cenario, amostra)]
    esperado = refaz(cenario, amostra)
    ordem = ["iso", "year"]
    a = obtido.sort_values(ordem).reset_index(drop=True)
    b = esperado.sort_values(ordem).reset_index(drop=True)
    assert list(zip(a.iso, a.year)) == list(zip(b.iso, b.year))
    for c in [c for c in b.columns if c.startswith("p_")] + ["n_train", "train_end"]:
        np.testing.assert_allclose(a[c], b[c], atol=1e-8, err_msg=f"{cenario} {amostra} {c}")
    assert (a.train_end == a.year - (3 if cenario == "h3" else 2)).all()


def test_main_winsor_e_finlandia_mudam_o_resultado(rodada):
    base = rodada["previsoes"][("base", "principal")]
    winsor = rodada["previsoes"][("winsor", "principal")]
    assert np.abs(base.p_principal.to_numpy() - winsor.p_principal.to_numpy()).max() > 1e-6
    anos = lambda fc: set(fc.year[fc.iso == "FIN"])
    fin = rodada["previsoes"][("fin", "principal")]
    assert not anos(base) & set(range(1990, 2013))
    assert anos(fin) - anos(base)


def test_main_recortes_usam_o_h_do_cenario(rodada):
    res = rodada["res"]
    for cenario, h in [("base", 2), ("h3", 3), ("pos2", 2)]:
        fc = rodada["previsoes"][(cenario, "principal")]
        r = res[(res.cenario == cenario) & (res.amostra == "principal") & (res.bloco == 5)]
        obs = r.groupby("recorte").obs.first()
        assert obs["todas"] == len(fc)
        assert obs["sem_2007_08"] == (~fc.year.between(2007 - h, 2007)).sum()
        assert obs["pre_2007"] == (fc.year <= 2006 - h).sum()
    assert set(res[res.cenario == "base"].bloco) == {3, 5, 10}
