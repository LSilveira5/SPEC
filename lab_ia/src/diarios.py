"""Retornos diários dos 49 setores, usados só na variável de volatilidade (D63).

Uso: python lab_ia/src/diarios.py   (baixa o que faltar e registra em fontes.json)
"""
import json
import urllib.request
from datetime import date

import pandas as pd

import dados

DIARIO = "49_Industry_Portfolios_daily_CSV.zip"
SECAO = "Average Value Weighted Returns -- Daily"


def baixar() -> None:
    reg = json.loads(dados.FONTES.read_text(encoding="utf-8"))
    destino = dados.RAW / DIARIO
    if destino.exists():
        conteudo = destino.read_bytes()
    else:
        req = urllib.request.Request(dados.BASE + DIARIO, headers={"User-Agent": "research script (academic)"})
        with urllib.request.urlopen(req, timeout=300) as resp:
            conteudo = resp.read()
    obtido = dados.sha256(conteudo)
    if DIARIO in reg and reg[DIARIO]["sha256"] != obtido:
        raise ValueError(f"{DIARIO}: hash diferente do registrado")
    destino.write_bytes(conteudo)
    if DIARIO not in reg:
        linha1 = dados.texto_do_zip(conteudo).splitlines()[0].strip()
        reg[DIARIO] = {"url": dados.BASE + DIARIO, "sha256": obtido, "acesso": date.today().isoformat(),
                       "versao": linha1}
        dados.FONTES.write_text(json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def ler_diario(texto: str) -> pd.DataFrame:
    """Tabela diária ponderada por valor, em fração, sem "Other"."""
    linhas = texto.splitlines()
    achadas = [k for k, l in enumerate(linhas) if l.strip() == SECAO]
    if len(achadas) != 1:
        raise ValueError(f"seção {SECAO!r} encontrada {len(achadas)} vezes")
    i = achadas[0] + 1
    colunas = [c.strip() for c in linhas[i].split(",")[1:]]
    datas, valores = [], []
    for l in linhas[i + 1:]:
        partes = [p.strip() for p in l.split(",")]
        if len(partes[0]) != 8 or not partes[0].isdigit():
            break
        if len(partes) != len(colunas) + 1:
            raise ValueError(f"linha {partes[0]} com {len(partes)} campos")
        datas.append(partes[0])
        valores.append([float(p) for p in partes[1:]])
    df = pd.DataFrame(valores, index=pd.to_datetime(datas, format="%Y%m%d"), columns=colunas)
    if not (df.index.is_monotonic_increasing and df.index.is_unique):
        raise ValueError("dias fora de ordem ou repetidos")
    return df.mask(df.isin(dados.AUSENTES)).drop(columns="Other") / 100


def carregar_diario() -> pd.DataFrame:
    reg = json.loads(dados.FONTES.read_text(encoding="utf-8"))
    conteudo = (dados.RAW / DIARIO).read_bytes()
    if dados.sha256(conteudo) != reg[DIARIO]["sha256"]:
        raise ValueError(f"{DIARIO}: hash diferente do registrado")
    return ler_diario(dados.texto_do_zip(conteudo))


if __name__ == "__main__":
    baixar()
    print(dados.FONTES.read_text(encoding="utf-8"))
