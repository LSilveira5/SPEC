"""Fase 4 da v2: termometro com dados do BIS ate 2025 (SPEC_v2 secao 8; D45 e Q24).

Uso (na raiz do projeto):  .venv/Scripts/python src/v2/termometro.py
O teste de compatibilidade vem antes dos modelos: grupo reprovado nao tem probabilidade calculada.
A previsao registrada (reports/v2/termometro_t2025.csv) nunca e sobrescrita por outra diferente.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def _modulo(nome: str):
    spec = importlib.util.spec_from_file_location(nome + "_v2", Path(__file__).resolve().with_name(nome + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F = _modulo("features")                       # tira src/v2 do sys.path: daqui em diante, nomes da v1
from models import fit_logit  # noqa: E402

DATA = "2026-12-25"
REL = F.ROOT / "reports" / "v2"
T, POST, LIMITE, MIN_ANOS, INFLACAO = 2025, 4, 0.8, 10, 40.0
X = "d2_credito"
GRUPOS = {"avancada": "avançadas", "emergente": "emergentes", "fora": "fora da população"}
OUTRA = {"avancada": "JST", "emergente": "Banco Mundial"}
NOMES = dict(par.split(":") for par in (
    "ARG:Argentina|AUS:Austrália|AUT:Áustria|BEL:Bélgica|BRA:Brasil|CAN:Canadá|CHE:Suíça|CHL:Chile|CHN:China|COL:Colômbia|"
    "CZE:Tchéquia|DEU:Alemanha|DNK:Dinamarca|ESP:Espanha|FIN:Finlândia|FRA:França|GBR:Reino Unido|GRC:Grécia|"
    "HKG:Hong Kong|HUN:Hungria|IDN:Indonésia|IND:Índia|IRL:Irlanda|ISR:Israel|ITA:Itália|JPN:Japão|KOR:Coreia do Sul|"
    "LUX:Luxemburgo|MEX:México|MYS:Malásia|NLD:Países Baixos|NOR:Noruega|NZL:Nova Zelândia|POL:Polônia|PRT:Portugal|"
    "RUS:Rússia|SAU:Arábia Saudita|SGP:Singapura|SWE:Suécia|THA:Tailândia|TUR:Turquia|USA:Estados Unidos|"
    "ZAF:África do Sul").split("|"))


# ---------------------------------------------------------------- series

def serie_q4(bis: pd.DataFrame) -> pd.DataFrame:
    """Credito no 4o trimestre, em fracao do PIB. Entrada: iso, periodo ('2025-Q4') e valor em % do PIB."""
    q = bis[bis["periodo"].str.endswith("Q4")].dropna(subset=["valor"])
    return pd.DataFrame({"iso": q["iso"], "year": q["periodo"].str[:4].astype(int),
                         "credito": q["valor"] / 100}).reset_index(drop=True)


def variacao2(s: pd.DataFrame) -> pd.DataFrame:
    """d2: credito em t menos em t-2, por ano de calendario. O arredondamento tira so o ruido de ponto flutuante,
    que faria variacoes iguais parecerem diferentes em `posicao`."""
    antes = s[["iso", "year", "credito"]].assign(year=s["year"] + 2)
    m = s[["iso", "year", "credito"]].merge(antes, on=["iso", "year"], suffixes=("", "_2"), validate="1:1")
    return m.assign(d2=(m["credito"] - m["credito_2"]).round(12))[["iso", "year", "d2"]].dropna().reset_index(drop=True)


def ler_bis(L) -> dict:
    """Series do BIS em % do PIB, ajustadas por quebras: 'B' = bancos, 'A' = todos os credores."""
    L.exigir(L.sha256(L.RAW / "WS_TC_csv_flat.zip") == L.FONTES["WS_TC_csv_flat.zip"][1], "hash divergente: BIS")
    col = {"FREQ:Frequency": "freq", "BORROWERS_CTY:Borrowers' country": "pais", "TC_BORROWERS:Borrowing sector": "tomador",
           "TC_LENDERS:Lending sector": "credor", "VALUATION:Valuation method": "valoracao", "UNIT_TYPE:Unit type": "unidade",
           "TC_ADJUST:Adjustment": "ajuste", "TIME_PERIOD:Time period or range": "periodo", "OBS_VALUE:Observation Value": "valor"}
    x = L.ler_zip("WS_TC_csv_flat.zip", "WS_TC_csv_flat.csv", usecols=list(col), low_memory=False).rename(columns=col)
    x = x.dropna(subset=["periodo", "valor"])
    for c in ("freq", "pais", "tomador", "credor", "valoracao", "unidade", "ajuste"):
        x[c] = x[c].str.split(":").str[0]
    return {c: x[(x["freq"] == "Q") & (x["tomador"] == "P") & (x["credor"] == c) & (x["valoracao"] == "M")
                 & (x["unidade"] == "770") & (x["ajuste"] == "A")][["pais", "periodo", "valor"]] for c in "BA"}


# ---------------------------------------------------------------- compatibilidade e portao

def compatibilidade(bis: pd.DataFrame, outra: pd.DataFrame, paises: list, min_anos: int = MIN_ANOS) -> pd.DataFrame:
    """Correlacao de Pearson entre as duas variacoes (iso, year, d2), por pais, nos anos em que ambas existem."""
    j = bis.dropna(subset=["d2"]).merge(outra.dropna(subset=["d2"]), on=["iso", "year"], suffixes=("", "_o"), validate="1:1")
    linhas = []
    for iso in paises:
        g = j[j["iso"] == iso]
        n = len(g)
        corr = float(np.corrcoef(g["d2"], g["d2_o"])[0, 1]) if n >= 2 and min(g["d2"].std(), g["d2_o"].std()) > 0 else np.nan
        linhas.append({"iso": iso, "n": n, "primeiro": g["year"].min() if n else pd.NA, "ultimo": g["year"].max() if n else pd.NA,
                       "corr": corr, "na_mediana": bool(n >= min_anos and np.isfinite(corr))})
    return pd.DataFrame(linhas).astype({"primeiro": "Int64", "ultimo": "Int64"})


def decide(tabela: pd.DataFrame, limite: float = LIMITE) -> tuple[float, bool]:
    """Mediana dos paises validos e se o grupo passa (mediana >= limite)."""
    c = tabela.loc[tabela["na_mediana"].astype(bool), "corr"]
    m = float(np.median(c)) if len(c) else float("nan")
    return m, bool(m >= limite)


def aplicar_portao(df: pd.DataFrame, aprovados: list) -> pd.DataFrame:
    """Apaga a probabilidade dos grupos nao aprovados; o resto fica."""
    return df.assign(p=df["p"].where(df["grupo"].isin(aprovados)))


# ---------------------------------------------------------------- por pais

def posicao(d: pd.DataFrame, iso: str, ano: int) -> tuple[float, int]:
    """% dos anos do pais, ate `ano`, com variacao menor ou igual a de `ano`; e o numero de anos."""
    h = d[(d["iso"] == iso) & (d["year"] <= ano)].dropna(subset=["d2"])
    atual = h.loc[h["year"] == ano, "d2"]
    if atual.empty:
        return float("nan"), len(h)
    return float(100 * (h["d2"] <= atual.iloc[0]).mean()), len(h)


def elegivel(d: dict, t: int = T) -> tuple[bool, str]:
    """Regras da amostra em t. `d`: grupo, deflator {ano: %} e crises (anos de inicio, com as limitrofes)."""
    if d["grupo"] == "fora":
        return False, "fora da população da v2"
    motivos = [f"crise iniciada em {a}" for a in d["crises"] if t - POST <= a <= t]
    if d["grupo"] == "emergente":
        for a in range(t - 2, t + 1):
            v = d["deflator"].get(a, np.nan)
            if pd.isna(v):
                motivos.append(f"deflator ausente em {a}")
            elif v > INFLACAO:
                motivos.append(f"deflator acima de 40% em {a}")
    return not motivos, "; ".join(motivos)


def ajustar(av: pd.DataFrame, em: pd.DataFrame, modelo: str) -> tuple:
    """A: so avancadas. C: os dois grupos, inclinacao comum e intercepto proprio. Todos os rotulos dos paineis."""
    treino = av.assign(emergente=0.0)
    if modelo == "C":
        treino = pd.concat([em.assign(emergente=1.0), treino], ignore_index=True)
    return fit_logit(treino, [X] if modelo == "A" else [X, "emergente"]), treino


def prever(av: pd.DataFrame, em: pd.DataFrame, atual: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta p, modelo (A nas avancadas, C nos emergentes) e fora_do_intervalo do treino do modelo."""
    r = atual.assign(p=np.nan, modelo="", fora_do_intervalo=False)
    for grupo, modelo in (("avancada", "A"), ("emergente", "C")):
        s = (r["grupo"] == grupo) & r[X].notna()
        r.loc[r["grupo"] == grupo, "modelo"] = modelo
        if s.any():                           # modelo sem pais a prever nao e ajustado
            f, treino = ajustar(av, em, modelo)
            r.loc[s, "p"] = f.predict_proba1(r[s].assign(emergente=float(modelo == "C")))
            r.loc[s, "fora_do_intervalo"] = ~r.loc[s, X].between(treino[X].min(), treino[X].max())
    return r


# ---------------------------------------------------------------- registro

def registrar(df: pd.DataFrame, caminho: Path) -> None:
    """Grava a previsao uma unica vez. Repetir com o mesmo conteudo nao faz nada; conteudo diferente da erro."""
    novo = df.to_csv(index=False, float_format="%.10g", lineterminator="\n").encode("utf-8")
    caminho = Path(caminho)
    if not caminho.exists():
        with caminho.open("xb") as f:
            f.write(novo)
    elif caminho.read_bytes() != novo:
        raise RuntimeError(f"previsao ja registrada com conteudo diferente: {caminho}. Correcao entra como nova versao, "
                           "em outro arquivo")


def registrar_meta(meta: dict, caminho: Path) -> None:
    """Como `registrar`, para os metadados. Fora da comparacao: o commit, preenchido depois, e a data de acesso das
    fontes, que muda quando alguem baixa os mesmos arquivos (o hash continua conferido)."""
    if not caminho.exists():
        caminho.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        return

    def sem(m: dict) -> dict:
        m = {k: v for k, v in m.items() if k != "commit_do_codigo"}
        if "fontes" in m:
            m["fontes"] = {n: {k: v for k, v in f.items() if k != "acesso"} for n, f in m["fontes"].items()}
        return m
    if sem(json.loads(caminho.read_text("utf-8"))) != sem(json.loads(json.dumps(meta))):
        raise RuntimeError(f"metadados ja registrados com conteudo diferente: {caminho}")


# ---------------------------------------------------------------- calculo com a base real

def montar(dados: dict) -> dict:
    """Variacoes, grupos e teste de compatibilidade. Nenhum modelo."""
    import features as v1

    L, df = dados["load"], dados["emergentes"]
    iso3 = {v: k for k, v in dados["wdi"]["paises"]["2-alpha code"].items()}
    d2 = {}
    for credor, x in ler_bis(L).items():      # agregados do BIS (zona do euro etc.) nao tem ISO3 e saem
        x = x.assign(iso=x["pais"].map(iso3)).dropna(subset=["iso"])
        d2[credor] = variacao2(serie_q4(x))
    hoje = df[df["year"] == T].set_index("iso")
    paises = sorted(d2["B"].loc[d2["B"]["year"] == T, "iso"])
    grupo = {i: "avancada" if i in dados["jst"] else
             "emergente" if hoje.at[i, "pop"] >= F.POP_MIN and hoje.at[i, "classe"] in F.RENDA else "fora" for i in paises}
    membros = {g: [i for i in paises if grupo[i] == g] for g in GRUPOS}
    L.exigir([len(membros[g]) for g in ("avancada", "emergente")] == [18, 21], "grupos diferentes dos da Q24 (18 e 21)")

    jst = dados["avancadas"]
    outra = {"avancada": jst[["iso", "year"]].assign(d2=v1.make_features(jst)[X]),
             "emergente": df[["iso", "year"]].assign(d2=F.make_features(df)[X])}
    paineis = {"avancada": F.painel_avancadas(dados), "emergente": F.painel_emergentes(dados)}
    compat, decisao = {}, {}
    for g, o in outra.items():
        c = compatibilidade(d2["B"], o, membros[g])
        so = compatibilidade(d2["B"], paineis[g].rename(columns={X: "d2"})[["iso", "year", "d2"]], membros[g])
        decisao[g] = {"mediana": decide(c)[0], "passa": decide(c)[1], "mediana_amostra": decide(so)[0],
                      "paises_amostra": int(so["na_mediana"].sum())}
        compat[g] = c.assign(n_amostra=so["n"], corr_amostra=so["corr"])
    return {"d2": d2, "grupo": grupo, "compat": compat, "decisao": decisao, "paineis": paineis}


def tabela_previsao(dados: dict, m: dict) -> tuple[pd.DataFrame, list]:
    """Uma linha por pais do BIS, em ordem alfabetica. So os elegiveis de grupo aprovado chegam ao modelo."""
    aprovados = [g for g, d in m["decisao"].items() if d["passa"]]
    defl = dados["emergentes"].set_index(["iso", "year"])["deflator_pct"]
    lv, jst = dados["crises"], dados["avancadas"]
    linhas = []
    for iso, g in m["grupo"].items():
        crises = sorted(lv.loc[lv["iso"] == iso, "year"])
        if g == "avancada":                   # JST ate 2020; depois, Laeven e Valencia
            crises = sorted(jst.loc[(jst["iso"] == iso) & (jst["crisisJST"] == 1), "year"]) + [a for a in crises if a > 2020]
        ok, motivo = elegivel({"grupo": g, "deflator": {a: defl.get((iso, a), np.nan) for a in range(T - 2, T + 1)},
                               "crises": crises})
        motivos = [motivo] if motivo else []
        if g in m["decisao"]:
            c = m["compat"][g].set_index("iso").loc[iso]
            if c["n"] < MIN_ANOS:
                motivos.append(f"menos de {MIN_ANOS} anos em comum com a outra fonte")
            if g not in aprovados:
                motivos.append("grupo reprovado no teste de compatibilidade")
        v = {k: d.set_index(["iso", "year"])["d2"].get((iso, T), np.nan) for k, d in m["d2"].items()}
        pct, n = posicao(m["d2"]["B"], iso, T)
        p = m["paineis"].get(g)
        linhas.append({"iso": iso, "pais": NOMES[iso], "grupo": g, "t": T, X: round(v["B"], 6),
                       "d2_credito_total": round(v["A"], 6), "freq_historica_grupo": np.nan if p is None else round(p["y"].mean(), 6),
                       "posicao_pct": round(pct, 2), "n_anos": n, "motivo_sem_probabilidade": "; ".join(motivos)})
    r = pd.DataFrame(linhas)
    vai = r["motivo_sem_probabilidade"] == ""
    p = aplicar_portao(prever(m["paineis"]["avancada"], m["paineis"]["emergente"], r.loc[vai, ["iso", "grupo", X]]), aprovados)
    r = r.merge(p[["iso", "modelo", "p", "fora_do_intervalo"]], on="iso", how="left")
    r = r.sort_values("pais", key=lambda c: c.str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii"))
    r["p"] = r["p"].round(6)
    ordem = ["iso", "pais", "grupo", "t", X, "d2_credito_total", "modelo", "p", "freq_historica_grupo", "posicao_pct", "n_anos",
             "fora_do_intervalo", "motivo_sem_probabilidade"]
    return r[ordem].reset_index(drop=True), aprovados


def coeficientes(m: dict, aprovados: list) -> dict:
    """Parametros na escala original (d2 em fracao do PIB) e tamanho do treino, so dos modelos usados."""
    saida = {}
    for g in aprovados:
        nome = {"avancada": "A", "emergente": "C"}[g]
        f, treino = ajustar(m["paineis"]["avancada"], m["paineis"]["emergente"], nome)
        incl = f.coef_ / f.scale_.to_numpy()
        saida[nome] = {"aplicado_a": GRUPOS[g], "intercepto": round(float(f.intercept_ - (incl * f.mean_.to_numpy()).sum()), 6),
                       "inclinacao_d2": round(float(incl[0]), 6),
                       **({"adicional_emergentes": round(float(incl[1]), 6)} if nome == "C" else {}),
                       "convergiu": bool(f.converged_), "separacao": bool(f.separated_), "obs_treino": len(treino),
                       "y1_treino": int(treino["y"].sum()), "t_treino": [int(treino["year"].min()), int(treino["year"].max())],
                       "d2_min_treino": round(float(treino[X].min()), 6), "d2_max_treino": round(float(treino[X].max()), 6)}
    return saida


# ---------------------------------------------------------------- saidas

def num(v, casas: int = 1, sinal: bool = False) -> str:
    return "" if pd.isna(v) else f"{v:{'+' if sinal else ''}.{casas}f}".replace(".", ",")


def tab(linhas: list, cab: list) -> list:
    return ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)] + ["| " + " | ".join(map(str, r)) + " |" for r in linhas] + [""]


def figura(r: pd.DataFrame) -> None:
    """Variacoes do credito por pais, em ordem alfabetica. Sem probabilidades, para nao sugerir ranking."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5})
    paineis = [("Avançadas", r[r["grupo"] == "avancada"]), ("Emergentes da v2", r[r["grupo"] == "emergente"]),
               ("Fora da população", r[r["grupo"] == "fora"])]
    fig, eixos = plt.subplots(1, 3, figsize=(14, 7), sharex=True, facecolor="#fcfcfb")
    for ax, (titulo, g) in zip(eixos, paineis):
        y = np.arange(len(g))
        ax.set_facecolor("#fcfcfb")
        ax.axvline(0, color="#898781", lw=1, zorder=1)
        ax.hlines(y, 100 * g[X], 100 * g["d2_credito_total"], color="#c9c8c1", lw=1.5, zorder=2)
        ax.scatter(100 * g["d2_credito_total"], y, s=46, facecolor="#fcfcfb", edgecolor="#b4541a", lw=1.6, zorder=3,
                   label="crédito total (inclui não bancos)")
        ax.scatter(100 * g[X], y, s=46, color="#2a78d6", zorder=4, label="crédito bancário (usado no modelo)")
        ax.set_yticks(y, g["pais"])
        ax.set_ylim(20.6, -.6)                # mesma altura de linha nos tres paineis
        ax.set_title(titulo, loc="left", color="#0b0b0b", fontsize=11, fontweight="bold")
        ax.grid(axis="x", color="#e1e0d9", lw=.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors="#52514e", length=0)
        ax.spines[:].set_visible(False)
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "\u2212"))
        ax.set_xlabel("pontos percentuais do PIB", color="#52514e")
    eixos[2].legend(*eixos[0].get_legend_handles_labels(), loc="lower left", labelcolor="#52514e",
                    facecolor="#fcfcfb", edgecolor="none", framealpha=1)
    fig.suptitle(f"Variação do crédito em dois anos, 4º trimestre de {T - 2} a 4º trimestre de {T}", x=.01, ha="left",
                 fontsize=12.5, color="#0b0b0b")
    fig.text(.01, .012, "Países em ordem alfabética. Séries ajustadas por quebras. A figura não mostra probabilidades. "
             "Source: BIS total credit statistics; cálculos próprios.", color="#52514e", fontsize=8.5)
    fig.tight_layout(rect=(0, .03, 1, .98))
    fig.savefig(REL / "fase4_termometro.png", dpi=150, facecolor=fig.get_facecolor(), metadata={"Software": None})
    plt.close(fig)


def destaque(l: pd.Series) -> str:
    """Leitura de um pais, sem ir alem do que o modelo permite."""
    txt = (f"entre o fim de {T - 2} e o fim de {T}, o crédito bancário variou {num(100 * l[X], 1, True)} p.p. do PIB, e o total, "
           f"{num(100 * l['d2_credito_total'], 1, True)} p.p. Em {num(l['posicao_pct'], 0)}% dos {l['n_anos']} anos da série do país, "
           "a variação bancária foi menor ou igual a essa. ")
    if pd.isna(l["p"]):
        return txt + f"Sem probabilidade: {l['motivo_sem_probabilidade']}."
    return txt + (f"O modelo {l['modelo']} dá **{num(100 * l['p'])}%** para o início de uma crise em {T + 1} ou {T + 2}; a frequência "
                  f"histórica do grupo é {num(100 * l['freq_historica_grupo'])}%.")


def relatorio(m: dict, r: pd.DataFrame, coef: dict) -> str:
    dec, por = m["decisao"], r.set_index("iso")
    t = [f"# Termômetro de crédito com dados até {T} (Fase 4 da v2)", "",
         f"Calculado em {DATA}. Dados do BIS até o 4º trimestre de {T}. A pergunta é se uma crise bancária começa em {T + 1} ou "
         f"{T + 2}. Isto é uma **aplicação** dos modelos a dados novos, não um teste deles: ainda não se sabe o que vai acontecer.", "",
         "## 1. Teste de compatibilidade", "",
         "Os modelos foram treinados com dados da JST e do Banco Mundial, e o termômetro usa dados do BIS. Antes de calcular qualquer "
         "probabilidade, comparei as variações em dois anos das fontes, país por país. O grupo só recebe probabilidade se a mediana das "
         "correlações for de pelo menos 0,8. Na Itália, 1989 fica de fora, porque o valor da JST é interpolado (D12).", ""]
    t += tab([[GRUPOS[g].capitalize(), OUTRA[g], int(m["compat"][g]["na_mediana"].sum()), num(d["mediana"], 3),
               "passou" if d["passa"] else "**não passou: só variação do crédito**", f"{num(d['mediana_amostra'], 3)} ({d['paises_amostra']})"]
              for g, d in dec.items()],
             ["Grupo", "BIS comparado com", "Países na mediana", "Mediana", "Resultado", "Só nas observações da amostra (países)"])
    t += ["A última coluna é informativa e não decide nada.", ""]
    for g, c in m["compat"].items():
        b = c[c["corr"] < LIMITE].sort_values("corr")
        t += [f"- {GRUPOS[g].capitalize()}: {len(b)} de {len(c)} países têm correlação própria abaixo de 0,8: "
              + ", ".join(f"{NOMES[i]} ({num(v, 3)})" for i, v in zip(b["iso"], b["corr"])) + "."]
    t += ["", "O portão é por grupo, então esses países mantêm a probabilidade, mas neles a ligação entre o BIS e a fonte do treino é mais "
          "fraca. Na Nova Zelândia, as maiores diferenças vêm de um salto da série do Banco Mundial (1988 e 1989) que o BIS não mostra. Na "
          "Coreia do Sul, vêm de um salto do Banco Mundial em 2001 e, em 2000, de uma queda que só o BIS mostra. A mediana aceita até "
          "metade do grupo com ligação fraca. A correlação mede se as séries andam juntas, não se têm o mesmo tamanho. Tabela completa em "
          "`fase4_compatibilidade.csv`.", "", "## 2. Como ler", "",
          "**Na v1, o modelo deu 4% aos EUA em 2006, e a crise americana começou em 2007. Valor baixo não significa ausência de bolha.** O "
          "modelo enxerga boom de crédito bancário doméstico, não contágio, bolsa ou crédito privado (fora dos bancos).", "",
          "- Os 4% são do modelo principal da v1. O modelo só com crédito, que é o usado aqui, dava 6,4% aos EUA em 2006, um pouco abaixo "
          "da frequência histórica da época (6,7%).",
          "- **As probabilidades não superaram a frequência histórica.** Na Fase 3, o critério 3 não foi atendido: nos emergentes, o erro "
          "do modelo C não foi comprovadamente menor que o de repetir a frequência histórica. Nas avançadas, na v1, a diferença do modelo de "
          "crédito para o ingênuo também foi inconclusiva. A frequência do grupo é a referência, não um detalhe.",
          "- **O nível tende a ser alto demais.** Nos emergentes, fora da amostra, o modelo A previa em média 8,0% e o C 4,3%, contra 2,8% "
          "observados. O C, usado aqui, exagera menos que o A, mas também exagera. Nas avançadas, na v1, o modelo de "
          "crédito previa 8,4% contra 6,4% observados.",
          "- As probabilidades não trazem margem de erro. Diferenças pequenas entre países não significam nada, e a tabela está em ordem "
          "alfabética de propósito: ela não classifica países por perigo.",
          "- Probabilidades de grupos diferentes não são comparáveis: vêm de modelos e de definições de crise diferentes.",
          "- Isto não é recomendação de investimento.", ""]
    t += ["## 3. Estados Unidos e Brasil", "", "- **Estados Unidos:** " + destaque(por.loc["USA"])
          + " Ficar abaixo da frequência histórica não é um sinal próprio dos EUA: com variação zero, o modelo A já dá 5,6%, e ele só passa "
          "de 7,5% com alta acima de 3,4 p.p. Das 18 avançadas, 16 estão abaixo. O número não diz nada sobre bolsa, crédito fora dos "
          "bancos ou contágio. Em 2006 o modelo também dava um valor baixo, e a crise veio.",
          "- **Brasil:** " + destaque(por.loc["BRA"])
          + " É uma **extrapolação de outros países**: o Brasil não tem nenhuma crise avaliável na amostra (as 25 observações de avaliação "
          "são todas sem crise), então não há como conferir se o modelo funciona para ele. O valor é praticamente a frequência do grupo.", "",
          "## 4. Tabela por país", "",
          "Variações em pontos percentuais do PIB. \"Posição\" é a parte dos anos da série do país com variação bancária menor ou igual à "
          "atual, com o número de anos entre parênteses. O crédito total aparece só ao lado e não entra em modelo algum.", ""]
    for g, titulo in (("avancada", "Avançadas (modelo A)"), ("emergente", "Emergentes da v2 (modelo C)"),
                      ("fora", "No BIS, mas fora da população da v2 (só variação)")):
        s = r[r["grupo"] == g]
        t += [f"### {titulo}", ""]
        t += tab([[l["pais"], num(100 * l[X], 1, True), num(100 * l["d2_credito_total"], 1, True),
                   "sem probabilidade" if pd.isna(l["p"]) else num(100 * l["p"]) + "%",
                   "" if g == "fora" else num(100 * l["freq_historica_grupo"]) + "%", f"{num(l['posicao_pct'], 0)}% ({l['n_anos']})",
                   l["motivo_sem_probabilidade"] or ("fora do intervalo do treino" if l["fora_do_intervalo"] else "")]
                  for _, l in s.iterrows()],
                 ["País", "Crédito bancário", "Crédito total", "Probabilidade", "Frequência do grupo", "Posição", "Observação"])
    n_fora = int(r["fora_do_intervalo"].eq(True).sum())
    t += [f"Países com variação fora do intervalo visto no treino: {n_fora}.", "", "![Variação do crédito por país](fase4_termometro.png)", "",
          "## 5. Modelos usados", ""]
    t += tab([[k, c["aplicado_a"], f"{c['obs_treino']} ({c['y1_treino']} com y=1)", f"{c['t_treino'][0]} a {c['t_treino'][1]}",
               num(c["intercepto"], 3), num(c.get("adicional_emergentes", np.nan), 3), num(c["inclinacao_d2"], 3),
               "sim" if c["convergiu"] and not c["separacao"] else "**não**"] for k, c in coef.items()],
             ["Modelo", "Aplicado a", "Observações de treino", "Anos", "Intercepto", "Adicional dos emergentes", "Inclinação",
              "Convergiu, sem separação"])
    t += ["Os dois são logits sem penalização, só com a variação do crédito bancário em dois anos (em fração do PIB). O C junta avançadas e "
          "emergentes, com a mesma inclinação e intercepto próprio. Desenho completo na D45 e na Q24 de `DECISIONS.md`.", "",
          "## 6. Limites", "",
          "- **Fontes diferentes:** o treino usa JST e Banco Mundial, e a previsão usa BIS. As definições de crédito, de bancos e de PIB "
          "não são iguais, e passar no teste de correlação não elimina diferença de escala.",
          "- **Informação posterior na série do BIS:** a série ajustada por quebras reajusta níveis passados com cálculos feitos depois. Isso "
          "afeta o teste de compatibilidade e a posição na própria história. Os dados recentes também podem ser revisados.",
          "- **Arredondamento:** o BIS publica % do PIB com uma casa decimal, então cada variação pode errar em até 0,1 p.p.",
          "- **O PIB também mexe na conta:** crédito/PIB cai quando o PIB nominal cresce mais rápido que o crédito, mesmo com crédito em alta.",
          f"- **Crises recentes:** a JST vai até 2020. Para {T - POST} a {T}, usei Laeven e Valencia, com outra definição de crise. Nenhum país "
          "do BIS ficou sem probabilidade por esse motivo.",
          "- **Definições de crise diferentes nos dois grupos:** JST nas avançadas, Laeven e Valencia nos emergentes.", "",
          "## 7. Registro", "",
          "A previsão está em `termometro_t2025.csv`, e as versões dos dados, em `termometro_t2025_meta.json`. O programa se recusa a gravar por "
          "cima com valores diferentes. Correção futura entra como nova versão, e a original fica. "
          "A previsão só conta como registrada quando o commit indicado nos metadados estiver publicado no repositório remoto.", "",
          "Source: BIS total credit statistics. Outras fontes: Jordà-Schularick-Taylor Macrohistory Database (R6), Banco Mundial (WDI), "
          "Laeven e Valencia (2026).", ""]
    return "\n".join(t)


def main() -> None:
    dados = F.carregar_dados()
    L = dados["load"]
    m = montar(dados)                                         # portao decidido aqui, antes de qualquer modelo
    comp = pd.concat([c.assign(grupo=g, pais=c["iso"].map(NOMES), outra_fonte=OUTRA[g]) for g, c in m["compat"].items()])
    comp = comp[["grupo", "iso", "pais", "outra_fonte", "n", "primeiro", "ultimo", "corr", "na_mediana", "n_amostra", "corr_amostra"]]
    for g, d in m["decisao"].items():
        print(f"{g}: mediana {d['mediana']:.4f}, {'passou' if d['passa'] else 'NAO passou'}")

    r, aprovados = tabela_previsao(dados, m)
    coef = coeficientes(m, aprovados)
    L.exigir(all(c["convergiu"] and not c["separacao"] for c in coef.values()), "modelo sem convergencia ou com separacao")
    registrar(r, REL / f"termometro_t{T}.csv")
    acesso = {k: v["acesso"] for k, v in json.loads(L.MANIFEST.read_text("utf-8")).items()}
    jst = L.conferir_jst()
    fontes = {n: {"url": L.FONTES[n][0], "sha256": L.FONTES[n][1], "acesso": acesso[n]}
              for n in ("WS_TC_csv_flat.zip", "WDI_CSV.zip", "OGHIST_2026_10_08.xlsx", "lv_wp2694.pdf")}
    fontes[jst["arquivo"]] = {k: jst[k] for k in ("url", "sha256", "acesso")}
    registrar_meta({
        "data_da_previsao": DATA, "t": T, "previsao": f"inicio de crise bancaria em {T + 1} ou {T + 2}",
        "arquivo": f"termometro_t{T}.csv", "sha256_do_arquivo": L.sha256(REL / f"termometro_t{T}.csv"),
        "commit_do_codigo": None,
        "commit_observacao": "commit_do_codigo e preenchido pela sessao principal depois do commit",
        "versao_dos_dados": {"BIS": "WS_TC(2.0), 4o trimestre, Q.<pais>.P.B.M.770.A (bancos) e Q.<pais>.P.A.M.770.A (total)",
                             "WDI": dados["wdi"]["data_base"], "JST": "R6", "crises": "Laeven e Valencia, IMF WP/26/94"},
        "fontes": fontes, "citacao_bis": "Source: BIS total credit statistics",
        "compatibilidade": {g: {"mediana": round(d["mediana"], 6), "passa": d["passa"], "limite": LIMITE} for g, d in m["decisao"].items()},
        "modelos": coef}, REL / f"termometro_t{T}_meta.json")
    comp.to_csv(REL / "fase4_compatibilidade.csv", index=False, float_format="%.6f", lineterminator="\n")
    figura(r)
    (REL / "fase4_termometro.md").write_text(relatorio(m, r, coef), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
