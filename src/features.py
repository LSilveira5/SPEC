"""Variaveis explicativas e painel final (SPEC secoes 3 e 4; D7 a D9, D12 e D13).

Uso (na raiz do projeto):  .venv/Scripts/python src/features.py
Gera reports/fase2_variaveis.md. Nao treina modelos nem relaciona variaveis com crises.

Implementacao independente da de src/load.py: de la vem somente a constante
EXCLUSOES e, no relatorio, os valores usados na comparacao.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent))

from target import make_target, para_linhas, para_matriz, sample_mask  # noqa: E402

MAIN = ["d2_credito", "inclinacao", "d2_credito_outros", "inclinacao_outros"]
EXTRA = ["d2_imoveis_real", "ca_pib", "inflacao"]
CONJUNTOS = {"main": MAIN, "extended": MAIN + EXTRA}


def _media_outros(m: pd.DataFrame) -> pd.DataFrame:
    """Media por ano dos demais paises com dado; NaN se nenhum tem."""
    return pd.DataFrame({iso: m.drop(columns=iso).mean(axis=1) for iso in m.columns},
                        index=m.index, columns=m.columns)


def make_features(df: pd.DataFrame, exclusions: list | None = None) -> pd.DataFrame:
    """Variaveis de MAIN + EXTRA, com o indice de `df`, usando so dados ate t.

    `exclusions`: lista de dicts com iso, variavel e anos (D12). O valor excluido
    fica ausente e sai tambem da media dos outros paises. None usa load.EXCLUSOES;
    lista vazia nao exclui nada.
    """
    if exclusions is None:
        from load import EXCLUSOES as exclusions
    w = {c: para_matriz(df, c).astype(float)
         for c in ("tloans", "gdp", "stir", "ltrate", "hpnom", "cpi", "ca")}
    credito = w["tloans"] / w["gdp"]
    imoveis = w["hpnom"] / w["cpi"]
    v = {
        "d2_credito": credito - credito.shift(2),
        "inclinacao": w["ltrate"] - w["stir"],
        "d2_imoveis_real": imoveis / imoveis.shift(2) - 1,
        "ca_pib": w["ca"] / w["gdp"],
        "inflacao": w["cpi"] / w["cpi"].shift(1) - 1,
    }
    for e in exclusions:
        if e["variavel"] not in v:
            raise ValueError(f"exclusao de variavel desconhecida: {e['variavel']}")
        m = v[e["variavel"]]
        if e["iso"] in m.columns:
            m.loc[m.index.isin(e["anos"]), e["iso"]] = np.nan
    for c in ("d2_credito", "inclinacao"):
        v[c + "_outros"] = _media_outros(v[c])
    return pd.DataFrame({c: para_linhas(v[c], df) for c in MAIN + EXTRA}, index=df.index)


def build_panel(df: pd.DataFrame, h: int = 2, post: int = 4, features: str = "main",
                exclusions: list | None = None) -> pd.DataFrame:
    """iso, year, y e variaveis do conjunto, so com linhas da amostra e sem ausentes.

    As variaveis sao calculadas na base inteira, antes do filtro (D7).
    """
    if features not in CONJUNTOS:
        raise ValueError(f"features deve ser um de {list(CONJUNTOS)}")
    colunas = CONJUNTOS[features]
    x = make_features(df, exclusions)[colunas]
    p = pd.concat([df[["iso", "year"]], make_target(df, h), x], axis=1)
    p = p[sample_mask(df, h, post) & x.notna().all(axis=1)]
    return p.sort_values(["iso", "year"]).reset_index(drop=True)


def realign_fin(df: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    """Robustez da D12: copia de `df` com stir da FIN(t) = valor registrado em t-1, e as
    exclusoes que restam (sem a FIN). O primeiro ano do trecho defasado fica ausente."""
    from load import EXCLUSOES, REALINHAR

    ini, fim = REALINHAR["anos"]
    anterior = para_linhas(para_matriz(df, "stir").astype(float).shift(1), df)
    trecho = (df["iso"] == REALINHAR["iso"]) & df["year"].between(ini, fim)
    novo = df.copy()
    novo["stir"] = df["stir"].astype(float).mask(trecho, anterior.where(df["year"] > ini))
    return novo, [e for e in EXCLUSOES if e["iso"] != REALINHAR["iso"]]


# ---------------------------------------------------------------- relatorio da Fase 2

FICHA = {
    "d2_credito": ("tloans/gdp em t menos tloans/gdp em t-2 (D8)", "fracao do PIB (0,10 = 10 p.p. do PIB)"),
    "inclinacao": ("ltrate - stir em t", "pontos percentuais (1 = 1 p.p.)"),
    "d2_credito_outros": ("media simples de d2_credito dos outros paises com dado em t (D7)", "fracao do PIB"),
    "inclinacao_outros": ("media simples de inclinacao dos outros paises com dado em t (D7)", "pontos percentuais"),
    "d2_imoveis_real": ("(hpnom/cpi em t) / (hpnom/cpi em t-2) - 1 (D8)", "fracao (0,10 = 10% em dois anos)"),
    "ca_pib": ("ca/gdp em t", "fracao do PIB"),
    "inflacao": ("cpi em t / cpi em t-1 - 1 (D9)", "fracao (0,10 = 10% ao ano)"),
}
CENARIOS = [("base_h2_pos4", 2, 4), ("robustez_h3_pos4", 3, 4), ("robustez_h2_pos2", 2, 2)]
CONJUNTO_ETAPA = [("main", "E5", "principal"), ("extended", "E6", "ampliado")]
ESPERADO = {  # totais aprovados: obs, y=1, crises
    ("base_h2_pos4", "main"): (1694, 127, 67), ("base_h2_pos4", "extended"): (1390, 92, 49),
    ("robustez_h3_pos4", "main"): (1677, 182, 67), ("robustez_h3_pos4", "extended"): (1373, 134, 49),
    ("robustez_h2_pos2", "main"): (1835, 135, 70), ("robustez_h2_pos2", "extended"): (1495, 95, 50),
}


def _contagens(df: pd.DataFrame, p: pd.DataFrame, h: int) -> pd.DataFrame:
    """obs, y=1 e crises distintas antecedidas por ao menos uma observacao, por pais e total."""
    ini = df.loc[df["crisisJST"] == 1, ["iso", "year"]]
    na_amostra = set(zip(p["iso"], p["year"]))
    tem = [any((i, a - k) in na_amostra for k in range(1, h + 1)) for i, a in zip(ini["iso"], ini["year"])]
    t = pd.DataFrame({"obs": p.groupby("iso").size(), "y1": p.groupby("iso")["y"].sum(),
                      "crises": ini[tem].groupby("iso").size()}).reindex(sorted(df["iso"].unique()))
    t = t.fillna(0).astype(int)
    t.loc["TOTAL"] = t.sum()
    return t


def _compara_amostra(df: pd.DataFrame) -> pd.DataFrame:
    """Contagens de build_panel contra reports/amostra_por_pais.csv (Fase 1) e os totais aprovados."""
    ref = pd.read_csv(RELATORIOS / "amostra_por_pais.csv")
    linhas = []
    for cenario, h, post in CENARIOS:
        for conjunto, etapa, nome in CONJUNTO_ETAPA:
            c = _contagens(df, build_panel(df, h, post, conjunto), h)
            r = ref[(ref["cenario"] == cenario) & (ref["etapa"] == etapa)].set_index("iso")[["obs", "y1", "crises"]]
            total = tuple(int(x) for x in c.loc["TOTAL"])
            linhas.append({
                "cenario": cenario, "conjunto": nome, "obs / y=1 / crises": "/".join(map(str, total)),
                "total esperado": "/".join(map(str, ESPERADO[cenario, conjunto])),
                "celulas por pais divergentes": int((c != r.loc[c.index]).sum().sum()),
                "ok": "sim" if total == ESPERADO[cenario, conjunto] and c.equals(r.loc[c.index].astype(int)) else "NAO"})
    return pd.DataFrame(linhas)


def _compara_valores(df: pd.DataFrame, x: pd.DataFrame) -> pd.DataFrame:
    """Valores de make_features contra load.variaveis, na base inteira."""
    import load

    d = load.variaveis(df)
    return pd.DataFrame([{
        "variavel": c, "n": int(x[c].notna().sum()),
        "ausencias divergentes": int((x[c].isna() != d[c].isna()).sum()),
        "diferenca absoluta maxima": f"{(x[c] - d[c]).abs().max():.2e}",
        "ok": "sim" if (x[c].isna() == d[c].isna()).all() and (x[c] - d[c]).abs().max() < 1e-9 else "NAO",
    } for c in x])


def _vazamento(df: pd.DataFrame, x: pd.DataFrame) -> pd.DataFrame:
    """Para cada corte t, muda todos os dados posteriores e compara as variaveis ate t."""
    dados = ["crisisJST", "tloans", "gdp", "stir", "ltrate", "hpnom", "cpi", "ca"]
    df = df[["iso", "year"] + dados].astype({c: float for c in dados})
    rng = np.random.default_rng(0)
    cortes = range(int(df["year"].min()), int(df["year"].max()))
    linhas = []
    for modo in ("altera", "ausente", "remove"):
        ruins, futuras, maxima = 0, 0, 0.0
        for t in cortes:
            fut = df["year"] > t
            o = df.copy()
            if modo == "altera":
                o.loc[fut, dados] = rng.uniform(1, 100, (int(fut.sum()), len(dados)))
            elif modo == "ausente":
                o.loc[fut, dados] = np.nan
            else:
                o = o[~fut]
            b = make_features(o)
            antes, depois = x[~fut], b.loc[df.index[~fut]]
            dif = float((antes - depois).abs().max().max()) if antes.notna().any(axis=None) else 0.0
            ruins += bool((antes.isna() != depois.isna()).any(axis=None) or dif > 1e-12)
            maxima = max(maxima, dif)
            if modo != "remove":
                futuras += not x[fut].equals(b[fut])
        linhas.append({"modo": modo, "cortes": f"{cortes[0]} a {cortes[-1]}", "n de cortes": len(cortes),
                       "cortes com mudanca ate t": ruins, "diferenca maxima ate t": f"{maxima:.1e}",
                       "cortes com mudanca depois de t (controle)": "nao se aplica" if modo == "remove" else futuras,
                       "ok": "NAO" if ruins else "sim"})
    return pd.DataFrame(linhas)


def _descritivas(p: pd.DataFrame, colunas: list) -> pd.DataFrame:
    t = p[colunas].describe(percentiles=[.01, .05, .25, .5, .75, .95, .99]).T
    t.columns = ["n", "media", "desvio", "min", "p1", "p5", "p25", "p50", "p75", "p95", "p99", "max"]
    return t.map(lambda v: f"{v:.4f}").assign(n=t["n"].astype(int)).rename_axis("variavel").reset_index()


def _extremos(p: pd.DataFrame, colunas: list, k: int = 5) -> pd.DataFrame:
    def lista(s):
        return "; ".join(f"{p.at[i, 'iso']} {p.at[i, 'year']}: {v:.4f}" for i, v in s.items())
    return pd.DataFrame([{"variavel": c, f"{k} menores": lista(p[c].nsmallest(k)),
                          f"{k} maiores": lista(p[c].nlargest(k))} for c in colunas])


def _peso(p: pd.DataFrame, colunas: list) -> pd.DataFrame:
    """Quanto da soma dos quadrados dos desvios vem das observacoes mais distantes da media."""
    linhas = []
    for c in colunas:
        d2 = (p[c] - p[c].mean()) ** 2
        ordem = d2.sort_values(ascending=False)
        i = ordem.index[0]
        amplitude = p[c].quantile(.75) - p[c].quantile(.25)
        linhas.append({
            "variavel": c, "mais distante": f"{p.at[i, 'iso']} {p.at[i, 'year']}",
            "distancia em desvios-padrao": f"{np.sqrt(d2[i]) / p[c].std():.1f}",
            "distancia da mediana em amplitudes interquartis": f"{abs(p.at[i, c] - p[c].median()) / amplitude:.1f}",
            "% da soma de quadrados: 1 obs.": f"{100 * ordem.iloc[0] / d2.sum():.1f}",
            "% 5 obs.": f"{100 * ordem.iloc[:5].sum() / d2.sum():.1f}",
            "obs. a mais de 5 desvios": int((np.sqrt(d2) > 5 * p[c].std()).sum())})
    return pd.DataFrame(linhas)


def _md(t: pd.DataFrame) -> str:
    linhas = [list(t.columns), ["---"] * t.shape[1]] + t.astype(str).values.tolist()
    return "\n".join("| " + " | ".join(l) + " |" for l in linhas)


RELATORIOS = Path(__file__).resolve().parents[1] / "reports"


def main() -> None:
    import load

    df = load.carregar_bruto()
    x = make_features(df)
    base = pd.concat([df[["iso", "year"]], x], axis=1)
    principal, ampliado = build_panel(df), build_panel(df, features="extended")
    amostra, valores, vaz = _compara_amostra(df), _compara_valores(df, x), _vazamento(df, x)
    infinitos = int(np.isinf(x.to_numpy()).sum())
    todas = MAIN + EXTRA
    ficha = pd.DataFrame([(c, "principal" if c in MAIN else "ampliado", *FICHA[c]) for c in todas],
                         columns=["variavel", "conjunto", "formula", "unidade"])
    por_pais = pd.concat({nome: _contagens(df, p, 2).astype(str).agg("/".join, axis=1)
                          for nome, p in [("principal", principal), ("ampliado", ampliado)]}, axis=1)
    texto = ["# Fase 2: alvo e variaveis", "",
             "Gerado por `python src/features.py`. Descricao incondicional: nenhuma variavel e cruzada com crises "
             "e nenhum valor e cortado, transformado ou excluido alem das exclusoes D12.", "",
             "Dados: Jorda, Schularick e Taylor (2017), JST Macrohistory Database R6, CC BY-NC-SA 4.0.", "",
             "## Formulas e unidades", "", _md(ficha), "",
             "Defasagens por ano de calendario. As unidades diferem entre variaveis: inclinacao esta em pontos "
             "percentuais e as demais em fracao.", "",
             "## Contagens", "", "Confronto com a tabela de amostra da Fase 1, total e por pais.", "", _md(amostra), "",
             "Caso base por pais (obs / y=1 / crises):", "", _md(por_pais.rename_axis("iso").reset_index()), "",
             "## Comparacao com a implementacao de src/load.py", "",
             f"Base inteira, {len(df)} linhas. Valores infinitos: {infinitos}.", "", _md(valores), "",
             "## Verificacao de vazamento na base real", "",
             "Para cada corte t, os dados posteriores a t sao trocados por numeros aleatorios, apagados ou removidos. "
             "As variaveis ate t nao podem mudar: "
             "mesmas ausencias e diferenca de no maximo 1e-12 (arredondamento da soma nas medias). O controle mostra que a troca chega as variaveis posteriores.", "",
             _md(vaz), "",
             "A verificacao cobre o codigo, nao a fonte: um valor da base que ja embute dado futuro (como nos casos "
             "da D12) nao e detectado aqui.", "",
             "## Estatisticas descritivas", ""]
    for titulo, p, cols in [("Amostra principal (h=2, pos 4)", principal, MAIN),
                            ("Amostra ampliada (h=2, pos 4)", ampliado, todas),
                            ("Base inteira, apos a D12, sem filtro de amostra", base, todas)]:
        texto += [f"### {titulo}", "", _md(_descritivas(p, cols)), "", _md(_extremos(p, cols)), "",
                  _md(_peso(p, cols)), ""]
    texto += ["### Peso dos extremos na primeira janela de treino (t <= 1968, origem 1970)", ""]
    for nome, p, cols in [("Principal", principal, MAIN), ("Ampliada", ampliado, todas)]:
        q = p[p["year"] <= 1968].reset_index(drop=True)
        texto += [f"{nome}, {len(q)} observacoes:", "", _md(_peso(q, cols)), ""]
    texto += NOTAS
    (RELATORIOS / "fase2_variaveis.md").write_text("\n".join(texto), encoding="utf-8", newline="\n")
    falhou = "NAO" in [*amostra["ok"], *valores["ok"], *vaz["ok"]] or infinitos > 0
    print(_md(amostra), _md(valores), _md(vaz), sep="\n\n")
    if falhou:
        sys.exit("ERRO: alguma verificacao falhou; ver reports/fase2_variaveis.md")


# Leitura dos extremos, escrita a mao a partir das tabelas; a base e fixada por hash (D1).
NOTAS = """## Extremos que podem dominar um logit

Nada foi cortado, transformado ou excluido. As causas citadas vem dos proprios componentes na base.

- **Hiperinflacao alema: fora das duas amostras.** A inflacao de 1923 (1,06 bilhao, em fracao) domina a base inteira,
  mas DEU 1921-1925 nao tem `tloans` em t ou t-2 e sai pelo filtro de variaveis. DEU 1920 esta na amostra
  principal (d2_credito -0,29, com o PIB nominal multiplicado por 2,7 em um ano). O imovel real de DEU 1924 (+1634%)
  tambem fica fora. Isso depende do conjunto: um modelo so com inflacao, sem exigir `d2_credito`, incluiria esses anos.
- **d2_imoveis_real (ampliado): FIN 1926-1928.** FIN 1927 (+189%) esta a 11 desvios; `hpnom` passa de 0,077 em 1924 para
  0,386 em 1927. Tambem BEL 1922 (+119%), FIN 1952 (+92%) e AUS 1950-1951 (+96% e +107%). E a variavel mais concentrada: cinco
  observacoes somam 24% da soma de quadrados.
- **inflacao (ampliado): FRA 1948 (+59%)**, a 11 desvios; depois FIN 1948, JPN 1919, FRA 1926 e FRA 1937.
- **inclinacao: FIN 1955-1961.** FIN 1961 (14,15 p.p.) vem de `ltrate` de 16,4 em 1960, 20,9 em 1961 e 10,6 em 1962,
  com `stir` parado em 6,75. O salto ja constava em `reports/amostra_suspeitos.csv` e foi mantido (D10).
  No outro extremo, JPN 1897-1900 (ate -6,8 p.p.).
- **d2_credito: IRL 2014-2016 (ate -0,51) e IRL e ESP 2005-2007 (ate +0,40).** Em IRL 2015 o PIB nominal sobe 35% em um
  ano, de modo que parte da queda vem do denominador, e nao do credito.
- **Medias dos outros:** sem observacao isolada extrema (maximo de 3,4 desvios), mas quase iguais entre paises no mesmo
  ano. Os extremos chegam em blocos (1907, 1937, 2006-2007, 2009-2011) e nao sao observacoes independentes.

Os extremos anteriores a 1969 estao em todas as janelas de treino e pesam mais nas primeiras, que sao menores. A
padronizacao ajustada no treino muda a escala, mas nao reduz o peso relativo desses pontos.
""".splitlines()


if __name__ == "__main__":
    main()
