"""O que o script da Fase 3 (src/v2/fase3.py) passa a cada especificacao (Q22, Q23, D18, D19, D43, D44).

Roda `main` uma vez com paineis ficticios: os dados reais nunca sao lidos, os bootstraps usam
poucas replicas e texto, figura, verificacao de vazamento e processos paralelos sao trocados.
"""

import importlib.util

import numpy as np
import pandas as pd
import pytest

from ajuda_v2 import RAIZ, faixa

ROBUSTEZAS = ["r_lim_como_crise", "r_inflacao_25", "r_sem_siria", "r_mantem_zimbabue", "r_sem_quebras",
              "r_sem_nicaragua", "r_sem_alta_renda", "r_h3", "r_pos2", "r_winsor", "r_bootstrap_pais"]
CENARIOS = ["base"] + ROBUSTEZAS
RECORTES = ["todas", "sem_asia", "sem_2007_08", "pre_2007"]


def carregar():
    spec = importlib.util.spec_from_file_location("fase3_v2", RAIZ / "src" / "v2" / "fase3.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ficticio(isos, anos, semente):
    """Em todo ano ha ao menos um y=1 e um y=0; x sorteado, sem relacao com y."""
    d = pd.DataFrame([(i, a, float(k == 0 or (k == 3 and a % 3 == 0))) for a in anos
                      for k, i in enumerate(isos)], columns=["iso", "year", "y"])
    d["d2_credito"] = np.random.default_rng(semente).uniform(-.3, .3, len(d))
    return d


class Serial:
    """No lugar de ProcessPoolExecutor: as substituicoes nao chegariam a outros processos."""

    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def map(self, f, itens):
        return [f(x) for x in itens]

    def submit(self, f, *a):
        r = f(*a)
        return type("Futuro", (), {"result": lambda self: r})()


@pytest.fixture(scope="module")
def rodada(tmp_path_factory):
    S = carregar()
    pasta = tmp_path_factory.mktemp("fase3")
    reg = {"previsoes": [], "avaliacoes": {}, "bootstraps": {}}
    atual = ["criterios"]                       # especificacao que esta sendo calculada
    crises = pd.DataFrame([("AAA", 2000, 0), ("CCC", 1990, 0), ("BBB", 2010, 1)],
                          columns=["iso", "year", "limitrofe"])

    def emergentes(dados, excl=None, sem_alta_renda=False, **p):
        return ficticio(["AAA", "BBB", "CCC", "DDD"], range(1978, 2026 - p.get("h", 2)), 1)

    def avancadas(df, h=2, post=4):
        return ficticio(["USA", "GBR", "FRA", "ITA"], range(1970, 2019), 2).assign(cfg=f"h{h} pos{post}")

    def prever(tarefa):
        reg["previsoes"].append((tarefa[1]["cfg"].iloc[0], tarefa[2]))
        return original_prever(tarefa)

    def avaliar(tarefa):
        fc, onsets, h, bloco, chave = tarefa
        atual[0] = (chave["cenario"], chave["recorte"], bloco)
        reg["avaliacoes"][atual[0]] = {"anos": sorted(fc["year"].unique()), "h": h}
        try:
            return original_avaliar(tarefa)
        finally:
            atual[0] = "criterios"

    def blocos(fc, stat, block=S.E.BLOCO, reps=None, seed=S.E.SEMENTE):
        reg["bootstraps"].setdefault(atual[0], []).append(("anos", block))
        return original_blocos(fc, stat, block, 10, seed)

    def paises(fc, stat, reps=None, seed=S.E.SEMENTE):
        reg["bootstraps"].setdefault(atual[0], []).append(("pais", None))
        return original_paises(fc, stat, 10, seed)

    original_prever, original_avaliar = S.prever, S.avaliar
    original_blocos, original_paises = S.E.block_bootstrap, S.E.country_bootstrap
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(S.F, "carregar_dados",
                   lambda: {"crises": crises, "emergentes": None, "avancadas": None, "jst": [], "load": None})
        mp.setattr(S.F, "painel_emergentes", emergentes)
        mp.setattr(S.F, "advanced_panel", avancadas)
        mp.setattr(S.E, "block_bootstrap", blocos)
        mp.setattr(S.E, "country_bootstrap", paises)
        mp.setattr(S, "ProcessPoolExecutor", Serial)
        mp.setattr(S, "prever", prever)
        mp.setattr(S, "avaliar", avaliar)
        mp.setattr(S, "verificar_vazamento", lambda *a: pd.DataFrame({"ok": ["sim"]}))
        mp.setattr(S, "figura", lambda *a: None)
        mp.setattr(S, "relatorio", lambda *a: "")
        mp.setattr(S, "log", lambda *a: "")
        mp.setattr(S, "REL", pasta)
        S.main()
    reg["resultados"] = pd.read_csv(pasta / "fase3_resultados.csv")
    return reg


def anos(rodada, cen, rec):
    achados = [v["anos"] for (c, r, _), v in rodada["avaliacoes"].items() if (c, r) == (cen, rec)]
    assert achados, (cen, rec)
    assert all(a == achados[0] for a in achados)
    return achados[0]


def fora(de, *excluidos):
    return [a for a in de if a not in excluidos]


@pytest.mark.parametrize("cen", CENARIOS)
def test_recortes_seguem_o_horizonte(rodada, cen):
    """D19 e D43: h=2 retira t 2005-2007 e para em 2004; h=3, 2004-2007 e para em 2003."""
    h3 = cen == "r_h3"
    todos = faixa(1988, 2022 if h3 else 2023)
    assert anos(rodada, cen, "todas") == todos
    assert anos(rodada, cen, "sem_2007_08") == fora(todos, *faixa(2004 if h3 else 2005, 2007))
    assert anos(rodada, cen, "pre_2007") == faixa(1988, 2003 if h3 else 2004)
    assert anos(rodada, cen, "sem_asia") == fora(todos, *faixa(1994 if h3 else 1995, 1997))
    for (c, _, _), v in rodada["avaliacoes"].items():
        if c == cen:
            assert v["h"] == (3 if h3 else 2)


def test_avancadas_recebem_a_configuracao_do_cenario(rodada):
    """D43: h=3 e pos-crise de 2 anos valem para os dois grupos. O bootstrap por pais
    reaproveita as previsoes do caso base."""
    previstos = CENARIOS[:-1]
    assert len(rodada["previsoes"]) == len(previstos)
    for cen, (cfg, kw) in zip(previstos, rodada["previsoes"]):
        assert cfg == {"r_h3": "h3 pos4", "r_pos2": "h2 pos2"}.get(cen, "h2 pos4"), cen
        assert kw.get("h", 2) == (3 if cen == "r_h3" else 2), cen
        assert kw.get("winsor", False) == (cen == "r_winsor"), cen


@pytest.mark.parametrize("cen", CENARIOS)
def test_contagem_de_crises_e_limitrofes(rodada, cen):
    """Sistemicas: CCC 1990 e AAA 2000. A limitrofe (BBB 2010) so conta como crise na robustez."""
    r = rodada["resultados"]
    r = r[(r.cenario == cen) & (r.recorte == "todas")]
    assert set(r.crises) == {3 if cen == "r_lim_como_crise" else 2}


def test_bootstrap_de_cada_especificacao(rodada):
    """D18, D43: blocos de 5 anos; 3 e 10 so no caso base; a robustez por pais sorteia paises."""
    b = rodada["bootstraps"]
    assert b.pop("criterios") == [("anos", 5)]
    esperadas = {(c, r, x) for c in CENARIOS for r in RECORTES
                 for x in (["3", "5", "10"] if c == "base" else ["pais"] if c == "r_bootstrap_pais" else ["5"])}
    assert {(c, r, str(x)) for c, r, x in b} == esperadas
    for (cen, rec, bloco), chamadas in b.items():
        esperado = ("pais", None) if cen == "r_bootstrap_pais" else ("anos", int(bloco))
        assert chamadas == [esperado], (cen, rec, bloco)


def test_resultados_gravados_tem_o_bloco_de_cada_especificacao(rodada):
    r = rodada["resultados"]
    for cen in CENARIOS:
        obtido = set(r.loc[r.cenario == cen, "bloco"].astype(str))
        assert obtido == ({"3", "5", "10"} if cen == "base" else {"pais"} if cen == "r_bootstrap_pais" else {"5"}), cen
