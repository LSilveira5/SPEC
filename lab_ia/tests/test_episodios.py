"""Testes do laboratório com séries fictícias. Valores esperados calculados à mão a partir da spec."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import dados  # noqa: E402
import episodios as ep  # noqa: E402

R = ep.Regras()


def painel(retornos, mercado=None, empresas=20, inicio="1950-01"):
    """Um setor 'X' com os retornos dados."""
    n = len(retornos)
    idx = pd.period_range(inicio, periods=n, freq="M")
    ret = pd.DataFrame({"X": np.asarray(retornos, dtype=float)}, index=idx)
    mer = pd.Series(np.zeros(n) if mercado is None else np.asarray(mercado, dtype=float), index=idx)
    emp = pd.DataFrame({"X": np.broadcast_to(np.asarray(empresas, dtype=float), n)}, index=idx)
    return ret, mer, emp


def cond(ret, mer, emp, regras=R):
    return ep.condicao(ep.medidas(ret, mer, regras), emp, regras)["X"].to_numpy()


def serie(n, choques):
    r = np.zeros(n)
    for i, v in choques.items():
        r[i] = v
    return r


# Condição de alta -------------------------------------------------------------

def test_limite_de_100_por_cento_e_inclusivo_e_a_janela_tem_24_meses():
    # Dobra no mês 70: vale de 70 a 93 (24 meses que contêm o choque) e deixa de valer em 94.
    c = cond(*painel(serie(120, {70: 1.0})))
    assert np.flatnonzero(c).tolist() == list(range(70, 94))


def test_abaixo_de_100_nao_vale():
    assert not cond(*painel(serie(120, {70: 0.99}))).any()


def test_excesso_e_diferenca_de_retornos_compostos():
    # Setor +150%; mercado +50% em dois anos: excesso de exatos 100 pontos. Com +51%, não vale.
    assert cond(*painel(serie(120, {70: 1.5}), serie(120, {70: 0.5})))[70]
    assert not cond(*painel(serie(120, {70: 1.5}), serie(120, {70: 0.51}))).any()


def test_retorno_e_composto_e_nao_somado():
    # 1,42 * 1,42 = 2,0164: composto passa de 100%, a soma (84%) não.
    c = cond(*painel(serie(120, {60: 0.42, 70: 0.42})))
    assert np.flatnonzero(c).tolist() == list(range(70, 84))


def test_cinco_anos_elimina_recuperacao():
    # Cai 50% e dobra: cinco anos = 0%, não vale enquanto a queda estiver nos 60 meses.
    assert not cond(*painel(serie(110, {60: -0.5, 100: 1.0}))).any()
    # Cai 20% e dobra: +60% em cinco anos, vale; com o limite de 100%, não.
    p = painel(serie(110, {60: -0.2, 100: 1.0}))
    assert cond(*p)[100]
    assert not cond(*p, ep.Regras(alta_5a=1.0)).any()


def test_historico_de_24_a_59_meses_usa_o_inicio_da_serie():
    p = painel(serie(40, {30: 1.0}))
    assert np.flatnonzero(cond(*p)).tolist() == list(range(30, 40))
    assert not cond(*p, ep.Regras(exigir_60=True)).any()
    # Queda de 50% no começo da série curta derruba o retorno desde o início para 0%.
    assert not cond(*painel(serie(40, {2: -0.5, 30: 1.0}))).any()


def test_menos_de_24_meses_nao_avalia():
    c = cond(*painel(serie(30, {5: 1.0})))
    assert np.flatnonzero(c).tolist() == list(range(23, 29))


def test_mes_ausente_reinicia_a_sequencia_sem_preenchimento():
    r = serie(120, {70: 1.0})
    r[75] = np.nan
    # Vale de 70 a 74; depois a janela só se completa em 99, já sem o choque.
    assert np.flatnonzero(cond(*painel(r))).tolist() == list(range(70, 75))


def test_minimo_de_10_empresas_no_mes():
    e = np.full(120, 9.0)
    e[80:] = 10
    assert np.flatnonzero(cond(*painel(serie(120, {70: 1.0}), empresas=e))).tolist() == list(range(80, 94))


def test_nenhum_dado_posterior_ao_mes_de_avaliacao():
    rng = np.random.default_rng(1)
    r = rng.normal(0.02, 0.10, 300)
    m = rng.normal(0.0, 0.04, 300)
    base = ep.medidas(*painel(r, m)[:2], R)
    c0 = cond(*painel(r, m))
    assert c0.any()
    for t in (60, 150, 250):
        r2, m2, e2 = r.copy(), m.copy(), np.full(300, 20.0)
        r2[t + 1:], m2[t + 1:], e2[t + 1:] = np.nan, 0.5, 0
        alt = ep.medidas(*painel(r2, m2)[:2], R)
        for k in base:
            pd.testing.assert_frame_equal(base[k].iloc[: t + 1], alt[k].iloc[: t + 1])
        assert (cond(*painel(r2, m2, e2))[: t + 1] == c0[: t + 1]).all()


# Episódios --------------------------------------------------------------------

def test_intervalo_de_24_meses_entre_episodios():
    c = np.zeros(80, dtype=bool)
    c[[5, 6, 20, 28, 29, 40, 53]] = True
    # 28 está a 23 meses de 5; 29 a 24; 53 a 24 de 29.
    assert ep.inicios(pd.Series(c), 24) == [5, 29, 53]
    assert ep.inicios(pd.Series(c), 25) == [5, 40]


def test_condicao_continua_gera_novo_episodio_apos_24_meses():
    assert ep.inicios(pd.Series([True] * 50), 24) == [0, 24, 48]


def test_periodo_filtra_mas_o_intervalo_lembra_episodio_anterior():
    # Condição vale de 70 a 93 e de 80 a 103 (dois choques): único início em 70, novo em 94.
    p = painel(serie(200, {70: 1.0, 80: 1.0}))
    todos = ep.identificar(*p)
    assert todos["mes"].astype(str).tolist() == [str(p[0].index[70]), str(p[0].index[94])]
    parte = ep.identificar(*p, de=str(p[0].index[75]))
    assert parte["mes"].astype(str).tolist() == [str(p[0].index[94])]
    assert ep.identificar(*p, ate=str(p[0].index[93]))["mes"].astype(str).tolist() == [str(p[0].index[70])]


def test_setores_nao_se_misturam():
    a, m, e = painel(serie(120, {70: 1.0}))
    ret = a.assign(Y=0.0)
    emp = e.assign(Y=20.0)
    r = ep.identificar(ret, m, emp)
    assert r["setor"].tolist() == ["X"]
    with pytest.raises(ValueError):
        ep.identificar(ret, m, emp[["Y", "X"]])


# Queda ------------------------------------------------------------------------

def test_queda_de_40_exatos_a_partir_de_t():
    d = ep.desfecho(serie(24, {0: -0.4}), R)
    assert d["queda"] and d["meses_ate_40"] == 1 and d["perda_max"] == pytest.approx(0.4)
    assert not ep.desfecho(serie(24, {0: -0.39}), R)["queda"]


def test_queda_medida_do_pico_e_nao_de_t():
    # Sobe 100% e cai 45%: termina 10% acima de t, mas perdeu 45% do pico.
    d = ep.desfecho(serie(24, {3: 1.0, 10: -0.45}), R)
    assert d["queda"] and d["perda_max"] == pytest.approx(0.45) and d["meses_ate_40"] == 11


def test_queda_em_varios_meses_e_composta():
    # 0,8 * 0,8 * 0,9 = 0,576: perda de 42,4%.
    d = ep.desfecho(serie(24, {1: -0.2, 5: -0.2, 9: -0.1}), R)
    assert d["perda_max"] == pytest.approx(0.424) and d["meses_ate_40"] == 10


def test_alta_antes_da_queda_nao_conta_como_perda():
    # Cai 30%, dobra, cai 30%: nenhuma perda de pico a vale chega a 40%.
    d = ep.desfecho(serie(24, {1: -0.3, 5: 1.0, 9: -0.3}), R)
    assert not d["queda"] and d["perda_max"] == pytest.approx(0.3)


def test_mes_24_entra_e_mes_25_nao():
    assert ep.desfecho(serie(48, {23: -0.5}), R)["queda"]
    assert not ep.desfecho(serie(48, {24: -0.5}), R)["queda"]


def test_sensibilidade_com_perda_completada_ate_48():
    longa = ep.Regras(janela_queda=48)
    assert ep.desfecho(serie(48, {24: -0.5}), longa)["queda"]
    # Pico formado depois de t+24 não serve: sobe 100% no mês 30 e cai 45% no 40 (-45% do pico tardio, +10% sobre t).
    assert not ep.desfecho(serie(48, {29: 1.0, 39: -0.45}), longa)["queda"]


def test_episodio_em_aberto_fica_fora_das_frequencias():
    assert ep.desfecho(serie(23, {0: -0.9}), R)["aberto"]
    r = serie(24, {0: -0.9})
    r[10] = np.nan
    assert ep.desfecho(r, R)["aberto"]
    p1, p2 = painel(serie(120, {70: 1.0, 80: -0.5})), painel(serie(75, {70: 1.0, 72: -0.5}))
    juntos = pd.concat([ep.identificar(*p1), ep.identificar(*p2)], ignore_index=True)
    assert ep.frequencia(juntos) == {"episodios": 2, "abertos": 1, "encerrados": 1, "quedas": 1, "frequencia": 1.0}


# Leitura ----------------------------------------------------------------------

TEXTO = """Cabeçalho

  Average Value Weighted Returns -- Monthly
,Aa ,Other
192607,   1.00, -99.99
192608,  -2.50, -999

  Average Value Weighted Returns -- Annual
,Aa ,Other
1927,   9.00,   9.00
"""


def test_leitura_para_no_fim_da_secao_e_marca_ausentes():
    d = dados.ler_secao(TEXTO, dados.SECAO_RETORNO)
    assert list(d.columns) == ["Aa", "Other"] and d.index.astype(str).tolist() == ["1926-07", "1926-08"]
    assert d["Aa"].tolist() == [1.0, -2.5] and d["Other"].isna().all()


def test_leitura_recusa_mes_faltando_e_secao_inexistente():
    with pytest.raises(ValueError):
        dados.ler_secao(TEXTO.replace("192608", "192609"), dados.SECAO_RETORNO)
    with pytest.raises(ValueError):
        dados.ler_secao(TEXTO, "Outra")


# Lacunas apontadas pelo auditor na Fase 1 --------------------------------------

def _arquivos(tmp_path, monkeypatch, n_meses=30):
    """Zips fictícios com 49 setores: S00 a S47 e Other."""
    import json
    import zipfile
    nomes = [f"S{i:02d}" for i in range(48)] + ["Other"]
    meses = [str(p).replace("-", "") for p in pd.period_range("2000-01", periods=n_meses, freq="M")]
    def tabela(v):
        return "\n".join([",".join([""] + nomes)] + [",".join([m] + [v] * 49) for m in meses])
    setores = (f"x\n\n  {dados.SECAO_RETORNO}\n{tabela('2.00')}\n\n  {dados.SECAO_EMPRESAS}\n{tabela('15')}\n")
    fatores = "x\n\n,Mkt-RF,SMB,HML,RF\n" + "\n".join(f"{m},1.00,0,0,0.30" for m in meses) + "\n"
    reg = {}
    for nome, texto in ((dados.SETORES, setores), (dados.FATORES, fatores)):
        with zipfile.ZipFile(tmp_path / nome, "w") as z:
            z.writestr("a.csv", texto)
        reg[nome] = {"sha256": dados.sha256((tmp_path / nome).read_bytes())}
    (tmp_path / "fontes.json").write_text(json.dumps(reg), encoding="utf-8")
    monkeypatch.setattr(dados, "RAW", tmp_path)
    monkeypatch.setattr(dados, "FONTES", tmp_path / "fontes.json")


def test_carregar_soma_taxa_livre_exclui_other_e_corta_na_data(tmp_path, monkeypatch):
    _arquivos(tmp_path, monkeypatch)
    ret, mer, emp = dados.carregar(ate="2001-06")
    assert mer.to_numpy() == pytest.approx(0.013)
    assert ret.shape == emp.shape == (18, 48) and "Other" not in ret and "Other" not in emp
    assert {str(t.index[-1]) for t in (ret, mer, emp)} == {"2001-06"}
    assert ret.iloc[0, 0] == pytest.approx(0.02) and emp.iloc[0, 0] == 15


def test_carregar_recusa_arquivo_com_hash_diferente(tmp_path, monkeypatch):
    _arquivos(tmp_path, monkeypatch)
    with open(tmp_path / dados.FATORES, "ab") as f:
        f.write(b"x")
    with pytest.raises(ValueError, match="hash"):
        dados.carregar()


def test_desfecho_comeca_exatamente_no_mes_seguinte():
    # Queda de 50% em t+1 conta e se completa em 1 mês.
    e = ep.identificar(*painel(serie(120, {70: 1.0, 71: -0.5})))
    assert e.loc[0, "queda"] and e.loc[0, "meses_ate_40"] == 1
    # Em t: +150% e, dentro do mesmo setor, nada depois. A alta do próprio mês t não entra no desfecho.
    e = ep.identificar(*painel(serie(120, {70: 1.5, 75: -0.3})))
    assert not e.loc[0, "queda"] and e.loc[0, "perda_max"] == pytest.approx(0.3)
    # Queda em t (t só passa do limite apesar dela) não é perda futura.
    e = ep.identificar(*painel(serie(94 + 24, {60: 2.0, 70: -0.3}), empresas=[9] * 70 + [20] * 48))
    assert str(e.loc[0, "mes"]) == str(pd.Period("1950-01", "M") + 70) and e.loc[0, "perda_max"] == 0
    assert e.loc[0, "queda"] is False or not e.loc[0, "queda"]


def test_ultimo_mes_da_janela_no_painel():
    # Dados até t+24 encerram o episódio; até t+23, deixam em aberto.
    assert not ep.identificar(*painel(serie(95, {70: 1.0}))).loc[0, "aberto"]
    assert ep.identificar(*painel(serie(94, {70: 1.0}))).loc[0, "aberto"]


def test_folga_numerica_nao_afrouxa_o_limite():
    assert not cond(*painel(serie(120, {70: 0.9995}))).any()
    assert not ep.desfecho(serie(24, {0: -0.3995}), R)["queda"]


def test_datas_de_inicio_e_fim_sao_inclusivas():
    p = painel(serie(120, {70: 1.0}))
    mes = str(p[0].index[70])
    assert len(ep.identificar(*p, de=mes, ate=mes)) == 1


def test_casamento_com_folga_de_12_meses_e_um_para_um():
    from fase1_diferencas import casar
    def tab(*linhas):
        return pd.DataFrame({"setor": [s for s, _ in linhas], "mes": [pd.Period(m, "M") for _, m in linhas]})
    nossos = tab(("A", "2000-01"), ("A", "2000-10"), ("B", "2001-02"), ("C", "2001-01"))
    artigo = tab(("A", "2000-09"), ("B", "2000-01"), ("C", "2000-01"), ("D", "2000-01"))
    # A: o mais próximo é 2000-10; B está a 13 meses e não casa; C, a 12, casa.
    assert sorted(casar(nossos, artigo)) == [(1, 0, 1), (3, 2, 12)]
