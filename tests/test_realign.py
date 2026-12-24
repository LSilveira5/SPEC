"""Robustez da D12/D21: stir da Finlandia realinhada em um ano."""

import copy

import numpy as np
import pandas as pd
import pytest

from conftest import confere, embaralha, pais, painel

ANOS = list(range(1980, 2018))


def base(anos=ANOS):
    """stir = ano - 1900 (FIN) e ano - 1800 (demais); ltrate = 300."""
    anos = list(anos)
    return painel(*[pais(iso, anos, stir=[a - d for a in anos], ltrate=300,
                         tloans=[(a - 1970) ** 2 for a in anos])
                    for iso, d in [("FIN", 1900), ("ITA", 1800), ("SWE", 1800)]])


def test_realign_desloca_so_stir_da_fin(features):
    df = embaralha(base())
    antes = df.copy(deep=True)
    novo, _ = features.realign_fin(df)
    pd.testing.assert_frame_equal(df, antes)
    ordem = ["iso", "year"]
    a = df.sort_values(ordem).reset_index(drop=True)
    b = novo.sort_values(ordem).reset_index(drop=True)
    pd.testing.assert_frame_equal(a.drop(columns="stir"), b[a.columns].drop(columns="stir"))
    fin = b[b.iso == "FIN"].set_index("year").stir
    for ano in ANOS:
        if ano == 1987:
            assert np.isnan(fin[ano])
        elif 1988 <= ano <= 2013:
            assert fin[ano] == ano - 1 - 1900, ano
        else:
            assert fin[ano] == ano - 1900, ano
    np.testing.assert_allclose(b[b.iso != "FIN"].stir, a[a.iso != "FIN"].stir)


def test_realign_usa_ano_calendario(features):
    df = base([a for a in ANOS if a != 2000])
    novo, _ = features.realign_fin(df)
    fin = novo[novo.iso == "FIN"].set_index("year").stir
    assert np.isnan(fin[2001]) and fin[2002] == 101


def test_realign_exclusoes_sem_a_fin(features):
    import load

    original = copy.deepcopy(load.EXCLUSOES)
    _, ex = features.realign_fin(base())
    assert list(ex) == [e for e in original if e["iso"] != "FIN"]
    assert load.EXCLUSOES == original


def test_realign_no_painel_final(features):
    df = base()
    novo, ex = features.realign_fin(df)
    f = features.make_features(novo, exclusions=ex)
    confere(novo, f.inclinacao, "FIN", {1986: 214, 1987: np.nan, 1988: 213, 2013: 188, 2014: 186})
    p = features.build_panel(novo, exclusions=ex)
    chaves = set(zip(p.iso, p.year))
    assert ("FIN", 1987) not in chaves and ("FIN", 1990) in chaves
    assert ("ITA", 1989) not in chaves
    linha = p[(p.iso == "ITA") & (p.year == 1990)].iloc[0]
    # ITA 1990: media de FIN (300 - 89) e SWE (300 - 190).
    assert linha.inclinacao_outros == pytest.approx((211 + 110) / 2)
