"""Termometro (SPEC_v2 secao 8; D45 e Q24). Somente dados ficticios; valores a mao ou por Newton proprio.

src/v2/termometro.py e carregado por caminho, com o nome `termometro_v2`.
"""

import importlib.util
import sys

import numpy as np
import pandas as pd
import pytest

from ajuda_f3 import aleatorio, celula, junta, logistica, newton
from ajuda_v2 import N, RAIZ, faixa

CAMINHO = RAIZ / "src" / "v2" / "termometro.py"


@pytest.fixture
def tm():
    nome = "termometro_v2"
    if nome not in sys.modules:
        if not CAMINHO.exists():
            raise ModuleNotFoundError(f"modulo ainda inexistente: {CAMINHO}", name=nome)
        spec = importlib.util.spec_from_file_location(nome, CAMINHO)
        modulo = importlib.util.module_from_spec(spec)
        sys.modules[nome] = modulo
        try:
            spec.loader.exec_module(modulo)
        except BaseException:
            del sys.modules[nome]
            raise
    return sys.modules[nome]


def valores(df, coluna):
    """{(iso, ano): valor} so dos presentes: ausente pode ser linha que falta ou NaN."""
    d = df.dropna(subset=[coluna])
    assert not d.duplicated(["iso", "year"]).any()
    return {(i, int(a)): float(v) for i, a, v in zip(d.iso, d.year, d[coluna])}


def confere(obtido, esperado):
    assert set(obtido) == set(esperado)
    for k, v in esperado.items():
        assert obtido[k] == pytest.approx(v, abs=1e-12), k


def serie(iso, anos, vals, coluna="d2"):
    return pd.DataFrame({"iso": iso, "year": list(anos), coluna: list(vals)})


# ---------------------------------------------------------------- series

def test_serie_usa_so_o_4o_trimestre_e_vira_fracao(tm):
    bis = pd.DataFrame(
        [("AAA", "2023-Q4", 50.0), ("AAA", "2023-Q1", 999.0), ("AAA", "2024-Q3", 70.0),
         ("AAA", "2025-Q4", 0.5), ("BBB", "2024-Q4", 120.0), ("AAA", "2022-Q4", N),
         ("BBB", "2025-Q2", 130.0)],
        columns=["iso", "periodo", "valor"])
    s = tm.serie_q4(bis)
    assert {"iso", "year", "credito"} <= set(s.columns)
    # 2024 de AAA so tem o 3o trimestre: fica ausente. 0,5% nao e 50%.
    confere(valores(s, "credito"), {("AAA", 2023): .50, ("AAA", 2025): .005, ("BBB", 2024): 1.20})


def test_variacao_em_dois_anos_de_calendario(tm):
    s = pd.concat([serie("AAA", [2019, 2020, 2022, 2023, 2024], [.30, .35, .50, .45, .70], "credito"),
                   serie("BBB", [2021, 2022, 2023], [1.0, 1.1, 1.3], "credito")])
    s = s.sample(frac=1, random_state=1)
    d = tm.variacao2(s)
    assert {"iso", "year", "d2"} <= set(d.columns)
    # Falta 2021 em AAA: 2022 = .50 - .35; 2023 nao tem; 2024 = .70 - .50.
    confere(valores(d, "d2"), {("AAA", 2022): .15, ("AAA", 2024): .20, ("BBB", 2023): .30})


def test_do_bis_a_variacao_em_fracao(tm):
    bis = pd.DataFrame({"iso": "AAA", "periodo": ["2023-Q4", "2025-Q4"], "valor": [90.0, 100.0]})
    confere(valores(tm.variacao2(tm.serie_q4(bis)), "d2"), {("AAA", 2025): .10})


# ---------------------------------------------------------------- compatibilidade e portao

def linha(tabela, iso):
    r = tabela[tabela.iso == iso]
    assert len(r) == 1, iso
    return r.iloc[0]


def test_correlacao_por_pais_nos_anos_comuns(tm):
    anos = faixa(2000, 2009)
    bis = pd.concat([
        serie("AAA", anos + [2010, 2011], list(range(10)) + [500, N]),
        serie("BBB", anos, list(range(10))),
        serie("CCC", anos, list(range(10))),
        serie("ZZZ", anos, list(range(10)))])
    outra = pd.concat([
        serie("AAA", [1999] + anos + [2011], [-800] + [2 * k + 3 for k in range(10)] + [900]),
        serie("BBB", anos, [-k for k in range(10)]),
        serie("CCC", anos[:9], list(range(9))),
        serie("ZZZ", anos, list(range(10)))])
    t = tm.compatibilidade(bis, outra, ["AAA", "BBB", "CCC", "DDD"])
    assert {"iso", "n", "primeiro", "ultimo", "corr", "na_mediana"} <= set(t.columns)
    assert sorted(t.iso) == ["AAA", "BBB", "CCC", "DDD"]
    for iso, n, corr, entra in [("AAA", 10, 1.0, True), ("BBB", 10, -1.0, True), ("CCC", 9, 1.0, False)]:
        r = linha(t, iso)
        assert (r.n, bool(r.na_mediana)) == (n, entra), iso
        assert r["corr"] == pytest.approx(corr), iso
    assert (linha(t, "AAA").primeiro, linha(t, "AAA").ultimo) == (2000, 2009)
    assert linha(t, "CCC").ultimo == 2008
    d = linha(t, "DDD")
    assert d.n == 0 and not d.na_mediana


def test_correlacao_de_pearson_a_mao_e_min_anos(tm):
    # desvios (-1,5 -0,5 0,5 1,5) e (-1,5 0,5 -0,5 1,5): soma dos produtos 4, somas dos quadrados 5.
    anos = faixa(2000, 2003)
    bis, outra = serie("AAA", anos, [1, 2, 3, 4]), serie("AAA", anos, [1, 3, 2, 4])
    r = linha(tm.compatibilidade(bis, outra, ["AAA"], min_anos=4), "AAA")
    assert r["corr"] == pytest.approx(0.8) and r.na_mediana
    assert not linha(tm.compatibilidade(bis, outra, ["AAA"], min_anos=5), "AAA").na_mediana


def tabela(corrs, entra=None):
    n = len(corrs)
    return pd.DataFrame({"iso": [f"P{i}" for i in range(n)], "n": 20, "primeiro": 2000, "ultimo": 2019,
                         "corr": corrs, "na_mediana": entra or [True] * n})


@pytest.mark.parametrize("corrs, entra, mediana, passa", [
    ([0.1, 0.8, 0.9], None, 0.8, True),                              # exatamente no limite
    ([0.1, 0.7999, 0.9], None, 0.7999, False),
    ([0.95, 0.96, 0.2, 0.3, 0.4], None, 0.4, False),                 # mediana, e nao media
    ([0.5, 0.99, 0.99], [True, False, False], 0.5, False),           # fora da mediana nao conta
    ([0.9, -1.0, -1.0], [True, False, False], 0.9, True),
    ([0.7, 0.9, 0.95, 0.1], None, 0.8, True),                        # par: media dos dois centrais
])
def test_decisao_pela_mediana(tm, corrs, entra, mediana, passa):
    m, ok = tm.decide(tabela(corrs, entra))
    assert m == pytest.approx(mediana)
    assert bool(ok) is passa


def test_decisao_sem_pais_valido_e_limite_proprio(tm):
    m, ok = tm.decide(tabela([0.99, 0.99], [False, False]))
    assert np.isnan(m) and not ok
    assert not tm.decide(tabela([0.85]), limite=0.9)[1]


def test_portao_tira_a_probabilidade_e_mantem_a_variacao(tm):
    df = pd.DataFrame({"iso": ["USA", "BRA", "ARG"], "grupo": ["avancada", "emergente", "fora"],
                       "d2_credito": [.01, .05, -.02], "p": [.04, .06, N]})
    antes = df.copy()
    for aprovados, p in [(["avancada"], [.04, N, N]), (["emergente"], [N, .06, N]),
                         (["avancada", "emergente"], [.04, .06, N]), ([], [N, N, N])]:
        r = tm.aplicar_portao(df, aprovados)
        r = r.set_index("iso").loc[df.iso]
        np.testing.assert_allclose(r.p, p, equal_nan=True, err_msg=str(aprovados))
        np.testing.assert_allclose(r.d2_credito, df.d2_credito)
    pd.testing.assert_frame_equal(df, antes)


# ---------------------------------------------------------------- posicao

def test_posicao_na_propria_historia(tm):
    d = pd.concat([serie("AAA", [2001, 2002, 2003, 2005, 2006, 2007], [.10, N, .30, .20, .20, .90]),
                   serie("BBB", faixa(2001, 2006), [-1.0] * 6)]).sample(frac=1, random_state=2)
    # Ate 2006: .10 .30 .20 .20 (2002 ausente, 2007 e futuro). <= .20: tres de quatro.
    pct, n = tm.posicao(d, "AAA", 2006)
    assert (pct, n) == (pytest.approx(75.0), 4)
    assert tm.posicao(d, "AAA", 2007) == (pytest.approx(100.0), 5)
    assert tm.posicao(d, "AAA", 2001) == (pytest.approx(100.0), 1)


# ---------------------------------------------------------------- elegibilidade

def dados(grupo="emergente", crises=(), **defl):
    deflator = {2023: 5.0, 2024: 5.0, 2025: 5.0}
    deflator.update({int(k[1:]): v for k, v in defl.items()})
    return {"grupo": grupo, "deflator": {a: v for a, v in deflator.items() if v != "sem"},
            "crises": list(crises)}


@pytest.mark.parametrize("d, ok", [
    (dados(), True),
    (dados(a2025=40.0, a2023=40.0), True),                       # no limite fica
    (dados(a2025=40.001), False),
    (dados(a2024=80.0), False),
    (dados(a2023=80.0), False),
    (dados(a2022=80.0), True),                                   # antes de t-2
    (dados(a2025=-60.0), True),
    (dados(a2024="sem"), False),
    (dados(a2024=N), False),
    (dados(crises=[2021]), False),                               # t-4
    (dados(crises=[2025]), False),
    (dados(crises=[2020]), True),                                # t-5
    (dados(crises=[1994, 2023]), False),
    (dados("avancada", a2024=80.0, a2025="sem"), True),          # sem filtro de inflacao
    (dados("avancada", crises=[2021]), False),
    (dados("avancada", crises=[2008]), True),
    (dados("fora"), False),
])
def test_elegivel(tm, d, ok):
    r, motivo = tm.elegivel(d)
    assert bool(r) is ok, motivo
    assert isinstance(motivo, str)
    if not ok:
        assert motivo


def test_elegivel_segue_t(tm):
    d = dados(crises=[2020], a2022=5.0)
    assert not tm.elegivel(d, t=2024)[0]
    assert tm.elegivel(d, t=2025)[0]


# ---------------------------------------------------------------- previsao

def atual(*linhas):
    return pd.DataFrame(list(linhas), columns=["iso", "grupo", "d2_credito"])


def por_iso(r):
    assert {"iso", "grupo", "p", "modelo", "fora_do_intervalo"} <= set(r.columns)
    assert not r.iso.duplicated().any()
    return r.set_index("iso")


def test_previsao_com_solucao_fechada(tm):
    av = junta(celula("A", 2000, 0.0, 5, 1), celula("B", 2001, 0.1, 2, 1))      # chances 1/4 e 1
    em = junta(celula("E", 2000, 0.0, 9, 1), celula("F", 2001, 0.1, 3, 1))      # chances 1/8 e 1/2
    r = por_iso(tm.prever(av, em, atual(("USA", "avancada", 0.0), ("GBR", "avancada", 0.1),
                                        ("BRA", "emergente", 0.0), ("MEX", "emergente", 0.1))))
    np.testing.assert_allclose(r.loc[["USA", "GBR", "BRA", "MEX"], "p"], [1 / 5, 1 / 2, 1 / 9, 1 / 3],
                               atol=1e-5)
    assert r.loc[["USA", "GBR", "BRA", "MEX"], "modelo"].tolist() == ["A", "A", "C", "C"]
    assert not r.fora_do_intervalo.astype(bool).any()                            # extremos incluidos


def test_A_so_nas_avancadas_C_nos_dois_com_todos_os_rotulos(tm):
    av = aleatorio("A", faixa(1960, 2018), 6, 0.05, a=-2.0, b=25.0, semente=21)
    em = aleatorio("E", faixa(1975, 2023), 5, 0.3, a=-3.0, b=1.0, semente=22)
    a_av, a_em = av.copy(), em.copy()
    alvo = atual(("USA", "avancada", 0.03), ("BRA", "emergente", 0.03))
    r = por_iso(tm.prever(av, em, alvo))
    a = newton(np.column_stack([np.ones(len(av)), av.d2_credito]), av.y.to_numpy())
    x = np.column_stack([np.ones(len(av) + len(em)), np.r_[av.d2_credito, em.d2_credito],
                         np.r_[np.zeros(len(av)), np.ones(len(em))]])
    c = newton(x, np.r_[av.y, em.y])
    assert r.p["USA"] == pytest.approx(float(logistica(a[0] + a[1] * 0.03)), abs=1e-5)
    assert r.p["BRA"] == pytest.approx(float(logistica(c[0] + c[2] + c[1] * 0.03)), abs=1e-5)
    pd.testing.assert_frame_equal(av, a_av)
    pd.testing.assert_frame_equal(em, a_em)


def test_fora_do_intervalo_e_o_do_treino_de_cada_modelo(tm):
    av = junta(celula("A", 2000, -0.05, 6, 1), celula("B", 2001, 0.05, 6, 3))
    em = junta(celula("E", 2000, -0.5, 6, 1), celula("F", 2001, 0.5, 6, 3))
    r = por_iso(tm.prever(av, em, atual(
        ("AU1", "avancada", 0.3), ("AU2", "avancada", -0.06), ("AU3", "avancada", -0.05),
        ("EM1", "emergente", 0.3), ("EM2", "emergente", 0.51), ("EM3", "emergente", -0.5))))
    esperado = {"AU1": True, "AU2": True, "AU3": False, "EM1": False, "EM2": True, "EM3": False}
    assert {i: bool(r.fora_do_intervalo[i]) for i in esperado} == esperado


def test_variacao_ausente_nao_gera_probabilidade(tm):
    av = junta(celula("A", 2000, 0.0, 5, 1), celula("B", 2001, 0.1, 2, 1))
    r = por_iso(tm.prever(av, av.copy(), atual(("USA", "avancada", N), ("GBR", "avancada", 0.1))))
    assert np.isnan(r.p["USA"]) and np.isfinite(r.p["GBR"])


# ---------------------------------------------------------------- registro

def previsao():
    return pd.DataFrame({"iso": ["USA", "BRA", "ARG"], "p": [1 / 3, 0.1 + 0.2, N],
                         "d2_credito": [-0.012345678901234, 0.05, 0.2], "modelo": ["A", "C", "C"],
                         "fora_do_intervalo": [False, True, False]})


def test_registro_grava_e_repetir_nao_muda_nada(tm, tmp_path):
    arq = tmp_path / "previsao.csv"
    tm.registrar(previsao(), arq)
    lido = pd.read_csv(arq)
    assert lido.iso.tolist() == ["USA", "BRA", "ARG"]
    np.testing.assert_allclose(lido.p, previsao().p, atol=1e-9, equal_nan=True)
    antes, mtime = arq.read_bytes(), arq.stat().st_mtime_ns
    tm.registrar(previsao(), arq)
    assert arq.read_bytes() == antes and arq.stat().st_mtime_ns == mtime


def muda(coluna, v):
    d = previsao()
    d.loc[1, coluna] = v
    return d


@pytest.mark.parametrize("novo", [
    muda("p", 0.301), muda("p", N), muda("iso", "MEX"), muda("modelo", "A"), previsao().iloc[:2],
    pd.concat([previsao(), previsao().iloc[[0]]]), previsao().drop(columns="d2_credito"),
    previsao().assign(extra=1),
], ids=["valor", "virou_ausente", "pais", "modelo", "linha_a_menos", "linha_a_mais",
        "coluna_a_menos", "coluna_a_mais"])
def test_registro_diferente_da_erro_e_preserva_o_original(tm, tmp_path, novo):
    arq = tmp_path / "previsao.csv"
    tm.registrar(previsao(), arq)
    antes = arq.read_bytes()
    with pytest.raises(Exception):
        tm.registrar(novo, arq)
    assert arq.read_bytes() == antes
    assert [p.name for p in tmp_path.iterdir()] == ["previsao.csv"]
