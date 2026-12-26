"""Download, conferência e leitura das tabelas de Kenneth French (D54).

Uso: python lab_ia/src/dados.py [--versao-nova]
Os dados ficam em data/lab_ia/raw, fora do git. Só URL, hash e data são versionados.
"""
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "lab_ia" / "raw"
FONTES = RAIZ / "lab_ia" / "fontes.json"
BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
SETORES = "49_Industry_Portfolios_CSV.zip"
FATORES = "F-F_Research_Data_Factors_CSV.zip"
SECAO_RETORNO = "Average Value Weighted Returns -- Monthly"
SECAO_EMPRESAS = "Number of Firms in Portfolios"
AUSENTES = (-99.99, -999.0)


def sha256(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()


def baixar(versao_nova: bool = False) -> None:
    """Baixa o que faltar e confere o hash com o registrado em fontes.json."""
    RAW.mkdir(parents=True, exist_ok=True)
    reg = json.loads(FONTES.read_text(encoding="utf-8")) if FONTES.exists() else {}
    for nome in (SETORES, FATORES):
        destino = RAW / nome
        if destino.exists() and not versao_nova:
            conteudo = destino.read_bytes()
        else:
            req = urllib.request.Request(BASE + nome, headers={"User-Agent": "research script (academic)"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                conteudo = resp.read()
        obtido = sha256(conteudo)
        if nome in reg and reg[nome]["sha256"] != obtido and not versao_nova:
            raise ValueError(f"{nome}: hash diferente do registrado. O site substitui os arquivos todo mês; "
                             "use --versao-nova para aceitar, sabendo que os resultados podem mudar.")
        destino.write_bytes(conteudo)
        if nome not in reg or reg[nome]["sha256"] != obtido:
            linha1 = texto_do_zip(conteudo).splitlines()[0].strip()
            reg[nome] = {"url": BASE + nome, "sha256": obtido, "acesso": date.today().isoformat(), "versao": linha1}
    FONTES.write_text(json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def texto_do_zip(conteudo: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(conteudo)) as z:
        nomes = z.namelist()
        if len(nomes) != 1:
            raise ValueError(f"zip com {len(nomes)} arquivos, esperado 1")
        return z.read(nomes[0]).decode("latin-1")


def ler_secao(texto: str, titulo: str | None) -> pd.DataFrame:
    """Lê uma tabela mensal (índice AAAAMM). Com titulo None, lê a primeira do arquivo."""
    linhas = texto.splitlines()
    if titulo is None:
        i = next(k for k, l in enumerate(linhas) if l.startswith(","))
    else:
        achadas = [k for k, l in enumerate(linhas) if l.strip() == titulo]
        if len(achadas) != 1:
            raise ValueError(f"seção {titulo!r} encontrada {len(achadas)} vezes")
        i = achadas[0] + 1
    colunas = [c.strip() for c in linhas[i].split(",")[1:]]
    datas, valores = [], []
    for l in linhas[i + 1:]:
        partes = [p.strip() for p in l.split(",")]
        if len(partes[0]) != 6 or not partes[0].isdigit():
            break
        if len(partes) != len(colunas) + 1:
            raise ValueError(f"linha {partes[0]} com {len(partes)} campos")
        datas.append(partes[0])
        valores.append([float(p) for p in partes[1:]])
    idx = pd.PeriodIndex([f"{d[:4]}-{d[4:]}" for d in datas], freq="M")
    df = pd.DataFrame(valores, index=idx, columns=colunas)
    if not df.index.equals(pd.period_range(idx[0], idx[-1], freq="M")):
        raise ValueError("meses faltando ou fora de ordem")
    return df.mask(df.isin(AUSENTES))


def carregar(ate: str | None = None) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame]:
    """Retornos dos 48 setores, retorno do mercado (em fração) e número de empresas, até o mês `ate`."""
    reg = json.loads(FONTES.read_text(encoding="utf-8"))
    textos = {}
    for nome in (SETORES, FATORES):
        conteudo = (RAW / nome).read_bytes()
        if sha256(conteudo) != reg[nome]["sha256"]:
            raise ValueError(f"{nome}: hash diferente do registrado")
        textos[nome] = texto_do_zip(conteudo)
    ret = ler_secao(textos[SETORES], SECAO_RETORNO) / 100
    n = ler_secao(textos[SETORES], SECAO_EMPRESAS)
    fat = ler_secao(textos[FATORES], None) / 100
    if ret.shape[1] != 49 or list(ret.columns) != list(n.columns) or "Other" not in ret:
        raise ValueError("setores diferentes do esperado")
    if not (ret.index.equals(n.index) and ret.index.equals(fat.index)):
        raise ValueError("períodos diferentes entre as tabelas")
    mercado = fat["Mkt-RF"] + fat["RF"]
    if mercado.isna().any():
        raise ValueError("retorno do mercado com mês ausente")
    ret, n = ret.drop(columns="Other"), n.drop(columns="Other")
    return ret.loc[:ate], mercado.loc[:ate], n.loc[:ate]


if __name__ == "__main__":
    baixar("--versao-nova" in sys.argv[1:])
    print(FONTES.read_text(encoding="utf-8"))
