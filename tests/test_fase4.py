"""Fase 4 de ponta a ponta (D21 a D23; SPEC secao 7) sobre a base ficticia, sem reports/.

`fase4.main()` roda uma vez, sequencial, com 3 arvores, 16 origens e 2 sementes extras,
gravando em pasta temporaria. Os numeros sao refeitos aqui, por fora. Nenhum teste
depende do texto de LEITURA.
"""

import importlib
from collections import Counter

import numpy as np
import pandas as pd
import pytest

from test_lacunas_fase3 import bruto

# pre_2007 precisa de ao menos 10 anos (bloco 10), tambem com h=3.
ORIGENS = [*range(1990, 2001), *range(2004, 2009)]
ARVORES = 3
SEMENTES = [1, 2]
CENARIOS = {"base": (2, 4, False), "h3": (3, 4, False), "pos2": (2, 2, False),
            "fin": (2, 4, False), "winsor": (2, 4, True)}
DIFS = ["rf - principal", "rf - ingenuo", "rf - credito"]


def mod(nome):
    return importlib.import_module(nome)


def acelera(mp, chamadas=None):
    """Poucas arvores e origens, um processo; `chamadas` registra (h, winsor, semente)."""
    fase4 = mod("fase4")
    floresta, prever = fase4.rf_model, fase4.expanding_forecasts

    def rf(features, h=2, winsor=False, seed=0, n_estimators=500):
        if chamadas is not None and chamadas["ligado"]:
            chamadas["rf"].append((h, winsor, seed, tuple(features), n_estimators))
        return floresta(features, h=h, winsor=winsor, seed=seed, n_estimators=ARVORES)

    mp.setattr(fase4, "rf_model", rf)
    mp.setattr(fase4, "expanding_forecasts",
               lambda *a, **k: prever(*a, **{"origins": ORIGENS, **k}))
    mp.setattr(fase4, "ORIGENS", ORIGENS)
    mp.setattr(fase4, "SEMENTES", SEMENTES)
    mp.setattr(fase4, "PROCESSOS", 1)
    mp.setattr(fase4, "TESTE_VAZAMENTO", [1996, 2005])


@pytest.fixture(scope="module")
def rodada(tmp_path_factory):
    fase3, fase4, load, evaluate = map(mod, ["fase3", "fase4", "load", "evaluate"])
    df, pasta = bruto(), tmp_path_factory.mktemp("reports4")
    cap, chamadas = {}, {"ligado": True, "rf": []}
    sortear, criterio_ml, verificar = (fase3.block_bootstrap, fase4.criterio_ml,
                                       fase4.verificar_vazamento)

    def relatorio(res, selecao, fc, crit, vaz, conf):
        cap.update(res=res, selecao=selecao, fc=fc, crit=crit, vaz=vaz)
        return ""

    def vazamento(*a):
        chamadas["ligado"] = False
        return verificar(*a)

    with pytest.MonkeyPatch.context() as mp:
        acelera(mp, chamadas)
        mp.setattr(load, "carregar_bruto", lambda: df.copy())
        mp.setattr(fase4, "RELATORIOS", pasta)
        mp.setattr(fase4, "relatorio", relatorio)
        mp.setattr(fase4, "verificar_vazamento", vazamento)
        mp.setattr(fase4, "figura", lambda *a, **k: None)
        # A conferencia compara com os CSV reais da Fase 3, que aqui nao existem.
        mp.setattr(fase4, "conferir_fase3", lambda *a: 0.0)
        mp.setattr(fase4, "criterio_ml",
                   lambda *a, **k: criterio_ml(*a, **{**k, "reps": 20}))
        mp.setattr(fase3, "block_bootstrap",
                   lambda fc, stat, block=5, **k: sortear(fc, stat, block=block, reps=20))
        fase4.main()
    cap.update(df=df, pasta=pasta, chamadas=chamadas["rf"], evaluate=evaluate)
    return cap


_refeitos = {}


def refaz(cenario, semente=0):
    """Previsoes e escolhas refeitas sem passar por fase4."""
    if (cenario, semente) not in _refeitos:
        features, models, evaluate = map(mod, ["features", "models", "evaluate"])
        df, exclusoes = bruto(), None
        h, post, w = CENARIOS[cenario]
        if cenario == "fin":
            df, exclusoes = features.realign_fin(df)
        p = features.build_panel(df, h=h, post=post, features="main", exclusions=exclusoes)
        partes, escolhas = [], {}
        for T in ORIGENS:
            floresta = models.rf_model(features.MAIN, h=h, winsor=w, seed=semente,
                                       n_estimators=ARVORES)
            mods = {"ingenuo": models.naive_model,
                    "credito": models.logit_model(["d2_credito"], winsor=w),
                    "principal": models.logit_model(features.MAIN, winsor=w), "rf": floresta}
            partes.append(evaluate.expanding_forecasts(p, mods, h=h, origins=[T]))
            escolhas[T] = floresta.last_selection_
        fc = pd.concat(partes).sort_values(["iso", "year"]).reset_index(drop=True)
        _refeitos[(cenario, semente)] = fc, escolhas
    return _refeitos[(cenario, semente)]


def pontual(res, cenario, semente, modelo, metrica, recorte="todas"):
    r = res[(res.cenario == cenario) & (res.semente == semente) & (res.recorte == recorte)
            & (res.bloco == 5) & (res.modelo == modelo) & (res.metrica == metrica)]
    assert len(r) == 1, (cenario, semente, modelo, metrica, recorte)
    return r.iloc[0]


# ---------------------------------------------------------------- previsoes e selecao

@pytest.mark.parametrize("cenario", list(CENARIOS))
def test_previsoes_gravadas_por_pais_e_ano(rodada, cenario):
    gravado = pd.read_csv(rodada["pasta"] / f"fase4_previsoes_{cenario}.csv")
    gravado = gravado.sort_values(["iso", "year"]).reset_index(drop=True)
    esperado, _ = refaz(cenario)
    assert list(zip(gravado.iso, gravado.year)) == list(zip(esperado.iso, esperado.year))
    for c in ["y", "p_ingenuo", "p_credito", "p_principal", "p_rf"]:
        np.testing.assert_allclose(gravado[c], esperado[c], atol=1e-8, err_msg=c)
    if cenario == "base":
        for s in SEMENTES:
            np.testing.assert_allclose(gravado[f"p_rf_semente{s}"], refaz("base", s)[0].p_rf,
                                       atol=1e-8, err_msg=f"semente {s}")


@pytest.mark.parametrize("cenario, semente", [(c, 0) for c in CENARIOS]
                         + [("base", s) for s in SEMENTES])
def test_selecao_e_metricas_de_cada_cenario_e_semente(rodada, cenario, semente):
    fc, escolhas = refaz(cenario, semente)
    sel = rodada["selecao"]
    sel = sel[(sel.cenario == cenario) & (sel.semente == semente)].set_index("origem")
    assert sorted(sel.index) == ORIGENS
    for T, e in escolhas.items():
        assert (sel.min_samples_leaf[T], sel.max_features[T]) == (
            e["params"]["min_samples_leaf"], e["params"]["max_features"])
        assert sel.n_pos_val[T] == e["n_pos_val"]
        for r in e["scores"].itertuples():
            coluna = f"brier_folha{r.min_samples_leaf}_var{r.max_features}"
            assert sel[coluna][T] == pytest.approx(r.brier, abs=1e-12), (T, coluna)
    y, p = fc.y.to_numpy(), fc.p_rf.to_numpy()
    s = rodada["evaluate"].scores(y, p)
    for metrica, valor in s.items():
        assert pontual(rodada["res"], cenario, semente, "rf", metrica).valor == pytest.approx(
            valor, abs=1e-9), metrica


def test_floresta_recebe_quatro_variaveis_h_winsor_e_semente_de_cada_cenario(rodada):
    n = len(ORIGENS)
    esperado = Counter({(2, False, 0): 3 * n, (3, False, 0): n, (2, True, 0): n,
                        **{(2, False, s): n for s in SEMENTES}})
    assert Counter(c[:3] for c in rodada["chamadas"]) == esperado
    main = tuple(mod("features").MAIN)
    assert {c[3] for c in rodada["chamadas"]} == {main}
    assert {c[4] for c in rodada["chamadas"]} == {500}  # D22


def test_finlandia_realinhada_entra_na_amostra(rodada):
    def fin(cenario):
        fc = pd.read_csv(rodada["pasta"] / f"fase4_previsoes_{cenario}.csv")
        return set(fc.year[fc.iso == "FIN"])

    assert not fin("base") & set(ORIGENS)
    assert fin("fin") & set(ORIGENS)


def test_recortes_usam_o_h_do_cenario(rodada):
    res = rodada["res"]
    for cenario, (h, _, _) in CENARIOS.items():
        fc, _ = refaz(cenario)
        obs = lambda recorte: pontual(res, cenario, 0, "rf", "brier", recorte).obs
        assert obs("todas") == len(fc)
        assert obs("sem_2007_08") == (~fc.year.between(2007 - h, 2007)).sum()
        assert obs("pre_2007") == (fc.year <= 2006 - h).sum()


# ---------------------------------------------------------------- pares (PARES de fase3)

def test_pares_do_random_forest_presentes_e_pareados(rodada):
    res = rodada["res"]
    for cenario in CENARIOS:
        for recorte in ["todas", "sem_2007_08", "pre_2007"]:
            for par in DIFS:
                a, b = par.split(" - ")
                for metrica in ["auroc", "pr_auc", "brier"]:
                    d = pontual(res, cenario, 0, par, metrica, recorte)
                    assert d.tipo == "diferenca"
                    assert d.valor == pytest.approx(
                        pontual(res, cenario, 0, a, metrica, recorte).valor
                        - pontual(res, cenario, 0, b, metrica, recorte).valor, abs=1e-12)
                    assert d.ic90_inf <= d.ic90_sup


# ---------------------------------------------------------------- verificacao de vazamento

def verifica(rodada, monkeypatch, fc=None, selecao=None, painel=None):
    fase4 = mod("fase4")
    acelera(monkeypatch)
    if painel is not None:
        monkeypatch.setattr(fase4, "build_panel", painel)
    return fase4.verificar_vazamento(rodada["df"].copy(),
                                     rodada["fc"].copy() if fc is None else fc,
                                     rodada["selecao"].copy() if selecao is None else selecao)


def test_verificacao_de_vazamento_aprova_o_pipeline_correto(rodada, monkeypatch):
    for vaz in (rodada["vaz"], verifica(rodada, monkeypatch)):
        assert vaz.origem.tolist() == [1996, 2005]
        assert vaz.ok.tolist() == ["sim", "sim"]


def test_verificacao_de_vazamento_reprova_previsao_diferente(rodada, monkeypatch):
    fc = rodada["fc"].assign(p_rf=rodada["fc"].p_rf + .01)
    assert verifica(rodada, monkeypatch, fc=fc).ok.tolist() == ["NAO", "NAO"]


def test_verificacao_de_vazamento_reprova_selecao_diferente(rodada, monkeypatch):
    sel = rodada["selecao"].copy()
    sel["brier_folha5_var1"] += .01
    assert verifica(rodada, monkeypatch, selecao=sel).ok.tolist() == ["NAO", "NAO"]


def test_verificacao_de_vazamento_reprova_variavel_que_usa_o_futuro(rodada, monkeypatch):
    original = mod("fase4").build_panel

    def vazado(df, *a, **k):
        p = original(df, *a, **k)
        # Defeito: soma o stir do ano seguinte (t+1) do mesmo pais.
        seguinte = df.set_index(["iso", "year"]).stir
        chaves = pd.MultiIndex.from_arrays([p.iso, p.year + 1])
        p["d2_credito"] = p.d2_credito + seguinte.reindex(chaves).fillna(0).to_numpy()
        return p

    vaz = verifica(rodada, monkeypatch, painel=vazado)
    assert vaz.ok.tolist() == ["NAO", "NAO"]


# ---------------------------------------------------------------- log e criterio

def br(v):
    return f"{v:.3f}".replace(".", ",")


def test_log_registra_cada_cenario_com_a_sua_semente(rodada):
    fase4 = mod("fase4")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(fase4, "SEMENTES", SEMENTES)
        texto = fase4.log(rodada["res"])
    texto = texto if isinstance(texto, str) else "\n".join(texto)
    linhas = [l for l in texto.splitlines() if "Random Forest;" in l]
    rodadas = [(c, 0) for c in CENARIOS] + [("base", s) for s in SEMENTES]
    assert len(linhas) == len(rodadas)
    rotulos = {c[0]: c[3] for c in fase4.CENARIOS}
    for cenario, semente in rodadas:
        linha = [l for l in linhas
                 if f"; {rotulos[cenario]};" in l and f"semente {semente} " in l]
        assert len(linha) == 1, (cenario, semente)
        campos = [c.strip() for c in linha[0].split("|")]
        for metrica in ["auroc", "brier"]:
            valor = pontual(rodada["res"], cenario, semente, "rf", metrica).valor
            inicio = br(valor) if metrica == "auroc" else f"{valor:.5f}".replace(".", ",")
            assert any(c.startswith(inicio) for c in campos), (cenario, semente, metrica, linha)


def resultados(auroc_rf, brier_rf, ic):
    linhas = []
    for modelo, auroc, brier in [("rf", auroc_rf, brier_rf), ("principal", .7, .05)]:
        for metrica, v in [("auroc", auroc), ("brier", brier), ("pr_auc", .2)]:
            linhas.append(("nivel", modelo, metrica, v, v - .01, v + .01))
    linhas += [("diferenca", "rf - principal", "auroc", auroc_rf - .7, *ic),
               ("diferenca", "rf - principal", "brier", brier_rf - .05, -.02, .02),
               ("diferenca", "rf - principal", "pr_auc", 0.0, -.1, .1)]
    r = pd.DataFrame(linhas, columns=["tipo", "modelo", "metrica", "valor", "ic90_inf", "ic90_sup"])
    return r.assign(cenario="base", amostra="principal", semente=0, recorte="todas", bloco=5,
                    obs=100, y1=10, crises=5, anos=40, descartes=0)


@pytest.mark.parametrize("auroc, brier, ic", [
    (.8, .04, (.02, .2)),    # atende
    (.8, .06, (.02, .2)),    # Brier pior
    (.6, .04, (-.2, -.02)),  # AUROC pior
    (.8, .04, (-.05, .2)),   # IC inclui zero
    (.6, .06, (-.2, -.02)),  # tudo pior
])
def test_texto_do_criterio_segue_os_numeros(auroc, brier, ic):
    cond = [auroc > .7, brier < .05, ic[0] > 0]
    crit = dict(auroc_maior=cond[0], brier_menor=cond[1], ic_acima_de_zero=cond[2],
                atendido=all(cond), ic_dif_auroc=ic)
    texto = mod("fase4").criterio(resultados(auroc, brier, ic), crit)
    texto = texto if isinstance(texto, str) else "\n".join(texto)
    linhas = texto.splitlines()
    for n, ok, nome in zip("123", cond, ["AUROC", "Brier", "IC de 90%"]):
        linha = [l for l in linhas if l.startswith(n + ".")]
        assert len(linha) == 1 and nome in linha[0]
        assert linha[0].rstrip(" .").endswith("**sim**" if ok else "**não**"), linha[0]
    final = [l for l in linhas if l.startswith("Critério")]
    assert len(final) == 1
    assert final[0].rstrip(" .").endswith("**atendido**" if all(cond) else "**não atendido**")
    # Na linha 1, o valor do Random Forest vem antes do valor do logit principal.
    um = [l for l in linhas if l.startswith("1.")][0]
    assert um.index(f"({auroc:.4f})".replace(".", ",")) < um.index("(0,7000)")
