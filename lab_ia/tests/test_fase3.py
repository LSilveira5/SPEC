"""Testes das etapas C e D com séries fictícias."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import diarios  # noqa: E402
import episodios as ep  # noqa: E402
import fase3 as f3  # noqa: E402

R = ep.Regras()


def painel(n, choques, inicio="2000-01", setores=("Chips", "Toys")):
    idx = pd.period_range(inicio, periods=n, freq="M")
    ret = pd.DataFrame(0.0, index=idx, columns=list(setores))
    for s, i, v in choques:
        ret.iloc[i, ret.columns.get_loc(s)] = v
    return ret, pd.Series(0.0, index=idx), pd.DataFrame(20.0, index=idx, columns=ret.columns)


def diario_de(ret, desvio):
    """Quatro dias por mês com desvio dado por `desvio(setor, mes)`: +d, -d, +d, -d."""
    linhas, datas = [], []
    for m in ret.index:
        for k in range(4):
            datas.append(pd.Timestamp(m.year, m.month, 3 + k))
            linhas.append([(1 if k % 2 == 0 else -1) * desvio(s, m) for s in ret.columns])
    return pd.DataFrame(linhas, index=pd.DatetimeIndex(datas), columns=ret.columns)


# Etapa C ----------------------------------------------------------------------

def test_situacao_no_mes_pedido_sem_dado_posterior():
    p = painel(100, [("Chips", 70, 1.0), ("Toys", 90, 1.0)])
    mes = str(p[0].index[80])
    s = f3.situacao(*p, R, mes)
    assert s["condicao"].to_dict() == {"Chips": True, "Toys": False}
    assert s["ligado_a_ia"].to_dict() == {"Chips": True, "Toys": False}
    assert s.loc["Chips", "acima_mercado_24m"] == pytest.approx(1.0)
    assert not f3.situacao(*p, R, str(p[0].index[94]))["condicao"]["Chips"]


def test_mes_fixado_e_o_ultimo_que_fecha_a_janela_da_etapa_b():
    assert pd.Period(f3.FIM_B, "M") + 24 == pd.Period(f3.T, "M")


# Variáveis --------------------------------------------------------------------

def test_aceleracao_separa_alta_recente_de_alta_antiga():
    # Dobra no mês 30. Em 35 está nos últimos 12 meses: 1 - 0. Em 45, nos primeiros 12: 1 - 1.
    a = f3.aceleracao(painel(60, [("Chips", 30, 1.0)])[0])["Chips"]
    assert a.iloc[35] == pytest.approx(1.0) and a.iloc[41] == pytest.approx(1.0)
    assert a.iloc[42] == pytest.approx(0.0) and a.iloc[53] == pytest.approx(0.0)
    assert np.isnan(a.iloc[22])
    # +50% em cada metade: 1,25 - 0,5.
    b = f3.aceleracao(painel(60, [("Chips", 30, 0.5), ("Chips", 45, 0.5)])[0])["Chips"]
    assert b.iloc[50] == pytest.approx(0.75)


def test_mudanca_de_volatilidade_por_posto_entre_setores():
    ret = painel(48, [], setores=("A", "B"))[0]
    corte = ret.index[24]
    # A é o menos volátil até o mês 23 e o mais volátil depois.
    d = f3.mudanca_volatilidade(diario_de(ret, lambda s, m: 0.02 if s == "B" else (0.05 if m >= corte else 0.01)), ret)
    assert d["A"].iloc[35] == pytest.approx(0.5) and d["B"].iloc[35] == pytest.approx(-0.5)
    assert d["A"].iloc[47] == pytest.approx(0.0)
    assert d.iloc[:23].isna().all().all() and d.iloc[23].notna().all()


def test_volatilidade_nao_usa_dia_posterior_e_nao_preenche_lacuna():
    ret = painel(48, [], setores=("A", "B", "C"))[0]
    rng = np.random.default_rng(0)
    di = pd.DataFrame(rng.normal(0, 0.01, (48 * 4, 3)), index=diario_de(ret, lambda s, m: 1).index, columns=ret.columns)
    base = f3.mudanca_volatilidade(di, ret)
    alt = di.copy()
    alt[alt.index.to_period("M") > ret.index[30]] *= [9, 1, 5]
    pd.testing.assert_frame_equal(base.iloc[:31], f3.mudanca_volatilidade(alt, ret).iloc[:31])
    falta = ret.copy()
    falta.iloc[10, 0] = np.nan
    assert f3.mudanca_volatilidade(di, falta)["A"].iloc[23:34].isna().all()


def test_leitura_diaria():
    txt = (f"x\n\n  {diarios.SECAO}\n,Aa ,Other\n19260701,  1.00, 2.00\n19260702, -99.99, 1.00\n\n"
           "  Average Equal Weighted Returns -- Daily\n,Aa ,Other\n19260701, 5.00, 5.00\n")
    d = diarios.ler_diario(txt)
    assert list(d.columns) == ["Aa"] and len(d) == 2
    assert d["Aa"].iloc[0] == pytest.approx(0.01) and np.isnan(d["Aa"].iloc[1])
    with pytest.raises(ValueError):
        diarios.ler_diario(txt.replace("19260702", "19260701"))


# Logit e validação ------------------------------------------------------------

def test_logit_confere_com_otimizador_independente():
    from scipy.optimize import minimize
    rng = np.random.default_rng(5)
    x = rng.normal(3, 2, 40)
    y = (rng.random(40) < 1 / (1 + np.exp(-(x - 3)))).astype(float)
    z = (x - x.mean()) / x.std()

    def perda(b):
        e = b[0] + b[1] * z
        return np.sum(np.logaddexp(0, e) - y * e) + 0.5 * b[1] ** 2
    ref = minimize(perda, [0, 0], tol=1e-12).x
    a, b, m, s = f3.ajustar(x, y)
    assert (a, b) == (pytest.approx(ref[0], abs=1e-4), pytest.approx(ref[1], abs=1e-4))
    assert f3.prever((a, b, m, s), x.mean()) == pytest.approx(1 / (1 + np.exp(-a)))


def test_logit_com_separacao_perfeita_fica_finito_e_sem_variacao_da_a_media():
    p = f3.prever(f3.ajustar(np.arange(10.0), np.arange(10) >= 5), 9)
    assert 0.5 < p < 1
    y = np.array([1, 0, 0, 0.0])
    assert f3.prever(f3.ajustar(np.ones(4), y), 7) == pytest.approx(0.25)


def historico(n=40, passo=6, semente=2):
    rng = np.random.default_rng(semente)
    meses = [pd.Period("1950-01", "M") + passo * i for i in range(n)]
    x = rng.normal(size=n)
    return pd.DataFrame({"setor": "X", "mes": meses, "aberto": False, "queda": x + rng.normal(size=n) > 0,
                         "mudanca_volatilidade": x, "aceleracao": rng.normal(size=n)})


def test_validacao_treina_so_com_desfecho_conhecido():
    h = historico()
    v = f3.validacao_temporal(h)
    # Passo de 6 meses: no episódio i, estão encerrados os de índice até i-4. Mínimo de 15: i = 18.
    assert v["mes"].iloc[0] == h["mes"][18] and v["n_treino"].tolist() == list(range(15, 37))
    assert v["frequencia"].iloc[0] == pytest.approx(h["queda"][:15].mean())
    # Mudar desfechos ainda desconhecidos no mês do episódio 25 não muda a previsão dele.
    alt = h.copy()
    alt.loc[22:, "queda"] = ~alt.loc[22:, "queda"].astype(bool)
    alt.loc[26:, ["aceleracao", "mudanca_volatilidade"]] = 9.0
    a, b = (t[t["mes"] == h["mes"][25]][["frequencia", *f3.VARIAVEIS]].to_numpy() for t in (v, f3.validacao_temporal(alt)))
    assert a == pytest.approx(b)


def test_validacao_ignora_abertos_e_sem_variavel():
    h = historico()
    h.loc[0, "aberto"], h.loc[1, "aceleracao"] = True, np.nan
    assert f3.validacao_temporal(h)["mes"].iloc[0] == h["mes"][20]


def test_brier_e_escolha():
    v = pd.DataFrame({"queda": [1.0, 0.0], "frequencia": [0.5, 0.5], "mudanca_volatilidade": [0.8, 0.4],
                      "aceleracao": [0.0, 1.0]})
    b = f3.brier(v)
    assert b == {"frequencia": 0.25, "mudanca_volatilidade": pytest.approx(0.10), "aceleracao": 1.0}
    assert f3.escolher(b) == "mudanca_volatilidade"
    assert f3.escolher({"frequencia": 0.2, "mudanca_volatilidade": 0.2, "aceleracao": 0.3}) == "frequencia"


# Intervalos -------------------------------------------------------------------

def test_grupos():
    m = pd.Series([pd.Period(x, "M") for x in ("2000-12", "1999-12", "2001-12", "2003-01")])
    assert f3.grupos_por_ano(m).tolist() == [2000, 1999, 2001, 2003]
    # 12 meses encadeiam; 13 separam.
    assert f3.grupos_encadeados(m).tolist() == [0, 0, 0, 1]


def test_ic_reamostra_grupos_inteiros():
    y = np.array([1] * 10 + [0] * 10)
    assert f3.ic_frequencia(y, np.array([1] * 10 + [2] * 10), 1000) == (0.0, 1.0)
    lo, hi = f3.ic_frequencia(y, np.arange(20), 2000)
    assert 0.25 < lo < 0.40 and 0.60 < hi < 0.75


def test_ic_do_logit_contem_a_estimativa():
    h = historico(60)
    x, y = h["mudanca_volatilidade"].to_numpy(), h["queda"].astype(float).to_numpy()
    lo, hi = f3.ic_logit(x, y, np.arange(60), 1.0, 300)
    assert lo < f3.prever(f3.ajustar(x, y), 1.0) < hi


# Execução completa ------------------------------------------------------------

def _executar(tmp_path, monkeypatch, choques_finais):
    rng = np.random.default_rng(11)
    nomes = ["Chips", "Hardw", "Softw", "Toys", "Fun", "Oil"]
    idx = pd.period_range("1960-01", "2026-10", freq="M")
    ret = pd.DataFrame(rng.normal(0.012, 0.09, (len(idx), 6)), index=idx, columns=nomes)
    ret.loc["2021-01":] = 0.0
    for s, m, v in choques_finais:
        ret.loc[pd.Period(m, "M"), s] = v
    emp = pd.DataFrame(20.0, index=idx, columns=nomes)
    monkeypatch.setattr(f3, "carregar", lambda ate=None: (ret.loc[:ate], pd.Series(0.0, index=idx).loc[:ate], emp.loc[:ate]))
    monkeypatch.setattr(f3, "carregar_diario", lambda: diario_de(ret, lambda s, m: 0.01 + 0.001 * ((nomes.index(s) + m.month) % 5)))
    monkeypatch.setattr(f3, "SAIDA", tmp_path)
    monkeypatch.setattr(f3, "REPLICAS", 50)
    f3.main()
    return ret, emp


def test_sem_setor_de_ia_em_alta_nao_ha_etapa_d(tmp_path, monkeypatch):
    _executar(tmp_path, monkeypatch, [("Toys", "2026-01", 1.2)])
    assert sorted(p.name for p in tmp_path.iterdir()) == ["fase3_episodios_abertos.csv", "fase3_situacao.csv"]


def test_com_setor_de_ia_em_alta_a_probabilidade_usa_so_episodios_encerrados(tmp_path, monkeypatch):
    ret, emp = _executar(tmp_path, monkeypatch, [("Toys", "2026-01", 1.2), ("Chips", "2025-06", 1.5)])
    ab = pd.read_csv(tmp_path / "fase3_episodios_abertos.csv")
    assert set(zip(ab["setor"], ab["mes"])) == {("Toys", "2026-01"), ("Chips", "2025-06")} and ab["ainda_em_alta"].all()
    assert "queda" not in ab
    t = pd.read_csv(tmp_path / "fase3_probabilidades.csv").set_index("calculo")
    esperado = ep.frequencia(ep.identificar(ret, pd.Series(0.0, index=ret.index), emp, R, ate="2024-10"))
    p = t.loc["Principal: frequência histórica, IC por ano"]
    assert (p["encerrados"], p["quedas"]) == (esperado["encerrados"], esperado["quedas"])
    assert p["ic90_inf"] <= p["probabilidade"] <= p["ic90_sup"]
    assert sum(i.startswith("Logit") for i in t.index) == 4
    assert pd.read_csv(tmp_path / "fase3_brier.csv")["escolhido"].sum() == 1


# Lacunas apontadas pelo auditor na Fase 3 --------------------------------------

def test_constantes_registradas_em_decisoes():
    assert set(f3.SETORES_IA) == {"Chips", "Hardw", "Softw"}
    assert (f3.NIVEL, f3.MIN_TREINO, f3.REPLICAS, f3.SEMENTE) == (0.90, 15, 5000, 20261226)


def test_validacao_exige_24_meses_e_nao_23():
    # Um episódio por mês: em i, encerrados são os de índice até i-24. O 15º encerrado aparece em i = 38.
    h = historico(60, passo=1)
    v = f3.validacao_temporal(h)
    assert v["mes"].iloc[0] == h["mes"][38] and v["n_treino"].iloc[0] == 15


def test_saidas_da_etapa_d_conferem_com_o_recalculo(tmp_path, monkeypatch):
    ret, emp = _executar(tmp_path, monkeypatch, [("Hardw", "2025-06", 1.5), ("Hardw", "2026-10", 0.3)])
    mer = pd.Series(0.0, index=ret.index)
    acel, dvol = f3.aceleracao(ret), f3.mudanca_volatilidade(f3.carregar_diario(), ret)
    h = pd.read_csv(tmp_path / "fase3_episodios_historicos.csv")
    assert len(h) > 20
    for _, e in h.iterrows():
        assert e["aceleracao"] == pytest.approx(acel.loc[e["mes"], e["setor"]], abs=1e-4)
        assert e["mudanca_volatilidade"] == pytest.approx(dvol.loc[e["mes"], e["setor"]], abs=1e-4)
    t = pd.read_csv(tmp_path / "fase3_probabilidades.csv").set_index("calculo")
    freq = t[~t.index.str.startswith("Logit")]
    assert freq["probabilidade"].to_numpy() == pytest.approx((freq["quedas"] / freq["encerrados"]).to_numpy(), abs=1e-4)
    base = ep.identificar(ret, mer, emp, R, ate="2024-10")
    y, anos = base["queda"].astype(float).to_numpy(), np.array([m.year for m in base["mes"]])
    p = t.loc["Principal: frequência histórica, IC por ano"]
    assert (p["ic90_inf"], p["ic90_sup"]) == pytest.approx(f3.ic_frequencia(y, anos), abs=1e-4)
    for nome, var in (("aceleracao", acel), ("mudanca_volatilidade", dvol)):
        x = np.array([var.loc[m, s] for s, m in zip(base["setor"], base["mes"])])
        esperado = float(f3.prever(f3.ajustar(x, y), var.loc["2026-10", "Hardw"]))
        linha = t[t.index.str.startswith(f"Logit {nome}: Hardw")]
        assert len(linha) == 1 and linha["probabilidade"].iloc[0] == pytest.approx(esperado, abs=1e-4)


def test_diario_recusa_hash_diferente(tmp_path, monkeypatch):
    import json
    import dados
    (tmp_path / diarios.DIARIO).write_bytes(b"x")
    (tmp_path / "fontes.json").write_text(json.dumps({diarios.DIARIO: {"sha256": "0"}}), encoding="utf-8")
    monkeypatch.setattr(dados, "RAW", tmp_path)
    monkeypatch.setattr(dados, "FONTES", tmp_path / "fontes.json")
    with pytest.raises(ValueError, match="hash"):
        diarios.carregar_diario()
    with pytest.raises(ValueError, match="hash"):
        diarios.baixar()
