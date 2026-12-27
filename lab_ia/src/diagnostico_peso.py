"""Diagnóstico posterior: peso dos setores de IA na base e maior alta relativa recente de semicondutores.

Não altera regra, resultado nem previsão. Uso: python lab_ia/src/diagnostico_peso.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dados  # noqa: E402
from episodios import Regras, condicao, medidas  # noqa: E402

MES = "2026-10"


def pesos(empresas, tamanho):
    """Parcela de cada setor no valor de mercado (empresas x tamanho médio), com os 49 setores no total."""
    valor = empresas * tamanho
    return valor.div(valor.sum(axis=1, skipna=False), axis=0)


if __name__ == "__main__":
    ret, mercado, n = dados.carregar(MES)      # confere os hashes
    texto = dados.texto_do_zip((dados.RAW / dados.SETORES).read_bytes())
    p = pesos(dados.ler_secao(texto, dados.SECAO_EMPRESAS), dados.ler_secao(texto, "Average Firm Size"))
    # O tamanho de cada mês acompanha o retorno do mês anterior: é o valor no início do mês.
    todos = dados.ler_secao(texto, dados.SECAO_RETORNO) / 100
    fim = p.loc[MES] * (1 + todos.loc[MES])
    fim /= fim.sum()
    for s in ("Hardw", "Chips"):
        print(f"{s}: {p.loc[MES, s]:.1%} no início de {MES}; {fim[s]:.1%} no fim (aproximado pelo retorno do mês)")
    med = medidas(ret, mercado, Regras())
    cond = condicao(med, n, Regras())["Chips"]
    exc = med["exc24"]["Chips"]
    for de in ("2013-01", "2023-01"):
        print(f"Chips, maior alta acima do mercado desde {de}: {exc.loc[de:].max():.1%} em {exc.loc[de:].idxmax()}; "
              f"meses em alta forte: {int(cond.loc[de:].sum())}")
