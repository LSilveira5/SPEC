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


def test_divida_soma_e_marca_parcela_corrente_ausente():
    u = {"A": conta(fato(None, "2026-09-30", 2)), "B": conta(fato(None, "2026-09-30", 30), fato(None, "2025-09-30", 20))}
    assert fi.divida(u, ("A", "B"), "2026-09-30")[:2] == (32, True)
    assert fi.divida(u, ("A", "B"), "2025-09-30")[:2] == (20, False)
    with pytest.raises(ValueError):
        fi.divida(u, ("A", "B"), "2024-09-30")
