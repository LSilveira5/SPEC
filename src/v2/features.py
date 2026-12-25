"""Alvo, amostra e variavel da v2 (SPEC_v2 secoes 4 e 5; D26 a D41 e D44).

Uso (na raiz do projeto):  .venv/Scripts/python src/v2/features.py
Gera reports/v2/fase2_variaveis.md. Nao treina modelos nem relaciona a variavel com crises.

`painel_emergentes` e `painel_avancadas` montam os paineis reais. A mascara nao usa
`filtros()` de src/v2/load.py: de la vem os dados, as listas D31-D34, D37, D39 e D41 e a referencia do relatorio.

Os modulos `load` e `features` importados por nome sao os da v1. O load.py da v2 e
carregado por caminho, e src/v2 sai do sys.path para nao os encobrir.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if __name__ == "features":
    raise ImportError("`features` e o modulo da v1; carregue src/v2/features.py por caminho, com outro nome")

V2 = Path(__file__).resolve().parent
ROOT = V2.parents[1]
sys.path[:] = [p for p in sys.path if Path(p).resolve() != V2]
if str(V2.parent) not in sys.path:
    sys.path.append(str(V2.parent))

from target import para_linhas, para_matriz  # noqa: E402

DATAS = (1970, 2025)          # periodo coberto por Laeven e Valencia
POP_MIN = 1_000_000
RENDA = ("LM", "UM", "H")
COLUNAS = ["iso", "year", "y", "d2_credito"]


# ---------------------------------------------------------------- alvo e amostra

def _inicios(df: pd.DataFrame, crises: pd.DataFrame, h: int) -> pd.DataFrame:
    """Matriz ano x pais: 1 no ano de inicio, 0 sem inicio, NaN fora do periodo das datas."""
    if df.duplicated(["iso", "year"]).any():
        raise ValueError("par (iso, year) repetido")
    if h < 1:
        raise ValueError("h deve ser pelo menos 1")
    if not crises["year"].between(*DATAS).all():
        raise ValueError(f"crise fora de {DATAS[0]}-{DATAS[1]}")
    anos = range(min(df["year"].min(), DATAS[0]), max(df["year"].max(), DATAS[1]) + 1)
    m = pd.DataFrame(np.nan, index=anos, columns=sorted(df["iso"].unique()))
    m.loc[DATAS[0]:DATAS[1]] = 0.0
    for iso, ano in zip(crises["iso"], crises["year"]):
        if iso in m.columns:
            m.loc[ano, iso] = 1.0
    return m


def _na_janela(m: pd.DataFrame, h: int) -> pd.DataFrame:
    """Ha inicio entre t+1 e t+h?"""
    return pd.DataFrame(np.any([m.shift(-k) == 1 for k in range(1, h + 1)], axis=0), m.index, m.columns)


def make_target(df: pd.DataFrame, crises: pd.DataFrame, h: int = 2,
                borderline_as_crisis: bool = False) -> pd.Series:
    """1 se uma crise comeca entre t+1 e t+h; 0 se a janela inteira e observada sem crise; senao NaN.

    A limitrofe so vale 1 com `borderline_as_crisis`; sem isso, quem a retira e a mascara.
    """
    m = _inicios(df, crises if borderline_as_crisis else crises[crises["limitrofe"] == 0], h)
    y = _na_janela(m, h).astype(float)
    completa = np.all([m.shift(-k).notna() for k in range(1, h + 1)], axis=0)
    return para_linhas(y.where((y == 1) | completa), df).rename("y")


def sample_mask(df: pd.DataFrame, crises: pd.DataFrame, h: int = 2, post: int = 4,
                max_inflation: float = 0.40, borderline_as_crisis: bool = False,
                jst: list | None = None, exclusions: list | None = None) -> pd.Series:
    """Regras de amostra da secao 4, sem olhar o credito.

    `max_inflation` em fracao. `jst`: paises a retirar. `exclusions`: dicts com iso e
    anos (valores de t; None = pais inteiro); None ou lista vazia nao exclui nada.
    """
    if post < 0:
        raise ValueError("post nao pode ser negativo")
    m = _inicios(df, crises, h)          # a limitrofe tambem dispara o pos-crise (D28)
    recuperacao = (m == 1).astype(int).rolling(post + 1, min_periods=1).max() == 1
    ok = ~para_linhas(recuperacao, df).astype(bool)
    if not borderline_as_crisis:
        limitrofe = _na_janela(_inicios(df, crises[crises["limitrofe"] == 1], h), h)
        ok &= ~para_linhas(limitrofe, df).astype(bool)

    infl = para_matriz(df, "deflator_pct").astype(float) / 100
    baixa = infl <= max_inflation        # ausente vira False: sai (D28)
    ok &= para_linhas(baixa & baixa.shift(1, fill_value=False) & baixa.shift(2, fill_value=False), df).astype(bool)

    ok &= df["year"].between(DATAS[0] - 1, DATAS[1] - h)
    ok &= (df["pop"] >= POP_MIN) & df["classe"].isin(RENDA) & ~df["iso"].isin(jst or [])
    for e in exclusions or []:
        ok &= ~((df["iso"] == e["iso"]) & (e["anos"] is None or df["year"].isin(e["anos"] or [])))
    return ok.astype(bool).rename("na_amostra")


# ---------------------------------------------------------------- variavel e paineis

def make_features(df: pd.DataFrame) -> pd.DataFrame:
    """d2_credito: credito/PIB em t menos em t-2, em fracao do PIB (D8)."""
    c = para_matriz(df, "credito_pct").astype(float) / 100
    return para_linhas(c - c.shift(2), df).to_frame("d2_credito")


def build_panel(df: pd.DataFrame, crises: pd.DataFrame, h: int = 2, post: int = 4,
                max_inflation: float = 0.40, borderline_as_crisis: bool = False,
                jst: list | None = None, exclusions: list | None = None) -> pd.DataFrame:
    """iso, year, y e d2_credito, so com linhas da amostra. A variavel e calculada antes do filtro."""
    x = make_features(df)
    p = pd.concat([df[["iso", "year"]], make_target(df, crises, h, borderline_as_crisis), x], axis=1)
    p = p[sample_mask(df, crises, h, post, max_inflation, borderline_as_crisis, jst, exclusions)
          & x["d2_credito"].notna()]
    return p.sort_values(["iso", "year"]).reset_index(drop=True)[COLUNAS]


def advanced_panel(df: pd.DataFrame, h: int = 2, post: int = 4) -> pd.DataFrame:
    """Amostra principal da v1 (com a D12), so com a variavel de credito."""
    import features as v1

    return v1.build_panel(df, h, post, "main")[COLUNAS]


# ---------------------------------------------------------------- dados reais

def carregar_load_v2():
    spec = importlib.util.spec_from_file_location("load_v2", V2 / "load.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def carregar_dados() -> dict:
    """Entradas dos dois paineis, com os hashes conferidos. A Siria ja vem corrigida (D30)."""
    import load as load_v1

    L = carregar_load_v2()
    for nome in ("WDI_CSV.zip", "OGHIST_2026_10_08.xlsx", "lv_wp2694.pdf"):
        L.exigir(L.sha256(L.RAW / nome) == L.FONTES[nome][1], f"hash divergente: {nome}")
    jst = L.conferir_jst()["paises"]     # confere tambem o hash da JST
    wdi, renda, cr = L.carregar_wdi(), L.carregar_renda(), L.extrair_crises()
    L.conferir_extracao_b(cr)
    df = wdi["painel"][["iso", "year", "credito_pct", "pop"]].assign(deflator_pct=wdi["painel"]["deflator"])
    df["classe"] = df["iso"].map({i: v[0] for i, v in renda["primeira"].items()})
    return {"load": L, "wdi": wdi, "renda": renda, "crises_lv": cr, "jst": jst, "emergentes": df,
            "crises": cr.rename(columns={"iso3": "iso", "ano_inicio": "year"})[["iso", "year", "limitrofe"]],
            "avancadas": load_v1.carregar_bruto()}


def exclusoes(L, fonte: bool = True, manter_zimbabue: bool = False, sem_siria: bool = False,
              sem_quebras: bool = False, sem_nicaragua: bool = False) -> list:
    """Lista para `exclusions`: D31-D33 e D37 (`fonte`) e as robustezes das D30, D32, D34/D39 e D41."""
    lista = [{"iso": i, "anos": range(a, b + 1)} for i, a, b, _, _ in L.EXCLUSOES_FONTE
             if fonte and not (manter_zimbabue and i == "ZWE")]
    if sem_siria:
        lista.append({"iso": "SYR", "anos": None})
    if sem_quebras:
        lista += [{"iso": i, "anos": [a, a + 1]} for i, anos in L.QUEBRAS.items() for a in anos]
    if sem_nicaragua:
        lista.append({"iso": "NIC", "anos": L.NICARAGUA})
    return lista


def painel_emergentes(dados: dict, excl: dict | None = None, sem_alta_renda: bool = False,
                      **parametros) -> pd.DataFrame:
    """Painel real dos emergentes. Sem argumentos, o caso base (D26 a D41).

    `excl`: opcoes de `exclusoes`. `parametros`: h, post, max_inflation, borderline_as_crisis.
    `sem_alta_renda` retira os paises de alta renda na primeira classificacao (robustez D44).
    """
    df = dados["emergentes"]
    if sem_alta_renda:
        df = df[df["classe"] != "H"]
    return build_panel(df, dados["crises"], jst=dados["jst"],
                       exclusions=exclusoes(dados["load"], **(excl or {})), **parametros)


def painel_avancadas(dados: dict, **parametros) -> pd.DataFrame:
    return advanced_panel(dados["avancadas"], **parametros)


# ---------------------------------------------------------------- relatorio da Fase 2

# cenario da Fase 1: (opcoes de exclusao, parametros)
CENARIOS = {
    "base": ({}, {}),
    "r_lim_como_crise": ({}, {"borderline_as_crisis": True}),
    "r_inflacao_25": ({}, {"max_inflation": 0.25}),
    "r_sem_siria": ({"sem_siria": True}, {}),
    "r_mantem_zimbabue": ({"manter_zimbabue": True}, {}),
    "r_sem_quebras": ({"sem_quebras": True}, {}),
    "r_sem_nicaragua": ({"sem_nicaragua": True}, {}),
    "r_sem_alta_renda": ({}, {"sem_alta_renda": True}),
    "x_sem_exclusoes_fonte": ({"fonte": False}, {}),
}
ESPERADO_BASE, ESPERADO_AVANCADAS = (2808, 85, 47, 40), (1694, 127, 67)
FIM_1O_TREINO = 1986          # t <= T-2 com T = 1988

# Leituras ja registradas: (grupo, iso, primeiro t, ultimo t, texto)
CAUSAS = [
    ("E", "CYP", 2008, 2009, "crédito +28% em 2008; o FMI mostra o mesmo"),
    ("E", "CYP", 2018, 2019, "crédito −24% em 2018; o FMI mostra o mesmo"),
    ("E", "QAT", 2020, 2021, "PIB −17% e crédito +13% em 2020"),
    ("E", "KWT", 2015, 2016, "PIB −26% e crédito +8% em 2015"),
    ("E", "KWT", 1991, 1991, "1990 ausente na fonte; variação de 1989 a 1991 sem verificação"),
    ("E", "KWT", 2022, 2023, "posterior à quebra de 2020, com outra cobertura (mantido, D38)"),
    ("E", "NZL", 1988, 1989, "provável quebra de série em 1988 (D34)"),
    ("E", "KOR", 2001, 2002, "quebra de série em 2001 (D34)"),
    ("E", "MYS", 1990, 1991, "provável quebra de série em 1990 (D34)"),
    ("E", "MYS", 1992, 1993, "provável quebra de série em 1992 (D34)"),
    ("E", "HUN", 1987, 1988, "quebra em 1987: crédito passa do banco central aos comerciais (D34)"),
    ("E", "ZAF", 2002, 2003, "provável quebra de série em 2002 (D34)"),
    ("E", "TTO", 2001, 2002, "troca de série em 2001 (D34)"),
    ("E", "POL", 2002, 2005, "quebras de série em 2002 e 2004 (D34)"),
    ("E", "TJK", 2004, 2005, "quebra de série em 2004 (D34)"),
    ("E", "TJK", 2006, 2007, "recuperação depois da quebra de 2004 (D39)"),
    ("E", "KGZ", 2007, 2008, "possível quebra em 2007 (D39)"),
    ("E", "JOR", 2008, 2009, "possível quebra em 2008 (D39)"),
    ("E", "NIC", 1979, 1980, "crédito nominal +80% em 1979, também no FMI; causa não encontrada (D41)"),
    ("E", "NIC", 1983, 1984, "crédito nominal −41% em 1983, também no FMI; causa não encontrada (D41)"),
    ("A", "IRL", 2015, 2016, "PIB nominal +35% em 2015 (v1, Fase 2)"),
    ("A", "DEU", 1920, 1920, "PIB nominal multiplicado por 2,7 em um ano (v1, Fase 2)"),
    ("A", "JPN", 1993, 1994, "possível quebra em 1993 (Q4)"),
]


# Escrita a mao a partir das tabelas; os dados estao fixados por hash.
LEITURA = """## Pontos que podem dominar um logit

Nada foi cortado nem transformado. O peso acima é uma indicação: a influência real também depende de y, que não foi olhado.

- **Primeira janela dos emergentes (t <= 1986):** é a mais concentrada. Cinco observações somam 28% da soma de quadrados, e a Nicarágua, com 16 observações, 24%. O crédito/PIB do país vai de 25,9% (1978) a 48,0% (1979) e de 55,2% (1982) a 28,0% (1983): saltos abaixo do limiar de 30 p.p., por isso fora da lista da Fase 1 e sem causa registrada. O crédito em moeda local do FMI mostra os mesmos movimentos (+80% em 1979 e −41% em 1983). Esses pontos estão em todas as janelas de treino dos modelos B e C e pesam mais nas primeiras. Os quatro da Nicarágua saem na robustez da D41.
- **Chipre:** 15 observações somam 17% da soma de quadrados da amostra inteira. O FMI confirma os movimentos de 2008 e 2018, e os demais anos não foram investigados. Os valores de 2016 em diante só entram no treino a partir de T = 2018.
- **Quebras da D34 e da D39:** Nova Zelândia 1988-1989, Coreia 2002 e Malásia 1992-1993 estão entre os 25 maiores e saem só na robustez. **Kuwait 1991** também é extremo e não está na lista.
- **Avançadas (treino do modelo A):** Suíça 1922 e 1937 e Alemanha 1920 são os maiores até 1986. Irlanda e Espanha 2005-2007 e Irlanda 2014-2016 só entram depois.
"""


def _crises_na(p: pd.DataFrame, inicios: set, h: int = 2) -> set:
    """Crises (iso, ano) antecedidas por ao menos uma observacao do painel."""
    obs = set(zip(p["iso"], p["year"]))
    return {(i, a) for i, a in inicios if any((i, a - k) in obs for k in range(1, h + 1))}


def _resumo(p: pd.DataFrame, inicios: set) -> tuple:
    c = _crises_na(p, inicios)
    return len(p), int(p["y"].sum()), len(c), len({i for i, _ in c})


def _por_pais(p: pd.DataFrame, inicios: set, paises: list) -> pd.DataFrame:
    c = pd.Series([i for i, _ in _crises_na(p, inicios)], dtype=object).value_counts()
    g = p.groupby("iso")["y"]
    return pd.DataFrame({"obs": g.size(), "y1": g.sum(), "crises": c}).reindex(paises).fillna(0).astype(int)


def _primeira_origem(p: pd.DataFrame, inicios: set) -> tuple:
    """Primeiro T com ao menos 10 crises em t <= T-2, e quantas sao."""
    for T in range(DATAS[0], DATAS[1]):
        n = len(_crises_na(p[p["year"] <= T - 2], inicios))
        if n >= 10:
            return T, n
    return None, 0


def _sim(ok) -> str:
    return "sim" if ok else "NAO"


def _barra(t) -> str:
    return "/".join(str(int(v)) for v in t)


def _linha_a_linha(p: pd.DataFrame, ref: pd.DataFrame) -> dict:
    j = p.merge(ref, on=["iso", "year"], how="outer", suffixes=("", "_ref"), indicator=True)
    dos_dois = j[j["_merge"] == "both"]
    so, y = int((j["_merge"] != "both").sum()), int((dos_dois["y"] != dos_dois["y_ref"]).sum())
    dif = float((dos_dois["d2_credito"] - dos_dois["d2_credito_ref"]).abs().max())
    return {"chaves só em um lado": so, "y diferentes": y, "maior diferença em d2_credito": f"{dif:.1e}",
            "linhas iguais": _sim(so == 0 and y == 0 and dif < 1e-12)}


def _emergentes_contra_fase1(dados: dict, paineis: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Totais, primeira origem e linhas em cada cenario; e o caso base por pais."""
    L, cr = dados["load"], dados["crises"]
    alt = pd.read_csv(L.REPORTS / "amostra_alternativas.csv").set_index("cenario")
    prep = L.preparar(dados["wdi"], dados["renda"])
    todas, linhas = [], []
    for nome, (_, par) in CENARIOS.items():
        sel = cr if par.get("borderline_as_crisis") else cr[cr["limitrofe"] == 0]
        ini, p, a = set(zip(sel["iso"], sel["year"])), paineis[nome], alt.loc[nome]
        obtido, ref = _resumo(p, ini), tuple(a[["obs", "y1", "crises", "paises_com_crise"]])
        origem, ref_o = _primeira_origem(p, ini), (a["s6_T"], a["s6_crises_treino"])
        ok = obtido == ref and origem == ref_o and (nome != "base" or obtido == ESPERADO_BASE)
        todas.append({"cenário": nome, "obs/y=1/crises/países": _barra(obtido), "Fase 1": _barra(ref),
                      "primeira origem T (crises no treino)": f"{origem[0]} ({origem[1]})",
                      "origem na Fase 1": f"{ref_o[0]} ({ref_o[1]})", "ok": _sim(ok)})
        cfg = {**L.CASO_BASE, **{c[0]: c[3] for c in L.CENARIOS}[nome]}
        masc, y = L.filtros(prep, dados["jst"], dados["crises_lv"], cfg)
        linhas.append({"painel": nome, **_linha_a_linha(p, prep.assign(y=y)[masc[-1]][COLUNAS])})
        if nome == "base":
            r = pd.read_csv(L.REPORTS / "amostra_por_pais.csv", keep_default_na=False)
            r = r[r["etapa"] == "E10"].set_index("iso")[["obs", "y1", "crises"]].astype(int)
            pais = _por_pais(p, ini, list(r.index)).join(r.add_suffix("_ref"))
    return pd.DataFrame(todas), pd.DataFrame(linhas), pais


def _avancadas_contra_v1(dados: dict, p: pd.DataFrame) -> tuple[dict, dict, pd.DataFrame]:
    import load as v1

    bruto = dados["avancadas"]
    ini = set(zip(bruto["iso"][bruto["crisisJST"] == 1], bruto["year"][bruto["crisisJST"] == 1]))
    r = pd.read_csv(v1.REPORTS / "amostra_por_pais.csv")
    r = r[(r["cenario"] == "base_h2_pos4") & (r["etapa"] == "E5")].set_index("iso")[["obs", "y1", "crises"]]
    r = r[r.index.isin(bruto["iso"])].astype(int)
    obtido, ref = _resumo(p, ini)[:3], tuple(int(v) for v in r.sum())
    d = v1.variaveis(bruto)
    ref_x = d.assign(y=v1.rotular(bruto, 2))[v1.mascaras(d, 2, 4)[-2]]
    linha = {"painel": "avançadas", **_linha_a_linha(p, ref_x[COLUNAS])}
    return ({"painel": "avançadas (v1, principal)", "obs/y=1/crises": _barra(obtido), "Fase 1 da v1": _barra(ref),
             "esperado": _barra(ESPERADO_AVANCADAS), "ok": _sim(obtido == ref == ESPERADO_AVANCADAS)},
            linha, _por_pais(p, ini, list(r.index)).join(r.add_suffix("_ref")))


def _vazamento(dados: dict) -> pd.DataFrame:
    """Em cada corte t, muda o que e posterior e compara variavel, mascara e y ate t."""
    df, cr = dados["emergentes"], dados["crises"]
    col = ["credito_pct", "deflator_pct", "pop"]
    df = df.astype({c: float for c in col})

    def calcula(d, c):
        m = sample_mask(d, c, jst=dados["jst"], exclusions=exclusoes(dados["load"]))
        return pd.concat([make_features(d), m, make_target(d, c)], axis=1)

    ref, rng, linhas = calcula(df, cr), np.random.default_rng(0), []
    cortes = range(int(df["year"].min()), int(df["year"].max()))
    for modo in ("dados trocados por números aleatórios", "dados apagados", "linhas removidas",
                 "crises posteriores a t+2 apagadas"):
        ruins = dict.fromkeys(ref, 0)
        controle = dict.fromkeys(ref, 0)
        for t in cortes:
            fut, d, c = df["year"] > t, df.copy(), cr
            if modo.startswith("crises"):
                c = cr[cr["year"] <= t + 2]
            elif modo.startswith("linhas"):
                d = df[~fut]
            elif modo.startswith("dados apagados"):
                d.loc[fut, col] = np.nan
            else:
                n = int(fut.sum())
                d.loc[fut, col] = np.column_stack([rng.uniform(1, 200, n), rng.uniform(-10, 80, n),
                                                   rng.uniform(5e5, 5e6, n)])
            novo = calcula(d, c)
            for v in ref:
                ruins[v] += not ref.loc[~fut, v].equals(novo.loc[df.index[~fut], v])
                if len(d) == len(df):
                    controle[v] += not ref.loc[fut, v].equals(novo.loc[fut, v])
        nomes = {"d2_credito": "variável", "na_amostra": "máscara", "y": "y"}
        linhas.append({"o que muda depois de t": modo, "cortes": f"{cortes[0]} a {cortes[-1]} ({len(cortes)})",
                       "cortes com mudança até t (variável / máscara / y)": " / ".join(str(ruins[v]) for v in nomes),
                       "controle: cortes com mudança depois de t": "não se aplica" if modo.startswith("linhas")
                       else " / ".join(str(controle[v]) for v in nomes),
                       "ok": _sim(not any(ruins.values()))})
    return pd.DataFrame(linhas)


def _descritivas(grupos: dict) -> pd.DataFrame:
    t = pd.DataFrame({g: p["d2_credito"].describe(percentiles=[.01, .05, .25, .5, .75, .95, .99])
                      for g, p in grupos.items()})
    t.index = ["n", "média", "desvio-padrão", "mínimo", "p1", "p5", "p25", "mediana", "p75", "p95", "p99", "máximo"]
    s = t.map(lambda v: f"{v:.4f}")
    s.loc["n"] = t.loc["n"].astype(int).astype(str)
    s.loc["países"] = [str(p["iso"].nunique()) for p in grupos.values()]
    s.loc["anos"] = [f"{p['year'].min()} a {p['year'].max()}" for p in grupos.values()]
    return s.rename_axis("estatística").reset_index()


def _peso(grupos: dict) -> pd.DataFrame:
    """Parcela da soma dos quadrados dos desvios que vem das observacoes mais distantes da media."""
    linhas = []
    for g, p in grupos.items():
        x = p["d2_credito"]
        q = ((x - x.mean()) ** 2).sort_values(ascending=False)
        i, um = q.index[0], int(np.ceil(len(q) / 100))
        pais = q.groupby(p["iso"]).sum().sort_values(ascending=False)
        linhas.append({"painel": g, "n": len(p), "mais distante": f"{p.at[i, 'iso']} {p.at[i, 'year']}",
                       "distância em desvios-padrão": f"{abs(x[i] - x.mean()) / x.std():.1f}",
                       "% da soma de quadrados: 1 obs.": f"{100 * q.iloc[0] / q.sum():.1f}",
                       "5 obs.": f"{100 * q.iloc[:5].sum() / q.sum():.1f}",
                       "1% das obs.": f"{100 * q.iloc[:um].sum() / q.sum():.1f} ({um} obs.)",
                       "país com maior peso": f"{pais.index[0]}: {100 * pais.iloc[0] / q.sum():.1f}% "
                                              f"({(p['iso'] == pais.index[0]).sum()} obs.)",
                       "obs. a mais de 5 desvios": int((np.sqrt(q) > 5 * x.std()).sum()),
                       "desvio sem as 5": f"{x.drop(q.index[:5]).std():.4f}"})
    return pd.DataFrame(linhas)


def _extremos(p: pd.DataFrame, grupo: str, k: int) -> pd.DataFrame:
    x = p["d2_credito"]
    z = (x - x.mean()) / x.std()
    linhas = []
    for i in z.abs().sort_values(ascending=False, kind="stable").index[:k]:
        iso, t = p.at[i, "iso"], p.at[i, "year"]
        causa = [c for g, pais, a, b, c in CAUSAS if g == grupo and pais == iso and a <= t <= b]
        linhas.append({"país": iso, "t": t, "d2_credito": f"{x[i]:.4f}", "desvios da média": f"{z[i]:+.1f}",
                       "causa registrada": "; ".join(causa) or "não investigada"})
    return pd.DataFrame(linhas)


def _fora_do_treino(em: pd.DataFrame, av: pd.DataFrame) -> str:
    """Observacoes emergentes de avaliacao fora do intervalo do treino das avancadas em cada origem."""
    fora, n = 0, 0
    for T, g in em[em["year"] >= FIM_1O_TREINO + 2].groupby("year"):
        x = av.loc[av["year"] <= T - 2, "d2_credito"]
        n, fora = n + len(g), fora + int((~g["d2_credito"].between(x.min(), x.max())).sum())
    return f"{fora} de {n}"


def _md(t: pd.DataFrame) -> str:
    linhas = [list(t.columns), ["---"] * t.shape[1]] + t.astype(str).values.tolist()
    return "\n".join("| " + " | ".join(map(str, l)) + " |" for l in linhas)


def _tabela_pais(t: pd.DataFrame) -> str:
    """So paises com observacoes em algum dos lados."""
    c = ["obs", "y1", "crises"]
    r = [x + "_ref" for x in c]
    t = t[(t[c + r] != 0).any(axis=1)]
    return _md(pd.DataFrame({"iso": t.index, "obs/y=1/crises": t[c].apply(_barra, axis=1),
                             "Fase 1": t[r].apply(_barra, axis=1)}))


def _paises_divergentes(t: pd.DataFrame) -> int:
    return int((t[["obs", "y1", "crises"]].to_numpy() != t[["obs_ref", "y1_ref", "crises_ref"]].to_numpy())
               .any(axis=1).sum())


def main() -> None:
    dados = carregar_dados()
    paineis = {n: painel_emergentes(dados, e, **par) for n, (e, par) in CENARIOS.items()}
    em, av = paineis["base"], painel_avancadas(dados)
    totais, linhas, pais_em = _emergentes_contra_fase1(dados, paineis)
    tot_av, linha_av, pais_av = _avancadas_contra_v1(dados, av)
    linhas = pd.concat([linhas, pd.DataFrame([linha_av])], ignore_index=True)
    vaz = _vazamento(dados)
    div_em, div_av = _paises_divergentes(pais_em), _paises_divergentes(pais_av)
    invalidos = int((~np.isfinite(pd.concat([em, av])[["y", "d2_credito"]])).sum().sum())

    em86, av86 = em[em["year"] <= FIM_1O_TREINO], av[av["year"] <= FIM_1O_TREINO]
    grupos = {"emergentes": em, "avançadas": av, "emergentes, t <= 1986": em86, "avançadas, t <= 1986": av86}
    texto = f"""# Fase 2 da v2: alvo e variável

Gerado por `python src/v2/features.py`. Descrição incondicional: a variável não é cruzada com crises, nenhum modelo foi rodado e nenhum valor foi cortado ou transformado.

Dados: Banco Mundial (WDI e classificação de renda), Laeven e Valencia (2026) e JST R6 (CC BY-NC-SA 4.0), com os hashes da Fase 1.

## Fórmula e unidade

- **Variável:** `d2_credito` = crédito/PIB em t menos crédito/PIB em t-2, por ano de calendário. **Fração do PIB:** 0,10 = 10 pontos percentuais.
- **Emergentes:** `FD.AST.PRVT.GD.ZS` dividido por 100, com a Síria já corrigida (D30). **Avançadas:** `tloans/gdp` da JST, a mesma variável da v1.
- **Alvo:** y = 1 se uma crise começa em t+1 ou t+2.
- **Deflator:** em percentual na fonte; os limites de 40% e 25% entram como 0,40 e 0,25.

## Contagens contra a Fase 1

Emergentes, contra `amostra_alternativas.csv`:

{_md(totais)}

{_md(pd.DataFrame([tot_av]))}

Por país, no caso base: {div_em} divergências nos {len(pais_em)} países do WDI e {div_av} nos {len(pais_av)} da JST. Tabelas no fim.

Cenários da Fase 1 fora desta tabela: os que mudam a definição de população, de renda ou das datas, o de deflator ausente que fica e o de limítrofe sem gatilho. Nenhum parâmetro de `build_panel` os cobre.

## Comparação linha a linha

Emergentes contra `filtros()` e `preparar()` de `src/v2/load.py`; avançadas contra `variaveis()`, `rotular()` e `mascaras()` de `src/load.py`. Valores ausentes ou infinitos nos painéis: {invalidos}.

{_md(linhas)}

## Vazamento na base real

Para cada corte t, muda-se tudo o que é posterior a t e recalculam-se variável, máscara e y. Exige igualdade exata até t.

{_md(vaz)}

- A máscara em t usa datas de crise até t+2 (limítrofe na janela), como o próprio y. Nenhum outro dado posterior a t entra.
- A classe de renda é fixa por país e não foi alterada no teste. Nas 612 observações anteriores à primeira classificação do país (609 antes de 1987 e três da Sérvia: 1999, 2004 e 2005) ela é informação posterior, como registra `amostra.md`.
- O teste cobre o código, não a fonte: não detecta séries revisadas nem valores que já embutem dados futuros.
- Nas avançadas, a mesma verificação está em `reports/fase2_variaveis.md`, da v1.

## Descritivas de d2_credito

{_md(_descritivas(grupos))}

A primeira janela de treino dos emergentes vai até t = 1986 (origem T = 1988).

## Peso dos extremos

Parcela da soma dos quadrados dos desvios em relação à média do painel. Mede só a posição da variável, sem olhar y.

{_md(_peso(grupos))}

**Extrapolação:** {_fora_do_treino(em, av)} observações emergentes com t >= 1988 ficam fora do intervalo entre mínimo e máximo das avançadas no treino da mesma origem (t <= T-2).

## Observações extremas

As mais distantes da média de cada painel. "Não investigada" quer dizer que os relatórios da Fase 1 não trazem causa.

### Emergentes, amostra inteira

{_md(_extremos(em, "E", 25))}

### Emergentes, t <= 1986

{_md(_extremos(em86, "E", 12))}

### Avançadas, amostra inteira

{_md(_extremos(av, "A", 12))}

### Avançadas, t <= 1986

{_md(_extremos(av86, "A", 12))}

{LEITURA}
## Casos decididos em D37 a D41

{_pendencias(em)}

## Contagens por país

### Emergentes (caso base)

{_tabela_pais(pais_em)}

### Avançadas

{_tabela_pais(pais_av)}
"""
    (dados["load"].REPORTS / "fase2_variaveis.md").write_text(texto, encoding="utf-8", newline="\n")
    print(_md(totais), _md(pd.DataFrame([tot_av])), _md(linhas), _md(vaz), sep="\n\n")
    print(f"\npaises divergentes: {div_em} emergentes, {div_av} avancadas; valores invalidos: {invalidos}")
    oks = [*totais["ok"], tot_av["ok"], *linhas["linhas iguais"], *vaz["ok"]]
    if "NAO" in oks or div_em or div_av or invalidos:
        sys.exit("ERRO: alguma verificacao falhou; ver reports/v2/fase2_variaveis.md")


def _pendencias(em: pd.DataFrame) -> str:
    """Valores e posicao das observacoes citadas em D37 a D41."""
    x = em["d2_credito"]
    posto = (x - x.mean()).abs().rank(ascending=False, method="first").astype(int)

    def lista(iso, anos):
        q = em[(em["iso"] == iso) & em["year"].isin(anos)]
        return "; ".join(f"{iso} {t}: {x[i]:+.3f} ({posto[i]}ª)" for i, t in q["year"].items()) or "fora da amostra"

    return "\n".join([
        "Valor de `d2_credito` e, entre parênteses, a posição por distância da média na amostra inteira. As mantidas continuam no caso base.", "",
        f"- **D37, El Salvador** em t = 1986 e 1987 (PIB e crédito em dólar): {lista('SLV', [1986, 1987])}.",
        f"- **D38, Kuwait** (depois da quebra de 2020; mantido): {lista('KWT', [2022, 2023])}.",
        f"- **D39, só na robustez sem quebras:** {lista('KGZ', [2007, 2008])}; {lista('JOR', [2008, 2009])}; "
        f"{lista('TJK', [2006, 2007])}.",
        f"- **D41, só na robustez sem esses anos:** {lista('NIC', [1979, 1980, 1983, 1984])}."])


if __name__ == "__main__":
    main()
