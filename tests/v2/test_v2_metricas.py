"""Metricas, bootstrap, recortes, criterios e robustezes (SPEC_v2 secoes 6 e 7; D18, D19, D42-D44)."""

import numpy as np
import pandas as pd
import pytest

from ajuda_f3 import ev2, junta  # noqa: F401
from ajuda_v2 import crises, faixa, fv2, pais, painel  # noqa: F401


def linhas(*t, cols=("iso", "year", "y", "p")):
    return pd.DataFrame(list(t), columns=list(cols))


# ---------------------------------------------------------------- AUROC dentro do ano

def test_auroc_dentro_do_ano_a_mao(ev2):
    # 2000: pares (.9,.1)=1 e (.9,.9)=1/2. 2001: (.2,.3)=0, (.2,.1)=1, (.2,.05)=1.
    # Junta os pares: 3,5/5 = 0,7 (a media dos anos seria 0,708). 2002 e 2003 nao tem par.
    year = [2000] * 3 + [2001] * 4 + [2002] * 2 + [2003]
    y = [1, 0, 0, 1, 0, 0, 0, 0, 0, 1]
    p = [.9, .1, .9, .2, .3, .1, .05, .99, .98, .01]
    d = pd.DataFrame({"y": y, "p": p, "year": year}).sample(frac=1, random_state=1)
    assert ev2.within_year_auroc(d.y, d.p, d.year) == pytest.approx(0.7)
    assert ev2.within_year_auroc(np.array(y), np.array(p), np.array(year)) == pytest.approx(0.7)


def test_auroc_dentro_do_ano_sem_par_e_ausente(ev2):
    assert np.isnan(ev2.within_year_auroc([1, 1, 0, 0], [.9, .8, .1, .2], [2000, 2000, 2001, 2001]))


# ---------------------------------------------------------------- bootstrap

def por_ano(anos, paises=("A", "B")):
    """Dois paises por ano: o primeiro com y=1, o segundo com y=0."""
    return linhas(*[(i, a, float(i == paises[0]), .5) for a in anos for i in paises])


def coleta(ev2, funcao, fc, **kw):
    vistas = []

    def stat(d):
        vistas.append(d.copy())
        return float(len(vistas))

    rep, descartes = funcao(fc, stat, **kw)
    assert len(rep) == kw["reps"]
    return [vistas[int(i) - 1] for i in rep], descartes


def anos_sorteados(d):
    """Um ano por copia; cada copia e um ano inteiro, sem paises repetidos."""
    for _, g in d.groupby("copia_ano"):
        assert g.year.nunique() == 1
        assert sorted(g.iso) == ["A", "B"]
    return tuple(sorted(d.groupby("copia_ano").year.first()))


def test_blocos_moveis_com_todos_os_paises_do_ano(ev2):
    reps, descartes = coleta(ev2, ev2.block_bootstrap, por_ano([2000, 2001, 2002]),
                             block=2, reps=200, seed=1)
    # Inicios 0 ou 1, dois blocos, cortados em 3 anos.
    assert {anos_sorteados(d) for d in reps} == {
        (2000, 2000, 2001), (2000, 2001, 2001), (2000, 2001, 2002), (2001, 2001, 2002)}
    assert descartes == 0


def test_blocos_na_sequencia_dos_anos_restantes(ev2):
    reps, _ = coleta(ev2, ev2.block_bootstrap, por_ano([1988, 1989, 1998, 1999]),
                     block=2, reps=300, seed=2)
    blocos = [(1988, 1989), (1989, 1998), (1998, 1999)]
    assert {anos_sorteados(d) for d in reps} == {tuple(sorted(a + b)) for a in blocos for b in blocos}


def test_copias_do_mesmo_ano_nao_formam_pares_entre_si(ev2):
    # AUROC do ano: 2000 = 1; 2001 = 0; 2002 = 0. Com 3 copias, a media so pode ser k/3.
    fc = linhas(("A", 2000, 1, .9), ("B", 2000, 0, .1), ("A", 2001, 1, .1), ("B", 2001, 0, .9),
                ("A", 2002, 1, .1), ("B", 2002, 0, .9))
    rep, _ = ev2.block_bootstrap(
        fc, lambda d: ev2.within_year_auroc(d.y, d.p, d.copia_ano), block=1, reps=200, seed=3)
    np.testing.assert_allclose(np.unique(rep.round(9)), [0, 1 / 3, 2 / 3, 1], atol=1e-8)


def test_descarta_replica_sem_classes_ou_sem_par(ev2):
    # 2000 so positivos, 2001 so negativos: so 2002 tem par.
    fc = linhas(("A", 2000, 1, .5), ("B", 2000, 1, .5), ("A", 2001, 0, .5), ("B", 2001, 0, .5),
                ("A", 2002, 1, .5), ("B", 2002, 0, .5))
    reps, descartes = coleta(ev2, ev2.block_bootstrap, fc, block=1, reps=200, seed=4)
    assert all((d.year == 2002).any() for d in reps)
    assert descartes > 0


def test_bootstrap_reprodutivel_e_padroes(ev2):
    fc = por_ano(range(2000, 2008))
    fc["p"] = np.linspace(0, 1, len(fc))
    stat = lambda d: float(d.p.mean())  # noqa: E731
    for f in (ev2.block_bootstrap, ev2.country_bootstrap):
        a, _ = f(fc, stat, reps=50, seed=5)
        np.testing.assert_array_equal(a, f(fc, stat, reps=50, seed=5)[0])
    assert not np.array_equal(ev2.block_bootstrap(fc, stat, reps=50, seed=5)[0],
                              ev2.block_bootstrap(fc, stat, reps=50, seed=6)[0])
    a, _ = ev2.block_bootstrap(fc, stat)
    assert len(a) == 2000
    np.testing.assert_array_equal(a, ev2.block_bootstrap(fc, stat, block=5, reps=2000, seed=20261224)[0])


def test_bootstrap_por_pais_sorteia_paises_inteiros(ev2):
    anos = [2000, 2001, 2002]
    fc = linhas(*[(i, a, float(j == a % 2), .5) for j, i in enumerate(["A", "B", "C", "D"])
                  for a in anos])
    reps, _ = coleta(ev2, ev2.country_bootstrap, fc, reps=100, seed=7)
    repetiu = False
    for d in reps:
        assert len(d) == len(fc)
        assert (d.copia_ano == d.year).all()
        n = d.iso.value_counts()
        assert (n % len(anos) == 0).all()
        assert (d.groupby(["iso", "year"]).size().groupby("iso").nunique() == 1).all()
        repetiu |= n.max() > len(anos)
    assert repetiu


def test_bootstrap_por_pais_descarta_sem_par(ev2):
    # So X (y=1) e Z (y=0) formam par; Y (y=0) esta em outro ano.
    fc = linhas(("X", 2000, 1, .5), ("Y", 2001, 0, .5), ("Z", 2000, 0, .5))
    reps, descartes = coleta(ev2, ev2.country_bootstrap, fc, reps=100, seed=8)
    assert all({"X", "Z"} <= set(d.iso) for d in reps)
    assert descartes > 0


# ---------------------------------------------------------------- alertas e recortes

def test_tabela_de_alertas_a_mao(ev2):
    fc = linhas(("A", 2000, 0, .25), ("A", 2001, 1, .05), ("A", 2002, 1, .10), ("A", 2003, 0, .50),
                ("A", 2004, 0, .01), ("B", 2000, 1, .05), ("B", 2001, 1, .05), ("B", 2002, 0, .90),
                ("C", 2000, 0, .30))
    onsets = {"A": [1990, 2003, 2010], "B": [2002], "Z": [2001]}
    chaves = ["alertas", "acertos", "falsos", "crises", "captadas", "perdidas"]
    # Corte .10: alertas A2000, A2002 (= corte), A2003, B2002, C2000. So A2002 acerta.
    # Crises com linha em t-1 ou t-2: A2003 (captada em 2002) e B2002 (perdida).
    r = ev2.alert_table(fc, "p", 0.10, onsets)
    assert [r[k] for k in chaves] == [5, 1, 4, 2, 1, 1]
    r = ev2.alert_table(fc, "p", 0.20, onsets)
    assert [r[k] for k in chaves] == [4, 0, 4, 2, 0, 2]


def test_alerta_com_h3_capta_tres_anos_antes(ev2):
    onsets = {"A": [2003]}
    fc = linhas(("A", 2000, 1, .5), ("A", 2001, 1, .0), ("A", 2002, 1, .0))
    assert ev2.alert_table(fc, "p", 0.1, onsets, h=3)["captadas"] == 1
    r = ev2.alert_table(fc.assign(y=[0, 1, 1]), "p", 0.1, onsets)
    assert (r["crises"], r["captadas"], r["perdidas"]) == (1, 0, 1)


@pytest.mark.parametrize("funcao, h, fora", [
    ("drop_asia", 2, faixa(1995, 1997)), ("drop_asia", 3, faixa(1994, 1997)),
    ("drop_gfc", 2, faixa(2005, 2007)), ("drop_gfc", 3, faixa(2004, 2007)),
    ("pre_gfc", 2, faixa(2005, 2012)), ("pre_gfc", 3, faixa(2004, 2012)),
])
def test_recortes(ev2, funcao, h, fora):
    fc = por_ano(faixa(1990, 2012))
    r = getattr(ev2, funcao)(fc, h=h)
    assert sorted(r.year.unique()) == [a for a in faixa(1990, 2012) if a not in fora]
    assert len(r) == 2 * r.year.nunique()


# ---------------------------------------------------------------- regra do melhor e criterios

def previsoes(n, colunas):
    """n anos com um positivo e um negativo. `colunas`: nome -> f(indice do ano) = (p_pos, p_neg)."""
    d = {"iso": ["P", "N"] * n, "year": np.repeat(np.arange(n) + 1960, 2), "y": [1.0, 0.0] * n}
    for nome, f in colunas.items():
        d[nome] = [v for i in range(n) for v in f(i)]
    return pd.DataFrame(d)


def meio(i):
    return .5, .5                                  # Brier .25 em todo ano


def bom(e):
    return lambda i: (1 - e, e)                    # Brier e^2 em todo ano


def um_ano_decisivo(i):
    """Melhor que `meio` na media, mas so por causa do ano 0: o IC inclui zero."""
    return (.9, .1) if i == 0 else (.499, .501)


@pytest.mark.parametrize("b, c, esperado", [
    (bom(.1), meio, "B"), (meio, bom(.1), "C"), (bom(.1), bom(.2), "B"), (bom(.2), bom(.1), "C"),
    (meio, meio, "A"), (bom(.8), bom(.8), "A"), (um_ano_decisivo, meio, "A"),
])
def test_escolha_do_melhor(ev2, b, c, esperado):
    fc = previsoes(10, {"p_ingenuo": meio, "p_A": meio, "p_B": b, "p_C": c})
    assert ev2.choose_best(fc, block=1, reps=300, seed=1) == esperado


def limiar(ruins_para_zerar, n=40):
    """20 anos em que o modelo ganha de `meio` e 20 em que perde. A diferenca media de Brier de
    uma replica (bloco 1) e positiva se os anos ruins sorteados, Bin(40; 0,5), passam do limiar."""
    a = .1 * ruins_para_zerar / n                  # ganho no ano bom
    b = .1 - a                                     # perda no ano ruim

    def f(i):
        e = np.sqrt(.25 + (b if i % 2 else -a))
        return 1 - e, e

    return f


KW = dict(block=1, reps=2000, seed=20261224)


def test_emergentes_usam_ic95_e_probabilidades_ic90(ev2):
    # P(anos ruins >= 26) = 4,0%: o IC de 90% fica abaixo de zero e o de 95% nao.
    f = limiar(25.5)
    r = ev2.success_criteria(previsoes(40, {"p_ingenuo": meio, "p_A": meio, "p_B": f, "p_C": meio}), **KW)
    assert r["melhor"] == "A" and not r["emergentes_ajuda"]
    assert r["ic_B_A"][0] < 0 < r["ic_B_A"][1]
    # A mesma diferenca, agora entre o melhor (A) e o ingenuo, com IC de 90%: passa.
    r = ev2.success_criteria(previsoes(40, {"p_ingenuo": meio, "p_A": f, "p_B": f, "p_C": f}), **KW)
    assert r["probabilidades_uteis"]
    assert r["ic_melhor_ingenuo"][1] < 0


def test_probabilidades_nao_uteis_quando_o_ic90_inclui_zero(ev2):
    f = limiar(23.5)                               # P(anos ruins >= 24) = 13%
    r = ev2.success_criteria(previsoes(40, {"p_ingenuo": meio, "p_A": f, "p_B": f, "p_C": f}), **KW)
    assert not r["probabilidades_uteis"]
    assert r["ic_melhor_ingenuo"][0] < 0 < r["ic_melhor_ingenuo"][1]


def test_probabilidades_julgam_o_melhor_modelo(ev2):
    fc = previsoes(10, {"p_ingenuo": meio, "p_A": meio, "p_B": bom(.1), "p_C": meio})
    r = ev2.success_criteria(fc, block=1, reps=300, seed=1)
    assert (r["melhor"], r["emergentes_ajuda"], r["probabilidades_uteis"]) == ("B", True, True)
    np.testing.assert_allclose(r["ic_B_A"], [-.24, -.24])      # B menos A
    np.testing.assert_allclose(r["ic_C_A"], [0, 0], atol=1e-12)
    np.testing.assert_allclose(r["ic_melhor_ingenuo"], [-.24, -.24])
    assert not r["transfere"]                      # A constante: AUROC 0,5, que nao e "acima"
    np.testing.assert_allclose(r["ic_transfere"], [.5, .5])


@pytest.mark.parametrize("bons, transfere", [(26, True), (24, False)])
def test_transfere_usa_o_limite_inferior_do_ic90(ev2, bons, transfere):
    # AUROC da replica = fracao de anos bons sorteados. P(<= 20 de 40) = 3,6% com 26 e 13% com 24.
    def a(i):
        return (.9, .1) if i < bons else (.1, .9)

    fc = previsoes(40, {"p_ingenuo": meio, "p_A": a, "p_B": meio, "p_C": meio})
    r = ev2.success_criteria(fc, **KW)
    assert bool(r["transfere"]) == transfere
    assert (r["ic_transfere"][0] > .5) == transfere


def test_separar_anos_sem_separar_paises_nao_transfere(ev2):
    # 2000-2002: os dois com y=1; 2003-2004: um de cada, mesma previsao; 2005-2009: y=0.
    rotulos = {a: (1, 1) if a <= 2002 else (1, 0) if a <= 2004 else (0, 0) for a in faixa(2000, 2009)}
    fc = linhas(*[(i, a, y, .9 if a <= 2004 else .1, .5, .5, .5)
                  for a, ys in rotulos.items() for i, y in zip("PQ", ys)],
                cols=("iso", "year", "y", "p_A", "p_B", "p_C", "p_ingenuo"))
    assert not ev2.success_criteria(fc, block=1, reps=200, seed=1)["transfere"]


def test_criterios_reprodutiveis(ev2):
    fc = previsoes(40, {"p_ingenuo": meio, "p_A": limiar(23.5), "p_B": limiar(25.5), "p_C": meio})
    a = ev2.success_criteria(fc, reps=200, seed=3)
    b = ev2.success_criteria(fc, reps=200, seed=3)
    for k in ("ic_transfere", "ic_B_A", "ic_C_A", "ic_melhor_ingenuo"):
        np.testing.assert_array_equal(a[k], b[k])


# ---------------------------------------------------------------- lista fechada de robustezes

# Formato: nome -> opcoes que mudam em relacao ao caso base.
#   excl: opcoes de features.exclusoes; emergentes/avancadas: argumentos de painel_emergentes e
#   painel_avancadas; previsao: argumentos de expanding_forecasts; bootstrap: "pais".
ESPERADAS = {
    "r_lim_como_crise": {"emergentes": {"borderline_as_crisis": True}},
    "r_inflacao_25": {"emergentes": {"max_inflation": 0.25}},
    "r_sem_siria": {"excl": {"sem_siria": True}},
    "r_mantem_zimbabue": {"excl": {"manter_zimbabue": True}},
    "r_sem_quebras": {"excl": {"sem_quebras": True}},
    "r_sem_nicaragua": {"excl": {"sem_nicaragua": True}},
    "r_sem_alta_renda": {"emergentes": {"sem_alta_renda": True}},
    "r_h3": {"emergentes": {"h": 3}, "avancadas": {"h": 3}, "previsao": {"h": 3}},
    "r_pos2": {"emergentes": {"post": 2}, "avancadas": {"post": 2}},
    "r_winsor": {"previsao": {"winsor": True}},
    "r_bootstrap_pais": {"bootstrap": "pais"},
}


def test_lista_fechada_de_robustezes(ev2):
    obtido = {nome: {k: dict(v) if isinstance(v, dict) else v for k, v in cfg.items() if v}
              for nome, cfg in ev2.ROBUSTEZES.items()}
    origens = obtido.get("r_h3", {}).get("previsao", {}).pop("origins", None)
    assert origens is not None and list(origens) == faixa(1988, 2022)   # D43
    assert obtido == ESPERADAS


def test_sem_alta_renda_sai_do_treino_e_da_avaliacao(ev2, fv2):
    anos = faixa(1975, 1995)
    df = painel(*[pais(iso, anos, classe=c, credito=[20.0 + (a % (k + 3)) for a in anos])
                  for k, (iso, c) in enumerate([("AAA", "UM"), ("BBB", "LM"), ("HHH", "H")])])
    dados = {"load": fv2.carregar_load_v2(), "emergentes": df, "jst": [],
             "crises": crises(("AAA", 1982), ("BBB", 1984), ("HHH", 1980))}
    cfg = ev2.ROBUSTEZES["r_sem_alta_renda"]
    em = fv2.painel_emergentes(dados, **cfg["emergentes"])
    assert set(em.iso) == {"AAA", "BBB"}
    av = fv2.painel_emergentes({**dados, "crises": crises(("AAA", 1981))})
    fc = ev2.expanding_forecasts(em, av, origins=[1992])
    assert set(fc.iso) == {"AAA", "BBB"}
    assert (fc.n_train_em == (em.year <= 1990).sum()).all()
