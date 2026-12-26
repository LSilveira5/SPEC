"""Trajetórias dos episódios alinhadas pelo mês de identificação (D67). Uso: python lab_ia/src/fase4_grafico.py"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import RAIZ, carregar  # noqa: E402
from episodios import Regras, identificar  # noqa: E402
from fase2 import FIM_B  # noqa: E402
from fase3 import T  # noqa: E402

JANELA = 24
ATUAL = ("Hardw", "2026-05")
SAIDA = RAIZ / "lab_ia" / "reports"
FUNDO, TINTA, TINTA2, GRADE = "#ffffff", "#191919", "#666666", "#e4e4e4"
FINA, AZUL, LARANJA = "#c4c4c4", "#257de0", "#f47230"


def trajetoria(ret: pd.Series, mes, janela: int = JANELA) -> pd.Series:
    """Índice de retorno total com o fim do mês `mes` = 100, de -janela a +janela."""
    i = ret.index.get_loc(pd.Period(mes, "M"))
    log = np.log1p(ret.to_numpy())
    v = {0: 100.0}
    ac = 0.0
    for k in range(1, janela + 1):
        ac += log[i + k] if i + k < len(log) else np.nan
        v[k] = 100 * np.exp(ac)
    ac = 0.0
    for k in range(1, janela + 1):
        # Valor no fim do mês -k: desconta os retornos dos meses -k+1 a 0.
        ac += log[i - k + 1] if i - k + 1 >= 0 else np.nan
        v[-k] = 100 * np.exp(-ac)
    return pd.Series(v).sort_index()


def medianas(ret: pd.DataFrame, ep: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray, pd.DataFrame]:
    """Trajetória de cada episódio, quais tiveram queda e a mediana de cada grupo."""
    tr = pd.DataFrame({f"{s} {m}": trajetoria(ret[s], m) for s, m in zip(ep["setor"], ep["mes"])})
    queda = ep["queda"].astype(bool).to_numpy()
    resumo = pd.DataFrame({"mediana_com_queda": tr.loc[:, queda].median(axis=1),
                           "mediana_sem_queda": tr.loc[:, ~queda].median(axis=1)})
    resumo.index.name = "mes_relativo"
    return tr, queda, resumo


def paineis(queda: np.ndarray) -> list[tuple[np.ndarray, str, str]]:
    """Episódios, mediana e título de cada painel, da esquerda para a direita."""
    return [(queda, "mediana_com_queda", f"Com queda de 40% ou mais ({queda.sum()} episódios)"),
            (~queda, "mediana_sem_queda", f"Sem queda ({(~queda).sum()} episódios)")]


def main() -> None:
    ret, mercado, empresas = carregar(ate=T)
    ep = identificar(ret, mercado, empresas, Regras(), ate=FIM_B)
    tr, queda, resumo = medianas(ret, ep)
    atual = trajetoria(ret[ATUAL[0]], ATUAL[1])
    # Só as medianas vão para o arquivo: a série de um setor permitiria reconstruir os dados de French.
    resumo.to_csv(SAIDA / "fase4_trajetorias.csv", float_format="%.1f", lineterminator="\n")
    print(resumo.loc[[-24, -12, 0, 1, 2, 5, 6, 12, 18, 24]].to_string(), "\n", tr.min().min(), tr.max().max())

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, eixos = plt.subplots(1, 2, figsize=(11, 5.4), sharex=True, sharey=True, facecolor=FUNDO)
    for ax, (filtro, col, titulo) in zip(eixos, paineis(queda)):
        ax.set_facecolor(FUNDO)
        ax.set_yscale("log")
        ax.grid(axis="y", color=GRADE, lw=0.8)
        ax.set_axisbelow(True)
        ax.axvline(0, color=TINTA2, lw=1.1, ls=(0, (6, 4)))
        ax.text(-0.8, 26, "identificação", color=TINTA2, fontsize=8.5, ha="right", va="bottom")
        ax.plot(tr.index, tr.loc[:, filtro], color=FINA, lw=0.7, solid_capstyle="round")
        ax.plot(resumo.index, resumo[col], color=AZUL, lw=2.4, solid_capstyle="round")
        ax.plot(atual.index, atual, color=LARANJA, lw=2.4, solid_capstyle="round")
        ax.set_title(titulo, loc="left", fontsize=11, color=TINTA, fontweight="bold")
        ax.set_xlabel("Meses em relação à identificação", color=TINTA2)
        ax.set_xticks(range(-24, 25, 6))
        ax.set_xlim(-24, 24)
        ax.set_yticks([25, 50, 100, 200])
        ax.set_yticklabels(["25", "50", "100", "200"])
        ax.minorticks_off()
        ax.tick_params(colors=TINTA2, length=0)
        for lado in ax.spines.values():
            lado.set_visible(False)
    eixos[0].set_ylabel("Retorno total acumulado (identificação = 100)", color=TINTA2)
    eixos[0].plot([], [], color=FINA, lw=1.2, label="Cada episódio")
    eixos[0].plot([], [], color=AZUL, lw=2.4, label="Mediana do painel")
    eixos[0].plot([], [], color=LARANJA, lw=2.4, label="Computadores, identificado em maio de 2026 (dados até outubro)")
    fig.legend(*eixos[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.06, 0.9), ncol=3, frameon=False,
               labelcolor=TINTA)
    fig.suptitle("Trajetória dos setores antes e depois de uma alta forte, 1928 a 2026", x=0.067, y=0.965, ha="left",
                 fontsize=13, color=TINTA, fontweight="bold")
    fig.text(0.067, 0.015, "Escala logarítmica. A separação dos painéis usa o desfecho, desconhecido no momento da identificação. "
             "Fonte: Kenneth French; cálculo próprio.", color=TINTA2, fontsize=8.5)
    fig.subplots_adjust(left=0.067, right=0.985, top=0.79, bottom=0.14, wspace=0.08)
    fig.savefig(SAIDA / "fase4_trajetorias.png", dpi=150, facecolor=FUNDO, metadata={"Software": None})


if __name__ == "__main__":
    main()
