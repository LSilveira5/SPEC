"""Etapa A: replicação até 2012 (D51 a D53). Uso: python lab_ia/src/fase1.py"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dados import RAIZ, carregar  # noqa: E402
from episodios import Regras, frequencia, identificar  # noqa: E402

FIM_A, FIM_ARTIGO, FIM_DADOS = "2012-12", "2012-03", "2014-12"
SAIDA = RAIZ / "lab_ia" / "reports"
CENARIOS = {
    "Caso base": Regras(),
    "Cinco anos com limite de 100% (D47)": Regras(alta_5a=1.0),
    "Exigir 60 meses de dados (D48)": Regras(exigir_60=True),
    "Perda completada até t+48 (D49)": Regras(janela_queda=48),
    "Novo episódio só a partir de t0+25 (D50)": Regras(intervalo=25),
}


def main() -> None:
    ret, mercado, empresas = carregar(ate=FIM_DADOS)
    resumo = []
    for nome, regras in CENARIOS.items():
        ep = identificar(ret, mercado, empresas, regras, ate=FIM_A)
        for corte in (FIM_A, FIM_ARTIGO):
            resumo.append({"cenario": nome, "ate": corte, **frequencia(ep[ep["mes"] <= pd.Period(corte, "M")])})
        if nome == "Caso base":
            ep.to_csv(SAIDA / "fase1_episodios.csv", index=False, float_format="%.4f", lineterminator="\n")
            print(ep.to_string())
    tab = pd.DataFrame(resumo)
    tab.to_csv(SAIDA / "fase1_resumo.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(tab.to_string())


if __name__ == "__main__":
    main()
