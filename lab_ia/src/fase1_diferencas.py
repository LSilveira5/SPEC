"""Compara os episódios da etapa A com a Tabela 1 do artigo (D53). Só descreve; não muda regra.

Casamento: mesmo setor, com diferença de até 12 meses, do par mais próximo para o mais distante.
Uso: python lab_ia/src/fase1_diferencas.py, depois de fase1.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import RAIZ, carregar  # noqa: E402
from episodios import Regras, condicao, medidas  # noqa: E402
from fase1 import FIM_DADOS, SAIDA  # noqa: E402


def casar(nossos: pd.DataFrame, artigo: pd.DataFrame, folga: int = 12) -> list[tuple[int, int, int]]:
    pares = sorted((abs((a.mes - n.mes).n), i, j) for i, n in nossos.iterrows() for j, a in artigo.iterrows()
                   if a.setor == n.setor and abs((a.mes - n.mes).n) <= folga)
    usados_i, usados_j, saida = set(), set(), []
    for d, i, j in pares:
        if i not in usados_i and j not in usados_j:
            usados_i.add(i)
            usados_j.add(j)
            saida.append((i, j, (nossos.mes[i] - artigo.mes[j]).n))
    return saida


def main() -> None:
    nossos = pd.read_csv(SAIDA / "fase1_episodios.csv")
    artigo = pd.read_csv(RAIZ / "lab_ia" / "referencia_artigo.csv")
    for t in (nossos, artigo):
        t["mes"] = pd.PeriodIndex(t["mes"], freq="M")
        t["queda"] = t["queda"].astype(bool)
    pares = casar(nossos, artigo)
    ret, mercado, empresas = carregar(ate=FIM_DADOS)
    med = medidas(ret, mercado, Regras())
    cond = condicao(med, empresas, Regras())
    linhas = []
    for i, j, d in pares:
        linhas.append({"situacao": "nos dois", "setor": nossos.setor[i], "mes_nosso": nossos.mes[i],
                       "mes_artigo": artigo.mes[j], "queda_nossa": nossos.queda[i], "queda_artigo": artigo.queda[j]})
    for i in sorted(set(nossos.index) - {p[0] for p in pares}):
        n = nossos.loc[i]
        ate = n.mes + 23
        linhas.append({"situacao": "só nosso", "setor": n.setor, "mes_nosso": n.mes, "queda_nossa": n.queda,
                       "acima_mercado_max": med["exc24"][n.setor].loc[n.mes:ate].max(), "bruto_max": n.ret_24m,
                       "ret_60m": n.ret_60m, "empresas": n.empresas,
                       "meses_com_condicao": int(cond[n.setor].loc[n.mes:ate].sum())})
    for j in sorted(set(artigo.index) - {p[1] for p in pares}):
        a = artigo.loc[j]
        jan = slice(a.mes - 12, a.mes + 12)
        k = med["exc24"][a.setor].loc[jan].idxmax()
        linhas.append({"situacao": "só artigo", "setor": a.setor, "mes_artigo": a.mes, "queda_artigo": a.queda,
                       "mes_mais_proximo": k, "acima_mercado_max": med["exc24"][a.setor][k],
                       "bruto_max": med["r24"][a.setor][k], "ret_60m": med["r60"][a.setor][k],
                       "empresas": empresas[a.setor][k], "meses_com_condicao": int(cond[a.setor].loc[jan].sum())})
    t = pd.DataFrame(linhas)
    t.to_csv(SAIDA / "fase1_comparacao.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(t.to_string())


if __name__ == "__main__":
    main()
