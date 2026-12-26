"""Diagnóstico POSTERIOR aos resultados, sem efeito no caso base: quanto a lista de episódios muda se as
carteiras forem um pouco diferentes?

O artigo monta carteiras próprias, com correlação mensal de 97,6% com as de French. Aqui somamos aos retornos
de French um ruído SIMULADO, independente entre setores e meses, com essa correlação, e refazemos a etapa A.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import carregar  # noqa: E402
from episodios import frequencia, identificar  # noqa: E402
from fase1 import FIM_A, FIM_DADOS, SAIDA  # noqa: E402
from fase1_diferencas import casar  # noqa: E402

CORRELACAO, REPLICAS, SEMENTE = 0.976, 500, 20261226


def main() -> None:
    ret, mercado, empresas = carregar(ate=FIM_DADOS)
    base = identificar(ret, mercado, empresas, ate=FIM_A)
    escala = ret.std() * np.sqrt(1 / CORRELACAO**2 - 1)
    rng = np.random.default_rng(SEMENTE)
    linhas = []
    for _ in range(REPLICAS):
        alt = (ret + rng.standard_normal(ret.shape) * escala.to_numpy()).clip(lower=-0.99)
        ep = identificar(alt, mercado, empresas, ate=FIM_A)
        pares = casar(ep, base)
        iguais = sum(ep.queda[i] == base.queda[j] for i, j, _ in pares)
        f = frequencia(ep)
        linhas.append({"episodios": f["episodios"], "frequencia": f["frequencia"], "em_comum": len(pares),
                       "mesmo_desfecho": iguais / len(pares)})
    t = pd.DataFrame(linhas)
    q = t.quantile([0.05, 0.5, 0.95])
    q.to_csv(SAIDA / "fase1_ruido.csv", index_label="quantil", float_format="%.4f", lineterminator="\n")
    print(q, "\nentre 35 e 45:", ((t.episodios >= 35) & (t.episodios <= 45)).mean(),
          "\nfrequência abaixo de 45%:", (t.frequencia < 0.45).mean())


if __name__ == "__main__":
    main()
