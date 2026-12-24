"""Fase 1: download, conferencia da JST R6 e tabela de amostra.

Uso (na raiz do projeto):  .venv/Scripts/python src/load.py

Nao treina modelos nem relaciona variaveis com crises. Nada e interpolado,
preenchido ou corrigido: valores suspeitos sao listados, e so os casos de
EXCLUSOES (D12 de DECISIONS.md) saem da amostra.

Dados: Jorda, Schularick e Taylor (2017), JST Macrohistory Database R6,
licenca CC BY-NC-SA 4.0 (uso nao comercial, com atribuicao).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"
MANIFEST = RAW / "manifest.json"

SITE = "https://www.macrohistory.net"
PAGINA = SITE + "/database/"
# O site oficial redireciona (302) os arquivos para este host.
HOSTS = {"www.macrohistory.net", "sfff5b3ac9317c4be.jimcontent.com"}
FILES = {
    "JSTdatasetR6.xlsx": (
        SITE + "/app/download/9834512569/JSTdatasetR6.xlsx?t=1763503850",
        "c1bb91fe56ea50d4f27af5c0fc897d481e89ae38ce41eaecab62134c9354981d",
    ),
    "JST_documentationR6.pdf": (
        SITE + "/app/download/9834516169/JST_documentationR6.pdf?t=1676279836",
        "36b428724246409f52b760d7803bc05a1281677abc7a67d28567a21c1c44e1f2",
    ),
    "JSTcrisis_chronology.pdf": (
        SITE + "/app/download/9844625569/JSTcrisis_chronology.pdf?t=1616702593",
        "2b1a36a933883f253acef98ee3cf83f5eb9e51eb98e2becab084702bbf7a8468",
    ),
}

GUERRAS = [(1914, 1918), (1939, 1945)]
ORIGEM = 1970
PRINCIPAL = ["d2_credito", "inclinacao", "d2_credito_outros", "inclinacao_outros"]
EXTRAS = ["d2_imoveis_real", "ca_pib", "inflacao"]
ETAPAS = [
    ("E0", "base bruta"),
    ("E1", "sem pos-crise"),
    ("E2", "sem guerras"),
    ("E3", "sem os 2 ultimos anos (h=3: 3)"),
    ("E4", "rotulo observavel (crisisJST ausente)"),
    ("E4b", "sem dado posterior a t (D12)"),
    ("E5", "conjunto principal"),
    ("E6", "conjunto ampliado"),
]
CENARIOS = [("base_h2_pos4", 2, 4), ("robustez_h3_pos4", 3, 4), ("robustez_h2_pos2", 2, 2)]


# Exclusoes (DECISIONS.md, D12 e D13): a variavel propria em t usa dado posterior a t por construcao
# da fonte. Unica lista; as Fases 2-4 devem obte-la daqui (via `variaveis`). Nao corrige nem altera o
# bruto: a variavel derivada fica ausente para o proprio pais e para a media dos outros, e a observacao
# (iso, t) sai da amostra (etapa E4b). Em t+2 o valor de t segue em uso (D13). `pagina` e da documentacao R6.
EXCLUSOES = [
    {"iso": "FIN", "variavel": "inclinacao", "origem": "stir", "anos": tuple(range(1987, 2014)), "pagina": 64,
     "motivo": "defasagem da fonte: stir do ano t e o de t+1"},
    {"iso": "ITA", "variavel": "d2_credito", "origem": "tloans", "anos": (1989,), "pagina": 110,
     "motivo": "componente de tloans e a media de 1988 e 1990"},
    {"iso": "IRL", "variavel": "d2_credito", "origem": "tloans", "anos": (1970,), "pagina": 103,
     "motivo": "interpolacao linear entre 1969 e 1971"},
]
# Robustez: stir da FIN em t = valor que a base registra em t-1 (t=1987 ausente; 2014+ original).
REALINHAR = {"iso": "FIN", "anos": (1987, 2013)}


# ---------------------------------------------------------------- download

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def baixar() -> dict:
    """Baixa o que faltar e confere o SHA-256 de tudo. Divergencia interrompe."""
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else {}
    for nome, (url, esperado) in FILES.items():
        destino = RAW / nome
        if not destino.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                final = resp.geturl()
                if urlparse(final).hostname not in HOSTS:
                    sys.exit(f"ERRO: redirecionamento para host inesperado: {final}")
                conteudo = resp.read()
            obtido = hashlib.sha256(conteudo).hexdigest()
            if obtido != esperado:
                sys.exit(f"ERRO: hash divergente no download de {nome}: {obtido} != {esperado}")
            destino.write_bytes(conteudo)
            manifest[nome] = {"url": url, "url_final": final, "sha256": obtido,
                              "bytes": len(conteudo), "acesso": dt.date.today().isoformat()}
            MANIFEST.write_text(json.dumps(manifest, indent=2), "utf-8")
        obtido = sha256(destino)
        if obtido != esperado:
            sys.exit(f"ERRO: hash divergente em {destino}: {obtido} != {esperado}")
        if nome not in manifest:
            sys.exit(f"ERRO: {nome} sem registro em {MANIFEST}; apague o arquivo para baixar de novo.")
    return manifest


# ---------------------------------------------------------------- validacao

def carregar_bruto() -> pd.DataFrame:
    destino = RAW / "JSTdatasetR6.xlsx"
    if sha256(destino) != FILES[destino.name][1]:
        sys.exit("ERRO: hash divergente na base.")
    return pd.read_excel(destino).sort_values(["iso", "year"]).reset_index(drop=True)


def exigir(cond: bool, msg: str) -> None:
    if not cond:
        sys.exit("ERRO de validacao: " + msg)


def paginas_pdf(nome: str) -> list[str]:
    leitor = PdfReader(RAW / nome)
    out = []
    for p in leitor.pages:
        t = unicodedata.normalize("NFKC", p.extract_text() or "").replace("–", "-")
        out.append("\n".join(" ".join(l.split()) for l in t.split("\n")))
    return out


PAISES_DOC = ["AUS", "BEL", "CAN", "DNK", "FIN", "FRA", "DEU", "IRL", "ITA", "JPN",
              "NLD", "NOR", "PRT", "ESP", "SWE", "CHE", "GBR", "USA"]

# codigo -> (rotulo exato na pagina 6, unidade, regex do titulo das secoes por pais)
CODIGOS = {
    "iso": ("ISO 3-letter code", "codigo de 3 letras", None),
    "year": ("Year", "ano", None),
    "crisisJST": ("Systemic financial crises (0-1 dummy); included since R5", "0/1", None),
    "tloans": ("Total loans to non-financial private sector (nominal, local currency)",
               "moeda local, nominal (escala por pais)", r"^Total loans to non-financial"),
    "gdp": ("GDP (nominal, local currency)", "moeda local, nominal (escala por pais)", r"^GDP ?\("),
    "stir": ("Short-term interest rate (nominal, percent per year)", "% ao ano", r"^Short-term interest rate"),
    "ltrate": ("Long-term interest rate (nominal, percent per year)", "% ao ano", r"^Long-term interest rate"),
    "hpnom": ("House prices (nominal index, 1990=100)", "indice, 1990=100", r"^House prices \("),
    "cpi": ("Consumer prices (index, 1990=100)", "indice, 1990=100", r"^Consumer prices \("),
    "ca": ("Current account (nominal, local currency)", "moeda local, nominal (escala por pais)",
           r"^Current Account \("),
}


def conferir_documentacao(df: pd.DataFrame) -> dict:
    doc = paginas_pdf("JST_documentationR6.pdf")
    pag6 = doc[5]
    for cod, (rotulo, _, _) in CODIGOS.items():
        exigir(re.search(rf"^{cod} {re.escape(rotulo)}", pag6, re.M) is not None,
               f"rotulo de {cod} nao encontrado na pagina 6 da documentacao")

    # inicio e unidade de cada secao de pais
    secoes = []
    for i, texto in enumerate(doc, 1):
        m = re.search(r"\(Data in ((?:millions|billions|trillions)[^\n]*)\)", texto)
        if m and i >= 20:
            secoes.append((i, m.group(1).strip()))
    exigir("1992" in doc[118] and "value has been interpolated" in " ".join(doc[118].split()),
           "nota de interpolacao do Japao nao encontrada na pagina 119")
    exigir(len(secoes) == 18, f"esperadas 18 secoes de pais, achadas {len(secoes)}")
    paises = {iso: {"pagina": pag, "unidade": un} for iso, (pag, un) in zip(PAISES_DOC, secoes)}

    limites = [s[0] for s in secoes] + [len(doc) + 1]
    for k, iso in enumerate(PAISES_DOC):
        for cod, (_, _, rx) in CODIGOS.items():
            if rx is None:
                continue
            achadas = [i for i in range(limites[k], min(limites[k + 1] + 1, len(doc) + 1))
                       if re.search(rx, doc[i - 1], re.M | re.I)]
            paises[iso][cod] = achadas[0] if achadas else None

    cron = paginas_pdf("JSTcrisis_chronology.pdf")
    completo = "\n".join(cron)
    exigir("first year a country is experiencing a systemic banking crisis" in " ".join(completo.split()),
           "definicao de crisisJST (inicio) nao encontrada na cronologia")
    pag_def = next(i for i, t in enumerate(cron, 1) if "banking crisis variable (crisisJST)" in t)
    mapa = {"GER": "DEU", "DEN": "DNK", "IRE": "IRL"}
    cronologia = {(mapa.get(c, c), int(a)) for c, a in re.findall(r"^([A-Z]{3})-(\d{4})\b", completo, re.M)}
    base = {(r.iso, int(r.year)) for r in df[df.crisisJST == 1].itertuples()}
    return {"paises": paises, "pag_def": pag_def, "cron_so": sorted(cronologia - base),
            "base_so": sorted(base - cronologia), "n_cron": len(cronologia)}


def validar(df: pd.DataFrame) -> None:
    faltam = [c for c in CODIGOS if c not in df.columns]
    exigir(not faltam, f"colunas ausentes: {faltam}")
    exigir(df.iso.nunique() == 18, "numero de paises diferente de 18")
    exigir(not df.duplicated(["iso", "year"]).any(), "pares (iso, year) duplicados")
    exigir(df.year.min() == 1870 and df.year.max() == 2020, "periodo diferente de 1870-2020")
    exigir(len(df) == 18 * 151, "painel nao e balanceado")
    exigir(set(df.crisisJST.dropna().unique()) <= {0, 1}, "crisisJST fora de {0,1}")


# ---------------------------------------------------------------- variaveis e alvo

def defasado(df: pd.DataFrame, col: str, k: int) -> pd.Series:
    """Valor de `col` no ano calendario t-k do mesmo pais (nao k linhas acima)."""
    ant = df[["iso", "year", col]].copy()
    ant["year"] += k
    return df[["iso", "year"]].merge(ant, on=["iso", "year"], how="left")[col].set_axis(df.index)


def media_outros(df: pd.DataFrame, col: str) -> tuple[pd.Series, pd.Series]:
    """Media dos demais paises com dado no mesmo ano e quantos contribuem."""
    g = df.groupby("year")[col]
    n = g.transform("count") - df[col].notna()
    soma = g.transform("sum") - df[col].fillna(0)
    return (soma / n.where(n > 0)), n


def variaveis(df: pd.DataFrame, exclusoes: list = EXCLUSOES, realinhar_fin: bool = False) -> pd.DataFrame:
    """Somente disponibilidade e cobertura nesta fase. Aplica `exclusoes` antes das medias globais
    (lista vazia = referencia sem exclusao)."""
    d = df.copy()
    d["credito_pib"] = d.tloans / d.gdp
    d["d2_credito"] = d.credito_pib - defasado(d, "credito_pib", 2)
    stir = d.stir
    if realinhar_fin:
        ini, fim = REALINHAR["anos"]
        da_fin = d.iso == REALINHAR["iso"]
        stir = stir.where(~(da_fin & d.year.between(ini + 1, fim)), defasado(d, "stir", 1))
        stir = stir.where(~(da_fin & (d.year == ini)))
        exclusoes = [e for e in exclusoes if e["origem"] != "stir"]
    d["inclinacao"] = d.ltrate - stir
    d["excluida"] = False
    for e in exclusoes:
        atingida = (d.iso == e["iso"]) & d.year.isin(e["anos"])
        d.loc[atingida, e["variavel"]] = np.nan
        d["excluida"] |= atingida
    for c in ["d2_credito", "inclinacao"]:
        d[c + "_outros"], d["n_" + c + "_outros"] = media_outros(d, c)
    d["imoveis_real"] = d.hpnom / d.cpi
    d["d2_imoveis_real"] = d.imoveis_real / defasado(d, "imoveis_real", 2) - 1
    d["ca_pib"] = d.ca / d.gdp
    d["inflacao"] = d.cpi / defasado(d, "cpi", 1) - 1
    d["inflacao_2a"] = d.cpi / defasado(d, "cpi", 2) - 1
    return d


def inicios(df: pd.DataFrame) -> dict[str, list[int]]:
    return {iso: sorted(g.year[g.crisisJST == 1]) for iso, g in df.groupby("iso")}


def rotular(df: pd.DataFrame, h: int) -> pd.Series:
    """1 se ha inicio observado em t+1..t+h; 0 se os h anos sao observados e sem crise;
    ausente caso contrario."""
    d = df[["iso", "year", "crisisJST"]]
    fut = pd.concat([defasado(d, "crisisJST", -k) for k in range(1, h + 1)], axis=1)
    um = (fut == 1).any(axis=1)
    completo = fut.notna().all(axis=1)
    return pd.Series(np.where(um, 1.0, np.where(completo, 0.0, np.nan)), index=df.index)


def em_guerra(anos: pd.Series) -> pd.Series:
    m = pd.Series(False, index=anos.index)
    for a, b in GUERRAS:
        m |= anos.between(a, b)
    return m


def mascaras(d: pd.DataFrame, h: int, pos: int, *, alt: str | None = None,
             inflacao: str = "inflacao") -> list[pd.Series]:
    """Mascaras cumulativas E0..E6 (com E4b), na ordem da SPEC. [-2] = principal, [-1] = ampliado."""
    ini = inicios(d)
    pos_crise = pd.Series(False, index=d.index)
    for iso, anos in ini.items():
        for a in anos:
            pos_crise |= (d.iso == iso) & d.year.between(a, a + pos)
    fim = d.year.max()
    ultimos = 2 if alt == "ultimos_2" else h
    y = rotular(d, h)

    m = [pd.Series(True, index=d.index)]
    m.append(m[-1] & ~pos_crise)
    fora = em_guerra(d.year)
    if alt == "guerra_janela":
        for k in range(1, h + 1):
            fora |= em_guerra(d.year + k)
    m.append(m[-1] & ~fora)
    m.append(m[-1] & (d.year <= fim - ultimos))
    obs = y.notna() | ((alt == "ultimos_2") & (d.year <= fim - 2) & d.crisisJST.notna())
    if alt == "historico_ausente":
        # exclui tambem t sem crisisJST e t cuja janela pos-crise passada tem anos sem dado
        for k in range(0, pos + 1):
            passado = defasado(d, "crisisJST", k)
            obs &= ~(passado.isna() & (d.year - k >= d.year.min()))
    m.append(m[-1] & obs)
    m.append(m[-1] & ~d.excluida)
    tem_principal = d[PRINCIPAL].notna().all(axis=1)
    if alt == "outros_completos":
        tem_principal &= (d.n_d2_credito_outros == 17) & (d.n_inclinacao_outros == 17)
    m.append(m[-1] & tem_principal)
    extras = [inflacao if c == "inflacao" else c for c in EXTRAS]
    m.append(m[-1] & d[extras].notna().all(axis=1))
    return m


# ---------------------------------------------------------------- contagens

def crises_na(d: pd.DataFrame, mask: pd.Series, h: int) -> set:
    """Crises distintas (iso, ano de inicio) com ao menos um ano pre-crise com y=1 na amostra."""
    anos = set(zip(d.iso[mask], d.year[mask]))
    return {(iso, a) for iso, lst in inicios(d).items() for a in lst
            if any((iso, a - k) in anos for k in range(1, h + 1))}


def contar(d: pd.DataFrame, mask: pd.Series, y: pd.Series, h: int) -> tuple[int, int, int]:
    return int(mask.sum()), int((y[mask] == 1).sum()), len(crises_na(d, mask, h))


def por_pais(d: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for nome, h, pos in CENARIOS:
        y = rotular(d, h)
        for (cod, etapa), m in zip(ETAPAS, mascaras(d, h, pos)):
            for iso in sorted(d.iso.unique()) + ["TOTAL"]:
                sel = m if iso == "TOTAL" else m & (d.iso == iso)
                o, u, c = contar(d, sel, y, h)
                linhas.append((nome, cod, etapa, iso, o, u, c))
    return pd.DataFrame(linhas, columns=["cenario", "etapa", "descricao", "iso", "obs", "y1", "crises"])


def motivo(d: pd.DataFrame, etapa: str, iso: str, ano: int, h: int, pos: int,
           antes: pd.Series) -> str:
    anos_pre = [ano - k for k in range(1, h + 1)]
    linhas = d[(d.iso == iso) & d.year.isin(anos_pre) & antes]
    txt = "/".join(str(a) for a in sorted(linhas.year))
    if etapa == "E0":
        return "sem ano anterior na base"
    if etapa == "E1":
        ant = [a for a in inicios(d)[iso] if a < ano and any(a <= p <= a + pos for p in linhas.year)]
        return f"anos {txt} na janela pos-crise de {', '.join(map(str, ant))}"
    if etapa == "E2":
        return f"anos {txt} em guerra"
    if etapa == "E3":
        return f"anos {txt} sem rotulo (fim da base)"
    if etapa == "E4":
        return f"anos {txt} sem rotulo observavel"
    if etapa == "E4b":
        return f"anos {txt} excluidos (D12)"
    cols = PRINCIPAL if etapa == "E5" else EXTRAS
    partes = [f"{r.year}: " + ",".join(c for c in cols if pd.isna(getattr(r, c)))
              for r in linhas.itertuples()]
    return "falta " + "; ".join(partes)


def perdidas(d: pd.DataFrame, h: int, pos: int) -> pd.DataFrame:
    todas = {(i, a) for i, lst in inicios(d).items() for a in lst}
    anterior, m_ant = todas, pd.Series(True, index=d.index)
    linhas = []
    for (cod, etapa), m in zip(ETAPAS, mascaras(d, h, pos)):
        atual = crises_na(d, m, h)
        for iso, ano in sorted(anterior - atual):
            linhas.append((cod, etapa, iso, ano, motivo(d, cod, iso, ano, h, pos, m_ant)))
        anterior, m_ant = atual, m
    return pd.DataFrame(linhas, columns=["etapa", "descricao", "iso", "inicio", "motivo"])


def treino_avaliacao(d: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for nome, h, pos in CENARIOS:
        y = rotular(d, h)
        ms = mascaras(d, h, pos)
        for conj, m in [("principal", ms[-2]), ("ampliado", ms[-1])]:
            treino = m & (d.year <= ORIGEM - h)
            aval = m & (d.year >= ORIGEM)
            cr_aval = crises_na(d, aval, h)
            linhas.append((nome, conj, ORIGEM - h, *contar(d, treino, y, h),
                           *contar(d, aval, y, h),
                           len({c for c in cr_aval if c[1] not in (2007, 2008)})))
    return pd.DataFrame(linhas, columns=[
        "cenario", "conjunto", "treino_t_ate", "treino_obs", "treino_y1", "treino_crises",
        "t1970_obs", "t1970_y1", "t1970_crises", "t1970_crises_sem_2007_08"])


def alternativas(d: pd.DataFrame) -> pd.DataFrame:
    casos = [
        ("leitura adotada", 2, 4, {}),
        ("guerra: excluir tambem t com janela t+1..t+h em guerra", 2, 4, {"alt": "guerra_janela"}),
        ("crisisJST ausente: excluir t sem dado ou com janela pos-crise incerta", 2, 4,
         {"alt": "historico_ausente"}),
        ("inflacao em 2 anos (em vez de 1)", 2, 4, {"inflacao": "inflacao_2a"}),
        ("medias globais exigem os 17 outros paises", 2, 4, {"alt": "outros_completos"}),
        ("leitura adotada h=3", 3, 4, {}),
        ("h=3: excluir so 2 ultimos anos (2018 vira y=0)", 3, 4, {"alt": "ultimos_2"}),
    ]
    linhas = []
    for nome, h, pos, kw in casos:
        y = rotular(d, h)
        if kw.get("alt") == "ultimos_2":
            y = y.where(~((d.year == d.year.max() - 2) & y.isna()), 0.0)
        ms = mascaras(d, h, pos, **kw)
        linhas.append((nome, *contar(d, ms[-2], y, h), *contar(d, ms[-1], y, h)))
    return pd.DataFrame(linhas, columns=["alternativa", "princ_obs", "princ_y1", "princ_crises",
                                         "ampl_obs", "ampl_y1", "ampl_crises"])


# ---------------------------------------------------------------- cobertura e suspeitos

def faixas(anos: list[int]) -> str:
    out = []
    for a in anos:
        if out and a == out[-1][1] + 1:
            out[-1][1] = a
        else:
            out.append([a, a])
    return "; ".join(str(a) if a == b else f"{a}-{b}" for a, b in out)


def cobertura(d: pd.DataFrame) -> pd.DataFrame:
    cols = ["crisisJST", "tloans", "gdp", "stir", "ltrate", "hpnom", "cpi", "ca"] + PRINCIPAL + EXTRAS
    linhas = []
    for var in cols:
        for iso, g in d.groupby("iso"):
            anos = sorted(int(a) for a in g.year[g[var].notna()])
            lac = sorted(set(range(anos[0], anos[-1] + 1)) - set(anos)) if anos else []
            linhas.append((var, iso, anos[0] if anos else None, anos[-1] if anos else None,
                           len(anos), len(lac), faixas(lac)))
    return pd.DataFrame(linhas, columns=["variavel", "iso", "primeiro", "ultimo", "n",
                                         "n_lacunas", "lacunas_internas"])


def suspeitos(d: pd.DataFrame) -> pd.DataFrame:
    """Lista, sem corrigir. Limiares sao triagem, nao prova de erro."""
    linhas = []

    def add(tipo, var, iso, ano, valor):
        linhas.append((tipo, var, iso, int(ano), valor, "sim" if em_guerra(pd.Series([ano]))[0] else "nao"))

    for var in ["tloans", "gdp", "cpi", "hpnom", "ca"]:
        for r in d[d[var] == 0].itertuples():
            add("valor zero", var, r.iso, r.year, "0")
    saltos = [("tloans", np.log(1.5)), ("gdp", np.log(1.5)), ("cpi", np.log(1.3)), ("hpnom", np.log(1.5))]
    for var, lim in saltos:
        delta = np.log(d[var]) - np.log(defasado(d, var, 1))
        for i in d.index[delta.abs() > lim]:
            add(f"salto anual |dlog|>{lim:.2f}", var, d.iso[i], d.year[i], f"{delta[i]:+.2f}")
    for var, lim in [("credito_pib", 0.20), ("ca_pib", 0.10), ("stir", 5), ("ltrate", 4)]:
        delta = d[var] - defasado(d, var, 1)
        for i in d.index[delta.abs() > lim]:
            add(f"variacao anual |d|>{lim}", var, d.iso[i], d.year[i], f"{delta[i]:+.3f}")
    for i in d.index[d.ca_pib.abs() > 0.15]:
        add("nivel |ca/pib|>0.15", "ca_pib", d.iso[i], d.year[i], f"{d.ca_pib[i]:+.3f}")
    for var in ["stir", "ltrate", "hpnom", "cpi", "tloans", "gdp"]:
        for iso, g in d.groupby("iso"):
            s = g.set_index("year")[var]
            bloco = (s != s.shift()).cumsum()
            for _, b in s.dropna().groupby(bloco):
                if len(b) >= (5 if var in ("stir", "ltrate") else 3):
                    add("valor repetido", var, iso, b.index[0], f"{len(b)} anos ate {b.index[-1]}: {b.iloc[0]:.6g}")
    return pd.DataFrame(linhas, columns=["tipo", "variavel", "iso", "ano", "valor", "guerra"])


# ---------------------------------------------------------------- relatorios

def md(df: pd.DataFrame) -> str:
    cab = "| " + " | ".join(map(str, df.columns)) + " |\n|" + "---|" * len(df.columns)
    return cab + "\n" + "\n".join("| " + " | ".join(str(v) for v in r) + " |"
                                  for r in df.itertuples(index=False))


def tabela_larga(pp: pd.DataFrame, cenario: str) -> str:
    t = pp[pp.cenario == cenario].copy()
    t["cel"] = t.obs.astype(str) + "/" + t.y1.astype(str) + "/" + t.crises.astype(str)
    w = t.pivot(index="iso", columns="etapa", values="cel")
    w = w.loc[sorted(i for i in w.index if i != "TOTAL") + ["TOTAL"]]
    return md(w.reset_index())


def escrever(nome: str, texto: str) -> None:
    (REPORTS / nome).write_text(texto, encoding="utf-8", newline="\n")


def csv(nome: str, df: pd.DataFrame) -> None:
    df.to_csv(REPORTS / nome, index=False, lineterminator="\n", encoding="utf-8")


def proveniencia(manifest: dict) -> str:
    linhas = [(n, v["url"], v["acesso"], v["bytes"], v["sha256"]) for n, v in
              ((n, manifest[n]) for n in FILES)]
    return (f"Fonte: {PAGINA} (arquivos servidos pelo host para o qual o site redireciona, "
            f"{', '.join(sorted(HOSTS - {'www.macrohistory.net'}))}).\n"
            "Licenca CC BY-NC-SA 4.0. Citar Jorda, Schularick e Taylor (2017); para precos de ativos, "
            "tambem Jorda et al. (2019).\n\n"
            + md(pd.DataFrame(linhas, columns=["arquivo", "url", "acesso", "bytes", "sha256"])))


def relatorio_codigos(df: pd.DataFrame, doc: dict, manifest: dict) -> None:
    linhas = [(c, r, u, "6") for c, (r, u, _) in CODIGOS.items()]
    paises = []
    for iso in PAISES_DOC:
        p = doc["paises"][iso]
        paises.append((iso, p["pagina"], p["unidade"],
                       *[p[c] if p[c] else "?" for c, v in CODIGOS.items() if v[2]]))
    cols = ["iso", "pag_secao", "unidade_da_secao"] + ["pag_" + c for c, v in CODIGOS.items() if v[2]]
    consecutivos = [(i, a) for i, l in inicios(df).items() for a in l if a + 1 in l]
    aus = df[df.crisisJST.isna()].groupby("iso").year.agg(["min", "max", "count"]).reset_index()
    escrever("amostra_codigos.md", "\n".join([
        "# Conferencia dos codigos na documentacao da JST R6",
        "", proveniencia(manifest), "",
        "Gerado por `src/load.py`. Paginas sao as do PDF `JST_documentationR6.pdf` (Release 6, julho de 2022).",
        "Definicoes transcritas da lista de variaveis (pagina 6).", "",
        md(pd.DataFrame(linhas, columns=["codigo", "definicao (documentacao)", "unidade", "pagina"])),
        "", "## Unidade e paginas das fontes por pais", "", md(pd.DataFrame(paises, columns=cols)), "",
        "## Definicao de crisisJST", "",
        "- A documentacao R6 so diz 'Systemic financial crises (0-1 dummy)' (p. 6); nao diz se e inicio ou duracao.",
        f"- A cronologia oficial (`JSTcrisis_chronology.pdf`, datada de 25/02/2021, p. {doc['pag_def']}) define: "
        "vale 1 no primeiro ano da crise sistemica e 0 caso contrario. E o ano de inicio.",
        f"- Na base: {int((df.crisisJST == 1).sum())} anos com 1; pares de anos consecutivos iguais a 1: "
        f"{len(consecutivos)}.",
        f"- Cronologia x base: {doc['n_cron']} episodios na narrativa; so na cronologia: {doc['cron_so'] or 'nenhum'}; "
        f"so na base: {doc['base_so'] or 'nenhum'}.",
        "- crisisJST ausente:", "", md(aus), ""]))


# ---------------------------------------------------------------- interpolacoes da propria fonte
# Levantamento pedido apos a auditoria. So os casos em EXCLUSOES (D12) saem da amostra. Lista transcrita da leitura das
# secoes por pais de JST_documentationR6.pdf; cada trecho e conferido na pagina indicada.

# (iso, variavel, anos, ano da informacao mais recente usada, pagina, tipo, trecho)
DOC_INTERP = [
    ("DEU", "tmort", [1927], {1927: 1928}, 93, "interpolacao linear", "1927 is a linear interpolation"),
    ("IRL", "thh", [1968], {1968: 1969}, 103, "media de taxas de crescimento vizinhas",
     "the average of the growth rates in 1967 and 1969"),
    ("IRL", "thh", [1970], {1970: 1971}, 103, "interpolacao linear",
     "filled by interpolating linearly between 1969 and 1971"),
    ("ITA", "thh", [1989], {1989: 1990}, 110, "media dos anos vizinhos", "1989: average of 1988 &"),
    ("JPN", "tloans", [1992], {1992: 1993}, 119, "media dos anos vizinhos",
     "simple average of 1991 value and 1993 value"),
    ("JPN", "tbus", [1985], {1985: 1986}, 120, "media dos anos vizinhos",
     "simple average of 1984 value and 1986 value"),
    ("ESP", "tmort", [1985], {1985: 1986}, 160, "media dos anos vizinhos", "1985 average of 1984 & 1986"),
    ("NOR", "tmort", [1975, 1976, 1977], {1975: 1975, 1976: 1976, 1977: 1977}, 140,
     "extrapolacao (fator fixo)", "calculated using previous year*1.25"),
]
# Emendas, retropolacoes por taxa de crescimento e trocas de fonte: nao sao interpolacao entre
# anos vizinhos; mudam o nivel (multiplicativo) ou a fonte. (iso, variavel, anos, pagina, trecho)
DOC_EMENDAS = [
    ("AUS", "tloans", "1948-1952", 26, "growth rate calculated from International Monetary Fund"),
    ("BEL", "gdp", "1914-1919, 1940-1947", 32, "Gaps: 1914 - 1919 & 1940 -"),
    ("BEL", "cpi", "1915-1919, 1940-1945", 33, "Implicit CPI"),
    ("BEL", "tloans", "1885-1911", 38, "1885 - 1911 growth rate calculated"),
    ("BEL", "tloans", "1934-1937, 1938-1940, 1950-1960", 38, "1950 - 1960 growth rate calculated from Total Financial Assets"),
    ("BEL", "tbus", "1997", 40, "1997 corrected for break in data series"),
    ("CAN", "tloans", "2011-2020", 49, "Chain-Linked to the previous values (1990-2010)"),
    ("CAN", "tmort", "2011-2020", 49, "update 1990-2010 series with growth rate of"),
    ("CHE", "tloans", "1870-1905", 178, "Chain-linked."),
    ("CHE", "tloans", "2009-2020", 179, "Chain-linked."),
    ("DEU", "gdp", "1870-1969", 85, "1950-1969 growth rates from Sensch"),
    ("DEU", "tloans", "1870-1882", 92, "Chainlinked."),
    ("DNK", "tloans", "2006-2020", 58, "2014 - 2020 growth rate from Statistics Denmark"),
    ("ESP", "stir", "2018", 156, "the growth rate from OECD short"),
    ("ESP", "ltrate", "1936", 157, "linked to previous series"),
    ("ESP", "tloans", "1946-1961", 160, "1946 - 1961 growth rate calculated"),
    ("FRA", "gdp", "1914-1919, 1939-1949", 71, "1914 - 1919 & 1939 - 1949 Bordo"),
    ("FRA", "tloans", "1946-1957", 77, "Chainlinked backwards"),
    ("FRA", "tbus", "1958-1976", 81, "Chainlinked."),
    ("GBR", "gdp", "1870-1947", 182, "are retropolated"),
    ("IRL", "tloans", "1932-2002", 102, "Chainlinked using private sector credit growth"),
    ("IRL", "hpnom", "1996-2004", 102, "extended back using the calculated year-on-year growth"),
    ("ITA", "ltrate", "1914-1918", 106, "Chain linked"),
    ("JPN", "gdp", "1875-1884, 1941-1959", 113, "Chainlinked."),
    ("JPN", "tloans", "1946-1948", 119, "from growth rate calculated"),
    ("JPN", "hpnom", "2008-2013", 116, "Chain-linked."),
    ("NOR", "stir", "2017-2020", 136, "Chain-linked."),
    ("PRT", "tloans", "1920", 150, "1920 growth rate calculated"),
    ("SWE", "tloans", "1871-1974", 169, "growth rate calculated from"),
]
EMENDAS_GERAIS = ("Alem disso, o cpi recente (IMF WEO) e o hpnom de 2013 em diante (OECD) sao encadeados na maioria "
                  "dos paises: so mudam o nivel.")
# Defasagem da fonte: o valor do ano t e o de t+1 (p. 64, FIN stir, FRED IR3TIB01FIA156N).
DEFASAGEM = {"iso": "FIN", "variavel": "stir", "documentado": (1987, 2013), "confirmado": (1998, 2013),
             "pagina": 64, "trecho": "First date of the year used as last date of previous year"}
TOL_DEF = 1e-4  # relativa; a fonte arredonda de modo diferente entre paises (FIN x IRL difere em ate 1e-5)
# Convencoes de fim de periodo lidas nos blocos de stir e ltrate: valor dentro do proprio ano t.
FIM_DE_PERIODO = [
    ("BEL", "stir", "1913-1914", 34), ("CAN", "ltrate", "1870-1873", 44), ("CHE", "stir", "2018-2020", 175),
    ("DEU", "stir", "1875-1879", 87), ("DEU", "stir", "1924-1940", 88), ("ESP", "stir", "1883-1914", 156),
    ("ESP", "ltrate", "1972-1978", 157), ("FRA", "stir", "1870-1879", 73), ("GBR", "ltrate", "2009-2020", 184),
    ("ITA", "stir", "1870-1871, 1885-1914", 106), ("JPN", "ltrate", "1914-1929", 115),
    ("NLD", "stir", "1870-1872, 1913-1914", 127), ("PRT", "stir", "1885-1914", 146),
    ("PRT", "ltrate", "1926-1930", 146), ("USA", "ltrate", "1871-1939", 194),
]
TOL = 1e-5  # relativa: valores com 6 algarismos significativos tem erro de arredondamento ate 5e-6
VARS7 = ["tloans", "gdp", "stir", "ltrate", "hpnom", "cpi", "ca"]
COMPONENTES = ["tmort", "thh", "tbus"]
# anos em que a documentacao define tloans como soma de thh e tbus
SOMA = {"JPN": [(1949, 2020)], "ITA": [(1950, 1994), (2014, 2020)], "AUS": [(1989, 2020)], "BEL": [(1997, 2020)]}
ORDEM = ["confirmado", "documentado com comovimento", "so dados: provavel", "so documento", "so dados: possivel (isolado)",
         "coincidencia plausivel"]


def algarismos(v: float) -> int:
    return len(f"{abs(v):.9e}".split("e")[0].replace(".", "").rstrip("0"))


def grade(x: pd.Series, ano: int) -> bool:
    """Serie 'grosseira' perto de `ano`: variacoes identicas reaparecem em anos nao contiguos
    (indice arredondado ou rebaseado, juros em degraus)."""
    dif = x.diff().loc[ano - 10:ano + 10].dropna().abs().tolist()
    unicas = [v for i, v in enumerate(dif) if i == 0 or abs(v - dif[i - 1]) > 1e-4 * max(v, 1e-12)]
    if len(unicas) < 6:
        return False
    rep = sum(any(j != i and abs(v - w) <= 1e-4 * max(v, 1e-12) for j, w in enumerate(unicas))
              for i, v in enumerate(unicas))
    return rep / len(unicas) > 0.25


def triagem(df: pd.DataFrame) -> pd.DataFrame:
    achados = {}
    for var in VARS7 + COMPONENTES:
        for iso, g in df.groupby("iso"):
            x = g.set_index("year")[var]
            a, b = x.shift(1), x.shift(-1)
            distintos = (a - b).abs() > 1e-4 * x.abs()
            geo = np.sqrt((a * b).where((a > 0) & (b > 0)))
            for nome, m in [("ponto medio aritmetico", (a + b) / 2), ("ponto medio geometrico", geo)]:
                for s in x.index[((x - m).abs() <= TOL * x.abs()) & distintos]:
                    achados.setdefault((iso, var, int(s)), [nome, int(s) + 1, False])
            for nome, z, esc in [("crescimento linear constante", x.diff(), x.abs()),
                                 ("crescimento log-linear constante", np.log(x.where(x > 0)).diff(), 1.0)]:
                igual = ((z - z.shift()).abs() <= TOL * esc) & (z.abs() > 1e-4 * esc)
                seq = []
                for s, v in list(igual.items()) + [(None, False)]:
                    if v:
                        seq.append(int(s))
                        continue
                    if len(seq) >= 2:  # >= 3 variacoes iguais: 2 ou mais pontos interiores
                        ini, fim = seq[0] - 2, seq[-1]
                        for k in range(ini + 1, fim):
                            achados[(iso, var, k)] = [f"{nome} {ini}-{fim}", fim, True]
                    seq = []
    linhas = []
    for (iso, var, s), (padrao, info, seq) in sorted(achados.items()):
        x = df[df.iso == iso].set_index("year")[var]
        viz = [x.get(s + k) for k in (-1, 0, 1)]
        grossa = max(algarismos(v) for v in viz if pd.notna(v)) <= 4 or grade(x, s)
        linhas.append((iso, var, s, info, padrao, seq, grossa))
    t = pd.DataFrame(linhas, columns=["iso", "variavel", "ano", "info_ate", "padrao", "sequencia", "grossa"])
    classes = []
    for r in t.itertuples():
        perto = t[(t.iso == r.iso) & (t.variavel == r.variavel) & ~t.grossa & (t.ano - r.ano).abs().le(10)]
        if r.grossa:
            classes.append("coincidencia plausivel")
        elif r.sequencia or len(perto) >= 3:
            classes.append("so dados: provavel")
        else:
            classes.append("so dados: possivel (isolado)")
    t["classe"] = classes
    return t


def reproduz(df: pd.DataFrame, iso: str, var: str, ano: int, tipo: str) -> tuple[bool, str]:
    x = df[df.iso == iso].set_index("year")[var]
    v = x[ano]
    if tipo.startswith("extrapolacao"):
        esp = 1.25 * x[ano - 1]
    elif "taxas" in tipo:
        g = x.pct_change()
        v, esp = g[ano], (g[ano - 1] + g[ano + 1]) / 2
    else:
        esp = (x[ano - 1] + x[ano + 1]) / 2
    return abs(v - esp) <= 1e-4 * abs(esp), f"{var} base={v:.6g}; formula={esp:.6g}"


def casos_interpolacao(df: pd.DataFrame) -> pd.DataFrame:
    doc = paginas_pdf("JST_documentationR6.pdf")
    plano = [" ".join(t.split()) for t in doc]
    for trecho, pag in [(c[-1], c[4]) for c in DOC_INTERP] + [(c[4], c[3]) for c in DOC_EMENDAS]:
        exigir(trecho.lower() in plano[pag - 1].lower(), f"trecho '{trecho}' nao achado na p. {pag}")
    t = triagem(df)
    casos = {(r.iso, r.variavel, r.ano): {"classe": r.classe, "info_ate": r.info_ate, "padrao": r.padrao,
                                           "pagina": "", "trecho": "", "conferencia": ""}
             for r in t.itertuples()}
    for iso, var, anos, info, pag, tipo, trecho in DOC_INTERP:
        for s in anos:
            ok, txt = reproduz(df, iso, var, s, tipo)
            alvo = var
            # IRL 1970: o componente nao e ponto medio, mas o total e
            if not ok and (iso, s) == ("IRL", 1970):
                ok, txt2 = reproduz(df, iso, "tloans", s, tipo)
                txt, alvo = txt + " | " + txt2, "tloans"
            if (iso, var, s) == ("IRL", "thh", 1968) or (iso, var, s) == ("IRL", "thh", 1970):
                alvo = "tloans"
            casos.pop((iso, var, s), None)
            casos[(iso, alvo, s)] = {"classe": "confirmado" if ok else "so documento", "info_ate": info[s],
                                     "padrao": tipo + ("" if alvo == var else f" (descrita para {var})"),
                                     "pagina": pag, "trecho": trecho, "conferencia": txt}
    for var in VARS7:  # valores repetidos: carregam o passado, nunca o futuro
        for iso, g in df.groupby("iso"):
            x = g.set_index("year")[var]
            for _, b in x.dropna().groupby((x != x.shift()).cumsum()):
                if len(b) >= (5 if var in ("stir", "ltrate") else 3):
                    provavel = var == "gdp" and algarismos(b.iloc[0]) > 4
                    for s in b.index[1:]:
                        casos.setdefault((iso, var, int(s)), {
                            "classe": "so dados: provavel" if provavel else "coincidencia plausivel",
                            "info_ate": int(s), "padrao": f"valor repetido desde {b.index[0]}",
                            "pagina": "", "trecho": "", "conferencia": ""})
    exigir(DEFASAGEM["trecho"] in plano[DEFASAGEM["pagina"] - 1], "nota de defasagem nao achada na p. 64")
    iso, var = DEFASAGEM["iso"], DEFASAGEM["variavel"]
    x = df.pivot(index="year", columns="iso", values=var)
    ini, fim = DEFASAGEM["documentado"]
    for s in range(ini, fim + 1):
        iguais = [j for j in x if j != iso and abs(x.at[s, iso] - x.at[s + 1, j]) <= TOL_DEF * abs(x.at[s, iso])]
        conf = DEFASAGEM["confirmado"][0] <= s <= DEFASAGEM["confirmado"][1]
        exigir(bool(iguais) == conf, f"defasagem {iso} {s}: confirmacao diferente do registrado")
        casos[(iso, var, s)] = {
            "classe": "confirmado" if conf else "documentado com comovimento", "info_ate": s + 1,
            "padrao": "defasagem da fonte", "pagina": DEFASAGEM["pagina"], "trecho": DEFASAGEM["trecho"],
            "conferencia": f"igual em t+1 a {', '.join(iguais)}" if iguais else "sem igualdade exata"}
    out = pd.DataFrame([dict(iso=k[0], variavel=k[1], ano=k[2], **v) for k, v in casos.items()])
    out["categoria"] = np.select(
        [out.padrao == "defasagem da fonte", out.padrao.str.startswith("valor repetido"),
         out.padrao.str.startswith("extrapolacao")],
        ["defasagem da fonte", "repeticao", "extrapolacao"], "interpolacao ou media de vizinhos")

    def entra(r):
        if r.variavel in VARS7:
            return r.variavel
        if r.variavel in ("thh", "tbus") and any(a <= r.ano <= b for a, b in SOMA.get(r.iso, [])):
            return "tloans"
        return ""

    out["afeta"] = out.apply(entra, axis=1)
    out["usa_futuro"] = np.where(out.info_ate > out.ano, "sim", "nao")
    return out.sort_values(["iso", "variavel", "ano"]).reset_index(drop=True)


def teste_defasagem(df: pd.DataFrame) -> pd.DataFrame:
    """x_i[t] == x_j[t+1] em 3+ anos seguidos, sem a igualdade em t e sem serie constante."""
    linhas = []
    for var in VARS7:
        w = df.pivot(index="year", columns="iso", values=var)
        soltos, seqs = 0, []
        for i in w:
            for j in w:
                if i == j:
                    continue
                a, prox = w[i], w[j].shift(-1)
                tol = TOL_DEF * a.abs()
                eq = ((a - prox).abs() <= tol) & ~((a - w[j]).abs() <= tol)
                eq &= ~((prox - w[j]).abs() <= tol) & ~((a - a.shift(1)).abs() <= tol)
                anos = [int(v) for v in eq.index[eq]]
                soltos += len(anos)
                for faixa in faixas(anos).split("; "):
                    if "-" in faixa and int(faixa[5:]) - int(faixa[:4]) >= 2:
                        seqs.append(f"{i}[t] = {j}[t+1], t={faixa}")
        linhas.append((var, soltos, "; ".join(seqs) or "nenhuma"))
    return pd.DataFrame(linhas, columns=["variavel", "igualdades (pares-ano)", "sequencias de 3+ anos"])


def comovimento(df: pd.DataFrame, a: int = 1988, b: int = 1997) -> tuple[float, float]:
    """Correlacao media das variacoes anuais de stir da FIN com os demais paises (so entre juros)."""
    w = df.pivot(index="year", columns="iso", values="stir").diff()
    iso = DEFASAGEM["iso"]
    outros = [c for c in w if c != iso]
    return tuple(float(np.mean([w[iso].loc[a:b].corr(w[o].shift(k).loc[a:b]) for o in outros])) for k in (0, -1))


def vazamentos(d: pd.DataFrame, casos: pd.DataFrame) -> pd.DataFrame:
    """Para cada i,t: a variavel propria usa dado posterior a t?"""
    info = {}
    for r in casos[(casos.afeta != "") & (casos.usa_futuro == "sim")].itertuples():
        chave = (r.iso, r.afeta, r.ano)
        info[chave] = max(info.get(chave, 0), r.info_ate)

    def vaza(variaveis_, defasagens):
        return np.array([any(info.get((i, v, t - k), 0) > t for v in variaveis_ for k in defasagens)
                         for i, t in zip(d.iso, d.year)])

    return pd.DataFrame({"d2_credito": vaza(["tloans", "gdp"], [0, 2]), "inclinacao": vaza(["stir", "ltrate"], [0]),
                         "d2_imoveis_real": vaza(["hpnom", "cpi"], [0, 2]), "ca_pib": vaza(["ca", "gdp"], [0]),
                         "inflacao": vaza(["cpi"], [0, 1])}, index=d.index)


def impacto(d: pd.DataFrame, casos: pd.DataFrame):
    y = rotular(d, 2)
    ms = mascaras(d, 2, 4)
    cenarios = [("(a) so confirmados", ORDEM[:1]), ("(a') a + FIN stir 1987-1997", ORDEM[:2]),
                ("(b) confirmados + provaveis", ORDEM[:3]),
                ("(c) sensibilidade: b + so documento", ORDEM[:4]),
                ("(d) sensibilidade: c + possiveis isolados", ORDEM[:5])]
    linhas, obs, globais = [], [], []
    for nome, classes in cenarios:
        v = vazamentos(d, casos[casos.classe.isin(classes)])
        for conj, m, cols in [("principal", ms[-2], list(v.columns[:2])), ("ampliado", ms[-1], list(v.columns))]:
            atingida = m & v[cols].any(axis=1)
            linhas.append((nome, conj, *contar(d, atingida, y, 2), *contar(d, m & ~atingida, y, 2)))
            if nome.split()[0] in ("(a)", "(a')", "(b)"):
                for col in cols:
                    for iso, g in d[m & v[col]].groupby("iso"):
                        obs.append((nome.split()[0], conj, col, iso, len(g), int((y[g.index] == 1).sum()),
                                    faixas(sorted(int(a) for a in g.year))))
            for col in ["d2_credito", "inclinacao"]:
                n_ano = v[col].groupby(d.year).transform("sum")
                outros = m & ((n_ano - v[col].astype(int)) > 0)
                globais.append((nome, conj, col + "_outros", int(outros.sum()), int(d.year[outros].nunique())))
    return (pd.DataFrame(linhas, columns=["cenario", "conjunto", "atingidas_obs", "atingidas_y1",
                                          "atingidas_crises", "restam_obs", "restam_y1", "restam_crises"]),
            pd.DataFrame(obs, columns=["cenario", "conjunto", "variavel", "iso", "obs", "y1", "anos t"]),
            pd.DataFrame(globais, columns=["cenario", "conjunto", "media", "obs_atingidas", "anos"]))


def relatorio_interpolacoes(df: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    casos = casos_interpolacao(df)
    fora = {(e["iso"], e["origem"], a) for e in EXCLUSOES for a in e["anos"]}
    casos["decisao"] = ["excluido" if (r.iso, r.afeta, r.ano) in fora else "fica" for r in casos.itertuples()]
    tab, obs, globais = impacto(d, casos)  # d = referencia sem exclusao
    csv("amostra_interpolacoes.csv", casos)
    resumo = (casos.groupby(["classe", "iso", "variavel", "usa_futuro"])
              .ano.apply(lambda a: faixas(sorted(a))).reset_index(name="anos"))
    resumo["n"] = [len(casos[(casos.classe == r.classe) & (casos.iso == r.iso) & (casos.variavel == r.variavel)
                             & (casos.usa_futuro == r.usa_futuro)]) for r in resumo.itertuples()]
    mencoes = []
    for iso, var, anos, _, pag, tipo, trecho in DOC_INTERP:
        sel = casos[(casos.iso == iso) & casos.ano.isin(anos) & (casos.pagina.astype(str) == str(pag))]
        mencoes.append((iso, var, faixas(anos), pag, tipo, trecho, "; ".join(sorted(set(sel.classe))),
                        "; ".join(sel.conferencia)))
    prior = resumo[resumo.classe != "coincidencia plausivel"].copy()
    prior["o"] = prior.classe.map(ORDEM.index)
    prior = prior.sort_values(["o", "iso", "variavel"]).drop(columns="o")
    partes = [
        "# Valores interpolados, extrapolados ou emendados pela propria JST R6", "",
        "Gerado por `src/load.py`. Lista completa, uma linha por ano, em `amostra_interpolacoes.csv` "
        "(coluna `decisao`).", "",
        "## O que foi excluido e o que ficou (DECISIONS.md, D12 e D13)", "",
        "Excluido: a variavel fica ausente para o proprio pais e para a media dos outros, e a observacao (iso, t) "
        "sai na etapa E4b. Nada e corrigido e o arquivo bruto nao muda.", "",
        md(pd.DataFrame([(e["iso"], e["origem"], faixas(list(e["anos"])), e["variavel"], e["pagina"], e["motivo"])
                         for e in EXCLUSOES],
                        columns=["iso", "origem", "anos t", "variavel excluida", "p.", "motivo"])), "",
        "Em t+2 (ITA 1991, IRL 1972) o valor de t continua em uso, pois ja e passado.", "",
        "Ficam na amostra, declarados (usam dado posterior a t ou podem usar):", "",
        md(casos[(casos.decisao == "fica") & (casos.usa_futuro == "sim") & (casos.afeta != "")
                 & (casos.classe != "coincidencia plausivel")]
           .groupby(["classe", "iso", "afeta"]).ano.apply(lambda a: faixas(sorted(set(a)))).reset_index(name="anos")),
        "", "Componentes sem efeito em `tloans` e coincidencias plausiveis tambem ficam. As tabelas de impacto "
        "abaixo sao sobre a referencia SEM exclusao; a linha (a') corresponde ao que foi aplicado.", "",
        "## Leitura da documentacao", "",
        "Nas secoes dos 18 paises (p. 21-200), os blocos de tloans e componentes, gdp, stir, ltrate, hpnom, cpi "
        "e ca foram separados automaticamente pelos titulos e lidos com os enderecos web removidos. Nao e a "
        "leitura integral das secoes: ficaram fora os demais blocos (populacao, PIB real, consumo, investimento, "
        "moeda, comercio, governo, divida, cambio, peg, desemprego, salarios, divida corporativa, balancos "
        "bancarios, retornos), so pesquisados por palavra-chave, e tambem p. 1-20 e p. 201.",
        "A nota de convencao temporal da Finlandia (p. 64) estava no texto lido e nao foi registrada na primeira "
        "versao deste relatorio. Os 36 blocos de stir e ltrate (18 paises) foram relidos depois.",
        "Nenhuma mencao a dado bienal ou decenal nem a anos repetidos nos blocos lidos.", "",
        "## Defasagem da fonte", "",
        f"FIN stir {DEFASAGEM['documentado'][0]}-{DEFASAGEM['documentado'][1]} (p. {DEFASAGEM['pagina']}): "
        f"'{DEFASAGEM['trecho']}'. O valor em t e o de t+1.",
        "- Confirmado em 1998-2013: igual (tolerancia relativa 1e-4) a NLD, PRT e IRL em t+1 em todos os anos, "
        "e em nenhum ano igual a eles em t.",
        "- 1987-1997: documentado, sem igualdade exata com outro pais da base. A segunda auditoria comparou com a "
        "serie anual do FRED (IR3TIB01FIA156N): o valor em t e o de t+1 nos 27 anos, 1987-2013. Correlacao media das variacoes anuais da FIN com os "
        "outros 17 paises, 1988-1997: {:.2f} no mesmo ano e {:.2f} com os outros em t+1.".format(*comovimento(df)),
        "- O valor de 2013 e identico ao de 2014 (media anual de 2014, ja de outra fonte).",
        "- ltrate da FIN nao tem essa nota.", "",
        "### Teste de defasagem nas 7 series", "",
        "Todos os pares de paises, x_i[t] = x_j[t+1] (tolerancia relativa 1e-4), ignorando igualdades tambem "
        "presentes em t e series constantes. So detecta defasagem quando outro pais tem a mesma cotacao. "
        "A sequencia ESP/CHE 1908-1910 e de taxas com poucas casas: coincidencia plausivel.", "",
        md(teste_defasagem(df)), "",
        "### Suica, stir (achado da segunda auditoria, por comparacao com o banco central suico)", "",
        "- 1987: a base traz 0.5625, valor de janeiro e fevereiro de 1988 na serie tomorrow-next; nenhum mes de "
        "1987 o tem. Possivel defasagem isolada, nao confirmada (a documentacao cita o FMI). Fica na amostra; "
        "1 observacao, y=0.",
        "- 1989-2020: a base coincide com o valor de dezembro, nao so em 2018-2020 como diz a documentacao. "
        "Sem defasagem, mas pode diferir muito da media anual.", "",
        "### Valores de fim de periodo (sem defasagem documentada)", "",
        "Referem-se ao fim do proprio ano t; diferem das medias anuais, mas nao usam dado posterior a t.", "",
        md(pd.DataFrame(FIM_DE_PERIODO, columns=["iso", "variavel", "anos", "p."])), "",
        "## Mencoes a interpolacao, media de vizinhos e extrapolacao", "",
        md(pd.DataFrame(mencoes, columns=["iso", "variavel", "anos", "p.", "tipo", "trecho", "classe", "conferencia"])),
        "", "## Emendas, retropolacoes e trocas de fonte (nao sao interpolacao)", "",
        "Encadear multiplica a serie por um fator constante calculado num ano de sobreposicao. Nao foi contado "
        "como informacao futura; note que o fator tambem escala a diferenca de credito/PIB em pontos percentuais.", "",
        md(pd.DataFrame([(a, b, c, p, t) for a, b, c, p, t in DOC_EMENDAS],
                        columns=["iso", "variavel", "anos", "p.", "trecho"])), "", EMENDAS_GERAIS, "",
        "## Triagem nos dados", "",
        f"- Ponto medio aritmetico ou geometrico dos vizinhos com tolerancia relativa {TOL:g} (arredondamento em 6 "
        "algarismos significativos), vizinhos distintos; sequencias com 3 ou mais variacoes iguais (linear ou "
        "log-linear); valores repetidos (3+ anos; 5+ em juros).",
        "- Coincidencia plausivel: ate 4 algarismos significativos, ou serie em grade (variacoes identicas em anos "
        "nao contiguos, janela de 10 anos), ou valor repetido fora do PIB.",
        "- Provavel: serie fina com sequencia, ou 3+ pontos medios no mesmo pais e variavel em 10 anos. "
        "Ponto medio isolado em serie fina: possivel.",
        "- A regra e heuristica e de minha escolha. Componentes (tmort, thh, tbus) so afetam `tloans` quando a "
        "documentacao o define como soma (JPN 1949+, ITA 1950-94 e 2014+, AUS 1989+, BEL 1997+).", "",
        "Contagem de anos-pais por classe e variavel:", "",
        md(casos.pivot_table(index="classe", columns="variavel", values="ano", aggfunc="count", fill_value=0)
           .reindex(ORDEM).astype(int).reset_index()), "",
        "## Casos (exceto coincidencias plausiveis)", "",
        "`usa_futuro` = o valor no ano usa dado posterior a ele.", "", md(prior), "",
        "Outros pontos: JPN 1993 tem salto de 16% em tloans (p. 119-121 nao citam quebra nesse ano): possivel "
        "quebra, nao interpolacao, sem informacao futura identificada.", "",
        "## Impacto sobre a referencia sem exclusao (h=2, exclusao 4)", "",
        "Atingida: a variavel propria de (i,t) usa dado posterior a t (em t ou t-2; t-1 na inflacao). "
        "y1 e crises contados nas atingidas e nas restantes.", "", md(tab), "",
        "### Observacoes atingidas, cenarios (a), (a') e (b)", "", md(obs), "",
        "### Medias dos outros paises (a parte; nao entram nas contagens acima)", "",
        "Observacoes da amostra cuja media usa ao menos um pais com valor atingido no mesmo ano.", "",
        md(globais), ""]
    escrever("amostra_interpolacoes.md", "\n".join(partes))
    return tab


def por_conjunto(pp: pd.DataFrame) -> pd.DataFrame:
    t = pp[pp.iso == "TOTAL"].copy()
    t["cel"] = t.obs.astype(str) + "/" + t.y1.astype(str) + "/" + t.crises.astype(str)
    w = t.pivot(index="etapa", columns="cenario", values="cel")[[c[0] for c in CENARIOS]]
    return w.loc[[e for e, _ in ETAPAS if e in w.index]].reset_index()


def min_paises(d: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        [(nome, int(d.n_d2_credito_outros[m].min()), int(d.n_inclinacao_outros[m].min()))
         for nome, m in zip(["principal", "ampliado"], mascaras(d, 2, 4)[-2:])],
        columns=["conjunto", "min_paises_credito", "min_paises_inclinacao"])


def relatorio_robustez_fin(r: pd.DataFrame) -> pd.DataFrame:
    pp = por_pais(r)
    fin = pp[(pp.iso == "FIN") & (pp.cenario == CENARIOS[0][0])][["etapa", "descricao", "obs", "y1", "crises"]]
    escrever("amostra_robustez_fin.md", "\n".join([
        "# Robustez: stir da Finlandia realinhada em um ano (somente contagens)", "",
        f"Para t de {REALINHAR['anos'][0] + 1} a {REALINHAR['anos'][1]}, stir(t) = valor registrado na base em t-1; "
        f"t={REALINHAR['anos'][0]} fica ausente; de {REALINHAR['anos'][1] + 1} em diante, o valor original. "
        "ITA 1989 e IRL 1970 continuam excluidos. Nao altera a amostra principal nem o arquivo bruto.", "",
        "Celulas: obs / y=1 / crises.", "", md(por_conjunto(pp)), "",
        "## Finlandia (h=2, pos 4)", "", md(fin), "",
        f"## Treino antes de {ORIGEM} e de {ORIGEM} em diante", "", md(treino_avaliacao(r)), "",
        "## Menor numero de outros paises nas medias (h=2)", "", md(min_paises(r)), ""]))
    return pp


def main() -> None:
    manifest = baixar()
    df = carregar_bruto()
    validar(df)
    doc = conferir_documentacao(df)
    d = variaveis(df)
    ref = variaveis(df, exclusoes=[])
    REPORTS.mkdir(exist_ok=True)

    pp = por_pais(d)
    perd = pd.concat([perdidas(d, h, pos).assign(cenario=n) for n, h, pos in CENARIOS])
    ta = treino_avaliacao(d)
    alt = alternativas(d)
    cob = cobertura(d)
    sus = suspeitos(d)

    relatorio_codigos(df, doc, manifest)
    csv("amostra_por_pais.csv", pp)
    csv("amostra_crises_perdidas.csv", perd)
    csv("amostra_cobertura.csv", cob)
    csv("amostra_suspeitos.csv", sus)
    interp = relatorio_interpolacoes(df, ref)
    pp_ref = por_pais(ref)
    pp_ref = pp_ref[pp_ref.etapa != "E4b"]
    perd_ref = pd.concat([perdidas(ref, h, pos).assign(cenario=n) for n, h, pos in CENARIOS])
    csv("amostra_por_pais_sem_exclusao.csv", pp_ref)
    csv("amostra_crises_perdidas_sem_exclusao.csv", perd_ref)
    pp_fin = relatorio_robustez_fin(variaveis(df, realinhar_fin=True))

    tot = pp[pp.iso == "TOTAL"].drop(columns="iso")
    resumo_sus = sus.groupby(["tipo", "variavel"]).size().reset_index(name="ocorrencias")

    partes = ["# Tabela de amostra (Fase 1)", "", proveniencia(manifest), "",
              "Celulas por pais: **obs / obs com y=1 / crises distintas com ao menos um ano pre-crise na amostra**.",
              "Etapas cumulativas: " + "; ".join(f"{c} = {n}" for c, n in ETAPAS) + ".",
              f"Base: {len(df)} linhas, {df.iso.nunique()} paises, {df.year.min()}-{df.year.max()}, "
              f"{int((df.crisisJST == 1).sum())} inicios de crise. Em E0, y=1 usa qualquer inicio observado.",
              "E4b exclui as observacoes cuja variavel propria usa dado posterior a t (DECISIONS.md, D12 e D13; "
              "lista em `amostra_interpolacoes.md`).", ""]
    for nome, h, pos in CENARIOS:
        partes += [f"## {nome} (h={h}, exclusao: inicio + {pos} anos)", "", tabela_larga(pp, nome), "",
                   md(tot[tot.cenario == nome].drop(columns="cenario")), ""]
    partes += ["## Crises perdidas no cenario base", "",
               md(perd[perd.cenario == "base_h2_pos4"].drop(columns=["cenario", "descricao"])), "",
               "Robustezes: ver `amostra_crises_perdidas.csv`.", "",
               f"## Treino antes da primeira origem ({ORIGEM}) e de {ORIGEM} em diante", "",
               f"Treino: t <= {ORIGEM} - h. Avaliacao: t >= {ORIGEM}. Ficam fora das duas t={ORIGEM - 1} com h=2 "
               f"e t={ORIGEM - 2} e {ORIGEM - 1} com h=3. Sem modelagem.", "", md(ta), "",
               "## Efeito de leituras alternativas (nao adotadas)", "", md(alt), "",
               "Menor numero de outros paises nas medias globais dentro da amostra (h=2):", "",
               md(min_paises(d)), "",
               "Com a exclusao D12, os paises fora a Finlandia tem no maximo 16 outros com inclinacao em 1987-2013; por isso a leitura "
               "'exigem os 17' elimina tambem esses anos.", "",
               "## Referencia: sem a exclusao D12", "",
               "Mesmas regras, sem a etapa E4b e com os valores nas medias. CSVs: "
               "`amostra_por_pais_sem_exclusao.csv` e `amostra_crises_perdidas_sem_exclusao.csv`.", "",
               md(por_conjunto(pp_ref)), "",
               "Por pais, h=2 (obs/y1/crises):", "", tabela_larga(pp_ref, CENARIOS[0][0]), "",
               md(treino_avaliacao(ref)), "", md(min_paises(ref)), "",
               "Robustez com a Finlandia realinhada: `amostra_robustez_fin.md`.", ""]
    escrever("amostra.md", "\n".join(partes))

    resumo = (cob.groupby("variavel", sort=False)
              .agg(primeiro=("primeiro", "min"), ultimo=("ultimo", "max"), n=("n", "sum"),
                   lacunas=("n_lacunas", "sum")).reset_index())
    partes = ["# Cobertura por variavel e pais", "",
              "Celulas: primeiro-ultimo ano (n observacoes; g = lacunas internas). "
              "Anos das lacunas em `amostra_cobertura.csv`.",
              "As variaveis derivadas ja refletem a exclusao D12 (lacunas em inclinacao da FIN 1987-2013 e em "
              "d2_credito de ITA 1989 e IRL 1970); as series brutas nao mudam.", "", md(resumo), ""]
    c = cob.copy()
    c["cel"] = [f"{int(r.primeiro)}-{int(r.ultimo)} ({r.n}; g{r.n_lacunas})" for r in c.itertuples()]
    for bloco in [["crisisJST", "tloans", "gdp", "stir", "ltrate"], ["hpnom", "cpi", "ca"], PRINCIPAL, EXTRAS]:
        w = c[c.variavel.isin(bloco)].pivot(index="iso", columns="variavel", values="cel")[bloco]
        partes += [md(w.reset_index()), ""]
    partes += ["## Valores suspeitos (nao corrigidos)", "",
               "Triagem por limiar; lista completa em `amostra_suspeitos.csv`. Duplicatas (iso, year): 0.", "",
               md(resumo_sus), "",
               "## Observacoes sobre a propria fonte (nao corrigidas)", "",
               "- Documentacao p. 119: afirma que o total de emprestimos do Japao em 1992 e interpolado "
               "(media simples de 1991 e 1993). Na base, o valor de 1992 (441.3) NAO e essa media "
               f"({df[(df.iso == 'JPN') & df.year.isin([1991, 1993])].tloans.mean():.1f}); nao foi possivel confirmar "
               "qual dos dois esta certo. Se houver interpolacao, d2_credito de JPN em t=1992 usa informacao de 1993.",
               "- Base: PIB nominal da Irlanda identico em 2018, 2019 e 2020 (ver `amostra_suspeitos.csv`).",
               "- Interpolacoes e defasagens da fonte, inclusive as excluidas pela D12: ver `amostra_interpolacoes.md`.",
               ""]
    escrever("amostra_cobertura.md", "\n".join(partes))

    print("Hashes conferidos; documentacao validada.")
    print("\n" + tabela_larga(pp, "base_h2_pos4"))
    for nome, *_ in CENARIOS:
        print(f"\n{nome}\n" + tot[tot.cenario == nome][["etapa", "obs", "y1", "crises"]].to_string(index=False))
    print("\n" + ta.to_string(index=False))
    print("\n" + alt.to_string(index=False))
    print("\n" + interp.to_string(index=False))
    print("\nReferencia sem exclusao:\n" + por_conjunto(pp_ref).to_string(index=False))
    print("\nFIN realinhada:\n" + por_conjunto(pp_fin).to_string(index=False))
    print("\nCrises perdidas (base):")
    print(perd[perd.cenario == "base_h2_pos4"][["etapa", "iso", "inicio", "motivo"]].to_string(index=False))
    print(f"\nCronologia x base: so cronologia {doc['cron_so']}; so base {doc['base_so']}; n={doc['n_cron']}")


if __name__ == "__main__":
    main()
