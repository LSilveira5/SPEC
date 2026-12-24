"""Fase 5: tabela final e grafico de EUA, Reino Unido e Espanha, 1995-2010 (D24). Grava reports/fase5_*.

Uso (na raiz do projeto, depois de src/fase4.py):  .venv/Scripts/python src/fase5.py
Nenhuma especificacao nova: mesmos modelos, sementes e janelas do caso base das Fases 3 e 4.
"""

from __future__ import annotations

import sys

import matplotlib
import pandas as pd
from joblib import Parallel, delayed

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import load
from evaluate import training_window
from fase3 import modelos
from features import MAIN, RELATORIOS, _md, build_panel, make_features
from models import rf_model

PAISES = {"USA": "Estados Unidos", "GBR": "Reino Unido", "ESP": "Espanha"}
ANOS = range(1995, 2011)
SERIES = [("p_ingenuo", "Ingênuo", "#898781"), ("p_principal", "Logit principal", "#2a78d6"),
          ("p_rf", "Random Forest", "#eb6834")]
NOMES = {"ingenuo": "Ingênuo", "credito": "Logit só com crédito", "principal": "Logit principal", "rf": "Random Forest"}
RECORTES = {"todas": "Todas, 1970-2018", "sem_2007_08": "Sem 2007-2008", "pre_2007": "Só até 2004"}


def prever(panel: pd.DataFrame, feats: pd.DataFrame, T: int) -> pd.DataFrame:
    """Previsoes de T para os tres paises, com treino t <= T-2, estejam ou nao na amostra de avaliacao."""
    treino = training_window(panel, T, 2)
    teste = feats[(feats["year"] == T) & feats["iso"].isin(PAISES)].reset_index(drop=True)
    if teste[MAIN].isna().any().any() or len(teste) != len(PAISES):
        sys.exit(f"ERRO: variavel ausente em {T}")
    m = modelos("principal")
    saida = teste[["iso", "year"]].copy()
    for nome, f in [("ingenuo", m["ingenuo"]), ("principal", m["principal"]), ("rf", rf_model(MAIN, h=2, seed=0))]:
        saida["p_" + nome] = f(treino, teste)
    return saida


def conferir(prev: pd.DataFrame) -> pd.DataFrame:
    """Marca o que esta na avaliacao e confere essas previsoes com as da Fase 4."""
    ref = pd.read_csv(RELATORIOS / "fase4_previsoes_base.csv")
    j = prev.merge(ref[["iso", "year", "y", "p_ingenuo", "p_principal", "p_rf"]], on=["iso", "year"], how="left",
                   suffixes=("", "_ref"))
    prev = prev.assign(na_avaliacao=j["y"].notna(), y=j["y"])
    dif = max((j["p_" + n] - j[f"p_{n}_ref"]).abs().max() for n in ("ingenuo", "principal", "rf"))
    if dif > 1e-9:
        sys.exit(f"ERRO: previsoes diferem da Fase 4 ({dif:.1e})")
    return prev


def grafico(prev: pd.DataFrame, onsets: dict) -> None:
    fundo, tinta, apoio = "#fcfcfb", "#0b0b0b", "#52514e"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, eixos = plt.subplots(3, 1, figsize=(9, 9.6), sharex=True, sharey=True, facecolor=fundo)
    topo = 1.18 * prev[[c for c, *_ in SERIES]].max().max()
    for ax, (iso, nome) in zip(eixos, PAISES.items()):
        q = prev[prev["iso"] == iso].sort_values("year")
        ax.set_facecolor(fundo)
        for ano in q.loc[~q["na_avaliacao"], "year"]:
            ax.axvspan(ano - .5, ano + .5, color="#ecebe6", lw=0, zorder=0)
        for a in onsets[iso]:
            if ANOS[0] <= a <= ANOS[-1]:
                ax.axvline(a, color=tinta, lw=1.2, ls="--", zorder=1)
                ax.text(a + .12, topo * .97, f"crise de {a}", color=tinta, fontsize=9, va="top")
        for col, _, cor in SERIES:
            ax.plot(q["year"], q[col], color=cor, lw=2, zorder=3)
            ax.scatter(q["year"], q[col], s=30, color=cor, edgecolor=fundo, linewidth=1, zorder=4)
        ax.set_title(nome, loc="left", color=tinta, fontsize=11, fontweight="bold")
        ax.set_ylim(0, topo)
        ax.set_xlim(ANOS[0] - .5, ANOS[-1] + .5)
        ax.grid(axis="y", color="#e1e0d9", lw=.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=apoio, length=0)
        for lado in ax.spines.values():
            lado.set_visible(False)
        ax.yaxis.set_major_formatter(lambda v, _: f"{100 * v:.0f}%")
    eixos[-1].set_xticks(list(ANOS)[::3])
    eixos[-1].set_xlabel("Ano t em que a previsão é feita", color=apoio)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    itens = [Line2D([], [], color=c, lw=2, marker="o", ms=5, label=n) for _, n, c in SERIES]
    itens.append(Patch(color="#ecebe6", label="fora da avaliação"))
    fig.legend(handles=itens, loc="upper left", bbox_to_anchor=(.01, .935), ncol=4, frameon=False, labelcolor=apoio)
    fig.suptitle("Probabilidade prevista de uma crise começar em t+1 ou t+2", x=.015, y=.985, ha="left",
                 fontsize=13, color=tinta)
    fig.text(.015, .012, "Cada ponto usa modelo treinado só com anos até t-2. Faixa cinza: anos sem uso nas métricas "
             "(início da crise e quatro anos seguintes).\nDados: Jordà, Schularick e Taylor, JST R6 (dados revisados).",
             color=apoio, fontsize=8.5)
    fig.tight_layout(rect=(0, .055, 1, .91))
    fig.savefig(RELATORIOS / "fase5_probabilidades.png", dpi=150, facecolor=fundo, metadata={"Software": None})
    plt.close(fig)


def pt(v: float, casas: int, sinal: bool = False) -> str:
    return f"{v:{'+' if sinal else ''}.{casas}f}".replace(".", ",")


def tabela() -> str:
    r = pd.read_csv(RELATORIOS / "fase4_resultados.csv")
    r = r[(r["cenario"] == "base") & (r["semente"] == 0) & (r["bloco"] == 5)]
    partes = []
    for rec, titulo in RECORTES.items():
        q = r[r["recorte"] == rec]
        a = q.iloc[0]
        linhas = []
        for m, nome in NOMES.items():
            c = {"Modelo": nome}
            for met, rot, k in [("auroc", "AUROC", 3), ("pr_auc", "PR-AUC", 3), ("brier", "Brier", 5)]:
                x = q[(q["modelo"] == m) & (q["metrica"] == met)].iloc[0]
                c[rot] = f"{pt(x['valor'], k)} [{pt(x['ic90_inf'], k)}; {pt(x['ic90_sup'], k)}]"
            linhas.append(c)
        partes += [f"### {titulo}", "", f"{a['obs']} observações, {a['y1']} com y=1, {a['crises']} crises.", "",
                   _md(pd.DataFrame(linhas)), ""]
    return "\n".join(partes)


def main() -> None:
    df = load.carregar_bruto()
    panel, feats = build_panel(df), make_features(df)
    feats = pd.concat([df[["iso", "year"]], feats[MAIN]], axis=1)
    prev = pd.concat(Parallel(n_jobs=8)(delayed(prever)(panel, feats, T) for T in ANOS), ignore_index=True)
    prev = conferir(prev)
    onsets = load.inicios(df)
    prev.to_csv(RELATORIOS / "fase5_probabilidades.csv", index=False, float_format="%.10g", lineterminator="\n")
    grafico(prev, onsets)
    texto = ("# Fase 5: comparação final\n\nGerado por `python src/fase5.py` a partir de `fase4_resultados.csv`. Caso base, "
             "previsões fora da amostra, IC de 90% entre colchetes.\n\n" + tabela()
             + "\n## Estados Unidos, Reino Unido e Espanha, 1995-2010\n\n![Probabilidades](fase5_probabilidades.png)\n")
    (RELATORIOS / "fase5_resultados.md").write_text(texto, encoding="utf-8", newline="\n")
    print(texto)
    print({k: [a for a in v if a >= 1990] for k, v in onsets.items() if k in PAISES})
    print(prev.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
