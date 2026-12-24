"""Teste posterior aos resultados (D25): Random Forest com folhas de 100 e 200 na grade.

Nao substitui a Fase 4. So muda a grade; selecao, regra dos 5 casos, treino e metricas sao os mesmos.
Uso (na raiz, depois de src/fase4.py):  .venv/Scripts/python src/fase4_grade.py
"""

from __future__ import annotations

import sys
import time
from itertools import product

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

import load
import models
from evaluate import BLOCO, ORIGENS, block_bootstrap, scores_rapido
from fase3 import METRICAS, RECORTES, avaliar, cel, recortar, um
from fase4 import PROCESSOS, uma_origem
from features import RELATORIOS, _md, build_panel

GRADE_MAIOR = [{"min_samples_leaf": f, "max_features": m} for f, m in product([5, 20, 50, 100, 200], [1, 2])]
SEMENTES = range(6)


def origem_grade_maior(panel, T, semente):
    models.GRADE = GRADE_MAIOR  # vale no processo filho; cada tarefa redefine
    return uma_origem(panel, T, 2, False, semente)


def contra_oficial(fc: pd.DataFrame) -> dict:
    """Diferenca pareada entre a floresta da grade maior e a oficial, mesma semente."""
    def stat(d):
        y = d["y"].to_numpy()
        return np.subtract(scores_rapido(y, d["p_rf"].to_numpy()), scores_rapido(y, d["p_oficial"].to_numpy()))
    rep, _ = block_bootstrap(fc[["iso", "year", "y", "p_rf", "p_oficial"]], stat, block=BLOCO)
    lo, hi = np.percentile(rep, [5, 95], axis=0)
    return {m: {"valor": v, "ic90_inf": lo[k], "ic90_sup": hi[k], "metrica": m}
            for k, (m, v) in enumerate(zip(METRICAS, stat(fc)))}


def main() -> None:
    inicio = time.time()
    df = load.carregar_bruto()
    onsets, painel = load.inicios(df), build_panel(df)
    of = pd.read_csv(RELATORIOS / "fase4_previsoes_base.csv")
    sel_of = pd.read_csv(RELATORIOS / "fase4_selecao.csv").query("cenario == 'base'")
    fila = [(s, T) for s in SEMENTES for T in ORIGENS]
    saidas = Parallel(n_jobs=PROCESSOS)(delayed(origem_grade_maior)(painel, T, s) for s, T in fila)

    linhas, selecao, previsoes, extra = [], [], of[["iso", "year", "y"]].copy(), {}
    for s in SEMENTES:
        meus = [o for (k, _), o in zip(fila, saidas) if k == s]
        p = pd.concat([a for a, _ in meus], ignore_index=True)
        se = pd.DataFrame([b for _, b in meus])
        fc = of.assign(p_oficial=of["p_rf" if s == 0 else f"p_rf_semente{s}"]).drop(columns="p_rf")
        fc = fc.merge(p, on=["iso", "year"], how="left", validate="1:1")
        # Os seis pontos antigos e as origens com a mesma escolha tem de reproduzir a Fase 4.
        ref = sel_of[sel_of["semente"] == s].reset_index(drop=True)
        velhos = [c for c in ref if c.startswith("brier_")]
        if np.abs(se[velhos].to_numpy() - ref[velhos].to_numpy()).max() > 1e-9:
            sys.exit("ERRO: Brier interno dos pontos antigos difere da Fase 4")
        igual = (se["min_samples_leaf"] == ref["min_samples_leaf"]) & (se["max_features"] == ref["max_features"])
        m = fc["year"].isin(se.loc[igual, "origem"])
        if fc["p_rf"].isna().any() or (fc.loc[m, "p_rf"] - fc.loc[m, "p_oficial"]).abs().max() > 1e-9:
            sys.exit("ERRO: previsao ausente ou diferente da Fase 4 com a mesma escolha")
        selecao.append(se.assign(semente=s, mesma_escolha=igual))
        previsoes[f"p_rf_semente{s}"] = fc["p_rf"]
        for rec in RECORTES:
            r = recortar(fc, rec, 2)
            linhas += avaliar(r, onsets, 2, BLOCO, {"semente": s, "recorte": rec})
            extra[s, rec] = contra_oficial(r)
    res, selecao = pd.DataFrame(linhas), pd.concat(selecao, ignore_index=True)
    for nome, t in [("previsoes", previsoes), ("resultados", res), ("selecao", selecao)]:
        t.to_csv(RELATORIOS / f"fase4_grade_{nome}.csv", index=False, float_format="%.10g", lineterminator="\n")

    tab = []
    for rec, titulo in RECORTES.items():
        for s in SEMENTES:
            f = res[res["semente"] == s]
            tab.append({"recorte": titulo, "semente": s,
                        "AUROC": cel(um(f, "auroc", "rf", recorte=rec)), "Brier": cel(um(f, "brier", "rf", recorte=rec)),
                        "AUROC - logit principal": cel(um(f, "auroc", "rf - principal", recorte=rec), True),
                        "Brier - logit principal": cel(um(f, "brier", "rf - principal", recorte=rec), True),
                        "AUROC - oficial": cel(pd.Series(extra[s, rec]["auroc"]), True),
                        "Brier - oficial": cel(pd.Series(extra[s, rec]["brier"]), True)})
    d0 = {m: um(res[res["semente"] == 0], m, "rf - principal", recorte="todas") for m in ("auroc", "brier")}
    conds = [d0["auroc"]["valor"] > 0, d0["brier"]["valor"] < 0, d0["auroc"]["ic90_inf"] > 0]
    livre = selecao[~selecao["fallback"]]
    cont = livre.groupby(["semente", "min_samples_leaf", "max_features"]).size().rename("origens").reset_index()
    texto = ["# Teste posterior: Random Forest com grade maior (D25)", "",
             "Gerado por `python src/fase4_grade.py`. **Feito depois de conhecer os resultados; não substitui a Fase 4.** "
             "Acrescenta folhas de 100 e 200 à grade; o resto é igual. Caso base, IC de 90% com blocos de 5 anos.", "",
             "As três condições da SPEC, semente 0, todas as origens: "
             + ", ".join("sim" if c else "não" for c in conds)
             + f". Critério: **{'atendido' if all(conds) else 'não atendido'}** neste teste.", "",
             _md(pd.DataFrame(tab)), "", "## Escolhas, fora das origens com a regra dos 5 casos", "", _md(cont), ""]
    (RELATORIOS / "fase4_grade.md").write_text("\n".join(texto), encoding="utf-8", newline="\n")
    print("\n".join(texto))
    print(f"Tempo: {time.time() - inicio:.0f} s")


if __name__ == "__main__":
    main()
