"""Testes da etapa B com séries fictícias. Valores esperados calculados à mão."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import episodios as ep  # noqa: E402
import fase2 as f2  # noqa: E402

R = ep.Regras()


def painel(series, empresas=20, inicio="2000-01"):
    n = len(next(iter(series.values())))
    idx = pd.period_range(inicio, periods=n, freq="M")
    ret = pd.DataFrame(series, index=idx, dtype=float)
    return ret, pd.Series(0.0, index=idx), pd.DataFrame(float(empresas), index=idx, columns=ret.columns)


def serie(n, choques):
    r = np.zeros(n)
    for i, v in choques.items():
        r[i] = v
    return r


def tabela(linhas):
    return pd.DataFrame([{"setor": s, "mes": pd.Period(m, "M"), "aberto": q is None, "queda": q} for s, m, q in linhas])


def test_base_conta_todos_os_meses_avaliaveis_e_as_quedas():
    # Queda de 50% no mês 60. Avaliável de 23 em diante; encerrado até 99-24=75.
    # Têm a queda na janela t+1..t+24 os meses de 36 a 59: 24 meses.
    b = f2.setores_meses(*painel({"X": serie(100, {60: -0.5})}), R, None, None)
    assert len(b) == 100 - 23 and b["aberto"].sum() == 24
    f = ep.frequencia(b)
    assert (f["encerrados"], f["quedas"]) == (53, 24)


def test_base_respeita_periodo_inclusivo_e_minimo_de_empresas():
    p = painel({"X": serie(100, {})})
    b = f2.setores_meses(*p, R, "2003-01", "2004-12")
    assert len(b) == 24 and str(b["mes"].min()) == "2003-01" and str(b["mes"].max()) == "2004-12"
    ret, m, e = p
    e.iloc[40:, 0] = 9
    assert f2.setores_meses(ret, m, e, R, "2003-01", "2004-12").shape[0] == 4


def test_base_inclui_todo_episodio_com_o_mesmo_desfecho():
    rng = np.random.default_rng(3)
    p = painel({s: rng.normal(0.02, 0.12, 240) for s in "ABC"})
    e = ep.identificar(*p, R, de="2005-01", ate="2016-12")
    b = f2.setores_meses(*p, R, "2005-01", "2016-12")
    j = e.merge(b, on=["setor", "mes"], suffixes=("", "_b"))
    assert len(e) > 3 and len(j) == len(e)
    assert (j["queda"].astype(bool) == j["queda_b"].astype(bool)).all()


def test_periodo_da_etapa_b_so_tem_desfecho_completo():
    # Dados até 2026-10: t=2024-10 tem 24 meses à frente; 2024-11 não teria.
    assert pd.Period(f2.FIM_B, "M") + 24 == pd.Period("2026-10", "M")
    assert pd.Period(f2.INICIO_B, "M") == pd.Period(f2.FIM_A, "M") + 1


def test_ic_exato_valores_conhecidos():
    # 0 em n: limite superior = 1 - 0,05^(1/n). n em n: inferior = 0,05^(1/n).
    assert f2.ic_exato(0, 5) == (0.0, pytest.approx(1 - 0.05 ** 0.2))
    assert f2.ic_exato(5, 5) == (pytest.approx(0.05 ** 0.2), 1.0)
    lo, hi = f2.ic_exato(5, 10)
    assert lo == pytest.approx(0.2224, abs=1e-4) and hi == pytest.approx(1 - 0.2224, abs=1e-4)
    assert np.isnan(f2.ic_exato(0, 0)).all()


def test_ic_da_diferenca_reamostra_anos_nas_duas_tabelas():
    # Em todo ano, episódios caem sempre e a base cai metade das vezes: diferença 0,5 em qualquer sorteio.
    anos = range(2013, 2018)
    e = tabela([("X", f"{a}-01", True) for a in anos])
    b = tabela([(s, f"{a}-01", q) for a in anos for s, q in (("X", True), ("Y", False))])
    assert f2.ic_diferenca(e, b, 200) == (0.5, 0.5, 0)
    # Dois anos opostos: a diferença só pode ser 0 (base e episódios iguais em cada ano).
    e = tabela([("X", "2013-01", True), ("X", "2014-01", False)])
    assert f2.ic_diferenca(e, e, 200) == (0.0, 0.0, 0)


def test_ic_da_diferenca_descarta_replicas_sem_episodio_e_ignora_abertos():
    e = tabela([("X", "2013-01", True), ("Y", "2014-01", None)])
    b = tabela([("X", "2013-01", False), ("X", "2014-01", False)])
    lo, hi, vazias = f2.ic_diferenca(e, b, 4000)
    # Só o sorteio (2014, 2014) não tem episódio: 25% das réplicas.
    assert (lo, hi) == (1.0, 1.0) and vazias / 4000 == pytest.approx(0.25, abs=0.03)


def test_episodios_do_mesmo_ano_andam_juntos():
    # 10 episódios em um só ano que cai e 10 em outro que não cai: o IC cobre de 0 a 1, e não perto de 0,5.
    e = tabela([(f"S{i}", "2013-01", True) for i in range(10)] + [(f"S{i}", "2014-01", False) for i in range(10)])
    b = tabela([("Z", "2013-01", False), ("Z", "2014-01", False)])
    assert f2.ic_diferenca(e, b, 1000)[:2] == (0.0, 1.0)


def test_mesmos_meses_exclui_o_proprio_setor():
    e = tabela([("X", "2013-01", True), ("Y", "2014-01", False), ("Z", "2015-01", None)])
    b = tabela([("X", "2013-01", True), ("Y", "2013-01", True), ("Z", "2013-01", False),
                ("X", "2014-01", False), ("Y", "2014-01", False), ("Z", "2014-01", None), ("Y", "2015-01", True)])
    # 2013: Y caiu e Z não = 0,5. 2014: X não caiu, Z em aberto = 0. Média 0,25.
    assert f2.mesmos_meses(e, b) == pytest.approx(0.25)


def test_menos_de_10_e_inconclusivo_seja_qual_for_a_diferenca():
    assert f2.conclusao(9, 0.9).startswith("inconclusivo")
    assert f2.conclusao(10, 0.01) == "queda mais frequente após altas fortes"
    assert f2.conclusao(10, 0.0).startswith("diferença não distinguível")


# Lacunas apontadas pelo auditor na Fase 2 --------------------------------------

def test_base_aceita_exatas_10_empresas_e_exige_cinco_anos_quando_pedido():
    assert len(f2.setores_meses(*painel({"X": serie(100, {})}, empresas=10), R, None, None)) == 77
    assert len(f2.setores_meses(*painel({"X": serie(100, {})}), ep.Regras(exigir_60=True), None, None)) == 41


def test_mesmos_meses_ignora_setor_em_aberto():
    e = tabela([("Y", "2014-01", False)])
    b = tabela([("X", "2014-01", True), ("Y", "2014-01", False), ("Z", "2014-01", None)])
    assert f2.mesmos_meses(e, b) == 1.0


def test_execucao_completa_com_painel_ficticio(tmp_path, monkeypatch):
    idx = pd.period_range("2000-01", "2026-10", freq="M")
    ret = pd.DataFrame(0.0, index=idx, columns=["X", "Y", "Z"])
    for s, m, v in [("X", "2012-12", 1.0), ("X", "2019-01", -0.5),
                    ("Y", "2018-01", 1.5), ("Y", "2018-06", -0.5), ("Y", "2024-11", 1.0),
                    ("Z", "2012-06", -0.5), ("Z", "2024-10", 1.0)]:
        ret.loc[pd.Period(m, "M"), s] = v
    emp = pd.DataFrame(20.0, index=idx, columns=ret.columns)
    monkeypatch.setattr(f2, "carregar", lambda: (ret, pd.Series(0.0, index=idx), emp))
    monkeypatch.setattr(f2, "SAIDA", tmp_path)
    monkeypatch.setattr(f2, "CENARIOS", {"Caso base": R, "48": ep.Regras(janela_queda=48)})
    monkeypatch.setattr(f2, "MINIMO_EPISODIOS", 2)
    f2.main()
    # X (2012-12) é da etapa A e bloqueia 2013; Y em 2024-11 é da etapa C e não pode aparecer.
    lista = pd.read_csv(tmp_path / "fase2_episodios.csv")
    assert list(zip(lista["setor"], lista["mes"], lista["queda"])) == [("Y", "2018-01", True), ("Z", "2024-10", False)]
    t = pd.read_csv(tmp_path / "fase2_resumo.csv").set_index(["cenario", "etapa"])
    b = t.loc[("Caso base", "B")]
    # Base: 3 setores x 142 meses; quedas de X e Y com 24 meses cada. A de Z (2012) fica fora.
    assert (b["encerrados"], b["quedas"], b["setores_meses"]) == (2, 1, 426)
    assert b["freq_base"] == pytest.approx(48 / 426, abs=1e-4)
    # Em 2018-01, X cai e Z não (0,5); em 2024-10, nenhum (0).
    assert b["freq_mesmos_meses"] == pytest.approx(0.25)
    assert not b["leitura"].startswith("inconclusivo")
    # Com 48 meses, Z fica em aberto: dois episódios, mas só um encerrado.
    longo = t.loc[("48", "B")]
    assert (longo["episodios"], longo["encerrados"]) == (2, 1) and longo["leitura"].startswith("inconclusivo")
    # Etapa A lê só até 2014-12: com 48 meses, X fica em aberto.
    assert t.loc[("Caso base", "A"), "abertos"] == 0 and t.loc[("48", "A"), "abertos"] == 1
