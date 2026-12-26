"""Termometro de ponta a ponta: montar, tabela_previsao, coeficientes, registro e main
(SPEC_v2 secao 8; D45, Q24, D28). Paineis e series ficticios: nenhum arquivo real e lido.

Os dados ficticios tem 18 paises avancados e 21 emergentes, como exige a Q24, mais a China,
fora da populacao. Credito em % do PIB; a variacao em dois anos e sorteada.

Emergentes: a amostra vai de t = 1982 a 2000 (depois o deflator passa de 40% ate 2022). Nesses anos a
variacao e pequena e a do Banco Mundial tem o sinal trocado; fora deles e grande e igual a do BIS.
Correlacao no periodo comum: perto de 1. So nas observacoes da amostra: -1. So a primeira decide.
"""

import importlib.util
import json
import types

import numpy as np
import pandas as pd
import pytest

from ajuda_v2 import N, RAIZ, faixa

AV = ["AUS", "BEL", "CAN", "CHE", "DEU", "DNK", "ESP", "FIN", "FRA", "GBR", "IRL", "ITA", "JPN", "NLD",
      "NOR", "PRT", "SWE", "USA"]
EM = ["ARG", "AUT", "BRA", "CHL", "COL", "CZE", "GRC", "HKG", "HUN", "ISR", "KOR", "MEX", "MYS", "NZL",
      "POL", "RUS", "SAU", "SGP", "THA", "TUR", "ZAF"]
TODOS = AV + EM + ["CHN"]
ANOS = faixa(1970, 2025)
CURTOS = EM[:11]                                  # so 9 anos em comum no cenario `curtos`

# (iso, ano, limitrofe) de Laeven e Valencia ficticio
CRISES = [("BRA", 1990, 0), ("CHL", 1990, 0), ("COL", 1995, 0), ("MEX", 1995, 0), ("ZAF", 1992, 0),
          ("ISR", 2021, 0), ("THA", 2022, 1), ("TUR", 2020, 1),
          ("SWE", 2021, 0), ("ESP", 2025, 0), ("NOR", 2023, 1), ("DNK", 2020, 0)]
SEM_P_POR_CRISE = ["ISR", "THA", "SWE", "ESP", "NOR"]
CRISES_JST = {"USA": 1995, "GBR": 1991, "FRA": 1994, "JPN": 1997, "CAN": 1983, "NLD": 2008}


def carregar():
    spec = importlib.util.spec_from_file_location("termometro_v2_montagem", RAIZ / "src" / "v2" / "termometro.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def nivel(d2):
    """Serie de credito (% do PIB) cujas variacoes em dois anos sao `d2`."""
    c = {a: 100.0 for a in ANOS[:2]}
    for a in ANOS[2:]:
        c[a] = c[a - 2] + d2[a]
    return c


def variacoes(semente):
    """Para cada pais: variacao do credito bancario do BIS, da outra fonte e do credito total."""
    rng = np.random.default_rng(semente)
    saida = {}
    for iso in TODOS:
        amostra = {a: iso in EM and a <= 2000 for a in ANOS}
        bis = {a: float(rng.normal(0, .5 if amostra[a] else 12)) for a in ANOS}
        outra = {a: -v if amostra[a] else v for a, v in bis.items()}
        total = {a: float(rng.normal(0, 12)) for a in ANOS}
        saida[iso] = (bis, outra, total)
    return saida


def fabrica(tmp, reprovados=(), curtos=False, bis_2025=0.0):
    """`dados` ficticios no formato de features.carregar_dados. `reprovados`: grupos em que a outra
    fonte anda ao contrario do BIS. `curtos`: CURTOS tem 9 anos em comum, e ao contrario."""
    d = variacoes(3)
    bis_linhas, jst, em = [], [], []
    for iso in TODOS:
        banco, outra, total = d[iso]
        grupo = "avancada" if iso in AV else "emergente"
        if grupo in reprovados:
            outra = {a: -v for a, v in banco.items()}
        inicio = None
        if curtos and iso in CURTOS:
            outra, inicio = {a: -v for a, v in banco.items()}, 2015        # d2 de 2017 a 2025
        if curtos and iso == EM[11]:
            outra, inicio = dict(banco), 2014                              # exatamente 10 anos
        b, o, t = nivel(banco), nivel(outra), nivel(total)
        b[2025] += bis_2025
        for credor, s in (("B", b), ("A", t)):
            bis_linhas += [(iso + "2", credor, f"{a}-Q4", s[a]) for a in ANOS]
        if iso in AV:
            jst += [(iso, a, float(CRISES_JST.get(iso) == a), o[a]) for a in ANOS if a <= 2020]
        else:
            for a in ANOS:
                defl = 100.0 if 2001 <= a <= 2022 else 2.0
                if (iso, a) == ("HUN", 2024):
                    defl = 60.0
                em.append((iso, a, N if inicio and a < inicio else o[a], defl, 5e6,
                           "L" if iso == "CHN" else "UM"))
    av = pd.DataFrame(jst, columns=["iso", "year", "crisisJST", "tloans"]).assign(
        gdp=100.0, stir=2.0, ltrate=3.0, hpnom=100.0, cpi=100.0, ca=0.0)
    bis = pd.DataFrame(bis_linhas, columns=["p", "l", "periodo", "valor"])
    cab = ["FREQ:Frequency", "BORROWERS_CTY:Borrowers' country", "TC_BORROWERS:Borrowing sector",
           "TC_LENDERS:Lending sector", "VALUATION:Valuation method", "UNIT_TYPE:Unit type",
           "TC_ADJUST:Adjustment", "TIME_PERIOD:Time period or range", "OBS_VALUE:Observation Value"]
    bruto = pd.DataFrame({cab[0]: "Q: Quarterly", cab[1]: bis.p + ": x", cab[2]: "P: x", cab[3]: bis.l + ": x",
                          cab[4]: "M: x", cab[5]: "770: x", cab[6]: "A: x", cab[7]: bis.periodo, cab[8]: bis.valor})
    nomes = ["WS_TC_csv_flat.zip", "WDI_CSV.zip", "OGHIST_2026_10_08.xlsx", "lv_wp2694.pdf"]
    manifesto = tmp / "manifest.json"
    manifesto.write_text(json.dumps({n: {"acesso": "2026-01-01"} for n in nomes}), encoding="utf-8")

    def exigir(cond, msg):
        assert cond, msg

    L = types.SimpleNamespace(
        exigir=exigir, sha256=lambda p: "h", RAW=tmp, MANIFEST=manifesto, EXCLUSOES_FONTE=[],
        FONTES={n: ("url", "h") for n in nomes}, ler_zip=lambda *a, **k: bruto.copy(),
        conferir_jst=lambda: {"arquivo": "jst.xlsx", "url": "u", "sha256": "h", "acesso": "2026-01-01"})
    return {"load": L, "jst": AV, "avancadas": av,
            "emergentes": pd.DataFrame(em, columns=["iso", "year", "credito_pct", "deflator_pct", "pop", "classe"]),
            "crises": pd.DataFrame(CRISES, columns=["iso", "year", "limitrofe"]),
            "wdi": {"data_base": "2026-01-01", "paises": pd.DataFrame(
                {"2-alpha code": [i + "2" for i in TODOS]}, index=TODOS)}}


def calcula(tmp_path_factory, **kw):
    tm = carregar()
    dados = fabrica(tmp_path_factory.mktemp("dados"), **kw)
    m = tm.montar(dados)
    r, aprovados = tm.tabela_previsao(dados, m)
    return {"m": m, "r": r.set_index("iso"), "aprovados": aprovados, "coef": tm.coeficientes(m, aprovados)}


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    return calcula(tmp_path_factory)


@pytest.fixture(scope="module")
def curtos(tmp_path_factory):
    return calcula(tmp_path_factory, curtos=True)


def com_p(r):
    return set(r.index[r.p.notna()])


VALIDOS = set(AV + EM) - set(SEM_P_POR_CRISE) - {"HUN"}
PREVISTAS = {"avancada": VALIDOS & set(AV), "emergente": VALIDOS & set(EM)}


# ---------------------------------------------------------------- credito bancario e portao

def test_variacao_e_do_credito_bancario_e_o_total_fica_ao_lado(base):
    d, r = variacoes(3), base["r"]
    for iso in TODOS:
        assert r.d2_credito[iso] == pytest.approx(d[iso][0][2025] / 100, abs=2e-6), iso
        assert r.d2_credito_total[iso] == pytest.approx(d[iso][2][2025] / 100, abs=2e-6), iso


def test_portao_usa_o_periodo_comum_e_nao_so_a_amostra(base):
    dec = base["m"]["decisao"]
    assert dec["avancada"]["passa"] and dec["emergente"]["passa"]
    assert dec["avancada"]["mediana"] == pytest.approx(1.0)
    assert dec["emergente"]["mediana"] > .9
    assert dec["emergente"]["mediana_amostra"] == pytest.approx(-1.0)
    assert sorted(base["aprovados"]) == ["avancada", "emergente"]
    assert com_p(base["r"]) == VALIDOS


@pytest.mark.parametrize("reprovados", [("avancada",), ("emergente",), ("avancada", "emergente")],
                         ids=["avancadas", "emergentes", "os_dois"])
def test_grupo_reprovado_sem_probabilidade_e_sem_modelo(tmp_path_factory, base, reprovados):
    c = calcula(tmp_path_factory, reprovados=reprovados)
    passam = [g for g in ("avancada", "emergente") if g not in reprovados]
    assert [g for g, d in c["m"]["decisao"].items() if d["passa"]] == passam
    assert sorted(c["aprovados"]) == sorted(passam)
    assert com_p(c["r"]) == set().union(*[PREVISTAS[g] for g in passam], set())
    assert set(c["coef"]) == {{"avancada": "A", "emergente": "C"}[g] for g in passam}
    # a variacao e a posicao continuam publicadas
    for col in ("d2_credito", "d2_credito_total", "posicao_pct"):
        pd.testing.assert_series_equal(c["r"][col], base["r"][col])
    for iso in set(AV + EM) - com_p(c["r"]):
        assert c["r"].motivo_sem_probabilidade[iso], iso


# ---------------------------------------------------------------- minimo de 10 anos

def test_paises_com_9_anos_ficam_fora_da_mediana(curtos):
    """11 de 21 emergentes com 9 anos e correlacao -1: se contassem, o grupo seria reprovado."""
    t = curtos["m"]["compat"]["emergente"].set_index("iso")
    assert (t.n[CURTOS] == 9).all() and not t.na_mediana[CURTOS].any()
    assert t.n[EM[11]] == 10 and t.na_mediana[EM[11]]
    assert curtos["m"]["decisao"]["emergente"]["passa"]
    assert "emergente" in curtos["aprovados"]


def test_pais_com_9_anos_sem_probabilidade(curtos):
    """Comportamento atual; a Q24 so diz que o pais fica fora da mediana."""
    r = curtos["r"]
    assert r.p[CURTOS].isna().all()
    assert r.motivo_sem_probabilidade[CURTOS].str.len().gt(0).all()
    assert pd.notna(r.p[EM[11]])


# ---------------------------------------------------------------- crises recentes

@pytest.mark.parametrize("iso, tem", [
    ("THA", False),                    # limitrofe em 2022 (D28)
    ("NOR", False),                    # limitrofe em 2023, avancada
    ("TUR", True),                     # limitrofe em 2020 = t-5
    ("SWE", False),                    # avancada, Laeven e Valencia em 2021 (a JST acaba em 2020)
    ("ESP", False),                    # avancada, 2025
    ("DNK", True),                     # avancada, 2020
    ("ISR", False),                    # emergente, 2021
])
def test_crise_recente_tira_a_probabilidade(base, iso, tem):
    r = base["r"]
    assert pd.notna(r.p[iso]) == tem
    assert (r.motivo_sem_probabilidade[iso] == "") == tem


# ---------------------------------------------------------------- metadados e main

META = {"t": 2025, "commit_do_codigo": None, "compatibilidade": {"avancada": {"mediana": .9, "passa": True}},
        "modelos": {"A": {"intercepto": -2.5}}}


def test_registrar_meta_ignora_so_o_commit(tmp_path):
    tm, arq = carregar(), tmp_path / "meta.json"
    tm.registrar_meta(META, arq)
    antes = arq.read_bytes()
    tm.registrar_meta(META, arq)
    tm.registrar_meta({**META, "commit_do_codigo": "abc123"}, arq)
    assert arq.read_bytes() == antes
    preenchido = json.dumps({**META, "commit_do_codigo": "abc123"}).encode()
    arq.write_bytes(preenchido)
    tm.registrar_meta(META, arq)
    assert arq.read_bytes() == preenchido


@pytest.mark.parametrize("novo", [
    {**META, "t": 2024},
    {**META, "modelos": {"A": {"intercepto": -2.4}}},
    {**META, "compatibilidade": {"avancada": {"mediana": .9, "passa": False}}},
    {**META, "extra": 1},
    {k: v for k, v in META.items() if k != "modelos"},
], ids=["valor", "coeficiente", "portao", "campo_a_mais", "campo_a_menos"])
def test_registrar_meta_recusa_diferente(tmp_path, novo):
    tm, arq = carregar(), tmp_path / "meta.json"
    tm.registrar_meta(META, arq)
    antes = arq.read_bytes()
    with pytest.raises(Exception):
        tm.registrar_meta(novo, arq)
    assert arq.read_bytes() == antes


def test_registrar_meta_ignora_data_de_acesso_mas_nao_o_hash(tmp_path):
    """Quem reproduz baixa os mesmos arquivos em outra data; arquivo diferente continua recusado."""
    tm, arq = carregar(), tmp_path / "meta.json"
    com = lambda sha, dia: {**META, "fontes": {"bis.zip": {"url": "u", "sha256": sha, "acesso": dia}}}  # noqa: E731
    tm.registrar_meta(com("a", "2026-12-24"), arq)
    antes = arq.read_bytes()
    tm.registrar_meta(com("a", "2027-01-05"), arq)
    assert arq.read_bytes() == antes
    with pytest.raises(RuntimeError):
        tm.registrar_meta(com("b", "2026-12-24"), arq)


def roda_main(tm, dados, pasta):
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tm.F, "carregar_dados", lambda: dados)
        mp.setattr(tm, "REL", pasta)
        mp.setattr(tm, "figura", lambda *a: None)
        mp.setattr(tm, "relatorio", lambda *a: "")
        tm.main()


def arquivos(pasta):
    return {p.name: p.read_bytes() for p in pasta.iterdir()}


def test_main_respeita_o_portao_no_que_grava(tmp_path):
    tm, pasta = carregar(), tmp_path / "rel"
    pasta.mkdir()
    roda_main(tm, fabrica(tmp_path, reprovados=("emergente",)), pasta)
    r = pd.read_csv(pasta / "termometro_t2025.csv").set_index("iso")
    assert com_p(r) == PREVISTAS["avancada"]
    assert r.d2_credito.notna().all()
    meta = json.loads((pasta / "termometro_t2025_meta.json").read_text("utf-8"))
    assert set(meta["modelos"]) == {"A"}
    assert not meta["compatibilidade"]["emergente"]["passa"]


def test_main_recusado_nao_altera_nenhum_arquivo(tmp_path):
    tm = carregar()
    pasta, outra = tmp_path / "rel", tmp_path / "outra"
    pasta.mkdir(), outra.mkdir()
    roda_main(tm, fabrica(tmp_path), pasta)
    antes = arquivos(pasta)
    roda_main(tm, fabrica(tmp_path), pasta)                    # repetir e permitido
    assert arquivos(pasta) == antes
    novos = fabrica(tmp_path, reprovados=("emergente",), bis_2025=1.0)
    roda_main(tm, novos, outra)                                # controle: a compatibilidade mudaria
    assert arquivos(outra)["fase4_compatibilidade.csv"] != antes["fase4_compatibilidade.csv"]
    with pytest.raises(RuntimeError):
        roda_main(tm, novos, pasta)
    assert arquivos(pasta) == antes
