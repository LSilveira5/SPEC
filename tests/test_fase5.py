"""Fase 5: a tabela final usa so o caso base, semente 0 e blocos de 5 anos; o grafico usa treino t <= T-2."""

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def fase5():
    import fase5
    return fase5


def _resultados():
    linhas = []
    for cen in ("base", "h3"):
        for sem in (0, 1):
            for bloco in (3, 5, 10):
                for i, rec in enumerate(("todas", "sem_2007_08", "pre_2007")):
                    certo = (cen, sem, bloco) == ("base", 0, 5)
                    for m in ("ingenuo", "credito", "principal", "rf"):
                        for met in ("auroc", "pr_auc", "brier"):
                            v = 0.1 * (i + 1) if certo else 0.9
                            linhas.append(dict(cenario=cen, semente=sem, bloco=bloco, recorte=rec, modelo=m, metrica=met,
                                               valor=v, ic90_inf=v - .05, ic90_sup=v + .05, obs=10, y1=2, crises=1))
    return pd.DataFrame(linhas).sample(frac=1, random_state=0)


def test_tabela_usa_so_caso_base_semente_0_bloco_5(fase5, tmp_path, monkeypatch):
    _resultados().to_csv(tmp_path / "fase4_resultados.csv", index=False)
    monkeypatch.setattr(fase5, "RELATORIOS", tmp_path)
    texto = fase5.tabela()
    assert "0,900" not in texto and "0,90000" not in texto
    for v in ("0,100 [0,050; 0,150]", "0,200 [0,150; 0,250]", "0,300 [0,250; 0,350]"):
        assert texto.count(v) == 8  # 4 modelos x (AUROC, PR-AUC)


def test_prever_usa_treino_ate_t_menos_2_mesmo_fora_da_avaliacao(fase5, monkeypatch):
    vistos = []

    def espiao(train, test):
        vistos.append((train["year"].max(), set(test["year"]), "y" in test))
        return np.full(len(test), .1)

    monkeypatch.setattr(fase5, "modelos", lambda amostra: {"ingenuo": espiao, "principal": espiao})
    monkeypatch.setattr(fase5, "rf_model", lambda f, h, seed: espiao if (h, seed) == (2, 0) else None)
    anos = range(1990, 2011)
    feats = pd.DataFrame([dict(iso=i, year=a, **{m: 0. for m in fase5.MAIN}) for i in ("USA", "GBR", "ESP", "FRA") for a in anos])
    painel = feats[feats["iso"] == "FRA"].assign(y=0.)
    saida = fase5.prever(painel, feats, 2008)
    assert vistos == [(2006, {2008}, False)] * 3
    assert sorted(saida["iso"]) == ["ESP", "GBR", "USA"]
