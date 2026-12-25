"""Fase 1 da v2: fontes, codigos, datas de crise, amostra de emergentes e portao.

Uso (na raiz do projeto):  .venv/Scripts/python src/v2/load.py

Nao treina modelos, nao calcula correlacao e nao compara variaveis com crises. Nada e
interpolado ou preenchido; a unica correcao e a unidade da Siria (D30). As contagens seguem SPEC_v2.md, secoes 3, 4 e 9.1;
onde a spec deixa o ponto em aberto, o caso base e a opcao CASO_BASE e as demais sao
mostradas em reports/v2/amostra_alternativas.csv.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "v2" / "raw"
REPORTS = ROOT / "reports" / "v2"
MANIFEST = RAW / "manifest.json"

CREDITO, DEFLATOR, POP = "FD.AST.PRVT.GD.ZS", "NY.GDP.DEFL.KD.ZG", "SP.POP.TOTL"
CODIGOS = [CREDITO, DEFLATOR, POP]

# nome local -> (url oficial, SHA-256 fixado)
FONTES = {
    "WDI_CSV.zip": (
        "https://databankfiles.worldbank.org/public/ddpext_download/WDI_CSV.zip",
        "f7354ba43bff804fcaf52592c6847b843501e6042cfdf7ae23f30dffd33a5ccb"),
    "OGHIST_2026_10_08.xlsx": (
        "https://ddh-openapi.worldbank.org/resources/DR0095334/download",
        "a4024eb8052150155034559daf053aabbc16336d8290efeb5629e6eeb6515a60"),
    "lv_wp2694.pdf": (
        "https://www.imf.org/-/media/files/publications/wp/2026/english/wpiea2026094-source-pdf.pdf",
        "266074fede721a5254b60b2c2800e68c996cf11305fcb42e8ed005845b1bebb1"),
    "WS_TC_csv_flat.zip": (
        "https://data.bis.org/static/bulk/WS_TC_csv_flat.zip",
        "b63b150dda1a9d84f30b398f0bbf2c2ca2bf785e987bd69fafe8d1f741526713"),
    "bis_credit_documentation.pdf": (
        "https://www.bis.org/pages/statistics/credit-private-documentation.pdf",
        "41ba5b4396b75eb72c898cd9f815c8ab4cf13eeba88ec5380a3061a3c0129018"),
}

ANO_PAINEL = (1960, 2025)
DATAS = (1970, 2025)          # periodo coberto pelas datas de crise (Laeven e Valencia)
T_MAX = 2023
POS_CRISE = 4
POP_MIN = 1_000_000
PORTAO = (30, 15)             # crises avaliaveis, paises com crise avaliavel
PAG_A1 = range(27, 32)        # paginas do PDF (1 = capa) da Tabela A1
PAG_T1 = 9                    # pagina do PDF da Tabela 1

# D30: o PIB do WDI da Siria esta na libra nova (100 antigas = 1 nova) e o credito, na antiga.
FATOR_SIRIA = 100
NOTA_SIRIA = r"redenominated its currency at a rate of 100 old Syrian pounds to one new Syrian pound"

# D31-D33 e D37: observacoes excluidas por problema documentado na fonte: (iso, t inicial, t final, decisao, motivo)
EXCLUSOES_FONTE = [
    ("IRN", ANO_PAINEL[0], ANO_PAINEL[1], "D31",
     "ano fiscal termina em março: o ano t inclui meses de t+1 (regra inviolável 1)"),
    ("ZWE", ANO_PAINEL[0], 2005, "D32", "PIB convertido por câmbio: o deflator não mede a inflação local"),
    ("ECU", 1988, 1995, "D32", "PIB convertido por câmbio: o deflator não mede a inflação local"),
    ("KWT", 2020, 2021, "D33", "crédito cai 95% em 2020 na própria fonte; a janela de dois anos cruza a quebra"),
    ("SLV", 1986, 1987, "D37", "PIB e crédito em dólar: a desvalorização de 1986 distorce a variação"),
]
# D34 e D39: quebras de serie conhecidas (ano da quebra; TJK 2006 = recuperacao); saem so como robustez, em t = ano e ano+1
QUEBRAS = {"KOR": (2001,), "MYS": (1990, 1992), "NZL": (1988,), "HUN": (1987,), "ZAF": (2002,),
           "TTO": (2001,), "POL": (2002, 2004), "TJK": (2004, 2006), "KGZ": (2007,), "JOR": (2008,)}
# D41: saltos do credito em 1979 e 1983 sem causa conhecida; saem so como robustez
NICARAGUA = (1979, 1980, 1983, 1984)

CASO_BASE = dict(pop="t", renda="primeira", defl_ausente="sai", lim_gatilho=True,
                 lim_crise=False, inflacao=40.0, datas="A1", armenia_lim=False, sem_alta=False,
                 excl_fonte=True, manter_zwe=False, sem_siria=False, sem_quebras=False,
                 sem_nicaragua=False)

# (nome, grupo, descricao, mudancas em relacao ao caso base)
CENARIOS = [
    ("base", "base", "caso base: D26 a D41", {}),
    ("a_pop_primeiro", "alternativa a D26", "populacao no primeiro ano disponivel (1960)", {"pop": "primeiro"}),
    ("a_pop_ultimo", "alternativa a D26", "populacao no ultimo ano disponivel (2025)", {"pop": "ultimo"}),
    ("b_renda_fy89", "alternativa a D27", "so a primeira classificacao publicada (FY89, dados de 1987)", {"renda": "fy89"}),
    ("c_defl_fica", "alternativa a D28", "deflator ausente em algum dos 3 anos: observacao fica", {"defl_ausente": "fica"}),
    ("d_lim_sem_gatilho", "alternativa a D28", "limitrofe nao dispara exclusao do inicio e 4 anos", {"lim_gatilho": False}),
    ("r_lim_como_crise", "robustez da spec", "limitrofe contada como crise", {"lim_crise": True}),
    ("r_inflacao_25", "robustez da spec", "limite de inflacao de 25%", {"inflacao": 25.0}),
    ("x_datas_tabela1", "informativo (divergencia no artigo)", "anos da Tabela 1/A2: Angola 2015, Gana 2015, Rep. do Congo 2018", {"datas": "T1"}),
    ("x_armenia_limitrofe", "informativo (duvida de leitura)", "Armenia 1994 ('4/') tratada como limitrofe", {"armenia_lim": True}),
    ("x_sem_alta_renda", "informativo (nao esta na spec)", "exclui tambem alta renda na primeira classificacao", {"sem_alta": True}),
    ("r_sem_siria", "robustez D30", "exclui a Siria", {"sem_siria": True}),
    ("r_mantem_zimbabue", "robustez D32", "mantem o Zimbabue com t ate 2005", {"manter_zwe": True}),
    ("r_sem_quebras", "robustez D34 e D39", "retira as quebras de serie conhecidas (t = ano e ano+1)", {"sem_quebras": True}),
    ("r_sem_nicaragua", "robustez D41", "retira a Nicaragua em t = 1979, 1980, 1983 e 1984", {"sem_nicaragua": True}),
    ("x_sem_exclusoes_fonte", "sensibilidade D31-D33 e D37", "sem nenhuma das exclusoes por problema na fonte",
     {"excl_fonte": False}),
]

ETAPAS = [
    ("E0", "painel: economias do WDI, t 1960-2025"),
    ("E1", "fora dos 18 paises da JST"),
    ("E2", "populacao de ao menos 1 milhao"),
    ("E3", "renda media ou alta (primeira classificacao)"),
    ("E4", "janela t+1..t+2 dentro de 1970-2025 e t <= 2023"),
    ("E5", "sem ano de inicio e quatro seguintes"),
    ("E6", "janela sem crise limitrofe"),
    ("E7", "deflator presente em t, t-1, t-2"),
    ("E8", "deflator ate o limite em t, t-1, t-2"),
    ("E9", "credito/PIB em t e em t-2"),
    ("E10", "sem problema documentado na fonte (D31-D33 e D37; nos cenarios de robustez, tambem D30, D34 ou D41)"),
]

# nome na Tabela A1 -> ISO3 (codigo do Banco Mundial)
ISO3 = {
    "Albania": "ALB", "Algeria": "DZA", "Angola": "AGO", "Argentina": "ARG", "Armenia": "ARM", "Austria": "AUT",
    "Azerbaijan": "AZE", "Bangladesh": "BGD", "Belarus": "BLR", "Belgium": "BEL", "Benin": "BEN", "Bolivia": "BOL",
    "Bosnia and Herzegovina": "BIH", "Brazil": "BRA", "Bulgaria": "BGR", "Burkina Faso": "BFA", "Burundi": "BDI",
    "Cameroon": "CMR", "Cape Verde": "CPV", "Central African Republic": "CAF", "Chad": "TCD", "Chile": "CHL",
    "China": "CHN", "Colombia": "COL", "Costa Rica": "CRI", "Cote d'Ivoire": "CIV", "Croatia": "HRV",
    "Cyprus": "CYP", "Czech Republic": "CZE", "Democratic Republic of Congo": "COD", "Denmark": "DNK",
    "Djibouti": "DJI", "Dominican Republic": "DOM", "Ecuador": "ECU", "Egypt": "EGY", "El Salvador": "SLV",
    "Equatorial Guinea": "GNQ", "Eritrea": "ERI", "Estonia": "EST", "Eswatini": "SWZ", "Finland": "FIN",
    "France": "FRA", "Georgia": "GEO", "Germany": "DEU", "Ghana": "GHA", "Greece": "GRC", "Guinea": "GIN",
    "Guinea-Bissau": "GNB", "Guyana": "GUY", "Haiti": "HTI", "Hungary": "HUN", "Iceland": "ISL", "India": "IND",
    "Indonesia": "IDN", "Ireland": "IRL", "Israel": "ISR", "Italy": "ITA", "Jamaica": "JAM", "Japan": "JPN",
    "Jordan": "JOR", "Kazakhstan": "KAZ", "Kenya": "KEN", "Korea": "KOR", "Kuwait": "KWT",
    "Kyrgyz Republic": "KGZ", "Latvia": "LVA", "Lebanon": "LBN", "Liberia": "LBR", "Lithuania": "LTU",
    "Luxembourg": "LUX", "Madagascar": "MDG", "Malaysia": "MYS", "Mali": "MLI", "Mauritania": "MRT",
    "Mexico": "MEX", "Moldova": "MDA", "Mongolia": "MNG", "Morocco": "MAR", "Mozambique": "MOZ", "Nepal": "NPL",
    "Netherlands": "NLD", "Nicaragua": "NIC", "Niger": "NER", "Nigeria": "NGA", "North Macedonia": "MKD",
    "Norway": "NOR", "Panama": "PAN", "Paraguay": "PRY", "Peru": "PER", "Philippines": "PHL", "Poland": "POL",
    "Portugal": "PRT", "Republic of Congo": "COG", "Romania": "ROU", "Russia": "RUS",
    "São Tomé and Príncipe": "STP", "Senegal": "SEN", "Sierra Leone": "SLE", "Slovak Republic": "SVK",
    "Slovenia": "SVN", "Spain": "ESP", "Sri Lanka": "LKA", "Sweden": "SWE", "Switzerland": "CHE",
    "Tajikistan": "TJK", "Tanzania": "TZA", "Thailand": "THA", "Togo": "TGO", "Tunisia": "TUN", "Türkiye": "TUR",
    "Uganda": "UGA", "Ukraine": "UKR", "United Kingdom": "GBR", "United States": "USA", "Uruguay": "URY",
    "Venezuela": "VEN", "Vietnam": "VNM", "Yemen": "YEM", "Zambia": "ZMB", "Zimbabwe": "ZWE",
}


def exigir(cond: bool, msg: str) -> None:
    if not cond:
        sys.exit("ERRO de validacao: " + msg)


def carregar_modulo(nome: str, caminho: Path):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- download

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def baixar() -> dict:
    """Baixa o que faltar e confere o SHA-256 de tudo. Divergencia interrompe."""
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else {}
    for nome, (url, esperado) in FONTES.items():
        destino = RAW / nome
        if not destino.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "research script (academic)"})
            try:
                with urllib.request.urlopen(req, timeout=600) as resp:
                    conteudo = resp.read()
            except OSError as e:
                sys.exit(f"ERRO: falha ao baixar {nome} de {url}: {e}. O site do FMI recusa clientes "
                         f"automaticos (403): baixe o arquivo pelo navegador e salve em {destino}. "
                         "Nenhuma fonte alternativa.")
            obtido = hashlib.sha256(conteudo).hexdigest()
            if obtido != esperado:
                sys.exit(f"ERRO: o arquivo servido por {url} mudou: {obtido} != {esperado}")
            destino.write_bytes(conteudo)
            manifest.pop(nome, None)
        obtido = sha256(destino)
        if obtido != esperado:
            sys.exit(f"ERRO: hash divergente em {destino}: {obtido} != {esperado}")
        if nome not in manifest:
            acesso = dt.date.fromtimestamp(destino.stat().st_mtime).isoformat()
            manifest[nome] = {"url": url, "sha256": obtido, "bytes": destino.stat().st_size, "acesso": acesso}
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True), "utf-8")
    return manifest


def conferir_jst() -> dict:
    """O arquivo da v1 e reutilizado sem novo download; so o hash e conferido."""
    v1 = carregar_modulo("load_v1", ROOT / "src" / "load.py")
    caminho = v1.RAW / "JSTdatasetR6.xlsx"
    exigir(caminho.exists(), f"arquivo da JST ausente em {caminho} (rode src/load.py da v1)")
    esperado = v1.FILES[caminho.name][1]
    exigir(sha256(caminho) == esperado, "hash da JST diverge do fixado na v1")
    reg = json.loads(v1.MANIFEST.read_text("utf-8"))[caminho.name]
    return {"arquivo": caminho.name, "url": reg["url"], "acesso": reg["acesso"], "sha256": esperado,
            "bytes": caminho.stat().st_size, "paises": list(v1.PAISES_DOC)}


# ---------------------------------------------------------------- Banco Mundial

def ler_zip(nome: str, membro: str, **kw) -> pd.DataFrame:
    with zipfile.ZipFile(RAW / nome) as z, z.open(membro) as f:
        return pd.read_csv(f, **kw)


def carregar_wdi() -> dict:
    paises = ler_zip("WDI_CSV.zip", "WDICountry.csv")
    paises = paises[paises["Region"].notna()].set_index("Country Code").sort_index()
    dados = ler_zip("WDI_CSV.zip", "WDICSV.csv")
    dados = dados[dados["Indicator Code"].isin(CODIGOS) & dados["Country Code"].isin(paises.index)]
    anos = [str(a) for a in range(ANO_PAINEL[0], ANO_PAINEL[1] + 1)]
    exigir(all(a in dados.columns for a in anos), "anos ausentes no WDI")
    longo = dados.melt(["Country Code", "Indicator Code"], anos, "year", "v")
    longo["year"] = longo["year"].astype(int)
    painel = longo.pivot(index=["Country Code", "year"], columns="Indicator Code", values="v")
    painel = painel.rename(columns={CREDITO: "credito_pct", DEFLATOR: "deflator", POP: "pop"}).reset_index()
    painel = painel.rename(columns={"Country Code": "iso"}).sort_values(["iso", "year"]).reset_index(drop=True)
    painel.columns.name = None

    # D30: conversao de unidade, valida so para o arquivo com o hash fixado e enquanto a nota existir
    exigir(sha256(RAW / "WDI_CSV.zip") == FONTES["WDI_CSV.zip"][1], "hash do WDI mudou: rever o fator da Siria (D30)")
    exigir(re.search(NOTA_SIRIA, str(paises.at["SYR", "Special Notes"])) is not None,
           "a nota da Siria no WDI nao menciona mais a redenominacao: rever o fator (D30)")
    painel["credito_pct_fonte"] = painel.credito_pct
    painel.loc[painel.iso == "SYR", "credito_pct"] /= FATOR_SIRIA
    painel["credito"] = painel.credito_pct / 100          # fracao do PIB

    series = ler_zip("WDI_CSV.zip", "WDISeries.csv").set_index("Series Code").loc[CODIGOS]
    notas_cs = ler_zip("WDI_CSV.zip", "WDIcountry-series.csv")
    notas_cs = notas_cs[notas_cs.SeriesCode.isin(CODIGOS)]
    rodape = ler_zip("WDI_CSV.zip", "WDIfootnote.csv", usecols=["CountryCode", "SeriesCode", "Year", "DESCRIPTION"])
    rodape = rodape[rodape.SeriesCode.isin(CODIGOS)].copy()
    rodape["year"] = rodape.Year.str[2:].astype(int)
    with zipfile.ZipFile(RAW / "WDI_CSV.zip") as z:
        data_base = "%04d-%02d-%02d" % z.getinfo("WDICSV.csv").date_time[:3]
    return {"paises": paises, "painel": painel, "series": series, "notas_cs": notas_cs,
            "rodape": rodape, "data_base": data_base}


def carregar_renda() -> dict:
    """Classificacao historica por renda (OGHIST). Devolve, por pais, a serie ano dos dados -> classe."""
    x = pd.read_excel(RAW / "OGHIST_2026_10_08.xlsx", sheet_name="Country Analytical History", header=None)
    exigir(str(x.iat[4, 2]) == "FY89" and int(x.iat[5, 2]) == 1987, "cabecalho da OGHIST mudou")
    anos = [int(a) for a in x.iloc[5, 2:] if pd.notna(a)]
    fy = [str(a) for a in x.iloc[4, 2:2 + len(anos)]]
    classes = {}
    for _, lin in x.iloc[6:].iterrows():
        if isinstance(lin[0], str):
            vals = [str(v).strip() if pd.notna(v) else ".." for v in lin.iloc[2:2 + len(anos)]]
            exigir(set(vals) <= {"L", "LM", "LM*", "UM", "H", ".."}, f"classe desconhecida: {set(vals)}")
            classes[lin[0]] = vals
    primeira = {}
    for iso, vals in classes.items():
        for ano, f, v in zip(anos, fy, vals):
            if v != "..":
                primeira[iso] = (v.rstrip("*"), ano, f)
                break
    return {"primeira": primeira, "fy89": {i: v[0].rstrip("*") for i, v in classes.items()},
            "serie": {i: [x.rstrip("*") for x in v] for i, v in classes.items()},
            "anos": anos, "fy": fy}


# ---------------------------------------------------------------- datas de crise

def extrair_crises() -> pd.DataFrame:
    """Extracao A: Tabela A1 do WP 26/94, lida do texto do PDF. Conferida visualmente nas paginas."""
    leitor = PdfReader(RAW / "lv_wp2694.pdf")
    linhas = []
    for pag in PAG_A1:
        nome = []
        for lin in leitor.pages[pag - 1].extract_text().split("\n"):
            lin = " ".join(lin.split())
            m = re.match(r"^(.*?)\s*\b((?:19|20)\d\d) ((?:19|20)\d\d|…)(?:\s|$)", lin)
            if m and not lin.startswith(("IMF", "INTERNATIONAL")):
                completo = " ".join(nome + ([m.group(1)] if m.group(1) else []))
                marca = re.search(r"\s(\d)/$", completo)
                pais = completo[:marca.start()] if marca else completo
                exigir(pais in ISO3, f"pais nao reconhecido na Tabela A1: {completo!r} (pagina {pag})")
                num = marca.group(1) if marca else ""
                nota = f"pagina impressa {pag - 2}"
                if num == "5":
                    nota += "; marca '5/' junto ao pais, lida como limitrofe (a legenda define limitrofe como 6/)"
                elif num:
                    nota += f"; marca '{num}/' junto ao pais, sem significado claro; NAO marcada como limitrofe"
                if pais == "Sri Lanka" and m.group(2) == "1989":
                    nota += "; Tabela A2 traz 'Sri Lanka Jun-05', sem linha correspondente na A1"
                linhas.append((pais, ISO3[pais], int(m.group(2)), int(num == "5"), pag, "A1", nota))
                nome = []
            elif re.fullmatch(r"[A-ZÀ-Ý][^\d/]*", lin) and lin not in ("Country",) and not lin.startswith(
                    ("IMF", "INTERNATIONAL", "Source", "Appendix", "Responses", "Output")):
                nome.append(lin)
            else:
                nome = []
    c = pd.DataFrame(linhas, columns=["pais_no_artigo", "iso3", "ano_inicio", "limitrofe", "pagina", "tabela", "nota"])

    # divergencias conhecidas entre a Tabela A1 e as Tabelas 1 e A2
    for iso, a1, t1 in [("AGO", 2016, 2015), ("GHA", 2017, 2015), ("COG", 2017, 2018)]:
        sel = (c.iso3 == iso) & (c.ano_inicio == a1)
        exigir(sel.sum() == 1, f"linha esperada ausente: {iso} {a1}")
        c.loc[sel, "nota"] += f"; DIVERGENCIA: Tabela 1 (p. {PAG_T1} do PDF) e Tabela A2 dizem {t1}"

    # totais declarados pelo proprio artigo
    exigir(len(c) == 164, f"artigo declara 164 episodios; extraidos {len(c)}")
    exigir(not c.duplicated(["iso3", "ano_inicio"]).any(), "episodio duplicado")
    n = c.iso3.value_counts()
    exigir(set(n[n > 2].index) == {"ARG", "TCD", "COD", "NIC", "UKR"} and n["ARG"] == 4,
           "paises com mais de duas crises divergem do texto")
    t1 = leitor.pages[PAG_T1 - 1].extract_text()
    for pais, ano in [("Nicaragua", 2018), ("Vietnam", 2022), ("Sri Lanka", 2023)]:
        exigir(f"{pais}*" in " ".join(t1.split()) and
               ((c.pais_no_artigo == pais) & (c.ano_inicio == ano) & (c.limitrofe == 1)).any(),
               f"limitrofe nova nao conferida: {pais} {ano}")
    exigir(c.ano_inicio.between(*DATAS).all(), "ano fora de 1970-2025")
    return c.sort_values(["iso3", "ano_inicio"]).reset_index(drop=True)


def conferir_extracao_b(a: pd.DataFrame) -> int:
    """Segunda extracao (feita as cegas, por leitura das imagens). Qualquer diferenca interrompe."""
    caminho = REPORTS / "amostra_crises_lv_extracao_B.csv"
    exigir(caminho.exists(), f"segunda extracao ausente: {caminho}")
    b = pd.read_csv(caminho, encoding="utf-8-sig")
    cols = ["pais_no_artigo", "iso3", "ano_inicio", "limitrofe"]
    exigir(set(cols) <= set(b.columns), "extracao B sem as colunas esperadas")

    def chaves(t: pd.DataFrame) -> list:
        return sorted((unicodedata.normalize("NFC", " ".join(str(p).split())), str(i), int(x), int(l))
                      for p, i, x, l in t[cols].itertuples(index=False, name=None))

    ka, kb = chaves(a), chaves(b)
    so_a, so_b = sorted(set(ka) - set(kb)), sorted(set(kb) - set(ka))
    exigir(ka == kb, f"extracoes A e B diferem ({len(ka)} x {len(kb)} linhas). So em A: {so_a}. So em B: {so_b}")
    return len(kb)


def datas_do_cenario(crises: pd.DataFrame, cfg: dict) -> tuple[dict, dict]:
    """(inicios sistemicos, inicios limitrofes) por pais, conforme o cenario."""
    c = crises.copy()
    if cfg["datas"] == "T1":
        for iso, a1, t1 in [("AGO", 2016, 2015), ("GHA", 2017, 2015), ("COG", 2017, 2018)]:
            c.loc[(c.iso3 == iso) & (c.ano_inicio == a1), "ano_inicio"] = t1
    if cfg["armenia_lim"]:
        c.loc[(c.iso3 == "ARM") & (c.ano_inicio == 1994), "limitrofe"] = 1
    if cfg["lim_crise"]:
        c["limitrofe"] = 0
    sist = {i: sorted(g.ano_inicio) for i, g in c[c.limitrofe == 0].groupby("iso3")}
    lim = {i: sorted(g.ano_inicio) for i, g in c[c.limitrofe == 1].groupby("iso3")}
    return sist, lim


# ---------------------------------------------------------------- amostra

def marcar(painel: pd.DataFrame, pares: set) -> np.ndarray:
    return np.fromiter((p in pares for p in zip(painel.iso, painel.year)), bool, len(painel))


def defasado(painel: pd.DataFrame, col: str, k: int) -> pd.Series:
    """Valor de `col` no ano t-k do mesmo pais (por ano calendario, nao por linha)."""
    ant = painel[["iso", "year", col]].copy()
    ant["year"] += k
    return painel[["iso", "year"]].merge(ant, on=["iso", "year"], how="left")[col].set_axis(painel.index)


def preparar(wdi: dict, renda: dict) -> pd.DataFrame:
    p = wdi["painel"].copy()
    for k in (1, 2):
        p[f"deflator_{k}"] = defasado(p, "deflator", k)
    p["credito_2"] = defasado(p, "credito", 2)
    p["d2_credito"] = p.credito - p.credito_2          # D8: diferenca simples, fracao
    p["pop_primeiro"] = p.iso.map(p.dropna(subset=["pop"]).groupby("iso")["pop"].first())
    p["pop_ultimo"] = p.iso.map(p.dropna(subset=["pop"]).groupby("iso")["pop"].last())
    p["classe"] = p.iso.map({i: v[0] for i, v in renda["primeira"].items()})
    p["classe_fy89"] = p.iso.map(renda["fy89"])
    return p


def exclusoes(cfg: dict) -> list:
    """Itens (iso, t inicial, t final, decisao, motivo) retirados na etapa E10 no cenario."""
    itens = []
    if cfg["excl_fonte"]:
        itens += [e for e in EXCLUSOES_FONTE if not (cfg["manter_zwe"] and e[0] == "ZWE")]
    if cfg["sem_siria"]:
        itens.append(("SYR", ANO_PAINEL[0], ANO_PAINEL[1], "D30", "robustez: Siria excluida"))
    if cfg["sem_quebras"]:
        itens += [(iso, a, a + 1, "D34/D39", f"robustez: quebra de serie em {a}")
                  for iso, anos in QUEBRAS.items() for a in anos]
    if cfg["sem_nicaragua"]:
        itens += [("NIC", t, t, "D41", "robustez: salto do credito sem causa conhecida") for t in NICARAGUA]
    return itens


def filtros(p: pd.DataFrame, jst: list, crises: pd.DataFrame, cfg: dict) -> tuple[list, pd.Series]:
    """Mascaras cumulativas E0..E10 (na ordem de ETAPAS) e o alvo y."""
    sist, lim = datas_do_cenario(crises, cfg)
    antes = {(i, a - k) for i, anos in sist.items() for a in anos for k in (1, 2)}
    janela = p.year.between(DATAS[0] - 1, DATAS[1] - 2)
    y = pd.Series(np.where(marcar(p, antes), 1.0, np.where(janela, 0.0, np.nan)), index=p.index)

    gatilho = {i: list(v) for i, v in sist.items()}
    if cfg["lim_gatilho"]:
        for i, v in lim.items():
            gatilho[i] = gatilho.get(i, []) + v
    pos = marcar(p, {(i, a + k) for i, anos in gatilho.items() for a in anos for k in range(POS_CRISE + 1)})
    com_lim = marcar(p, {(i, a - k) for i, anos in lim.items() for a in anos for k in (1, 2)})

    pop = p[{"t": "pop", "primeiro": "pop_primeiro", "ultimo": "pop_ultimo"}[cfg["pop"]]]
    classe = p["classe" if cfg["renda"] == "primeira" else "classe_fy89"]
    renda_ok = classe.isin(["LM", "UM", "H"] if not cfg["sem_alta"] else ["LM", "UM"])
    defl = p[["deflator", "deflator_1", "deflator_2"]]
    presente = defl.notna().all(axis=1) if cfg["defl_ausente"] == "sai" else pd.Series(True, index=p.index)

    passos = [
        pd.Series(True, index=p.index),
        ~p.iso.isin(jst),
        pop >= POP_MIN,
        renda_ok,
        janela & (p.year <= T_MAX),
        pd.Series(~pos, index=p.index),
        pd.Series(~com_lim, index=p.index),
        presente,
        ~(defl > cfg["inflacao"]).any(axis=1),
        p.d2_credito.notna(),
    ]
    fora = pd.Series(False, index=p.index)
    for iso, ini, fim, _, _ in exclusoes(cfg):
        fora |= (p.iso == iso) & p.year.between(ini, fim)
    passos.append(~fora)
    mascaras, m = [], pd.Series(True, index=p.index)
    for passo in passos:
        m = m & passo
        mascaras.append(m)
    exigir(len(mascaras) == len(ETAPAS), "numero de etapas divergente")
    return mascaras, y


def anos_por_pais(p: pd.DataFrame, mask: pd.Series) -> set:
    return set(zip(p.iso[mask], p.year[mask]))


def crises_na(obs: set, sist: dict) -> set:
    """Crises sistemicas com ao menos uma observacao t = inicio-1 ou inicio-2 no conjunto."""
    return {(i, a) for i, anos in sist.items() for a in anos if (i, a - 1) in obs or (i, a - 2) in obs}


def resumo(p: pd.DataFrame, mask: pd.Series, y: pd.Series, sist: dict) -> dict:
    cr = crises_na(anos_por_pais(p, mask), sist)
    return {"obs": int(mask.sum()), "y1": int((y[mask] == 1).sum()), "crises": len(cr),
            "paises_com_crise": len({i for i, _ in cr}), "paises": int(p.iso[mask].nunique())}


def secao6(p: pd.DataFrame, mask: pd.Series, sist: dict) -> dict:
    """So contagem de datas: primeira origem T e crises no treino e no periodo de avaliacao."""
    obs = anos_por_pais(p, mask)
    for T in range(DATAS[0], T_MAX + 1):
        treino = crises_na({(i, t) for i, t in obs if t <= T - 2}, sist)
        if len(treino) >= 10:
            aval = crises_na({(i, t) for i, t in obs if t >= T}, sist)
            return {"T": T, "crises_treino": len(treino), "crises_avaliacao": len(aval),
                    "paises_avaliacao": len({i for i, _ in aval}), "crises_nos_dois": len(treino & aval),
                    "obs_avaliacao": sum(t >= T for _, t in obs)}
    return {"T": None, "crises_treino": 0, "crises_avaliacao": 0, "paises_avaliacao": 0,
            "crises_nos_dois": 0, "obs_avaliacao": 0}


def rodar_cenario(p, jst, crises, mudancas: dict) -> dict:
    cfg = {**CASO_BASE, **mudancas}
    mascaras, y = filtros(p, jst, crises, cfg)
    sist, _ = datas_do_cenario(crises, cfg)
    final = mascaras[-1]
    r = resumo(p, final, y, sist)
    s6 = secao6(p, final, sist)
    sem = resumo(p, final & ~p.year.between(1995, 1997), y, sist)
    r.update({
        "portao_crises": "sim" if r["crises"] >= PORTAO[0] else "nao",
        "portao_paises": "sim" if r["paises_com_crise"] >= PORTAO[1] else "nao",
        "portao": "sim" if r["crises"] >= PORTAO[0] and r["paises_com_crise"] >= PORTAO[1] else "nao",
        **{f"s6_{k}": v for k, v in s6.items()},
        **{f"sem9597_{k}": v for k, v in sem.items()},
    })
    return r


# ---------------------------------------------------------------- tabelas

def tabela_filtros(p, jst, crises) -> pd.DataFrame:
    linhas = []
    for nome, _, _, mud in CENARIOS:
        cfg = {**CASO_BASE, **mud}
        mascaras, y = filtros(p, jst, crises, cfg)
        sist, _ = datas_do_cenario(crises, cfg)
        ant = None
        for (cod, desc), m in zip(ETAPAS, mascaras):
            r = resumo(p, m, y, sist)
            linhas.append({"cenario": nome, "etapa": cod, "descricao": desc, **r,
                           "obs_removidas": 0 if ant is None else ant["obs"] - r["obs"],
                           "y1_removidos": 0 if ant is None else ant["y1"] - r["y1"],
                           "crises_perdidas": 0 if ant is None else ant["crises"] - r["crises"]})
            ant = r
    return pd.DataFrame(linhas)


def tabela_por_pais(p, jst, crises, nomes: pd.Series) -> pd.DataFrame:
    mascaras, y = filtros(p, jst, crises, CASO_BASE)
    sist, _ = datas_do_cenario(crises, CASO_BASE)
    obs = {cod: m for (cod, _), m in zip(ETAPAS, mascaras)}
    tem = {cod: crises_na(anos_por_pais(p, m), sist) for cod, m in obs.items()}
    linhas = []
    for iso in sorted(p.iso.unique()):
        do_pais = p.iso == iso
        for cod, desc in ETAPAS:
            sel = obs[cod] & do_pais
            linhas.append((iso, nomes[iso], cod, desc, int(sel.sum()), int((y[sel] == 1).sum()),
                           sum(c[0] == iso for c in tem[cod])))
    return pd.DataFrame(linhas, columns=["iso", "pais", "etapa", "descricao", "obs", "y1", "crises"])


def fmt(v) -> str:
    return "ausente" if pd.isna(v) else f"{v:.1f}"


def razao(etapa: str, lin, iso: str, t: int, cfg: dict, sist: dict, lim: dict) -> str:
    if etapa == "E1":
        return "pais da JST"
    if etapa == "E2":
        return "populacao ausente" if pd.isna(lin["pop"]) else f"populacao {lin['pop']:.0f}"
    if etapa == "E3":
        if pd.isna(lin.classe):
            return "sem classificacao de renda"
        return f"primeira classificacao {lin.classe}"
    if etapa == "E4":
        return "fora do intervalo de t"
    if etapa == "E5":
        ant = [f"{a}" for a in sist.get(iso, []) if a <= t <= a + POS_CRISE]
        ant += [f"{a} (limitrofe)" for a in lim.get(iso, []) if a <= t <= a + POS_CRISE and cfg["lim_gatilho"]]
        return "inicio ou pos-crise de " + ", ".join(ant)
    if etapa == "E6":
        return "janela com limitrofe " + ", ".join(str(a) for a in lim.get(iso, []) if a - 2 <= t <= a - 1)
    if etapa == "E7":
        return "deflator ausente em " + ",".join(
            str(t - k) for k, c in enumerate(["deflator", "deflator_1", "deflator_2"]) if pd.isna(lin[c]))
    if etapa == "E8":
        return "deflator acima do limite: " + ", ".join(
            f"{t - k}={lin[c]:.1f}%" for k, c in enumerate(["deflator", "deflator_1", "deflator_2"])
            if lin[c] > cfg["inflacao"])
    if etapa == "E9":
        return "credito ausente em " + ",".join(
            str(a) for a, c in [(t, "credito"), (t - 2, "credito_2")] if pd.isna(lin[c]))
    exigir(etapa == "E10", f"etapa sem motivo definido: {etapa}")
    return "; ".join(f"{motivo} ({dec})" for i, ini, fim, dec, motivo in exclusoes(cfg)
                     if i == iso and ini <= t <= fim)


def crises_perdidas(p, jst, crises, nomes: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Uma linha por crise: perdidas (primeiro filtro que a eliminou) e avaliaveis."""
    mascaras, _ = filtros(p, jst, crises, CASO_BASE)
    sist, lim = datas_do_cenario(crises, CASO_BASE)
    idx = {(i, t): k for k, i, t in zip(p.index, p.iso, p.year)}
    descr = dict(ETAPAS)
    perdidas, aval = [], []
    for iso in sorted(sist):
        for a in sist[iso]:
            vivos = [t for t in (a - 2, a - 1) if (iso, t) in idx]
            motivos = []
            for (cod, _), m in zip(ETAPAS[1:], mascaras[1:]):
                saem = [t for t in vivos if not m[idx[(iso, t)]]]
                motivos += [f"t={t}: {razao(cod, p.loc[idx[(iso, t)]], iso, t, CASO_BASE, sist, lim)} [{cod}]"
                            for t in saem]
                vivos = [t for t in vivos if t not in saem]
                if not vivos:
                    perdidas.append((iso, nomes.get(iso, iso), a, cod, descr[cod], "; ".join(motivos)))
                    break
            else:
                aval.append((iso, nomes.get(iso, iso), a, len(vivos), " ".join(map(str, vivos)),
                             "; ".join(motivos)))
    return (pd.DataFrame(perdidas, columns=["iso", "pais", "inicio", "etapa", "filtro", "motivo"]),
            pd.DataFrame(aval, columns=["iso", "pais", "inicio", "n_obs_pre_crise", "t_na_amostra",
                                        "observacoes_que_sairam"]))


def tabela_alternativas(p, jst, crises) -> pd.DataFrame:
    return pd.DataFrame([{"cenario": nome, "grupo": grupo, "descricao": desc,
                          **rodar_cenario(p, jst, crises, mud)} for nome, grupo, desc, mud in CENARIOS])


def gravar(df: pd.DataFrame, nome: str) -> None:
    df.to_csv(REPORTS / nome, index=False, encoding="utf-8", lineterminator="\n", float_format="%.6g")


def main() -> None:
    manifest = baixar()
    jst_info = conferir_jst()
    jst = jst_info["paises"]
    wdi = carregar_wdi()
    renda = carregar_renda()
    crises = extrair_crises()
    n_b = conferir_extracao_b(crises)
    exigir(set(crises.iso3) <= set(wdi["paises"].index), "crise em pais ausente do WDI")
    p = preparar(wdi, renda)
    nomes = wdi["paises"]["Short Name"]
    REPORTS.mkdir(parents=True, exist_ok=True)

    gravar(crises, "amostra_crises_lv_extracao_A.csv")
    filt = tabela_filtros(p, jst, crises)
    perd, aval = crises_perdidas(p, jst, crises, nomes)
    alt = tabela_alternativas(p, jst, crises)
    base = filt[(filt.cenario == "base")]
    n_sist = int((crises.limitrofe == 0).sum())
    exigir(len(perd) + len(aval) == n_sist, "perdidas + avaliaveis != crises sistemicas")
    exigir(len(aval) == base.iloc[-1].crises, "avaliaveis divergem da tabela de filtros")
    exigir(base.iloc[0].crises == n_sist, "E0 nao contem todas as crises")
    for _, g in filt.groupby("cenario"):
        exigir(g.obs.iloc[0] - g.obs_removidas.sum() == g.obs.iloc[-1], "obs nao somam")
        exigir(g.crises.iloc[0] - g.crises_perdidas.sum() == g.crises.iloc[-1], "crises nao somam")
    gravar(filt, "amostra_filtros.csv")
    gravar(tabela_por_pais(p, jst, crises, nomes), "amostra_por_pais.csv")
    gravar(perd, "amostra_crises_perdidas.csv")
    gravar(aval, "amostra_crises_avaliaveis.csv")
    gravar(alt, "amostra_alternativas.csv")

    rel = carregar_modulo("load_relatorio", Path(__file__).with_name("load_relatorio.py"))
    rel.gerar(sys.modules[__name__], {
        "manifest": manifest, "jst": jst_info, "wdi": wdi, "renda": renda, "crises": crises, "painel": p,
        "filtros": filt, "perdidas": perd, "n_extracao_b": n_b, "avaliaveis": aval, "alternativas": alt, "nomes": nomes})
    b = alt.iloc[0]
    print(f"caso base: obs={b.obs} y1={b.y1} crises_avaliaveis={b.crises} paises_com_crise={b.paises_com_crise} "
          f"paises={b.paises} portao={b.portao}")


if __name__ == "__main__":
    main()
