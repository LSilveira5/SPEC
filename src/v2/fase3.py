"""Fase 3 da v2: ingenuo e modelos A, B e C nos emergentes.

Uso (na raiz do projeto):  .venv/Scripts/python src/v2/fase3.py
Grava reports/v2/fase3_*. Roda so o caso base e a lista fechada de robustezes (D42 a D44).
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib.util  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def _modulo(nome: str):
    spec = importlib.util.spec_from_file_location(nome + "_v2", Path(__file__).resolve().with_name(nome + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F, E = _modulo("features"), _modulo("evaluate")     # tiram src/v2 do sys.path: daqui em diante, nomes da v1
from fase3 import num, trocar_futuro  # noqa: E402
from features import _md  # noqa: E402

DATA = "2026-12-25"
REL = F.ROOT / "reports" / "v2"
NOMES = {"ingenuo": "Ingênuo", "A": "A. Transferido", "B": "B. Emergentes", "C": "C. Conjunto"}
METRICAS = {"auroc": "AUROC geral", "auroc_dentro": "AUROC dentro do ano", "brier": "Brier", "pr_auc": "PR-AUC"}
PARES = [("B", "A"), ("C", "A"), ("A", "ingenuo"), ("B", "ingenuo"), ("C", "ingenuo")]
TITULOS = {"base": "Caso base", "r_lim_como_crise": "Limítrofe como crise", "r_inflacao_25": "Inflação até 25%",
           "r_sem_siria": "Sem Síria", "r_mantem_zimbabue": "Mantém Zimbábue até 2005",
           "r_sem_quebras": "Sem quebras de série", "r_sem_nicaragua": "Sem quatro anos da Nicarágua",
           "r_sem_alta_renda": "Sem alta renda", "r_h3": "Horizonte h=3", "r_pos2": "Pós-crise de 2 anos",
           "r_winsor": "Winsorização 1%/99%", "r_bootstrap_pais": "Bootstrap por país"}
RECORTES = {"todas": "Completo", "sem_asia": "Sem episódio asiático", "sem_2007_08": "Sem 2007-2008 (diagnóstico)",
            "pre_2007": "Pré-2007 (diagnóstico)"}
ORIGENS_VAZAMENTO = (1988, 1990, 1996, 2002, 2007, 2013, 2019, 2023)


# ---------------------------------------------------------------- calculo

def horizonte(cen: str) -> int:
    return E.ROBUSTEZES.get(cen, {}).get("previsao", {}).get("h", 2)


def prever(tarefa: tuple) -> pd.DataFrame:
    em, av, kw = tarefa
    return E.expanding_forecasts(em, av, **kw)


def sinalizada(fc: pd.DataFrame) -> pd.Series:
    """Origens em que algum modelo nao convergiu ou teve separacao (D15)."""
    return ~fc[[f"conv_{m}" for m in "ABC"]].all(axis=1) | fc[[f"sep_{m}" for m in "ABC"]].any(axis=1)


def recortar(fc: pd.DataFrame, rec: str, h: int) -> pd.DataFrame:
    return {"todas": lambda: fc, "sem_asia": lambda: E.drop_asia(fc, h), "sem_2007_08": lambda: E.drop_gfc(fc, h),
            "pre_2007": lambda: E.pre_gfc(fc, h), "sem_sinalizadas": lambda: fc[~sinalizada(fc)]}[rec]()


def avaliar(tarefa: tuple) -> list[dict]:
    """Metricas, diferencas pareadas de Brier e IC percentis de uma especificacao."""
    fc, onsets, h, bloco, chave = tarefa
    cols = ["p_" + m for m in E.MODELOS]

    def stat(d):
        y, p, ano = d["y"].to_numpy(), d[cols].to_numpy(), d["copia_ano"].to_numpy()
        linhas = []
        for j in range(len(cols)):
            auroc, pr, brier = E.scores_rapido(y, p[:, j])
            linhas.append([auroc, E.within_year_auroc(y, p[:, j], ano), brier, pr])
        return np.array(linhas)

    ponto = stat(fc.assign(copia_ano=fc["year"]))
    for j, c in enumerate(cols):
        s = E.scores(fc["y"], fc[c])
        if np.abs(ponto[j, [0, 2, 3]] - [s["auroc"], s["brier"], s["pr_auc"]]).max() > 1e-12:
            raise RuntimeError(f"scores_rapido diverge do scikit-learn em {chave}")
    dados = fc[["iso", "year", "y"] + cols]
    rep, descartes = E.country_bootstrap(dados, stat) if bloco == "pais" else E.block_bootstrap(dados, stat, block=bloco)
    pares = E.pares_por_ano(fc["y"], fc["year"])
    base = {**chave, "bloco": bloco, "obs": len(fc), "y1": int(fc["y"].sum()),
            "crises": len(E.crises_avaliadas(fc, onsets, h)), "anos": fc["year"].nunique(),
            "anos_com_par": int((pares > 0).sum()), "pares": int(pares.sum()), "descartes": descartes}

    def linha(tipo, nome, metrica, v, r):
        q = np.percentile(r, [5, 95, 2.5, 97.5])
        return {**base, "tipo": tipo, "modelo": nome, "metrica": metrica, "valor": v, "ic90_inf": q[0],
                "ic90_sup": q[1], "ic95_inf": q[2], "ic95_sup": q[3]}

    saida = [linha("nivel", m, k, ponto[i, j], rep[:, i, j]) for i, m in enumerate(E.MODELOS)
             for j, k in enumerate(METRICAS)]
    i = {m: j for j, m in enumerate(E.MODELOS)}
    return saida + [linha("diferenca", f"{a} - {b}", "brier", ponto[i[a], 2] - ponto[i[b], 2],
                          rep[:, i[a], 2] - rep[:, i[b], 2]) for a, b in PARES]


def inicios(crises: pd.DataFrame, limitrofe: bool) -> dict:
    c = crises if limitrofe else crises[crises["limitrofe"] == 0]
    return {i: sorted(g) for i, g in c.groupby("iso")["year"]}


# ---------------------------------------------------------------- vazamento

def trocar_emergentes(dados: dict, corte: int, rng) -> dict:
    """Dados brutos dos emergentes e datas de crise posteriores a `corte` trocados por sorteio."""
    df = dados["emergentes"].astype({c: float for c in ("credito_pct", "deflator_pct", "pop")})
    fut = df["year"] > corte
    n = int(fut.sum())
    df.loc[fut, ["credito_pct", "deflator_pct", "pop"]] = np.column_stack(
        [rng.uniform(1, 200, n), rng.uniform(-10, 80, n), rng.uniform(5e5, 5e6, n)])
    novas = df.loc[fut, ["iso", "year"]][rng.random(n) < .1].assign(limitrofe=0)
    cr = dados["crises"]
    return {**dados, "emergentes": df, "crises": pd.concat([cr[cr["year"] <= corte], novas], ignore_index=True)}


def verificar_vazamento(dados: dict, ref: pd.DataFrame) -> pd.DataFrame:
    """Previsao de T com tudo o que e posterior a T trocado nos dois grupos. Controle: trocar tambem T-1 e T."""
    linhas = []
    fixas = ["p_" + m for m in E.MODELOS] + [c for c in ref if c.startswith(("coef_", "conv_", "sep_", "train_", "n_"))]
    for T in ORIGENS_VAZAMENTO:
        rng = np.random.default_rng(T)

        def refaz(corte):
            em = F.painel_emergentes(trocar_emergentes(dados, corte, rng))
            av = F.advanced_panel(trocar_futuro(dados["avancadas"], corte, rng))
            return E.expanding_forecasts(em, av, origins=[T]).set_index("iso")

        a, b, c = ref[ref["year"] == T].set_index("iso"), refaz(T), refaz(T - 2)
        faltam = a.index.difference(b.index)
        comum = a.index.intersection(b.index)
        dif = float((a.loc[comum, fixas].astype(float) - b.loc[comum, fixas].astype(float)).abs().max().max())
        muda = [m for m in "ABC" if abs(c[f"coef_{m}"].iloc[0] - a[f"coef_{m}"].iloc[0]) > 1e-6]
        linhas.append({"origem T": T, "observações previstas": len(a), "sumiram": len(faltam),
                       "entraram (limítrofe retirada)": len(b.index.difference(a.index)),
                       "maior mudança": f"{dif:.1e}", "controle: coeficientes que mudam": " ".join(muda) or "nenhum",
                       "ok": "sim" if dif == 0 and faltam.empty and muda else "NAO"})
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------- texto

def cel(r, sinal=False, nivel=90) -> str:
    c = 5 if r["metrica"] == "brier" else 3
    return f"{num(r['valor'], c, sinal)} [{num(r[f'ic{nivel}_inf'], c, sinal)}; {num(r[f'ic{nivel}_sup'], c, sinal)}]"


def ic(v: tuple, c: int, sinal=False) -> str:
    return f"[{num(v[0], c, sinal)}; {num(v[1], c, sinal)}]"


def um(res, cen, rec, modelo, metrica, bloco=None):
    r = res[(res["cenario"] == cen) & (res["recorte"] == rec) & (res["modelo"] == modelo) & (res["metrica"] == metrica)]
    if cen == "base":
        r = r[r["bloco"] == (bloco or E.BLOCO)]
    assert len(r) == 1, (cen, rec, modelo, metrica)
    return r.iloc[0]


def tabela_niveis(res, cen, rec) -> str:
    return _md(pd.DataFrame([{"modelo": NOMES[m], **{t: cel(um(res, cen, rec, m, k)) for k, t in METRICAS.items()}}
                             for m in E.MODELOS]))


def tabela_brier(res, cen, rec) -> str:
    linhas = []
    for a, b in PARES:
        r = um(res, cen, rec, f"{a} - {b}", "brier")
        linhas.append({"diferença de Brier": f"{a} − {'ingênuo' if b == 'ingenuo' else b}", "IC de 90%": cel(r, True),
                       "IC de 95%": ic((r["ic95_inf"], r["ic95_sup"]), 5, True)})
    return _md(pd.DataFrame(linhas))


def secao(res, cen, rec) -> list[str]:
    q = um(res, cen, rec, "A", "brier")
    return [f"{q['obs']} observações, {q['y1']} com y=1, {q['crises']} crises, {q['anos']} anos. AUROC dentro do ano: "
            f"{q['pares']} pares em {q['anos_com_par']} anos. Réplicas descartadas e sorteadas de novo: {q['descartes']}.",
            "", tabela_niveis(res, cen, rec), "", tabela_brier(res, cen, rec), ""]


def resumo(res, itens: list) -> str:
    """Uma linha por especificacao: (rotulo, cenario, recorte, bloco)."""
    linhas = []
    for rot, cen, rec, b in itens:
        f = dict(cen=cen, rec=rec, bloco=b)
        a = um(res, modelo="A", metrica="auroc_dentro", **f)
        linhas.append({"especificação": rot, "obs/y=1/crises": f"{a['obs']}/{a['y1']}/{a['crises']}",
                       "pares (anos)": f"{a['pares']} ({a['anos_com_par']})", "AUROC dentro do ano, A": cel(a),
                       "Brier A − ingênuo": cel(um(res, modelo="A - ingenuo", metrica="brier", **f), True),
                       "Brier B − A": cel(um(res, modelo="B - A", metrica="brier", **f), True),
                       "Brier C − A": cel(um(res, modelo="C - A", metrica="brier", **f), True),
                       "Brier C − ingênuo": cel(um(res, modelo="C - ingenuo", metrica="brier", **f), True),
                       "descartes": a["descartes"]})
    return _md(pd.DataFrame(linhas))


def criterios(c: dict) -> list[str]:
    sim = lambda b: "**atendido**" if b else "**não atendido**"  # noqa: E731
    m = c["melhor"]
    t = pd.DataFrame([
        {"critério (seção 7, só caso base)": "O sinal se transfere",
         "número": f"AUROC dentro do ano do modelo A: {num(c['auroc_dentro_A'])}; IC de 90% {ic(c['ic_transfere'], 3)}",
         "exigido": "IC inteiro acima de 0,5", "resultado": sim(c["transfere"])},
        {"critério (seção 7, só caso base)": "Treinar com emergentes ajuda",
         "número": f"Brier B − A: {num(c['dif_B_A'], 5, True)}; IC de 95% {ic(c['ic_B_A'], 5, True)}. "
                   f"C − A: {num(c['dif_C_A'], 5, True)}; IC de 95% {ic(c['ic_C_A'], 5, True)}",
         "exigido": "um dos dois IC inteiro abaixo de zero", "resultado": sim(c["emergentes_ajuda"])},
        {"critério (seção 7, só caso base)": "As probabilidades são úteis",
         "número": f"melhor modelo pela regra: {m}. Brier {m} − ingênuo: {num(c['dif_melhor_ingenuo'], 5, True)}; "
                   f"IC de 90% {ic(c['ic_melhor_ingenuo'], 5, True)}",
         "exigido": "IC inteiro abaixo de zero", "resultado": sim(c["probabilidades_uteis"])}])
    return ["## Resultado dos três critérios", "", _md(t), "",
            "**Ressalva sobre o primeiro critério (D44).** Em simulação com dados fictícios, o critério do AUROC dentro do ano "
            "passou em 10% a 12% dos casos sem sinal, acima dos 5% nominais. Ou seja, ele aprova por acaso mais do que deveria. "
            "O critério não mudou. O resultado foi informado pelo Luciano, e o código da simulação não está neste repositório. "
            "Na auditoria, outra simulação com dados fictícios, de desenho próprio, deu 9% a 12%.", "",
            "**O que os intervalos não cobrem.** Eles vêm de reamostrar as previsões, sem reestimar os modelos: não incluem a "
            "incerteza de estimação. O IC do terceiro critério também não desconta a escolha do melhor modelo.", "",
            "**AUROC de B e C não é evidência adicional.** Com uma só variável e coeficiente positivo, os três modelos ordenam "
            "os países de um mesmo ano da mesma forma (seção 5 da spec).", ""]


def figura(fc: pd.DataFrame) -> None:
    """Calibracao dos quatro modelos, no estilo da v1."""
    tabs = {m: E.calibration_table(fc["y"], fc["p_" + m]) for m in E.MODELOS}
    lim = 1.15 * max(max(t["p_mean"].max(), t["y_rate"].max()) for t in tabs.values())
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, eixos = plt.subplots(1, 4, figsize=(14, 4.6), sharex=True, sharey=True, facecolor="#fcfcfb")
    for ax, (m, t) in zip(eixos, tabs.items()):
        ax.set_facecolor("#fcfcfb")
        ax.plot([0, lim], [0, lim], color="#898781", lw=1, ls="--", zorder=1)
        ax.plot(t["p_mean"], t["y_rate"], color="#2a78d6", lw=2, zorder=2)
        ax.scatter(t["p_mean"], t["y_rate"], s=64, color="#2a78d6", edgecolor="#fcfcfb", linewidth=2, zorder=3)
        ax.set_title(NOMES[m], loc="left", color="#0b0b0b", fontsize=11, fontweight="bold")
        ax.set(xlim=(0, lim), ylim=(0, lim), aspect="equal")
        ax.grid(color="#e1e0d9", lw=.8)
        ax.tick_params(colors="#52514e", length=0)
        ax.spines[:].set_visible(False)
        for eixo in (ax.xaxis, ax.yaxis):
            eixo.set_major_locator(plt.MultipleLocator(.05))
            eixo.set_major_formatter(lambda v, _: f"{100 * v:.0f}%")
        ax.set_xlabel("Probabilidade prevista média", color="#52514e")
    eixos[0].set_ylabel("Frequência observada de y=1", color="#52514e")
    eixos[0].text(lim * .97, lim * .90, "calibração perfeita", color="#52514e", fontsize=8.5, ha="right", va="bottom",
                  rotation=45, rotation_mode="anchor")
    fig.suptitle(f"Calibração fora da amostra nos emergentes, {fc['year'].min()}-{fc['year'].max()} (caso base)", x=.01,
                 ha="left", fontsize=12.5, color="#0b0b0b")
    fig.text(.01, .015, f"{len(fc)} observações, {int(fc['y'].sum())} com y=1, em até 5 grupos por quantis da probabilidade "
             "prevista. Cada ponto é um grupo. Dados: Banco Mundial, Laeven e Valencia (2026), JST R6.",
             color="#52514e", fontsize=8.5)
    fig.tight_layout(rect=(0, .07, 1, .97))
    fig.savefig(REL / "fase3_calibracao.png", dpi=150, facecolor=fig.get_facecolor(), metadata={"Software": None})
    plt.close(fig)


def tabela_calibracao(fc) -> str:
    linhas = []
    for m in E.MODELOS:
        for i, r in enumerate(E.calibration_table(fc["y"], fc["p_" + m]).itertuples(), 1):
            linhas.append({"modelo": NOMES[m], "grupo": i, "n": r.n, "y=1": int(r.y1),
                           "previsto (faixa)": f"{num(r.p_min)} a {num(r.p_max)}", "previsto médio": num(r.p_mean),
                           "observado": num(r.y_rate)})
        linhas.append({"modelo": NOMES[m], "grupo": "total", "n": len(fc), "y=1": int(fc["y"].sum()),
                       "previsto (faixa)": f"{num(fc['p_' + m].min())} a {num(fc['p_' + m].max())}",
                       "previsto médio": num(fc["p_" + m].mean()), "observado": num(fc["y"].mean())})
    return _md(pd.DataFrame(linhas))


def tabela_alertas(fc, onsets) -> str:
    return _md(pd.DataFrame([{"modelo": NOMES[m], "corte": f"{100 * c:.0f}%",
                              **E.alert_table(fc, "p_" + m, c, onsets)} for m in E.MODELOS for c in (.10, .20)]))


def tabela_pares(fc) -> str:
    p = E.pares_por_ano(fc["y"], fc["year"])
    p = p[p > 0].sort_values(ascending=False, kind="stable")
    y1 = fc.groupby("year")["y"].agg(["sum", "size"])
    return _md(pd.DataFrame([{"t": a, "y=1": int(y1.at[a, "sum"]), "obs": y1.at[a, "size"], "pares": n,
                              "% dos pares": num(100 * n / p.sum(), 1),
                              "% acumulado": num(100 * p.loc[:a].sum() / p.sum(), 1)} for a, n in p.items()]))


def tabela_coeficientes(coef) -> str:
    linhas = []
    for (cen, m), g in coef.groupby(["cenario", "modelo"], sort=False):
        s = g.set_index("origem")["coef"]
        linhas.append({"cenário": TITULOS[cen], "modelo": m, **{f"T={a}": num(s[a], 2, True) for a in (1988, 1998, 2008, 2022)},
                       "mínimo": num(s.min(), 2, True), "máximo": num(s.max(), 2, True),
                       "origens com sinal negativo": f"{(s < 0).sum()} de {len(s)}",
                       "sem convergência": int((~g["convergiu"]).sum()), "com separação": int(g["separacao"].sum())})
    return _md(pd.DataFrame(linhas))


def log(res) -> str:
    linhas = []
    for cen, titulo in TITULOS.items():
        for m in E.MODELOS:
            a, b, d = (um(res, cen, "todas", m, k) for k in ("auroc", "brier", "auroc_dentro"))
            dentro = "0,500 por construção" if m == "ingenuo" else cel(d)
            outros = "; ".join(f"{nome} {num(um(res, cen, rec, m, 'auroc')['valor'])} / {cel(um(res, cen, rec, m, 'auroc_dentro'))} / "
                               f"{cel(um(res, cen, rec, m, 'brier'))}"
                               for rec, nome in [("sem_asia", "sem Ásia"), ("sem_2007_08", "sem 2007-08"), ("pre_2007", "pré-2007")])
            linhas.append({"Data": DATA, "Fase": "v2, 3", "Especificação": f"{NOMES[m]}; {titulo}",
                           "Amostra (obs. / crises)": f"{a['obs']} / {a['crises']}", "AUROC": cel(a), "Brier": cel(b),
                           "Observação": f"AUROC dentro do ano {dentro}. AUROC geral / dentro do ano / Brier: {outros}"})
    r = um(res, "base", "todas", "A", "brier")
    linhas.append({"Data": DATA, "Fase": "v2, 3", "Especificação": "Os quatro modelos; Caso base, completo e nos três recortes, com blocos de 3 e 10 anos",
                   "Amostra (obs. / crises)": f"{r['obs']} / {r['crises']}", "AUROC": "ver `reports/v2/fase3_resultados.md`",
                   "Brier": "idem", "Observação": "Sensibilidade (D43); não altera estimativas pontuais"})
    return _md(pd.DataFrame(linhas))


# Escrita a mao depois da execucao; dados fixados por hash e semente pela D18.
LEITURA = """## Leitura

- **O crédito das avançadas ajuda a ordenar os emergentes.** Num par de países do mesmo ano, um com crise à frente e outro sem, o
  modelo A dá risco maior ao primeiro em 72% dos casos. O IC fica acima de 0,5 no caso base, em todas as robustezes e em todos os
  recortes. O menor limite inferior é 0,565, no bootstrap por país só com origens até 2004. Todos esses testes usam quase as mesmas
  crises e não são confirmações independentes. A ressalva da D44 vale para todos.
- **As probabilidades do modelo A são ruins.** Ele prevê 8,0% em média, e a frequência observada é de 2,8%. No caso
  base, seu Brier é pior que o do ingênuo, com IC de 90% que exclui zero. Isso não se mantém sem quebras de série, sem alta renda
  nem no recorte pré-2007: ali o IC inclui zero.
- **O ganho de treinar com emergentes está no nível, não na ordem.** A e C têm o mesmo AUROC dentro do ano; C prevê 4,3% em média.
  Só com origens até 2004, os IC das diferenças B − A e C − A incluem zero. A comparação B − A é a mais frágil: seu IC de 95%
  inclui zero com blocos de 10 anos e em sete das onze robustezes. O de C − A exclui zero em todas, mas por pouco sem os países de alta renda.
- **Nenhum modelo mostrou probabilidade melhor que a frequência histórica no caso base.** O IC de C − ingênuo inclui zero. Isso é
  resultado inconclusivo, não prova de igualdade. Na avaliação completa, o IC de 90% fica abaixo de zero em duas robustezes (sem alta
  renda e winsorização). Nos recortes, isso ocorre em mais cinco combinações: sem alta renda, sem 2007-2008; e, no pré-2007, sem
  quebras, h=3, winsorização e caso base com blocos de 10 anos. Este último não serve de evidência: com 17 anos, os das pontas quase
  não são sorteados, e o intervalo nem contém a estimativa. Nada disso entra no critério.
- **O modelo B tem coeficiente negativo nas nove primeiras origens (1988 a 1996).** Nelas ele ordena ao contrário de A e C, e
  por isso seu AUROC dentro do ano difere. A e C têm coeficiente positivo em todas as origens.
- **Poucos episódios sustentam o resultado.** São 35 crises. Os anos t = 2006, 2007, 2013, 2014 e 2015 têm 49% dos pares do AUROC
  dentro do ano.
- **Alertas.** Com corte de 10%, o modelo A capta 17 das 35 crises, com 371 alertas falsos em 400. O modelo C, com probabilidades
  mais baixas, capta 5, com 60 falsos em 69.
""".splitlines() + [""]

LIMITACOES = """## Limitações

- As datas de crise vêm da JST no treino das avançadas e de Laeven e Valencia nos emergentes: os critérios diferem.
- As definições de crédito da JST e do Banco Mundial também diferem.
- Países com dados ruins ou ausentes tendem a ser os mais frágeis, o que enviesa a amostra.
- Os dados são revisados: é pseudo tempo real. A classe de renda é informação posterior nas observações anteriores a 1987
  e em três da Sérvia (1999, 2004 e 2005).
- Muitas crises em emergentes nascem de choques externos ou fiscais, que esta variável não mede.
- Os limites de 40% de inflação, 1 milhão de habitantes e 30 crises são escolhas de desenho.
- As datas da JST acabam em t = 2018: o treino das avançadas para de crescer em T = 2020.
""".splitlines()


def relatorio(res, prev, coef, crit, vaz, onsets, brasil) -> str:
    base, robustos = prev["base"], list(TITULOS)[1:]
    t = ["# Fase 3 da v2: modelos e validação nos emergentes", "",
         "Gerado por `python src/v2/fase3.py`. Desenho fixado antes de rodar qualquer modelo (D42 a D44).", ""]
    t += criterios(crit) + LEITURA
    t += ["## Como ler", "",
          "- **Origens:** T = 1988 a 2023, uma por ano. Em cada uma, tudo é reajustado com `t <= T-2` e a previsão é feita para os "
          "emergentes de `t = T`.",
          "- **Modelos:** ingênuo = frequência de crises nos emergentes do treino; A = logit só com avançadas; B = só com emergentes; "
          "C = os dois, com inclinação comum e intercepto próprio. Única variável: `d2_credito`.",
          f"- **Colchetes:** IC de 90% por bootstrap de blocos móveis de {E.BLOCO} anos ({E.REPLICAS} réplicas, semente {E.SEMENTE}).",
          "- **AUROC e PR-AUC:** maior é melhor. **Brier:** menor é melhor; diferença negativa favorece o primeiro modelo.",
          "- **AUROC dentro do ano:** só compara países do mesmo ano. Para o ingênuo vale 0,5 por construção.", "",
          "Dados: Banco Mundial (WDI), Laeven e Valencia (2026) e JST R6 (CC BY-NC-SA 4.0), com os hashes da Fase 1.", "",
          "## 1. Caso base", ""] + secao(res, "base", "todas")
    t += ["### Em que anos estão os pares do AUROC dentro do ano", "", tabela_pares(base), ""]
    t += ["## 2. Recortes do caso base", ""]
    for rec in list(RECORTES)[1:]:
        t += [f"### {RECORTES[rec]}", ""] + secao(res, "base", rec)
    t += ["## 3. Tamanho do bloco (caso base)", "", "Só os intervalos mudam. O critério usa 5 anos.", "",
          resumo(res, [(f"{RECORTES[r]}, bloco de {b}", "base", r, b) for r in RECORTES for b in (3, 5, 10)]), ""]
    t += ["## 4. Robustezes", "", "Lista fechada. Não entram no critério de sucesso. IC de 90% em todas as colunas.", "",
          resumo(res, [(TITULOS[c], c, "todas", None) for c in TITULOS]), "",
          "Nos recortes:", "",
          resumo(res, [(f"{TITULOS[c]}; {RECORTES[r]}", c, r, None) for c in robustos for r in list(RECORTES)[1:]]), "",
          "Métricas de todos os modelos em cada robustez:", ""]
    for c in robustos:
        t += [f"### {TITULOS[c]}", ""] + secao(res, c, "todas")
    t += ["## 5. Calibração (caso base)", "", "Até cinco grupos por quantis da probabilidade prevista; empates ficam juntos.", "",
          "![Calibração](fase3_calibracao.png)", "", tabela_calibracao(base), ""]
    t += ["## 6. Alertas (caso base)", "", "Alerta: probabilidade prevista maior ou igual ao corte. Acerto: alerta com y=1. Crise "
          "captada: ao menos um alerta em um dos dois anos anteriores.", "", tabela_alertas(base, onsets), ""]
    t += ["## 7. Coeficientes, convergência e separação", "", "Coeficiente de `d2_credito`, por unidade da variável (1 = 100 p.p. do "
          "PIB). Associação preditiva, não causal. Todas as origens em `fase3_coeficientes.csv`.", "", tabela_coeficientes(coef), ""]
    marcadas = res[res["recorte"] == "sem_sinalizadas"]["cenario"].unique()
    if len(marcadas) == 0:
        t += ["Nenhuma origem sem convergência ou com separação: não há métricas a repetir (D15).", ""]
    for c in marcadas:
        t += [f"### {TITULOS[c]}, sem as origens sinalizadas (D15)", ""] + secao(res, c, "sem_sinalizadas")
    t += ["## 8. Brasil", "", brasil, ""] + LIMITACOES
    t += ["", "## Verificações", "", "Vazamento, na base real e nos dois grupos: em cada origem, todos os dados e crises posteriores a T "
          "foram trocados por sorteio e tudo foi refeito, do painel à previsão. Previsões, coeficientes e contagens do treino têm de "
          "ficar idênticos. No controle, trocam-se também T-1 e T, e algum coeficiente precisa mudar.", "", _md(vaz), "",
          "Podem entrar países em T porque a troca apaga crises limítrofes de T+1 e T+2, que os tiravam da amostra. No controle, "
          "o modelo A não muda em 1996 e 2013 porque nenhuma crise sorteada atingiu países avançados do fim do treino, nem em 2023, porque "
          "esse treino acaba em 2018.", "",
          "AUROC, Brier e PR-AUC conferidos com o scikit-learn em cada especificação. O teste cobre o código, não revisões da fonte.", ""]
    return "\n".join(t)


# ---------------------------------------------------------------- execucao

def main() -> None:
    dados = F.carregar_dados()
    tarefas, onsets, paineis = {}, {}, {}
    for cen in TITULOS:
        cfg = E.ROBUSTEZES.get(cen, {})
        onsets[cen] = inicios(dados["crises"], cfg.get("emergentes", {}).get("borderline_as_crisis", False))
        paineis[cen] = F.painel_emergentes(dados, cfg.get("excl"), **cfg.get("emergentes", {}))
        tarefas[cen] = (paineis[cen], F.painel_avancadas(dados, **cfg.get("avancadas", {})), cfg.get("previsao", {}))
    del tarefas["r_bootstrap_pais"]                   # mesmas previsoes do caso base

    with ProcessPoolExecutor(min(12, os.cpu_count() or 1)) as ex:
        prev = dict(zip(tarefas, ex.map(prever, tarefas.values())))
        prev["r_bootstrap_pais"] = prev["base"]
        esp, f_crit = [], ex.submit(E_criterios, prev["base"])
        for cen in TITULOS:
            h, fc = horizonte(cen), prev[cen]
            for rec in list(RECORTES) + (["sem_sinalizadas"] if sinalizada(fc).any() else []):
                blocos = [E.BLOCO, 3, 10] if cen == "base" else ["pais"] if cen == "r_bootstrap_pais" else [E.BLOCO]
                esp += [(recortar(fc, rec, h), onsets[cen], h, b, {"cenario": cen, "recorte": rec}) for b in blocos]
        futuros = ex.map(avaliar, esp)
        vaz = verificar_vazamento(dados, prev["base"])
        res = pd.DataFrame([x for r in futuros for x in r])
        crit = f_crit.result()

    coefs = []
    for cen, fc in prev.items():
        if cen == "r_bootstrap_pais":
            continue
        fc.to_csv(REL / f"fase3_previsoes_{cen}.csv", index=False, float_format="%.10g", lineterminator="\n")
        for T, q in fc.groupby("year").first().iterrows():
            coefs += [{"cenario": cen, "origem": T, "modelo": m, "coef": q[f"coef_{m}"],
                       "sinal": "+" if q[f"coef_{m}"] > 0 else "-", "convergiu": bool(q[f"conv_{m}"]),
                       "separacao": bool(q[f"sep_{m}"])} for m in "ABC"]
    coef = pd.DataFrame(coefs)
    coef.to_csv(REL / "fase3_coeficientes.csv", index=False, float_format="%.10g", lineterminator="\n")
    res.to_csv(REL / "fase3_resultados.csv", index=False, float_format="%.10g", lineterminator="\n")
    figura(prev["base"])

    erros = []
    r = um(res, "base", "todas", "A", "auroc_dentro")
    d = um(res, "base", "todas", "B - A", "brier")
    if (r["ic90_inf"], r["ic90_sup"], d["ic95_inf"], d["ic95_sup"]) != (*crit["ic_transfere"], *crit["ic_B_A"]):
        erros.append("criterios e tabela usam replicas diferentes")
    bra = {c: [a for i, a in E.crises_avaliadas(p, {"BRA": onsets[c].get("BRA", [])}, horizonte(c))] for c, p in paineis.items()}
    n_bra = int((prev["base"]["iso"] == "BRA").sum())
    com = [TITULOS[c] for c, v in bra.items() if v]
    if bra["base"]:
        erros.append("ha crise brasileira avaliavel no caso base")
    brasil = (f"Nenhuma crise brasileira é avaliável no caso base (conferido no painel). O país tem {n_bra} observações na avaliação, "
              "todas com y=0: elas só mostram se o modelo dá alarme falso, não se ele acerta. "
              + (f"Há crise brasileira avaliável em: {', '.join(com)}." if com else "O mesmo vale em todas as robustezes."))
    if "NAO" in list(vaz["ok"]):
        erros.append("vazamento")
    altos = res[res["metrica"].isin(["auroc", "auroc_dentro"]) & (res["valor"] > .9)]
    if len(altos):
        erros.append(f"AUROC acima de 0,90 em {altos[['cenario', 'recorte', 'modelo']].drop_duplicates().values.tolist()}")

    texto = relatorio(res, prev, coef, crit, vaz, onsets["base"], brasil)
    (REL / "fase3_resultados.md").write_text(texto, encoding="utf-8", newline="\n")
    (REL / "fase3_log.md").write_text(
        "# Especificações rodadas na Fase 3 da v2\n\nGerado por `python src/v2/fase3.py`, no formato da seção "
        "\"Especificações testadas\" de `DECISIONS.md`. IC de 90%.\n\n" + log(res) + "\n", encoding="utf-8", newline="\n")
    for k, v in crit.items():
        print(k, v)
    print(_md(vaz))
    if erros:
        sys.exit("ERRO: " + "; ".join(erros))


def E_criterios(fc: pd.DataFrame) -> dict:
    return E.success_criteria(fc)


if __name__ == "__main__":
    main()
