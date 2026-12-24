"""Fase 3: ingenuo e logits. Chamado por `python src/evaluate.py`; grava reports/fase3_*.

As especificacoes sao a lista fechada de D14 a D21. Tudo que e rodado aparece no relatorio.
"""

from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

import load  # noqa: E402
from evaluate import (BLOCO, ORIGENS, REPLICAS, SEMENTE, block_bootstrap, calibration_table, common_sample,  # noqa: E402
                      drop_gfc, expanding_forecasts, pre_gfc, scores, scores_rapido, training_window)
from features import EXTRA, MAIN, RELATORIOS, _md, build_panel, realign_fin  # noqa: E402
from models import fit_logit, logit_model, naive_model  # noqa: E402

DATA = "2026-12-24"
METRICAS = ["auroc", "pr_auc", "brier"]
ROTULO = {"auroc": "AUROC", "pr_auc": "PR-AUC", "brier": "Brier"}
NOMES = {"ingenuo": "Ingênuo", "credito": "Logit de crédito", "principal": "Logit principal",
         "ampliado": "Logit ampliado", "rf": "Random Forest"}
VARS = {"credito": ["d2_credito"], "principal": MAIN, "ampliado": MAIN + EXTRA}
PARES = [("principal", "ingenuo"), ("credito", "ingenuo"), ("principal", "credito"),
         ("ampliado", "ingenuo"), ("ampliado", "principal"),
         ("rf", "principal"), ("rf", "ingenuo"), ("rf", "credito")]
CENARIOS = [("base", 2, 4, "Caso base (h=2, pós-crise 4)"), ("h3", 3, 4, "Horizonte h=3"),
            ("pos2", 2, 2, "Exclusão pós-crise de 2 anos"), ("fin", 2, 4, "Finlândia realinhada"),
            ("winsor", 2, 4, "Winsorização 1%/99%")]
AMOSTRAS = {"principal": "main", "ampliada": "extended"}
RECORTES = {"todas": "Todas as origens", "sem_2007_08": "Sem 2007-2008", "pre_2007": "Origens pré-crise de 2007"}


def modelos(amostra: str, winsor: bool = False) -> dict:
    nomes = ["credito", "principal"] + (["ampliado"] if amostra == "ampliada" else [])
    return {"ingenuo": naive_model, **{n: logit_model(VARS[n], winsor=winsor) for n in nomes}}


def recortar(fc: pd.DataFrame, recorte: str, h: int) -> pd.DataFrame:
    if recorte == "sem_2007_08":
        return drop_gfc(fc, h)
    if recorte == "pre_2007":
        return pre_gfc(fc, h)
    if recorte == "sem_sinalizadas":
        return fc[~sinalizada(fc)]
    return fc


def sinalizada(fc: pd.DataFrame) -> pd.Series:
    """Linhas de origens em que algum modelo nao convergiu ou teve separacao."""
    s = pd.Series(False, index=fc.index)
    for c in fc.columns:
        if c.startswith("conv_"):
            s |= fc[c].eq(False)
        elif c.startswith("sep_"):
            s |= fc[c].eq(True)
    return s


def n_crises(fc: pd.DataFrame, onsets: dict, h: int) -> int:
    tem = set(zip(fc["iso"], fc["year"]))
    return sum(any((i, c - k) in tem for k in range(1, h + 1)) for i, cs in onsets.items() for c in cs)


def avaliar(fc: pd.DataFrame, onsets: dict, h: int, bloco: int, chave: dict) -> list[dict]:
    """Metricas pontuais, diferencas pareadas e IC percentil de 90%."""
    nomes = [n for n in NOMES if "p_" + n in fc]
    ponto = np.array([list(scores(fc["y"], fc["p_" + n]).values()) for n in nomes])
    rapido = np.array([scores_rapido(fc["y"].to_numpy(), fc["p_" + n].to_numpy()) for n in nomes])
    if np.abs(ponto - rapido).max() > 1e-12:
        sys.exit(f"ERRO: scores_rapido diverge do scikit-learn em {chave}")

    colunas = ["p_" + n for n in nomes]

    def stat(d):
        y, p = d["y"].to_numpy(), d[colunas].to_numpy()
        return np.concatenate([scores_rapido(y, p[:, j]) for j in range(len(nomes))])

    rep, descartes = block_bootstrap(fc[["iso", "year", "y"] + colunas], stat, block=bloco)
    rep = rep.reshape(len(rep), len(nomes), 3)
    base = {**chave, "bloco": bloco, "obs": len(fc), "y1": int(fc["y"].sum()),
            "crises": n_crises(fc, onsets, h), "anos": fc["year"].nunique(), "descartes": descartes}
    itens = [("nivel", n, ponto[i], rep[:, i]) for i, n in enumerate(nomes)]
    itens += [("diferenca", f"{a} - {b}", ponto[nomes.index(a)] - ponto[nomes.index(b)],
               rep[:, nomes.index(a)] - rep[:, nomes.index(b)]) for a, b in PARES if a in nomes and b in nomes]
    saida = []
    for tipo, nome, v, r in itens:
        lo, hi = np.percentile(r, [5, 95], axis=0)
        saida += [{**base, "tipo": tipo, "modelo": nome, "metrica": m, "valor": v[k], "ic90_inf": lo[k],
                   "ic90_sup": hi[k]} for k, m in enumerate(METRICAS)]
    return saida


# ---------------------------------------------------------------- verificacoes

DADOS = ["crisisJST", "tloans", "gdp", "stir", "ltrate", "hpnom", "cpi", "ca"]


def trocar_futuro(df: pd.DataFrame, corte: int, rng) -> pd.DataFrame:
    """Copia de `df` com todos os dados brutos posteriores a `corte` trocados por numeros aleatorios."""
    o = df[["iso", "year"] + DADOS].astype({c: float for c in DADOS})
    f = o["year"] > corte
    for c in DADOS[1:]:
        o.loc[f, c] = rng.uniform(1, 100, int(f.sum()))
    o.loc[f, "crisisJST"] = (rng.random(int(f.sum())) < .1).astype(float)
    return o


def verificar_vazamento(df: pd.DataFrame) -> pd.DataFrame:
    """Embaralha todos os dados brutos posteriores a cada T e refaz painel, treino e previsao de T.
    Controle: a mesma troca a partir de T-1 (inclusive) deve mudar a previsao de T."""
    rng = np.random.default_rng(0)
    linhas = []
    for amostra, conj in AMOSTRAS.items():
        ref = expanding_forecasts(build_panel(df, features=conj), modelos(amostra))
        cols = ["p_" + n for n in modelos(amostra)]
        maior, controle, chaves_ok = 0.0, 0, True
        for T in ORIGENS:
            a = ref[ref["year"] == T].set_index("iso")[cols]
            b = expanding_forecasts(build_panel(trocar_futuro(df, T, rng), features=conj), modelos(amostra),
                                    origins=[T]).set_index("iso")[cols]
            chaves_ok &= a.index.equals(b.index)
            maior = max(maior, float((a - b).abs().max().max()))
            p = build_panel(trocar_futuro(df, T - 2, rng), features=conj)
            if (p["year"] == T).any():
                c = expanding_forecasts(p, modelos(amostra), origins=[T]).set_index("iso")[cols]
                controle += float((a - c).abs().max().max()) > 1e-6
            else:
                controle += 1
        linhas.append({"amostra": amostra, "origens": len(ORIGENS), "mesmas observações em T": "sim" if chaves_ok else "NAO",
                       "mudança máxima na previsão de T": f"{maior:.1e}",
                       "origens que mudam se T-1 e T também são trocados (controle)": controle,
                       "ok": "sim" if chaves_ok and maior < 1e-8 else "NAO"})
    return pd.DataFrame(linhas)


def verificar_scipy(paineis: dict) -> pd.DataFrame:
    """Coeficientes contra Newton (trust-exact) da scipy, a partir de zero."""
    linhas = []
    for amostra in AMOSTRAS:
        for T in (1970, 1990, 2018):
            treino = training_window(paineis["base", amostra][0], T)
            for nome in list(modelos(amostra))[1:]:
                f = fit_logit(treino, VARS[nome])
                x = treino[VARS[nome]].to_numpy(dtype=float)
                X = np.column_stack([np.ones(len(x)), (x - x.mean(axis=0)) / x.std(axis=0)])
                y = treino["y"].to_numpy()

                def p(b):
                    return 1 / (1 + np.exp(-X @ b))

                r = minimize(lambda b: np.logaddexp(0, X @ b).sum() - y @ (X @ b), np.zeros(X.shape[1]),
                             jac=lambda b: X.T @ (p(b) - y),
                             hess=lambda b: (X * (p(b) * (1 - p(b)))[:, None]).T @ X,
                             method="trust-exact", options={"gtol": 1e-9})
                dif = np.abs(r.x - np.r_[f.intercept_, f.coef_]).max()
                linhas.append({"amostra": amostra, "origem": T, "modelo": nome, "diferença máxima": f"{dif:.1e}",
                               "ok": "sim" if dif < 1e-4 else "NAO"})
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------- texto e figura

def num(v: float, casas: int = 3, sinal: bool = False) -> str:
    return f"{v:{'+' if sinal else ''}.{casas}f}".replace(".", ",")


def casas(m: str) -> int:
    return 5 if m == "brier" else 3


def cel(r, sinal: bool = False) -> str:
    c = casas(r["metrica"])
    return f"{num(r['valor'], c, sinal)} [{num(r['ic90_inf'], c, sinal)}; {num(r['ic90_sup'], c, sinal)}]"


def sel(res: pd.DataFrame, bloco: int = BLOCO, **f) -> pd.DataFrame:
    m = res["bloco"] == bloco
    for k, v in f.items():
        m &= res[k] == v
    return res[m]


def um(res, metrica, modelo, **f):
    r = sel(res, metrica=metrica, modelo=modelo, **f)
    assert len(r) == 1, (metrica, modelo, f)
    return r.iloc[0]


def tabela(r: pd.DataFrame, tipo: str) -> str:
    r = r[r["tipo"] == tipo]
    linhas = []
    for nome in r["modelo"].unique():
        q = r[r["modelo"] == nome].set_index("metrica")
        rot = " - ".join(NOMES[x] for x in nome.split(" - "))
        linha = {"modelo" if tipo == "nivel" else "diferença": rot}
        linha |= {ROTULO[m]: cel({**q.loc[m], "metrica": m}, tipo == "diferenca") for m in METRICAS}
        linhas.append(linha)
    return _md(pd.DataFrame(linhas))


def leitura(r: pd.DataFrame) -> str:
    """Frases sobre os IC, geradas dos numeros."""
    frases = []
    for nome in r[r["tipo"] == "nivel"]["modelo"].unique():
        q = r[(r["modelo"] == nome) & (r["metrica"] == "auroc")].iloc[0]
        onde = ("fica acima de 0,5" if q["ic90_inf"] > .5 else
                "fica abaixo de 0,5" if q["ic90_sup"] < .5 else "inclui 0,5")
        frases.append(f"{NOMES[nome]}: o IC do AUROC {onde}.")
    for nome in r[r["tipo"] == "diferenca"]["modelo"].unique():
        q = r[r["modelo"] == nome].set_index("metrica")
        partes = []
        for m in METRICAS:
            lo, hi = q.loc[m, "ic90_inf"], q.loc[m, "ic90_sup"]
            melhor = lo > 0 if m != "brier" else hi < 0
            pior = hi < 0 if m != "brier" else lo > 0
            partes.append(f"{ROTULO[m]} {'melhor, IC exclui zero' if melhor else 'pior, IC exclui zero' if pior else 'IC inclui zero'}")
        frases.append(" - ".join(NOMES[x] for x in nome.split(" - ")) + ": " + "; ".join(partes) + ".")
    return "\n".join("- " + f for f in frases)


def bloco_resultado(r: pd.DataFrame) -> list[str]:
    q = r.iloc[0]
    return [f"Avaliação: {q['obs']} observações, {q['y1']} com y=1, {q['crises']} crises, {q['anos']} anos. "
            f"Réplicas descartadas e sorteadas de novo: {q['descartes']}.", "",
            tabela(r, "nivel"), "", tabela(r, "diferenca"), "", leitura(r), ""]


def figura(fc: pd.DataFrame, nomes: tuple = ("ingenuo", "credito", "principal"),
           arquivo: str = "fase3_calibracao.png") -> None:
    tabs = [calibration_table(fc["y"], fc["p_" + n]) for n in nomes]
    lim = 1.15 * max(max(t["p_mean"].max(), t["y_rate"].max()) for t in tabs)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, eixos = plt.subplots(1, len(nomes), figsize=(11 * len(nomes) / 3, 4.7), sharex=True, sharey=True, facecolor="#fcfcfb")
    for ax, n, t in zip(eixos, nomes, tabs):
        ax.set_facecolor("#fcfcfb")
        ax.plot([0, lim], [0, lim], color="#898781", lw=1, ls="--", zorder=1)
        ax.plot(t["p_mean"], t["y_rate"], color="#2a78d6", lw=2, zorder=2)
        ax.scatter(t["p_mean"], t["y_rate"], s=64, color="#2a78d6", edgecolor="#fcfcfb", linewidth=2, zorder=3)
        ax.set_title(NOMES[n], loc="left", color="#0b0b0b", fontsize=11, fontweight="bold")
        ax.set_xlim(0, lim)
        ax.set_ylim(0, lim)
        ax.set_aspect("equal")
        ax.grid(color="#e1e0d9", lw=.8)
        ax.tick_params(colors="#52514e", length=0)
        for lado in ax.spines.values():
            lado.set_visible(False)
        ax.xaxis.set_major_formatter(lambda v, _: f"{100 * v:.0f}%")
        ax.yaxis.set_major_formatter(lambda v, _: f"{100 * v:.0f}%")
        ax.set_xlabel("Probabilidade prevista média", color="#52514e")
    eixos[0].set_ylabel("Frequência observada de y=1", color="#52514e")
    eixos[0].text(lim * .97, lim * .90, "calibração perfeita", color="#52514e", fontsize=8.5, ha="right",
                  va="bottom", rotation=45, rotation_mode="anchor")
    fig.suptitle("Calibração fora da amostra, 1970-2018 (caso base, amostra principal)", x=.01, ha="left",
                 fontsize=12.5, color="#0b0b0b")
    fig.text(.01, .015, f"{len(fc)} observações, {int(fc['y'].sum())} com y=1, em 5 grupos por quantis da probabilidade "
             "prevista. Cada ponto é um grupo. Dados: JST R6.", color="#52514e", fontsize=8.5)
    fig.tight_layout(rect=(0, .07, 1, .97))
    fig.savefig(RELATORIOS / arquivo, dpi=150, facecolor=fig.get_facecolor(),
                metadata={"Software": None})
    plt.close(fig)


# Escrita a mao depois da execucao; a base e fixada por hash (D1) e a semente, pela D18.
LEITURA = """## Leitura

- **Peso de 2007-2008.** As origens de 2005 a 2007 têm 26 dos 47 casos y=1 e 13 das 24 crises avaliadas. Sem elas restam
  21 casos e 11 crises, e o resultado é inconclusivo. O AUROC pontual do principal fica parecido, mas o IC depende do bloco:
  inclui 0,5 com blocos de 5 anos [0,465; 0,844] e de 10 [0,482; 0,817] e exclui com blocos de 3 [0,505; 0,846]. Com h=3 e
  blocos de 5 também exclui [0,521; 0,826]. Só com origens até 2004, o IC do caso base inclui 0,5 nos três blocos.
- **Brier.** A melhora do principal sobre o ingênuo no caso base tem IC que inclui zero por pouco, e muda de lado conforme o
  bloco: com 10 anos, exclui zero. O critério da SPEC pede só a comparação pontual do Brier.
- **O ingênuo não vale 0,5 no AUROC.** Sua previsão é igual para todos os países do ano e muda entre origens. Ela tem
  mínimo em 2006 (0,0666), perto de onde os casos se concentram, sobe até 2009 (0,0811) e volta a cair até 2018 (0,0766),
  num período sem casos y=1 na avaliação; por isso ordena os anos ao contrário. As
  diferenças de AUROC contra o ingênuo ficam infladas por isso. A comparação com 0,5 é a mais exigente das duas.
- **Principal contra crédito.** Nenhum IC da diferença exclui zero no caso base: não há evidência de que as outras três
  variáveis melhorem a previsão.
- **Conjunto ampliado.** Não há ganho pontual sobre o principal em nenhuma métrica no caso base com todas as origens; na
  PR-AUC ele é pior, com IC que exclui zero.
- **Coeficiente instável.** O de `d2_credito_outros` no principal vai de -0,06 na origem de 2007 a +0,41 na de 2008 e +0,59 na
  de 2009, quando os casos anteriores a 2007-2008 entram no treino. Até 2007 ele era pequeno e negativo.
- O AUROC reúne todas as origens e mistura duas tarefas: distinguir países num mesmo ano e distinguir anos.
""".splitlines() + [""]


# ---------------------------------------------------------------- execucao

def main() -> None:
    df = load.carregar_bruto()
    onsets = load.inicios(df)
    fin, ex_fin = realign_fin(df)

    paineis, previsoes, coefs, linhas = {}, {}, [], []
    for cen, h, post, _ in CENARIOS:
        for amostra, conj in AMOSTRAS.items():
            p = build_panel(fin if cen == "fin" else df, h, post, conj, ex_fin if cen == "fin" else None)
            c = []
            fc = expanding_forecasts(p, modelos(amostra, cen == "winsor"), h=h, onsets=onsets, coefs=c)
            paineis[cen, amostra], previsoes[cen, amostra] = (p, h), fc
            coefs += [{"cenario": cen, "amostra": amostra, **x} for x in c]
            fc.to_csv(RELATORIOS / f"fase3_previsoes_{cen}_{amostra}.csv", index=False, float_format="%.10g",
                      lineterminator="\n")
            recortes = list(RECORTES) + (["sem_sinalizadas"] if sinalizada(fc).any() else [])
            for rec in recortes:
                for b in ([BLOCO, 3, 10] if cen == "base" else [BLOCO]):
                    linhas += avaliar(recortar(fc, rec, h), onsets, h, b,
                                      {"cenario": cen, "amostra": amostra, "recorte": rec})
    # A amostra ampliada e a principal restrita as chaves comuns (D17).
    a, b = paineis["base", "principal"][0], paineis["base", "ampliada"][0]
    comum = common_sample(a, b).reset_index(drop=True)
    if not comum.equals(b[comum.columns]):
        sys.exit("ERRO: amostra ampliada difere da amostra comum")

    res, coef = pd.DataFrame(linhas), pd.DataFrame(coefs)
    res.to_csv(RELATORIOS / "fase3_resultados.csv", index=False, float_format="%.10g", lineterminator="\n")
    coef.to_csv(RELATORIOS / "fase3_coeficientes.csv", index=False, float_format="%.10g", lineterminator="\n")
    figura(previsoes["base", "principal"])
    vaz, sci = verificar_vazamento(df), verificar_scipy(paineis)
    texto = relatorio(res, coef, paineis, previsoes, vaz, sci)
    (RELATORIOS / "fase3_resultados.md").write_text(texto, encoding="utf-8", newline="\n")
    print(texto)
    if "NAO" in [*vaz["ok"], *sci["ok"]]:
        sys.exit("ERRO: alguma verificacao falhou; ver reports/fase3_resultados.md")
    if (res[res["metrica"] == "auroc"]["valor"] > .9).any():
        sys.exit("ALERTA: AUROC acima de 0,90; procurar vazamento antes de usar")


def relatorio(res, coef, paineis, previsoes, vaz, sci) -> str:
    base = dict(cenario="base", amostra="principal")
    t = ["# Fase 3: ingênuo e logits", "",
         "Gerado por `python src/evaluate.py`. Especificações fixadas em D14 a D21 antes de rodar qualquer modelo.", "",
         f"Origens anuais de 1970 a 2018; treino com t <= T-h, tudo reajustado a cada origem "
         "(com h=3, a última origem é 2017, porque o rótulo de 2018 não é observado). Entre colchetes, IC de 90% "
         f"por bootstrap de blocos móveis de {BLOCO} anos ({REPLICAS} réplicas, semente {SEMENTE}, percentil), sem reestimar "
         "os modelos: ele não inclui a incerteza de estimação. AUROC e PR-AUC: maior é melhor. Brier: menor é melhor. "
         "Diferenças pareadas; no Brier, valor negativo favorece o primeiro modelo.", "",
         "Dados: Jordà, Schularick e Taylor (2017), JST Macrohistory Database R6, CC BY-NC-SA 4.0.", ""]
    t += criterio(res)
    t += LEITURA
    t += ["## 1. Caso base, amostra principal", ""] + bloco_resultado(sel(res, **base, recorte="todas"))
    t += ["## 2. Sem 2007-2008 e origens pré-crise (D19)", "", "### Sem 2007-2008 (retira t = 2005 a 2007)", ""]
    t += bloco_resultado(sel(res, **base, recorte="sem_2007_08"))
    t += ["### Só origens até 2004", ""] + bloco_resultado(sel(res, **base, recorte="pre_2007"))
    t += ["## 3. Amostra ampliada (D17)", "", "Os quatro modelos treinados e avaliados nas mesmas observações.", ""]
    for rec, nome in RECORTES.items():
        t += [f"### {nome}", ""] + bloco_resultado(sel(res, cenario="base", amostra="ampliada", recorte=rec))
    t += ["## 4. Robustezes (D21)", "", "Não entram no critério de sucesso. Réplicas e blocos como no caso base.", ""]
    for cen, h, _, titulo in CENARIOS[1:]:
        for amostra in AMOSTRAS:
            t += [f"### {titulo}, amostra {amostra}", ""]
            t += bloco_resultado(sel(res, cenario=cen, amostra=amostra, recorte="todas"))
    t += ["### Robustezes sem 2007-2008 e pré-crise", "", resumo_recortes(res), ""]
    t += ["## 5. Sensibilidade ao tamanho do bloco", "", "Caso base. Os valores pontuais não mudam; só os intervalos.", "",
          blocos(res), ""]
    t += calibracao(previsoes) + sinalizadas(res, previsoes)
    t += ["## 8. Coeficientes padronizados (caso base)", "", "Efeito de um desvio-padrão do treino sobre o log da razão de "
          "chances. Associação preditiva, não causal. Todos os anos em `fase3_coeficientes.csv`.", "", coeficientes(coef), ""]
    t += ["## 9. Verificações", "", "Vazamento: todos os dados brutos posteriores a T são trocados por números aleatórios "
          "(inclusive as crises), e painel, treino e previsão de T são refeitos.", "", _md(vaz), "",
          "Coeficientes conferidos com um otimizador independente (scipy, trust-exact):", "", _md(sci), "",
          f"Maior AUROC em qualquer especificação ou recorte: {num(res[res['metrica'] == 'auroc'].query('tipo == \"nivel\"')['valor'].max())}.", ""]
    t += ["## 10. Todas as especificações rodadas (para o log de DECISIONS.md)", "",
          "Obs. / crises da avaliação. Nada foi rodado além desta lista; o caso base também foi avaliado com blocos de 3 e "
          "de 10 anos.", "", log(res), ""]
    return "\n".join(t)


def criterio(res) -> list[str]:
    b = dict(cenario="base", amostra="principal")
    f = dict(**b, recorte="todas")
    bp, bi = um(res, "brier", "principal", **f), um(res, "brier", "ingenuo", **f)
    ap, ai = um(res, "auroc", "principal", **f), um(res, "auroc", "ingenuo", **f)
    c1, c2 = bp["valor"] < bi["valor"], ap["ic90_inf"] > .5
    d = um(res, "brier", "principal - ingenuo", **f)
    cruza = d["ic90_inf"] <= 0 <= d["ic90_sup"]
    s = dict(**b, recorte="sem_2007_08")
    ds, aps = um(res, "brier", "principal - ingenuo", **s), um(res, "auroc", "principal", **s)
    sn = {True: "**sim**", False: "**não**"}
    return ["## Critério \"há sinal\" (SPEC, seção 7)", "", "Aplicado literalmente ao caso base, amostra principal, blocos de 5 anos.", "",
            f"1. Brier do logit principal ({num(bp['valor'], 5)}) menor que o do ingênuo ({num(bi['valor'], 5)}): {sn[bool(c1)]}.",
            f"2. Limite inferior do IC de 90% do AUROC do logit principal acima de 0,5 ({cel(ap)}): {sn[bool(c2)]}.",
            f"3. Critério (as duas condições): **{'atendido' if c1 and c2 else 'não atendido'}**.", "",
            "Para qualificar, sem mudar o critério:", "",
            f"- Diferença de Brier (principal - ingênuo): {cel(d, True)}; o IC {'inclui' if cruza else 'não inclui'} zero.",
            f"- AUROC do ingênuo: {cel(ai)}.",
            f"- Sem 2007-2008: AUROC do principal {cel(aps)}; diferença de Brier {cel(ds, True)}. Pelo mesmo teste, as condições "
            f"seriam {'atendida' if ds['valor'] < 0 else 'não atendida'} (Brier) e "
            f"{'atendida' if aps['ic90_inf'] > .5 else 'não atendida'} (AUROC).", ""]


def resumo_recortes(res) -> str:
    linhas = []
    for cen, _, _, titulo in CENARIOS[1:]:
        for amostra in AMOSTRAS:
            for rec in list(RECORTES)[1:]:
                f = dict(cenario=cen, amostra=amostra, recorte=rec)
                m = "ampliado" if amostra == "ampliada" else "principal"
                r = um(res, "auroc", "principal", **f)
                linhas.append({"robustez": titulo, "amostra": amostra, "recorte": RECORTES[rec],
                               "obs/y=1/crises": f"{r['obs']}/{r['y1']}/{r['crises']}",
                               "AUROC ingênuo": cel(um(res, "auroc", "ingenuo", **f)), "AUROC principal": cel(r),
                               "Brier principal - ingênuo": cel(um(res, "brier", "principal - ingenuo", **f), True),
                               "AUROC ampliado": cel(um(res, "auroc", m, **f)) if m == "ampliado" else "-"})
    return _md(pd.DataFrame(linhas))


def blocos(res) -> str:
    linhas = []
    for amostra in AMOSTRAS:
        for rec, nome in RECORTES.items():
            for b in (3, 5, 10):
                f = dict(bloco=b, cenario="base", amostra=amostra, recorte=rec)
                r = um(res, "auroc", "principal", **f)
                linhas.append({"amostra": amostra, "recorte": nome, "bloco": b, "AUROC principal": cel(r),
                               "AUROC principal - ingênuo": cel(um(res, "auroc", "principal - ingenuo", **f), True),
                               "Brier principal - ingênuo": cel(um(res, "brier", "principal - ingenuo", **f), True),
                               "descartes": r["descartes"]})
    return _md(pd.DataFrame(linhas))


def calibracao(previsoes) -> list[str]:
    t = ["## 6. Calibração (D20)", "", "Cinco grupos por quantis da probabilidade prevista; empates ficam juntos.", "",
         "![Calibração](fase3_calibracao.png)", ""]
    for amostra in AMOSTRAS:
        fc = previsoes["base", amostra]
        linhas = []
        for n in [n for n in NOMES if "p_" + n in fc]:
            for i, r in enumerate(calibration_table(fc["y"], fc["p_" + n]).itertuples(), 1):
                linhas.append({"modelo": NOMES[n], "grupo": i, "n": r.n, "y=1": int(r.y1),
                               "previsto (faixa)": f"{num(r.p_min)} a {num(r.p_max)}", "previsto médio": num(r.p_mean),
                               "observado": num(r.y_rate)})
            linhas.append({"modelo": NOMES[n], "grupo": "total", "n": len(fc), "y=1": int(fc["y"].sum()),
                           "previsto (faixa)": f"{num(fc['p_' + n].min())} a {num(fc['p_' + n].max())}",
                           "previsto médio": num(fc["p_" + n].mean()), "observado": num(fc["y"].mean())})
        t += [f"Caso base, amostra {amostra}:", "", _md(pd.DataFrame(linhas)), ""]
    return t


def sinalizadas(res, previsoes) -> list[str]:
    linhas = []
    for (cen, amostra), fc in previsoes.items():
        por_t = fc.groupby("year").first()
        for n in [n for n in VARS if "p_" + n in fc]:
            linhas.append({"cenário": cen, "amostra": amostra, "modelo": NOMES[n], "origens": len(por_t),
                           "sem convergência": int(por_t["conv_" + n].eq(False).sum()),
                           "separação completa": int(por_t["tipo_sep_" + n].eq("completa").sum()),
                           "separação quase completa": int(por_t["tipo_sep_" + n].eq("quase").sum())})
    q = res[res["recorte"] == "sem_sinalizadas"]
    t = ["## 7. Convergência e separação (D15)", "", _md(pd.DataFrame(linhas)), ""]
    if q.empty:
        return t + ["Nenhuma origem sinalizada; não há métricas a repetir.", ""]
    for (cen, amostra), r in q[q["bloco"] == BLOCO].groupby(["cenario", "amostra"], sort=False):
        t += [f"### Sem as origens sinalizadas: {cen}, amostra {amostra}", ""] + bloco_resultado(r)
    return t


def coeficientes(coef) -> str:
    c = coef[(coef["cenario"] == "base") & (coef["variavel"] != "intercepto")]
    linhas = []
    for (amostra, modelo, var), g in c.groupby(["amostra", "modelo", "variavel"], sort=False):
        s = g.set_index("origem")["coef_padronizado"]
        linhas.append({"amostra": amostra, "modelo": NOMES[modelo], "variável": var,
                       **{f"T={a}": num(s[a], 2, True) for a in (1970, 1990, 2005, 2018)},
                       "mínimo": num(s.min(), 2, True), "máximo": num(s.max(), 2, True)})
    return _md(pd.DataFrame(linhas))


def log(res) -> str:
    linhas = []
    for cen, _, _, titulo in CENARIOS:
        for amostra in AMOSTRAS:
            r = sel(res, cenario=cen, amostra=amostra, recorte="todas", tipo="nivel")
            for n in r["modelo"].unique():
                f = dict(cenario=cen, amostra=amostra)
                a, b = (um(res, m, n, **f, recorte="todas") for m in ("auroc", "brier"))
                obs = "; ".join(f"{nome}: {num(um(res, 'auroc', n, **f, recorte=rec)['valor'])} / "
                                f"{num(um(res, 'brier', n, **f, recorte=rec)['valor'], 4)}"
                                for rec, nome in [("sem_2007_08", "sem 2007-08"), ("pre_2007", "pré-2007")])
                linhas.append({"Data": DATA, "Fase": 3, "Especificação": f"{NOMES[n]}; {titulo}; amostra {amostra}",
                               "Amostra (obs. / crises)": f"{a['obs']} / {a['crises']}", "AUROC": cel(a), "Brier": cel(b),
                               "Observação": f"AUROC / Brier {obs}"})
    return _md(pd.DataFrame(linhas))
