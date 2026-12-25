"""Relatorios da Fase 1 da v2: qualidade das series, cobertura, codigos e amostra.md.

Chamado por src/v2/load.py. Nao relaciona variaveis com crises: os saltos e suspeitos sao
listados para todos os paises, com a marca de quantas observacoes da amostra tocam.
"""

from __future__ import annotations

import itertools
import re

import numpy as np
import pandas as pd

SALTO_PP = 30.0
LIMITE_WDI_FY = 6  # fiscal terminando antes de 30/06: o ano t inclui meses de t+1
BIS_WDI_PP = 15.0
POP_GRANDE = 50_000_000
MESES = ["January", "February", "March", "April", "May", "June", "July", "August", "September"]


# Leitura dos saltos restantes, transcrita de reports/v2/investigacao_fmi.md (secao 2; sem auditoria)
LEITURAS = {
    ("KOR", 2001): "quebra: troca da série antiga pela nova no FMI (28,5 dos 31,9 p.p.)",
    ("MYS", 1992): "provável quebra: crédito +64% dentro da série do FMI; BIS estável",
    ("NZL", 1988): "provável quebra: crédito +163% dentro da série do FMI; BIS estável",
    ("KWT", 2015): "movimento real do PIB: crédito +8%, PIB -26%",
    ("QAT", 2020): "movimento real do PIB: crédito +13%, PIB -17%",
    ("KWT", 2020): "erro ou mudança de cobertura na origem (também no FMI)",
    ("ZWE", 2002): "mistura de moedas",
    ("ZWE", 2003): "mistura de moedas",
    ("ZWE", 2004): "mistura de moedas",
    ("CYP", 2008): "movimento presente na fonte: o FMI, em euros, mostra o mesmo",
    ("CYP", 2018): "movimento presente na fonte: o FMI, em euros, mostra o mesmo",
}
SEM_LEITURA = "não investigado"


# ---------------------------------------------------------------- qualidade

def ano_fiscal(nota) -> tuple[str, bool]:
    """(texto do ano fiscal das contas nacionais, True se o ano t inclui meses de t+1)."""
    n = str(nota)
    m = (re.search(r"it is fiscal year-based \(fiscal year-end: (\w+) (\d+)\)", n)
         or re.search(r"Fiscal year ends? (?:on|:) (\w+) (\d+); reporting period for national accounts data: FY", n))
    if not m:
        return "", False
    mes = MESES.index(m.group(1)) + 1 if m.group(1) in MESES else 12
    return f"{m.group(1)} {m.group(2)}", mes < LIMITE_WDI_FY


def intervalos(anos) -> str:
    anos = sorted(anos)
    out, i = [], 0
    while i < len(anos):
        j = i
        while j + 1 < len(anos) and anos[j + 1] == anos[j] + 1:
            j += 1
        out.append(str(anos[i]) if i == j else f"{anos[i]}-{anos[j]}")
        i = j + 1
    return " ".join(out)


def saltos(L, d, final: set) -> pd.DataFrame:
    p, paises = d["painel"], d["wdi"]["paises"]
    rod = d["wdi"]["rodape"]
    rod = {(r.CountryCode, r.SeriesCode, r.year): r.DESCRIPTION for r in rod.itertuples()}
    ant = L.defasado(p, "credito_pct", 1)
    dif = p.credito_pct - ant
    linhas = []
    for k in p.index[dif.abs() > SALTO_PP]:
        iso, ano = p.iso[k], int(p.year[k])
        # o salto entre ano-1 e ano entra em d2 de t=ano e t=ano+1
        toca = [t for t in (ano, ano + 1) if (iso, t) in final]
        nota = paises.at[iso, "Special Notes"]
        marcas = []
        for rx, rotulo in [(r"(?i)denomination", "mudanca de denominacao"), (r"(?i)euro conversion", "conversao ao euro"),
                           (r"(?i)multiple or dual exchange", "cambio multiplo"),
                           (r"(?i)high inflation", "inflacao alta persistente")]:
            if re.search(rx, str(nota)):
                marcas.append(rotulo)
        fy = ano_fiscal(nota)[0]
        if fy:
            marcas.append(f"ano fiscal ({fy})")
        linhas.append({
            "iso": iso, "pais": d["nomes"][iso], "ano": ano, "credito_pib_ano_anterior_pct": ant[k],
            "credito_pib_pct": p.credito_pct[k], "salto_pp": dif[k], "pais_jst": int(iso in d["jst"]["paises"]),
            "primeira_classe": p.classe[k], "deflator_ano_anterior_pct": p.deflator_1[k], "deflator_pct": p.deflator[k],
            "obs_amostra_atingidas": " ".join(map(str, toca)), "n_obs_amostra_atingidas": len(toca),
            "nota_rodape_credito": rod.get((iso, L.CREDITO, ano), ""), "nota_especial_do_pais": "; ".join(marcas),
            "leitura_investigacao_fmi": LEITURAS.get((iso, ano), SEM_LEITURA)})
    return pd.DataFrame(linhas)


def suspeitos(L, d, final: set) -> pd.DataFrame:
    """Valores identicos consecutivos e trechos exatamente lineares (3+ anos) em credito e deflator."""
    linhas = []
    for iso, g in d["painel"].groupby("iso"):
        for var, col in [("credito", "credito_pct"), ("deflator", "deflator")]:
            s = g.set_index("year")[col]
            v, anos = s.to_numpy(), s.index.to_numpy()
            dif = np.diff(v)
            tol = 1e-9 * np.maximum(1.0, np.abs(v))
            iguais = np.abs(dif) <= tol[1:]
            linear = np.zeros(len(dif), bool)
            seg = (np.abs(np.diff(dif)) <= tol[2:]) & ~iguais[1:] & ~iguais[:-1]
            linear[:-1] |= seg
            linear[1:] |= seg
            for tipo, marca in [("valores identicos", iguais), ("trecho linear exato", linear)]:
                i = 0
                while i < len(marca):
                    if not marca[i]:
                        i += 1
                        continue
                    j = i
                    while j + 1 < len(marca) and marca[j + 1]:
                        j += 1
                    ini, fim = int(anos[i]), int(anos[j + 1])
                    # d2 usa t e t-2; o filtro de inflacao usa t, t-1 e t-2
                    toca = [t for t in range(ini, fim + 3) if (iso, t) in final]
                    linhas.append({"iso": iso, "pais": d["nomes"][iso], "variavel": var, "tipo": tipo,
                                   "de": ini, "ate": fim, "anos_no_trecho": fim - ini + 1,
                                   "pais_jst": int(iso in d["jst"]["paises"]),
                                   "n_obs_amostra_que_usam": len(toca)})
                    i = j + 1
    return pd.DataFrame(linhas, columns=["iso", "pais", "variavel", "tipo", "de", "ate", "anos_no_trecho",
                                         "pais_jst", "n_obs_amostra_que_usam"])


def cobertura(L, d, final: set) -> pd.DataFrame:
    n_final = pd.Series([i for i, _ in final]).value_counts()
    prim = d["renda"]["primeira"]
    linhas = []
    for iso, g in d["painel"].groupby("iso"):
        for var, col in [("credito", "credito_pct"), ("deflator", "deflator"), ("populacao", "pop"),
                         ("d2_credito", "d2_credito")]:
            anos = [int(a) for a in g.year[g[col].notna()]]
            buracos = sorted(set(range(anos[0], anos[-1] + 1)) - set(anos)) if anos else []
            linhas.append({
                "iso": iso, "pais": d["nomes"][iso], "variavel": var, "pais_jst": int(iso in d["jst"]["paises"]),
                "primeiro_ano": anos[0] if anos else None, "ultimo_ano": anos[-1] if anos else None,
                "n_anos": len(anos), "n_anos_em_lacuna": len(buracos), "anos_em_lacuna": intervalos(buracos),
                "primeira_classe": prim.get(iso, (None,))[0],
                "ano_dados_primeira_classe": prim.get(iso, (None, None))[1],
                "obs_na_amostra_final": int(n_final.get(iso, 0))})
    out = pd.DataFrame(linhas)
    for c in ["primeiro_ano", "ultimo_ano", "ano_dados_primeira_classe"]:
        out[c] = out[c].astype("Int64")
    return out


def cobertura_bis(L, d, final: set) -> pd.DataFrame:
    usar = {"FREQ:Frequency": "freq", "BORROWERS_CTY:Borrowers' country": "pais",
            "TC_BORROWERS:Borrowing sector": "tomador", "TC_LENDERS:Lending sector": "credor",
            "VALUATION:Valuation method": "valor", "UNIT_TYPE:Unit type": "unidade",
            "TC_ADJUST:Adjustment": "ajuste", "TIME_PERIOD:Time period or range": "periodo",
            "OBS_VALUE:Observation Value": "v"}
    x = L.ler_zip("WS_TC_csv_flat.zip", "WS_TC_csv_flat.csv", usecols=list(usar), low_memory=False).rename(columns=usar)
    x = x.dropna(subset=["periodo", "v"])
    codigo = {c: x[c].str.split(":").str[0] for c in ["freq", "pais", "tomador", "credor", "valor", "unidade", "ajuste"]}
    x = x.assign(**codigo)
    x = x[(x.freq == "Q") & (x.tomador == "P") & (x.valor == "M") & (x.unidade == "770") & (x.ajuste == "A")
          & x.credor.isin(["A", "B"])]
    L.exigir(set(x.credor) == {"A", "B"}, "series do BIS nao encontradas com os codigos esperados")
    iso2 = d["wdi"]["paises"]["2-alpha code"]
    iso3 = {v: k for k, v in iso2.items()}
    n_final = pd.Series([i for i, _ in final]).value_counts()
    linhas = []
    for (pais, credor), g in x.groupby(["pais", "credor"]):
        L.exigir(not g.periodo.duplicated().any(), f"BIS: periodo duplicado em {pais}/{credor}")
        per = pd.PeriodIndex(g.periodo.str.replace("-", ""), freq="Q").sort_values()
        iso = iso3.get(pais, "")
        linhas.append({
            "codigo_bis": pais, "iso3": iso, "serie": "banks" if credor == "B" else "total",
            "chave": f"Q.{pais}.P.{credor}.M.770.A", "primeiro": str(per[0]), "ultimo": str(per[-1]),
            "n_trimestres": len(per), "trimestres_em_lacuna": (per[-1] - per[0]).n + 1 - len(per),
            "pais_jst": int(iso in d["jst"]["paises"]), "obs_na_amostra_final": int(n_final.get(iso, 0))})
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------- markdown

def tabela(df: pd.DataFrame) -> str:
    cab = "| " + " | ".join(df.columns) + " |"
    sep = "|" + "---|" * len(df.columns)
    return "\n".join([cab, sep] + ["| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |"
                                   for r in df.itertuples(index=False, name=None)])


def md_codigos(L, d) -> str:
    s = d["wdi"]["series"]
    m = d["manifest"]
    jst = d["jst"]
    txt = ["# Fontes e códigos (Fase 1 da v2)", "", "## Arquivos fixados", ""]
    arqs = [{"arquivo": n, "URL": m[n]["url"], "acesso": m[n]["acesso"], "bytes": m[n]["bytes"],
             "SHA-256": m[n]["sha256"]} for n in L.FONTES]
    arqs.append({"arquivo": jst["arquivo"] + " (v1, sem novo download)", "URL": jst["url"], "acesso": jst["acesso"],
                 "bytes": jst["bytes"], "SHA-256": jst["sha256"]})
    txt += [tabela(pd.DataFrame(arqs)), "",
            "Os brutos ficam em `data/v2/raw/` (e o da JST em `data/raw/`), fora do git. O script confere o "
            "SHA-256 e para se o arquivo mudar. O `lv_wp2694.pdf` foi obtido da URL oficial com a ferramenta de "
            "leitura de páginas: o site do FMI responde 403 ao download por script; numa máquina sem o arquivo, "
            "baixe-o pelo navegador e salve em `data/v2/raw/`.", "",
            f"## Banco Mundial, World Development Indicators (arquivo em massa; data interna {d['wdi']['data_base']})", "",
            "A API v2, consultada em 2026-12-24, informava `lastupdated` 2026-12-16. Licença CC BY-4.0.", ""]
    for cod in L.CODIGOS:
        r = s.loc[cod]
        unid = r["Unit of measure"] if isinstance(r["Unit of measure"], str) else "não informada no arquivo"
        txt += [f"### `{cod}`: {r['Indicator Name']}", "",
                f"- Definição oficial: {' '.join(str(r['Long definition']).split())}",
                f"- Unidade no metadado: {unid}",
                f"- Fonte primária: {' '.join(str(r['Source']).split())}",
                f"- Metadado: https://api.worldbank.org/v2/sources/2/series/{cod}/metadata", ""]
        if isinstance(r["Limitations and exceptions"], str):
            txt.insert(-1, f"- Limitações declaradas: {' '.join(r['Limitations and exceptions'].split())[:600]}")
    txt += [
        "Uso no script: `credito` = `FD.AST.PRVT.GD.ZS` / 100 (fração do PIB); deflator em % ao ano, comparado com 40 "
        "(ou 25); população em pessoas. O deflator do PIB tem unidade no nome do indicador (annual %).", "",
        f"**Correção na Síria (D30):** `{L.CREDITO}` é dividido por {L.FATOR_SIRIA} em todos os anos, no "
        "carregamento. A nota do país no `WDICountry.csv` diz que 100 libras antigas viraram 1 nova em 1/1/2026 e que "
        "as contas nacionais estão na moeda nova; o crédito continua na antiga (conferência com o FMI em "
        "`investigacao_fmi.md`). O script para se o SHA-256 do WDI ou essa nota mudarem.", "",
        "## Classificação por renda (OGHIST)", "",
        "- Planilha `OGHIST_2026_10_08.xlsx`, aba `Country Analytical History`. Página oficial: "
        "https://datahelpdesk.worldbank.org/knowledgebase/articles/906519",
        f"- Primeiro ano fiscal publicado: {d['renda']['fy'][0]}, com dados do ano-calendário {d['renda']['anos'][0]}; "
        f"último: {d['renda']['fy'][-1]} (dados de {d['renda']['anos'][-1]}).",
        "- A nota da própria aba diz que a classificação é fixada em 1 de julho e vale até 30 de junho seguinte. "
        "Assim, a classe 'dados de 1987' foi publicada em julho de 1988.",
        "- Codigos: L, LM, UM, H, `..` (sem classificação) e `LM*` (lido como LM). Renda média ou alta = tudo menos L.", "",
        "## Laeven e Valencia (2026), IMF WP 26/94", "",
        "- Arquivo de dados oficial: não encontrado. Buscas em imf.org (página da publicação, seu "
        "`bundle-manifest.json` e busca restrita ao domínio) só mostram PDF, Markdown e JSON do texto. "
        "Por isso as datas vêm da Tabela A1 (páginas 27 a 31 do PDF; impressas 25 a 29).",
        "- Definição (p. impressa 4-5): crise bancária sistêmica exige sinais significativos de dificuldade no sistema "
        "bancário e intervenção de política significativa; o ano é o primeiro em que os dois critérios valem. Perdas "
        "severas (NPL acima de 20% ou fechamento de 20% dos ativos, ou custo fiscal acima de 5% do PIB) bastam.",
        "- Limítrofe (nota 6, p. impressa 7): a definição não é cumprida, mas alguns indicadores chegam perto ou "
        "cruzam limites.", "",
        "## BIS, séries longas de crédito (só registro para a Fase 4)", "",
        "- Arquivo `WS_TC_csv_flat.zip` (dataflow `BIS:WS_TC(2.0)`); documentação atualizada em 7 de dezembro de 2026.",
        "- Chave `FREQ.BORROWERS_CTY.TC_BORROWERS.TC_LENDERS.VALUATION.UNIT_TYPE.TC_ADJUST`: bancos "
        "`Q.<pais>.P.B.M.770.A`, total `Q.<pais>.P.A.M.770.A`. P = setor privado não financeiro; B = bancos "
        "domésticos; A = todos os setores; M = valor de mercado; 770 = % do PIB; A = ajustada por quebras.",
        "- Atenção para a Fase 4 (documentação, p. 1): dados anuais na origem são interpolados para trimestres; o PIB "
        "anual, quando usado, é interpolado linearmente; a série ajustada por quebras reajusta níveis passados com "
        "cálculos do BIS, ou seja, usa informação posterior.",
        "- Cobertura por país em `amostra_bis_cobertura.csv`.", ""]
    return "\n".join(txt)


# ---------------------------------------------------------------- analises pedidas pela auditoria

OPCOES = [("a (populacao)", "pop", ["t", "primeiro", "ultimo"]), ("b (renda)", "renda", ["primeira", "fy89"]),
          ("c (deflator ausente)", "defl_ausente", ["sai", "fica"]), ("d (limitrofe dispara)", "lim_gatilho", [True, False])]


def combinacoes(L, d) -> pd.DataFrame:
    linhas = []
    for valores in itertools.product(*[v for _, _, v in OPCOES]):
        mud = {chave: v for (_, chave, _), v in zip(OPCOES, valores)}
        r = L.rodar_cenario(d["painel"], d["jst"]["paises"], d["crises"], mud)
        linhas.append({**mud, **r})
    return pd.DataFrame(linhas)


def saltos_bis(L, d, final: set) -> tuple[pd.DataFrame, int]:
    """Verificacao auxiliar: anos em que o credito do WDI salta e o do BIS (bancos, 4o trimestre) nao.

    So paises da amostra e anos cujo salto entra em alguma observacao. Regra: |variacao WDI| > BIS_WDI_PP e
    |variacao BIS| < metade dela. Nao calcula correlacao nem o teste da secao 8."""
    usar = {"FREQ:Frequency": "freq", "BORROWERS_CTY:Borrowers' country": "pais",
            "TC_BORROWERS:Borrowing sector": "tomador", "TC_LENDERS:Lending sector": "credor",
            "VALUATION:Valuation method": "valor", "UNIT_TYPE:Unit type": "unidade",
            "TC_ADJUST:Adjustment": "ajuste", "TIME_PERIOD:Time period or range": "periodo",
            "OBS_VALUE:Observation Value": "v"}
    x = L.ler_zip("WS_TC_csv_flat.zip", "WS_TC_csv_flat.csv", usecols=list(usar), low_memory=False).rename(columns=usar)
    x = x.dropna(subset=["periodo", "v"])
    x = x.assign(**{c: x[c].str.split(":").str[0] for c in ["freq", "pais", "tomador", "credor", "valor", "unidade",
                                                            "ajuste"]})
    x = x[(x.freq == "Q") & (x.tomador == "P") & (x.credor == "B") & (x.valor == "M") & (x.unidade == "770")
          & (x.ajuste == "A") & x.periodo.str.endswith("Q4")]
    iso3 = {v: k for k, v in d["wdi"]["paises"]["2-alpha code"].items()}
    bis = {(iso3[r.pais], int(r.periodo[:4])): float(r.v) for r in x.itertuples() if r.pais in iso3}
    wdi = d["painel"].set_index(["iso", "year"]).credito_pct
    paises = {i for i, _ in final}
    linhas, comparaveis = [], 0
    for iso, ano in sorted(bis):
        if iso not in paises or (iso, ano - 1) not in bis:
            continue
        toca = [t for t in (ano, ano + 1) if (iso, t) in final]
        a, b = wdi.get((iso, ano - 1), np.nan), wdi.get((iso, ano), np.nan)
        if not toca or pd.isna(a) or pd.isna(b):
            continue
        comparaveis += 1
        dw, db = b - a, bis[(iso, ano)] - bis[(iso, ano - 1)]
        if abs(dw) > BIS_WDI_PP and abs(db) < abs(dw) / 2:
            linhas.append({"iso": iso, "pais": d["nomes"][iso], "ano": ano, "wdi_anterior_pct": a, "wdi_pct": b,
                           "variacao_wdi_pp": dw, "bis_anterior_pct": bis[(iso, ano - 1)], "bis_pct": bis[(iso, ano)],
                           "variacao_bis_pp": db, "acima_de_30pp": int(abs(dw) > SALTO_PP),
                           "obs_amostra_atingidas": " ".join(map(str, toca))})
    return pd.DataFrame(linhas), comparaveis


# ---------------------------------------------------------------- amostra.md

ETAPAS_PT = {
    "E0": "painel: economias do WDI, t 1960-2025", "E1": "fora dos 18 países da JST",
    "E2": "população de ao menos 1 milhão", "E3": "renda média ou alta (primeira classificação)",
    "E4": "janela t+1..t+2 dentro de 1970-2025 e t <= 2023", "E5": "sem ano de início e quatro seguintes",
    "E6": "janela sem crise limítrofe", "E7": "deflator presente em t, t-1, t-2",
    "E8": "deflator até o limite em t, t-1, t-2", "E9": "crédito/PIB em t e em t-2",
    "E10": "sem problema documentado na fonte (D31-D33 e D37)"}

CENARIOS_PT = {
    "base": "caso base: D26 a D41", "a_pop_primeiro": "população no primeiro ano disponível (1960)",
    "a_pop_ultimo": "população no último ano disponível (2025)",
    "b_renda_fy89": "só a primeira classificação publicada (FY89, dados de 1987)",
    "c_defl_fica": "deflator ausente em algum dos 3 anos: observação fica",
    "d_lim_sem_gatilho": "limítrofe não dispara a exclusão do início e 4 anos",
    "r_lim_como_crise": "limítrofe contada como crise", "r_inflacao_25": "limite de inflação de 25%",
    "x_datas_tabela1": "anos da Tabela 1/A2: Angola 2015, Gana 2015, Rep. do Congo 2018",
    "x_armenia_limitrofe": "Armênia 1994 ('4/') tratada como limítrofe",
    "r_sem_alta_renda": "exclui também alta renda na primeira classificação (robustez D44)",
    "r_sem_siria": "Síria excluída (robustez D30)",
    "r_mantem_zimbabue": "Zimbábue com t até 2005 mantido (robustez D32)",
    "r_sem_quebras": "sem as quebras de série conhecidas, t = ano e ano+1 (robustez D34 e D39)",
    "r_sem_nicaragua": "Nicarágua sem t = 1979, 1980, 1983 e 1984 (robustez D41)",
    "x_sem_exclusoes_fonte": "sem nenhuma das exclusões por problema na fonte (D31-D33 e D37)"}


def num(v, casas: int = 3) -> str:
    return f"{v:.{casas}f}".replace(".", ",")


def quad(r) -> str:
    return f"{r['obs']}/{r['y1']}/{r['crises']}/{r['paises_com_crise']}"


def md_amostra(L, d, extra) -> str:
    alt, filt, perd, aval = d["alternativas"], d["filtros"], d["perdidas"], d["avaliaveis"]
    b = alt.iloc[0]
    p, cr, final = d["painel"], d["crises"], extra["final"]
    sal, sus, cob, bis = extra["saltos"], extra["suspeitos"], extra["cobertura"], extra["bis"]
    comb, sbis = extra["combinacoes"], extra["saltos_bis"]
    base = filt[filt.cenario == "base"]
    nomes = d["nomes"]
    jst = d["jst"]["paises"]
    prim = d["renda"]["primeira"]
    mascaras, y = L.filtros(p, jst, cr, L.CASO_BASE)
    final_mask = mascaras[-1]
    sist, _ = L.datas_do_cenario(cr, L.CASO_BASE)

    a = alt[["cenario", "descricao", "obs", "y1", "crises", "paises_com_crise", "paises", "portao"]].copy()
    a["descricao"] = a.cenario.map(CENARIOS_PT)
    a["portao"] = a.portao.replace("nao", "não")
    a = a.rename(columns={"cenario": "cenário", "descricao": "descrição", "y1": "y=1", "crises": "crises aval.",
                          "paises_com_crise": "países c/ crise", "paises": "países", "portao": "portão"})
    s6 = alt[["cenario", "crises", "s6_T", "s6_crises_treino", "s6_crises_avaliacao", "s6_paises_avaliacao",
              "s6_obs_avaliacao"]].rename(columns={
                  "cenario": "cenário", "crises": "crises aval. (seção 4)", "s6_T": "T",
                  "s6_crises_treino": "crises no 1º treino", "s6_crises_avaliacao": "crises na avaliação (t>=T)",
                  "s6_paises_avaliacao": "países na avaliação", "s6_obs_avaliacao": "obs t>=T"}).copy()
    s6["T"] = s6["T"].astype("Int64")
    sem = alt[["cenario", "sem9597_obs", "sem9597_y1", "sem9597_crises", "sem9597_paises_com_crise",
               "sem9597_paises"]].copy()
    sem.columns = ["cenário", "obs", "y=1", "crises", "países c/ crise", "países"]
    f = base[["etapa", "descricao", "obs", "obs_removidas", "y1", "crises", "crises_perdidas", "paises",
              "paises_com_crise"]].copy()
    f["descricao"] = f.etapa.map(ETAPAS_PT)
    f.columns = ["etapa", "descrição", "obs", "obs saíram", "y=1", "crises", "crises perdidas", "países",
                 "países c/ crise"]

    # combinacoes
    medidas = [("seção 4", "crises", "paises_com_crise"), ("seção 6 (t>=T)", "s6_crises_avaliacao", "s6_paises_avaliacao"),
               ("sem t 1995-1997", "sem9597_crises", "sem9597_paises_com_crise")]
    linhas = []
    for rotulo, c, pc in medidas:
        m = comb.sort_values([c, pc], kind="stable").iloc[0]
        onde = (f"a={m['pop']}, b={m.renda}, c={m.defl_ausente}, "
                f"d={'dispara' if m.lim_gatilho else 'não dispara'}")
        empates = int(((comb[c] == comb[c].min()) & (comb[pc] == comb[pc].min())).sum())
        linhas.append({"contagem": rotulo, "crises (mín-máx)": f"{comb[c].min()}-{comb[c].max()}",
                       "países (mín-máx)": f"{comb[pc].min()}-{comb[pc].max()}",
                       "uma combinação do mínimo": onde, "combinações no mínimo": empates,
                       "com menos de 30 crises": int((comb[c] < L.PORTAO[0]).sum())})
    tc = pd.DataFrame(linhas)
    fy89 = alt[alt.cenario == "b_renda_fy89"].iloc[0]
    literal = L.rodar_cenario(p, jst, cr, {"defl_ausente": "fica", "lim_gatilho": False})
    fora = alt[(alt.s6_crises_avaliacao < L.PORTAO[0]) | (alt.s6_paises_avaliacao < L.PORTAO[1])]
    abaixo_s6 = "; ".join(f"`{r.cenario}` ({r.s6_crises_avaliacao} em {r.s6_paises_avaliacao})"
                          for r in fora.itertuples()) or "nenhum cenário"

    # exclusoes por problema na fonte: efeito de cada item sobre a amostra que chega a E10
    antes, ex = mascaras[-2], []
    for iso, ini, fim, dec, motivo in L.exclusoes(L.CASO_BASE):
        sai = antes & (p.iso == iso) & p.year.between(ini, fim)
        r0, r1 = L.resumo(p, antes, y, sist), L.resumo(p, antes & ~sai, y, sist)
        ex.append({"país": nomes[iso], "t": "todos" if (ini, fim) == L.ANO_PAINEL else
                   (f"até {fim}" if ini == L.ANO_PAINEL[0] else f"{ini}-{fim}"), "decisão": dec,
                   "motivo": motivo, "obs saíram": int(sai.sum()), "y=1": r0["y1"] - r1["y1"],
                   "crises perdidas": r0["crises"] - r1["crises"]})
    ex = pd.DataFrame(ex)

    # Siria: desvio-padrao com o valor da fonte e com a correcao
    fonte = p.credito_pct_fonte / 100
    d2_fonte = (fonte - L.defasado(p.assign(_c=fonte), "_c", 2))[final_mask]
    syr = p[p.iso == "SYR"].set_index("year")

    txt = [
        "# Amostra de emergentes (Fase 1 da v2)", "",
        "Gerado por `python src/v2/load.py`. Nenhum modelo, correlação ou comparação entre variável e crise.", "",
        "## Portão da seção 4", "",
        f"Exigido: ao menos {L.PORTAO[0]} crises avaliáveis e ao menos {L.PORTAO[1]} países com crise avaliável. "
        "Vale a contagem da seção 4; a do período da seção 6 é relatada ao lado (D29).", "",
        f"**Caso base: portão {b.portao.upper().replace('NAO', 'NÃO')}.** Amostra: {b.obs} observações, {b.y1} com "
        f"y=1, {b.paises} países.", "",
        tabela(pd.DataFrame([
            {"contagem": "seção 4 (amostra inteira; vale para o portão)", "crises avaliáveis": b.crises,
             "países com crise": b.paises_com_crise},
            {"contagem": f"seção 6 (só t >= T = {int(b.s6_T)})", "crises avaliáveis": b.s6_crises_avaliacao,
             "países com crise": b.s6_paises_avaliacao}])), "",
        f"Pela seção 4, {int((alt.portao == 'sim').sum())} dos {len(alt)} cenários passam (mínimo: {alt.crises.min()} "
        f"crises e {alt.paises_com_crise.min()} países). Contando só o período da seção 6, ficam abaixo de "
        f"{L.PORTAO[0]} crises ou {L.PORTAO[1]} países: {abaixo_s6}.", "",
        "**Definição de crise avaliável:** basta uma observação pré-crise (t = início-1 ou início-2) que sobreviva a "
        f"todos os filtros. Exigir as duas daria {int((aval.n_obs_pre_crise == 2).sum())} crises.", "",
        f"### Combinações das alternativas a D26-D28 ({len(comb)} = 3 x 2 x 2 x 2)", "", tabela(tc), "",
        "Letras: (a) população (D26), (b) renda (D27), (c) deflator ausente e (d) gatilho da limítrofe (D28). Todas "
        "as combinações, com obs., y=1 e países, em `amostra_combinacoes.csv`; a correção D30 e as exclusões D31-D33 e D37 valem em todas.", "",
        "## Filtros, na ordem (caso base)", "", tabela(f), "",
        "Em E0 a E3 o alvo só existe onde a janela é observável; 'crises' conta as sistêmicas com alguma observação "
        "pré-crise ainda presente. Todos os cenários em `amostra_filtros.csv`; por país em `amostra_por_pais.csv`.", "",
        "## Decisões e robustezes", "",
        "O caso base segue as decisões D26 a D41 de `DECISIONS.md`, aprovadas pelo Luciano antes de qualquer modelo "
        "da v2: população em t (D26); primeira classificação de renda de cada país (D27); deflator ausente exclui e a "
        "limítrofe dispara a exclusão do ano de início e dos quatro seguintes (D28); portão pela seção 4 (D29); Síria "
        "dividida por 100 (D30); Irã, Zimbábue até 2005, Equador 1988-1995 e Kuwait 2020-2021 excluídos (D31-D33); "
        "quebras de série mantidas (D34 e D39); Angola, Gana e República do Congo pela Tabela A1 (D35); texto da spec sobre "
        "o BIS corrigido (D36); El Salvador excluído em t = 1986 e 1987 (D37); Kuwait 2022-2023 mantido (D38); "
        "seção 4 da spec atualizada (D40); Nicarágua mantida, com robustez (D41).", "",
        "D28 vai além da letra da spec, que só manda sair a observação com deflator acima de 40% e a observação cuja "
        "janela contém crise limítrofe. A leitura literal das duas partes juntas dá "
        f"**{quad(literal)}** (obs./y=1/crises/países com crise).", "",
        "Cada linha abaixo muda uma coisa.", "", tabela(a), "",
        "## Contagem pela seção 6 (só datas)", "",
        "T = primeiro ano em que o treino de emergentes (t <= T-2) contém ao menos 10 crises avaliáveis.", "",
        tabela(s6), "", "## Recorte sem t de 1995 a 1997", "", tabela(sem), ""]

    # crises perdidas
    r = perd.groupby(["etapa", "filtro"]).size().rename("crises").reset_index()
    r["filtro"] = r.etapa.map(ETAPAS_PT)
    txt += ["## Crises perdidas (caso base)", "",
            f"{int((cr.limitrofe == 0).sum())} crises sistêmicas = {len(aval)} avaliáveis + {len(perd)} perdidas. "
            "Uma por linha, com o motivo, em `amostra_crises_perdidas.csv`. Primeiro filtro que eliminou a última "
            "observação pré-crise:", "", tabela(r), "",
            f"Das {len(aval)} avaliáveis, {int((aval.n_obs_pre_crise == 1).sum())} têm só uma observação pré-crise.", ""]

    # composicao
    alta = sorted({i for i, _ in final if prim[i][0] == "H"}, key=lambda i: nomes[i])
    obs_alta = sum(i in alta for i, _ in final)
    pop25 = p[p.year == 2025].set_index("iso")["pop"]
    baixa = sorted((i for i, v in prim.items() if v[0] == "L" and i not in jst and pop25.get(i, 0) >= POP_GRANDE),
                   key=lambda i: -pop25[i])
    tb = pd.DataFrame([{"país": nomes[i], "população 2025 (milhões)": round(pop25[i] / 1e6),
                        "crises sistêmicas perdidas": ", ".join(map(str, sist.get(i, []))) or "nenhuma"}
                       for i in baixa])
    e3 = perd[perd.etapa == "E3"]
    ano = d["renda"]["anos"]
    classes = d["renda"]["serie"]
    recentes = [(i, t) for i, t in final if t >= ano[0]]
    ja_alta = sum(t in ano and classes[i][ano.index(t)] == "H" for i, t in recentes)
    txt += [
        "## Composição da amostra", "",
        f"**Alta renda na primeira classificação:** {len(alta)} economias, que somam {obs_alta} das {b.obs} "
        f"observações: {'; '.join(nomes[i] for i in alta)}.", "",
        f"**Já de alta renda em t:** das {len(recentes)} observações com t >= {ano[0]}, {ja_alta} são de países "
        "classificados como alta renda no próprio ano t (dados do ano-calendário t na OGHIST). São 'emergentes' só "
        "pela classificação inicial.", "",
        f"**Excluídos por baixa renda na primeira classificação:** {len(e3)} crises se perdem nesse filtro. Os países "
        f"fora da JST com ao menos {POP_GRANDE // 1_000_000} milhões de habitantes em 2025 que saem por ele:", "",
        tabela(tb), ""]

    # Siria e exclusoes por problema na fonte
    sem_syr = alt[alt.cenario == "r_sem_siria"].iloc[0]
    txt += [
        "## Síria: conversão de unidade (D30)", "",
        f"`{L.CREDITO}` da Síria é dividido por {L.FATOR_SIRIA} em todos os anos. O PIB do WDI está na libra nova e "
        "o crédito, na antiga (nota do próprio WDI; conferência com o FMI em `investigacao_fmi.md`). Depois da "
        "correção, o crédito/PIB é "
        + ", ".join(f"{num(syr.credito_pct[a], 1)}% em {a}" for a in (1970, 1990, 2000, 2010)) + ".", "",
        f"Desvio-padrão de d2 na amostra do caso base ({int(final_mask.sum())} obs.): {num(d2_fonte.std())} com o "
        f"valor da fonte e {num(p.d2_credito[final_mask].std())} com a correção. Robustez sem a Síria "
        f"(`r_sem_siria`): {quad(sem_syr)}. O fator vale para o arquivo com o hash fixado; o script para se o hash "
        "ou a nota do país mudarem.", "",
        "## Exclusões por problema documentado na fonte (D31-D33 e D37)", "",
        "Última etapa dos filtros (E10). Perdas contadas sobre a amostra que chega a ela:", "", tabela(ex), "",
        f"Total: {int(base.iloc[-1].obs_removidas)} observações e {int(base.iloc[-1].crises_perdidas)} crise(s). "
        "Robustezes: `r_mantem_zimbabue` e `x_sem_exclusoes_fonte`. Segundo `investigacao_fmi.md` (contado na "
        "amostra anterior, de 2875 observações), 192 observações em 15 países não têm inflação ao consumidor nem no "
        "WDI nem na IFS; nelas, o problema do deflator convertido por câmbio não pôde ser testado.", ""]

    # Brasil
    br = p[(p.iso == "BRA") & p.year.between(1988, 1996)]
    br = pd.DataFrame({"ano": br.year, "crédito/PIB (%)": br.credito_pct.round(1), "deflator (%)": br.deflator.round(1),
                       "d2 crédito (fração)": br.d2_credito.round(3),
                       "na amostra": ["sim" if ("BRA", t) in final else "não" for t in br.year]})
    br_final = sorted(t for i, t in final if i == "BRA")
    txt += ["## Brasil", "",
            "Crises na Tabela A1: 1990 (limítrofe) e 1994 (sistêmica). Crises avaliáveis do Brasil no caso base: "
            f"{int((aval.iso == 'BRA').sum())}. Confere com a expectativa da seção 2 da spec.", "",
            "- 1994: no caso base, t=1992 e t=1993 caem no pós-crise da limítrofe de 1990. Sem esse gatilho (cenário "
            "`d_lim_sem_gatilho`), sairiam mesmo assim pelo deflator: ambos acima de 40% (tabela abaixo).",
            "- 1990 (se contada como crise): t=1988 e t=1989 saem pelo deflator acima de 40%.",
            f"- O Brasil tem {len(br_final)} observações na amostra: {intervalos(br_final)}.", "",
            tabela(br), "",
            "A série salta de menos de 20% do PIB em 1987 para mais de 100% em 1988 e 133% em 1993, sob "
            "hiperinflação. A spec (seção 2) atribui isso, como quase certo, ao estoque em preços de dezembro sobre "
            "PIB a preços médios. O metadado do WDI não traz nota que confirme ou desminta.", ""]

    # qualidade
    am = sal[sal.n_obs_amostra_atingidas > 0]
    fora_jst = sal[sal.pais_jst == 0]
    gap = cob[(cob.n_anos_em_lacuna > 0) & (cob.pais_jst == 0) & (cob.variavel != "d2_credito")]
    gap_am = gap[gap.obs_na_amostra_final > 0]
    g = gap_am.groupby("variavel").agg(paises=("iso", "nunique"), anos_em_lacuna=("n_anos_em_lacuna", "sum")).reset_index()
    g["variavel"] = g.variavel.replace({"credito": "crédito", "populacao": "população"})
    g.columns = ["variável", "países", "anos em lacuna"]
    ss = sus[(sus.pais_jst == 0) & (sus.n_obs_amostra_que_usam > 0)]
    sg = ss.groupby(["variavel", "tipo"]).agg(trechos=("iso", "size"), paises=("iso", "nunique"),
                                               obs_que_usam=("n_obs_amostra_que_usam", "sum")).reset_index()
    fy = {i: ano_fiscal(n) for i, n in d["wdi"]["paises"]["Special Notes"].items()}
    paises_am = sorted({i for i, _ in final})
    c = p.set_index(["iso", "year"]).credito_pct
    am_t = am.sort_values(["iso", "ano"])
    quebras = sum(len(v_) for v_ in L.QUEBRAS.values())
    altos = {}
    for i, t in sorted(final):
        for x in (t, t - 2):
            if c[(i, x)] > 300:
                altos.setdefault(i, []).append((t, c[(i, x)]))
    niveis = ", ".join(f"{nomes[i]} (máximo {max(v_ for _, v_ in v):.0f}%, {len({t for t, _ in v})} obs.)"
                       for i, v in altos.items()) or "nenhum"
    fy_am = [f"{nomes[i]} (fim em 20 de março, {sum(x == i for x, _ in final)} obs.)" if fy[i][0] == "March 20"
             else f"{nomes[i]} (fim em {fy[i][0]}, {sum(x == i for x, _ in final)} obs.)"
             for i in paises_am if fy[i][1]]
    fy_ok = sum(bool(fy[i][0]) and not fy[i][1] for i in paises_am)
    rod = d["wdi"]["rodape"]
    cs = d["wdi"]["notas_cs"]
    interp = rod[(rod.SeriesCode == L.POP) & rod.DESCRIPTION.str.contains("(?i)interpolat")]
    interp_am = sorted({i for i, yy in zip(interp.CountryCode, interp.year) if (i, yy) in final})
    antes_classe = sum(t < prim[i][1] for i, t in final)
    cedo = sum(t <= 1973 for _, t in final)

    def v(i, t):
        return "ausente" if pd.isna(c.get((i, t), np.nan)) else num(c[(i, t)], 1) + "%"

    meio = sorted((i, t) for i, t in final if pd.isna(c.get((i, t - 1), np.nan)))
    cyp_y1 = bool(y[(p.iso == "CYP") & (p.year == 2009)].iloc[0] == 1) and ("CYP", 2009) in final
    L.exigir(cyp_y1, "Chipre 2009 deixou de ser y=1 na amostra")

    txt += [
        "## Qualidade dos dados", "",
        f"**Saltos de crédito/PIB acima de {SALTO_PP:.0f} p.p. em um ano:** {len(sal)} no painel inteiro "
        f"({len(fora_jst)} fora da JST); {len(am)} deles, em {am.iso.nunique()} países, alimentam a variável d2 da "
        f"amostra ({int(am.n_obs_amostra_atingidas.sum())} usos; um salto entra em t=ano e t=ano+1). Por país: "
        + ", ".join(f"{i} {n}" for i, n in am.iso.value_counts().items())
        + ". Lista em `amostra_saltos.csv`. A única correção é a de unidade da Síria (D30), já aplicada antes "
        "desta lista.", "",
        "Saltos que restam na amostra, com a leitura de `investigacao_fmi.md` (investigação auditada em 2026-12-24):", "",
        tabela(pd.DataFrame({"país": am_t.pais, "ano": am_t.ano, "salto (p.p.)": am_t.salto_pp.round(1),
                             "t atingidos": am_t.obs_amostra_atingidas,
                             "leitura": am_t.leitura_investigacao_fmi})), "",
        f"**Quebras de série abaixo ou acima de {SALTO_PP:.0f} p.p. (D34 e D39):** {quebras} anos em {len(L.QUEBRAS)} "
        "países ficam no caso base e saem só em `r_sem_quebras`: "
        + "; ".join(f"{nomes[i]} {', '.join(map(str, v_))}" for i, v_ in L.QUEBRAS.items())
        + ". Abaixo do limiar, o FMI mostra: na Malásia 1990 e na África do Sul 2002, queda dentro da própria série, "
        "que o BIS não mostra; na Hungria 1987, crédito que passa do banco central para os bancos comerciais; em "
        "Trinidad e Tobago 2001, troca de série; na Polônia 2002 e 2004 e no Tajiquistão 2004, série nova que cai e "
        "volta sem a antiga acompanhar (2006 é a recuperação do Tajiquistão). Quirguistão 2007 e Jordânia 2008 são quebras "
        "possíveis. A busca de quebras não foi exaustiva.", "",
        "Casos que pedem atenção:", "",
        f"- **Kuwait 1991:** 1990 está ausente, então a lista de saltos (ano contra ano anterior) não o vê: "
        f"{v('KWT', 1989)} em 1989, {v('KWT', 1991)} em 1991. A variação entra em d2 de t=1991.",
        f"- **Chipre, t=2009:** observação com y=1 cujo d2 inclui o salto de 2008 ({v('CYP', 2007)} em 2007, "
        f"{v('CYP', 2008)} em 2008, {v('CYP', 2009)} em 2009). A série tem nota de conversão ao euro.",
        f"- **{len(meio)} observações com o ano do meio ausente** (d2 usa t e t-2, sem t-1, e não dá para ver salto "
        "nem quebra no intervalo): " + ", ".join(f"{nomes[i]} {t}" for i, t in meio) + ".", "",
        "**Níveis altos:** países com crédito/PIB acima de 300% em algum ano usado pela amostra (em t ou t-2): "
        + niveis + ".", "",
        f"**Verificação na fonte:** o WDI não traz nenhuma nota de rodapé "
        f"({int((rod.SeriesCode == L.CREDITO).sum())}) nem nota por país-série "
        f"({int((cs.SeriesCode == L.CREDITO).sum())}) para o crédito. Só há as notas especiais por país "
        "(denominação, euro, câmbio múltiplo, ano fiscal), anotadas na lista. A comparação com as séries do FMI está "
        "em `investigacao_fmi.md`.", "",
        "**Verificação auxiliar com o BIS** (crédito bancário, % do PIB, 4º trimestre; só países da amostra com "
        f"série e anos que entram em alguma observação: {extra['bis_comparaveis']} pares país-ano comparáveis). "
        f"Regra de listagem, escolhida aqui: variação do WDI acima de {BIS_WDI_PP:.0f} p.p. e variação do BIS menor "
        "que a metade dela. Não é o teste da seção 8, nada foi corrigido, e a série do BIS é ajustada por quebras "
        "com cálculos próprios. Lista em `amostra_saltos_bis.csv`:", "",
        tabela(pd.DataFrame({"país": sbis.pais, "ano": sbis.ano, "variação WDI (p.p.)": sbis.variacao_wdi_pp.round(1),
                             "variação BIS (p.p.)": sbis.variacao_bis_pp.round(1)})), "",
        "Síria, Zimbábue, Chipre, Kuwait e Catar não têm série no BIS, então a maior parte dos saltos fica sem "
        "verificação.", "",
        "**Lacunas internas** (países fora da JST com observações na amostra; `amostra_cobertura.csv`):", "",
        tabela(g), "",
        "**Valores idênticos e trechos lineares exatos** que alimentam observações da amostra "
        "(`amostra_suspeitos.csv`):", "", tabela(sg) if len(sg) else "Nenhum.", "",
        "**Informação futura na construção da fonte:**", "",
        "- O fator da Síria (D30) vem de uma troca de moeda de 2026. É conversão de unidade aplicada a todos os anos, "
        "não informação sobre a economia.",
        "- Ano fiscal: o Banco Mundial atribui o ano fiscal ao ano-calendário com a maior parte dos meses "
        "(https://datahelpdesk.worldbank.org/knowledgebase/articles/201203). Se termina antes de 30 de junho, o ano t "
        "inclui meses de t+1. Países da amostra nessa situação: " + (", ".join(fy_am) if fy_am else "nenhum")
        + f". Outros {fy_ok} países da amostra usam ano fiscal que termina em 30/06 ou depois (sem meses de t+1).",
        "- O deflator e a população são séries revisadas (pseudo tempo real).",
        "- População com nota de interpolação em anos da amostra (só afeta o limiar de 1 milhão): "
        + (", ".join(nomes[i] for i in interp_am) if interp_am else "nenhum") + ".",
        f"- Classificação de renda: {antes_classe} das {b.obs} observações têm t anterior ao ano dos dados da "
        "classificação usada (a primeira é de 1987, publicada em 1988). Selecionar países por ela usa informação "
        "posterior nesses t. A spec pede a primeira disponível; não há alternativa dentro da fonte.",
        f"- Datas de crise começam em 1970: {cedo} observações com t de 1969 a 1973 podem estar em pós-crise de um "
        "episódio anterior a 1970, que a base não mostra.", "",
        "## Datas de crise: duas extrações", "",
        "A extração A lê o texto do PDF; a B foi feita à parte, às cegas, por leitura das imagens das páginas "
        "(`amostra_crises_lv_extracao_B.csv`, que o script lê e não altera). O script compara país, ISO3, ano e marca "
        f"de limítrofe e para se houver diferença. Resultado: {extra['n_b']} episódios em cada uma, "
        "**nenhuma diferença**. As duas leem a mesma Tabela A1, então a concordância não resolve as divergências "
        "internas do artigo, abaixo.", "",
        "## Ambiguidades e divergências (não resolvidas)", "",
        "1. **Ano de início:** Angola (A1: 2016; Tabela 1 e A2: 2015), Gana (A1: 2017; T1 e A2: 2015) e República do "
        "Congo (A1: 2017; T1 e A2: 2018). O caso base usa a A1, a lista completa (D35). Ver `x_datas_tabela1`.",
        "2. **Figura 2 contra a A1:** a Figura 2 (p. 14 do PDF), que inclui limítrofes, mostra 4 crises em 2015 e 1 em "
        "2017; a A1 tem 3 e 2. Apontada pela segunda extração/auditoria e conferida nas coordenadas vetoriais da "
        "figura. A figura não nomeia países; é compatível com Gana em 2015, como dizem a Tabela 1 e a A2.",
        "3. **Sri Lanka:** a Tabela A2 traz 'Jun-05'; a A1 não tem episódio em 2005 (tem 1989 e 2023). Não incluído.",
        "4. **Marca de limítrofe:** a legenda da A1 define limítrofe como '6/', mas os países aparecem com '5/' "
        "(que na legenda é o truncamento da duração). Lidos '5/' como limítrofe: 13 casos, inclusive os 3 que o "
        "texto declara (Nicarágua 2018, Vietnã 2022, Sri Lanka 2023).",
        "5. **Armênia 1994** aparece com '4/' (na legenda, NPL em % dos empréstimos). Mantida como sistêmica. Ver "
        "`x_armenia_limitrofe`.",
        "6. **Totais:** o artigo declara 164 episódios incluindo limítrofes; extraídos 164 (151 sistêmicos e 13 "
        "limítrofes). 'Mais de duas crises' confere (Argentina 4; Chade, R. D. Congo, Nicarágua e Ucrânia 3). O texto "
        "diz 'past 53 years' para 1970-2025.",
        "7. **Mês/ano:** a A2 data por mês só parte dos episódios; usado só o ano. Uma crise de dezembro (Brasil, "
        "Dec-94) é tratada como do ano inteiro.",
        "8. **Crises próximas** no mesmo país (até 5 anos): " + extra["proximas"] + ". A segunda pode ficar sem "
        "observação pré-crise por causa do pós-crise da primeira.",
        "9. **Países extintos ou fundidos:** nenhum episódio da A1 é de país extinto. A OGHIST tem linhas para "
        "Iugoslávia, URSS e Tchecoslováquia, que não são usadas: países sucessores usam a sua primeira classificação.",
        "10. **Deflator e crédito:** 'deflator ausente' foi contado antes de 'acima do limite' (etapas E7 e E8). Com "
        "`c_defl_fica`, basta um dos anos presentes acima de 40% para excluir.", "",
        "## BIS (registro para a Fase 4)", "",
        f"Crédito bancário: {int((bis.serie == 'banks').sum())} economias e agregados; total: "
        f"{int((bis.serie == 'total').sum())}. Último período das séries: {bis.ultimo.min()} a {bis.ultimo.max()}. "
        f"O Brasil, em % do PIB, começa em {bis[(bis.iso3 == 'BRA') & (bis.serie == 'banks')].primeiro.iloc[0]}; a "
        "série em moeda local começa em 1993Q4, como diz a seção 2 da spec depois da D36. Detalhe em "
        "`amostra_bis_cobertura.csv`. O teste de compatibilidade da seção 8 não foi rodado.", ""]
    return "\n".join(txt)


def gerar(L, d: dict) -> None:
    mascaras, _ = L.filtros(d["painel"], d["jst"]["paises"], d["crises"], L.CASO_BASE)
    final = {(i, int(t)) for i, t in L.anos_por_pais(d["painel"], mascaras[-1])}
    proximas = []
    for iso, g in d["crises"].groupby("iso3"):
        anos = sorted(zip(g.ano_inicio, g.limitrofe))
        for (a1, l1), (a2, l2) in zip(anos, anos[1:]):
            if a2 - a1 <= 5:
                proximas.append(f"{iso} {a1}{'*' if l1 else ''}/{a2}{'*' if l2 else ''}")
    sbis, comparaveis = saltos_bis(L, d, final)
    extra = {"final": final, "saltos": saltos(L, d, final), "suspeitos": suspeitos(L, d, final),
             "cobertura": cobertura(L, d, final), "bis": cobertura_bis(L, d, final),
             "combinacoes": combinacoes(L, d), "saltos_bis": sbis, "bis_comparaveis": comparaveis,
             "n_b": d["n_extracao_b"], "proximas": ", ".join(proximas) + " (* limítrofe)"}
    for nome, chave in [("amostra_saltos.csv", "saltos"), ("amostra_suspeitos.csv", "suspeitos"),
                        ("amostra_cobertura.csv", "cobertura"), ("amostra_bis_cobertura.csv", "bis"),
                        ("amostra_combinacoes.csv", "combinacoes"), ("amostra_saltos_bis.csv", "saltos_bis")]:
        L.gravar(extra[chave], nome)
    for nome, texto in [("amostra_codigos.md", md_codigos(L, d)), ("amostra.md", md_amostra(L, d, extra))]:
        (L.REPORTS / nome).write_text(texto, encoding="utf-8", newline="\n")
