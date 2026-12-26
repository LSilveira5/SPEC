"""Testes da Fase 4 com dados fictícios."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import fase4_grafico as g  # noqa: E402
import financiamento as fi  # noqa: E402


def test_trajetoria_alinha_em_100_e_deixa_faltas_em_branco():
    r = pd.Series([0.0, 0.0, 1.0, 0.5, -0.2, 0.1], index=pd.period_range("2000-01", periods=6, freq="M"))
    t = g.trajetoria(r, "2000-04", janela=4)
    # Fim de abril = 100: março 100/1,5; fevereiro /2; janeiro igual; dezembro também (retorno de janeiro = 0).
    assert t[0] == 100 and t[-1] == pytest.approx(100 / 1.5) and t[-2] == pytest.approx(100 / 3)
    assert t[-3] == pytest.approx(100 / 3) and t[-4] == pytest.approx(100 / 3)
    assert t[1] == pytest.approx(80) and t[2] == pytest.approx(88) and np.isnan(t[3])


def fato(ini, fim, val, filed="2026-01-01", accn="a"):
    return {**({"start": ini} if ini else {}), "end": fim, "val": val, "filed": filed, "accn": accn}


def conta(*fatos):
    return {"units": {"USD": list(fatos)}}


def test_doze_meses_direto_e_por_composicao():
    direto = {"C": conta(fato("2025-10-01", "2026-09-30", 7), fato("2026-01-01", "2026-09-30", 5))}
    assert fi.doze_meses(direto, "C", "2026-09-30")[0] == 7
    # Ano de 2025 = 10; jan-set/2025 = 6; jan-set/2026 = 9: 10 + 9 - 6 = 13.
    comp = {"C": conta(fato("2025-01-01", "2025-12-31", 10), fato("2025-01-01", "2025-09-30", 6),
                       fato("2026-01-01", "2026-09-30", 9), fato("2026-07-01", "2026-09-30", 4))}
    assert fi.doze_meses(comp, "C", "2026-09-30")[0] == 13
    with pytest.raises(ValueError):
        fi.doze_meses({"C": conta(fato("2026-07-01", "2026-09-30", 4))}, "C", "2026-09-30")


def test_usa_a_versao_arquivada_por_ultimo():
    u = {"C": conta(fato("2025-10-01", "2026-09-30", 7), fato("2025-10-01", "2026-09-30", 8, "2026-06-01"))}
    assert fi.doze_meses(u, "C", "2026-09-30")[0] == 8


def test_divida_usa_conta_alternativa_com_ressalva():
    u = {"A": conta(fato(None, "2024-09-30", 1)), fi.ALTERNATIVA: conta(fato(None, "2024-09-30", 12))}
    assert fi.divida(u, ("A", "B"), "2024-09-30")[:2] == (13, "conta pode incluir leasing financeiro")


def test_divida_soma_e_marca_parcela_corrente_ausente():
    u = {"A": conta(fato(None, "2026-09-30", 2)), "B": conta(fato(None, "2026-09-30", 30), fato(None, "2025-09-30", 20))}
    assert fi.divida(u, ("A", "B"), "2026-09-30")[:2] == (32, "")
    assert fi.divida(u, ("A", "B"), "2025-09-30")[:2] == (20, "parcela corrente não informada")
    with pytest.raises(ValueError):
        fi.divida(u, ("A", "B"), "2024-09-30")


# Lacunas apontadas pelo auditor na Fase 4 --------------------------------------

def test_medianas_por_grupo_e_nada_de_serie_individual():
    idx = pd.period_range("2000-01", periods=60, freq="M")
    ret = pd.DataFrame({s: 0.0 for s in "ABCD"}, index=idx)
    for s, v in (("A", -0.5), ("B", -0.6), ("C", -0.9), ("D", 0.2)):
        ret.loc[idx[31], s] = v
    ep = pd.DataFrame({"setor": list("ABCD"), "mes": idx[30], "queda": [True, True, True, False]})
    tr, queda, r = g.medianas(ret, ep)
    assert queda.tolist() == [True, True, True, False] and tr.shape == (49, 4)
    # Mediana de 50, 40 e 10 é 40 (a média seria 33,3).
    assert r["mediana_com_queda"][1] == pytest.approx(40) and r["mediana_sem_queda"][1] == pytest.approx(120)
    assert list(r.columns) == ["mediana_com_queda", "mediana_sem_queda"]


def test_trajetoria_em_branco_antes_do_inicio_da_serie():
    r = pd.Series([0.1, 0.1, 0.1], index=pd.period_range("2000-01", periods=3, freq="M"))
    t = g.trajetoria(r, "2000-02", janela=3)
    assert t[-2] == pytest.approx(100 / 1.21) and np.isnan(t[-3])


def test_computadores_e_o_episodio_registrado_na_fase_3():
    ab = pd.read_csv(g.SAIDA / "fase3_episodios_abertos.csv")
    assert g.ATUAL in set(zip(ab["setor"], ab["mes"]))
    # O arquivo publicado do gráfico só tem medianas.
    assert list(pd.read_csv(g.SAIDA / "fase4_trajetorias.csv").columns) == [
        "mes_relativo", "mediana_com_queda", "mediana_sem_queda"]


def test_tabela_usa_a_conta_certa_de_cada_empresa_em_bilhoes():
    def usgaap(contas):
        return {c: conta(*[fato(None if saldo else f"{a - 1}-{ini}", f"{a}-{fim}", v * 1e9) for a in fi.ANOS])
                for c, (v, saldo, ini, fim) in contas.items()}
    s, o = ("10-01", "09-30"), ("09-01", "08-31")
    comum = {fi.IMOB: (1, False, *s), "PaymentsToAcquireProductiveAssets": (2, False, *s), fi.OPER: (3, False, *s),
             "LongTermDebtCurrent": (4, True, *s), "LongTermDebtNoncurrent": (50, True, *s)}
    oracle = {fi.IMOB: (6, False, *o), fi.OPER: (7, False, *o), "NotesPayableCurrent": (8, True, *o),
              "LongTermNotesAndLoans": (90, True, *o)}
    t = fi.tabela({cik: usgaap(oracle if n == "Oracle" else comum) for n, (cik, *_) in fi.EMPRESAS.items()})
    linha = t.set_index(["empresa", "fim"])[["investimento_12m", "caixa_operacional_12m", "divida_longo_prazo"]]
    assert linha.loc[("Amazon", "2026-09-30")].tolist() == [2, 3, 54]
    assert linha.loc[("Meta", "2024-09-30")].tolist() == [1, 3, 54]
    assert linha.loc[("Oracle", "2025-08-31")].tolist() == [6, 7, 98]
    assert (t["ressalva"] == "").all() and len(t) == 15


def test_doze_meses_nao_aceita_periodo_parecido():
    with pytest.raises(ValueError):
        fi.doze_meses({"C": conta(fato("2025-10-20", "2026-09-30", 7))}, "C", "2026-09-30")


def test_baixar_recusa_hash_diferente(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(fi, "SEC", tmp_path)
    monkeypatch.setattr(fi, "FONTES", tmp_path / "f.json")
    cik = fi.EMPRESAS["Alphabet"][0]
    (tmp_path / f"{cik}.json").write_bytes(b"x")
    fi.FONTES.write_text(json.dumps({f"{cik}.json": {"sha256": "0"}}), encoding="utf-8")
    with pytest.raises(ValueError, match="hash"):
        fi.baixar()


def test_cada_painel_mostra_o_proprio_grupo():
    (e, col_e, tit_e), (d, col_d, tit_d) = g.paineis(np.array([True, True, True, False]))
    assert e.tolist() == [True, True, True, False] and d.tolist() == [False, False, False, True]
    assert (col_e, col_d) == ("mediana_com_queda", "mediana_sem_queda")
    assert "Com queda" in tit_e and "(3 " in tit_e and "Sem queda" in tit_d and "(1 " in tit_d
