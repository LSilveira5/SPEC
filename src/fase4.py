"""Fase 4: Random Forest contra os modelos da Fase 3 (D22 e D23). Grava reports/fase4_*.

Uso (na raiz do projeto, depois de src/evaluate.py):  .venv/Scripts/python src/fase4.py
Uma origem por processo, em ate PROCESSOS processos; cada floresta depende so da semente e do treino.
"""

from __future__ import annotations

import os
import sys
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

import load
from evaluate import BLOCO, ORIGENS, REPLICAS, SEMENTE, calibration_table, criterio_ml, expanding_forecasts
from fase3 import (CENARIOS, DADOS, DATA, METRICAS, NOMES, RECORTES, ROTULO, avaliar, bloco_resultado, cel, figura,
                   modelos, num, recortar, sel, trocar_futuro, um)
from features import MAIN, RELATORIOS, _md, build_panel, realign_fin
from models import ARVORES, GRADE, rf_model

PROCESSOS = min(12, os.cpu_count() or 1)
SEMENTES = [1, 2, 3, 4, 5]
TESTE_VAZAMENTO = [1970, 1980, 1990, 2000, 2007, 2018]
NOMES4 = ("ingenuo", "credito", "principal", "rf")
DIFS = ["rf - principal", "rf - ingenuo", "rf - credito"]


def uma_origem(panel: pd.DataFrame, T: int, h: int, winsor: bool, semente: int) -> tuple[pd.DataFrame, list[dict]]:
    """Previsao da floresta para T, com selecao no treino, e uma linha por ponto da grade."""
    modelo = rf_model(MAIN, h=h, winsor=winsor, seed=semente)
    fc = expanding_forecasts(panel, {"rf": modelo}, h=h, origins=[T])
    s = modelo.last_selection_
    escolha = {"origem": T, "min_samples_leaf": s["params"]["min_samples_leaf"],
               "max_features": s["params"]["max_features"], "fallback": bool(s["fallback"]), "n_pos_val": s["n_pos_val"]}
    briers = {f"brier_folha{int(r.min_samples_leaf)}_var{int(r.max_features)}": r.brier
              for r in s["scores"].itertuples()}
    return fc[["iso", "year", "p_rf"]], {**escolha, **briers}


def rodar(tarefas: list[tuple]) -> list[tuple[pd.DataFrame, pd.DataFrame]]:
    """`tarefas`: (painel, h, winsor, semente). Todas as origens numa so fila, devolvidas na ordem."""
    fila = [(i, T) for i, (p, *_) in enumerate(tarefas) for T in ORIGENS if (p["year"] == T).any()]
    saidas = Parallel(n_jobs=PROCESSOS)(
        delayed(uma_origem)(tarefas[i][0], T, *tarefas[i][1:]) for i, T in fila)
    res = []
    for i in range(len(tarefas)):
        meus = [s for (j, _), s in zip(fila, saidas) if j == i]
        res.append((pd.concat([a for a, _ in meus], ignore_index=True), pd.DataFrame([b for _, b in meus])))
    return res


def conferir_fase3(fc: pd.DataFrame, cen: str) -> str:
    """Os tres modelos da Fase 3, refeitos aqui, contra o CSV gravado (10 algarismos)."""
    ref = pd.read_csv(RELATORIOS / f"fase3_previsoes_{cen}_principal.csv")
    if not fc[["iso", "year"]].equals(ref[["iso", "year"]]) or not (fc["y"] == ref["y"]).all():
        sys.exit(f"ERRO: chaves ou rotulos diferem da Fase 3 em {cen}")
    dif = max(float((fc["p_" + n] - ref["p_" + n]).abs().max()) for n in NOMES4[:3])
    if dif > 1e-9:
        sys.exit(f"ERRO: previsoes diferem da Fase 3 em {cen} ({dif:.1e})")
    return f"{dif:.1e}"


def verificar_vazamento(df: pd.DataFrame, fc: pd.DataFrame, selecao: pd.DataFrame) -> pd.DataFrame:
    """Troca os dados brutos depois de T, refaz painel, selecao, ajuste e previsao de T."""
    df = df[["iso", "year"] + DADOS]
    fila = [(T, corte) for T in TESTE_VAZAMENTO for corte in (T, T - 2)]
    saidas = Parallel(n_jobs=PROCESSOS)(
        delayed(uma_origem)(build_panel(trocar_futuro(df, corte, np.random.default_rng(T))), T, 2, False, 0)
        if corte == T else delayed(controle)(df, T) for T, corte in fila)
    linhas = []
    for T in TESTE_VAZAMENTO:
        a = fc[fc["year"] == T].set_index("iso")["p_rf"]
        novo, esc = saidas[fila.index((T, T))]
        b = novo.set_index("iso")["p_rf"]
        dif = float((a - b).abs().max()) if a.index.equals(b.index) else np.inf
        antes = selecao[selecao["origem"] == T].iloc[0]
        mesma = all(antes[k] == v for k, v in esc.items())
        c = saidas[fila.index((T, T - 2))]
        mudou = c is None or float((a - c[0].set_index("iso")["p_rf"]).abs().max()) > 1e-6
        linhas.append({"origem": T, "mudança máxima na previsão": f"{dif:.1e}",
                       "seleção e Brier internos idênticos": "sim" if mesma else "NAO",
                       "muda se T-1 e T também são trocados (controle)": "sim" if mudou else "NAO",
                       "ok": "sim" if dif == 0 and mesma and mudou else "NAO"})
    return pd.DataFrame(linhas)


def controle(df: pd.DataFrame, T: int):
    p = build_panel(trocar_futuro(df, T - 2, np.random.default_rng(T)))
    return uma_origem(p, T, 2, False, 0) if (p["year"] == T).any() else None


def main() -> None:
    inicio = time.time()
    df = load.carregar_bruto()
    onsets = load.inicios(df)
    fin, ex_fin = realign_fin(df)
    paineis = {c: (build_panel(fin if c == "fin" else df, h, post, "main", ex_fin if c == "fin" else None), h)
               for c, h, post, _ in CENARIOS}
    chaves = [(c, 0) for c, *_ in CENARIOS] + [("base", s) for s in SEMENTES]
    saidas = dict(zip(chaves, rodar([(*paineis[c], c == "winsor", s) for c, s in chaves])))

    previsoes, linhas, conferencia = {}, [], []
    for c, h, _, titulo in CENARIOS:
        fc = expanding_forecasts(paineis[c][0], modelos("principal", c == "winsor"), h=h, onsets=onsets)
        conferencia.append({"cenário": titulo, "diferença máxima (ingênuo, crédito, principal)": conferir_fase3(fc, c)})
        for s in [0] + (SEMENTES if c == "base" else []):
            novo = fc.merge(saidas[c, s][0], on=["iso", "year"], how="left", validate="1:1")
            if novo["p_rf"].isna().any():
                sys.exit("ERRO: previsao da floresta ausente")
            previsoes[c, s] = novo
            for rec in RECORTES:
                for b in ([BLOCO, 3, 10] if (c, s) == ("base", 0) else [BLOCO]):
                    linhas += avaliar(recortar(novo, rec, h), onsets, h, b,
                                      {"cenario": c, "amostra": "principal", "semente": s, "recorte": rec})
        gravar = previsoes[c, 0]
        if c == "base":
            gravar = gravar.assign(**{f"p_rf_semente{s}": previsoes[c, s]["p_rf"] for s in SEMENTES})
        gravar.to_csv(RELATORIOS / f"fase4_previsoes_{c}.csv", index=False, float_format="%.10g", lineterminator="\n")
    res = pd.DataFrame(linhas)
    selecao = pd.concat([saidas[k][1].assign(cenario=k[0], semente=k[1]) for k in chaves], ignore_index=True)
    selecao = selecao[["cenario", "semente"] + [c for c in selecao if c not in ("cenario", "semente")]]
    res.to_csv(RELATORIOS / "fase4_resultados.csv", index=False, float_format="%.10g", lineterminator="\n")
    selecao.to_csv(RELATORIOS / "fase4_selecao.csv", index=False, float_format="%.10g", lineterminator="\n")

    base = previsoes["base", 0]
    figura(base, NOMES4, "fase4_calibracao.png")
    vaz = verificar_vazamento(df, base, saidas["base", 0][1])
    crit = criterio_ml(base)
    d = um(res[res["semente"] == 0], "auroc", "rf - principal", cenario="base", recorte="todas")
    if max(abs(d["ic90_inf"] - crit["ic_dif_auroc"][0]), abs(d["ic90_sup"] - crit["ic_dif_auroc"][1])) > 1e-12:
        sys.exit("ERRO: IC de criterio_ml difere do da tabela")
    texto = relatorio(res, selecao, base, crit, vaz, pd.DataFrame(conferencia))
    (RELATORIOS / "fase4_resultados.md").write_text(texto, encoding="utf-8", newline="\n")
    print(texto, f"\nTempo: {time.time() - inicio:.0f} s", sep="\n")
    if "NAO" in list(vaz["ok"]):
        sys.exit("ERRO: verificacao de vazamento falhou")
    if (res[(res["metrica"] == "auroc") & (res["tipo"] == "nivel")]["valor"] > .9).any():
        sys.exit("ALERTA: AUROC acima de 0,90; procurar vazamento antes de usar")


# ---------------------------------------------------------------- relatorio

# Escrita a mao depois da execucao; a base e fixada por hash (D1) e as sementes, pela D22.
LEITURA = """## Leitura

- **Resultado.** O Random Forest não superou o logit principal no caso base: nenhuma das três condições foi atendida.
- **Ordenação.** No caso base, com todas as origens, a diferença de AUROC é inconclusiva: o IC inclui zero com os três
  blocos e as seis sementes. Sem 2007-2008 o valor pontual é pior (-0,067); o IC exclui zero com blocos de 3 e 5 anos, mas não
  com 10, nem com as sementes 2 e 5. Na PR-AUC o Random Forest é pior nos três recortes, com IC que
  exclui zero (exceção: semente 2, origens até 2004).
- **Probabilidade.** O Brier é pior que o do logit principal, com IC que exclui zero, nos três recortes, nos três blocos e nas
  seis sementes do caso base. Contra o ingênuo, o IC da diferença de Brier inclui zero, e a pequena vantagem pontual (-0,0005) só
  existe com 2005-2007 na avaliação: sem 2007-2008 e nas origens até 2004, o Brier pontual do Random Forest é pior que o do ingênuo.
- **Robustezes.** Com todas as origens, o único AUROC pontual maior que o do principal é o da exclusão pós-crise de 2 anos
  (+0,038), com IC que inclui zero. Com h=3 o Random Forest é pior nas três métricas, com IC que exclui zero. O Brier
  pontual é pior em todos os cenários e recortes; o IC inclui zero só com pós-crise de 2 anos e winsorização, com todas as origens.
- **Sementes.** O AUROC vai de 0,705 a 0,717 nas sementes 1 a 5. Só a semente 4 passa o principal, por 0,001. O
  Brier é pior em todas.
- **Winsorização.** As previsões são idênticas às do caso base. Com folhas de 20 ou mais observações, nenhum corte cai nas
  caudas de 1%, que têm no máximo 17; as folhas de 5, em que haveria diferença, nunca foram escolhidas.
- **Seleção.** Em 14 das 49 origens (1970 a 1983) valeu a regra dos 5 casos, que impõe folha 20 e 2 variáveis e pode prejudicar o
  Random Forest. Entre 1984 e 2006, com a semente 0, a escolha foi sempre a floresta mais suave (folha 50, 1 variável). Nas 35 origens
  com escolha livre, o pior ponto da grade teve Brier interno em média 15% acima do melhor.
- O Random Forest foi testado com uma grade pequena, quatro variáveis e 24 crises na avaliação. O resultado não vale para ML em geral.
""".splitlines() + [""]


def relatorio(res, selecao, fc, crit, vaz, conf) -> str:
    r0 = res[res["semente"] == 0]
    t = ["# Fase 4: Random Forest", "",
         "Gerado por `python src/fase4.py`. Especificações fixadas em D21 a D23 antes de rodar o modelo.", "",
         f"{ARVORES} árvores, quatro variáveis principais, amostra principal. Hiperparâmetros escolhidos a cada origem, só no "
         "treino, pelo Brier em três blocos de 10 anos em ordem temporal. Origens de 1970 a 2018 (2017 com h=3). Entre colchetes, "
         f"IC de 90% por bootstrap de blocos móveis de {BLOCO} anos ({REPLICAS} réplicas, semente {SEMENTE}), sem reestimar os "
         "modelos. AUROC e PR-AUC: maior é melhor. Brier: menor é melhor; diferença negativa favorece o primeiro modelo.", "",
         "Dados: Jordà, Schularick e Taylor (2017), JST Macrohistory Database R6, CC BY-NC-SA 4.0.", ""]
    t += criterio(r0, crit) + LEITURA
    t += ["## 1 e 2. Quatro modelos no caso base e diferenças pareadas", ""]
    for rec, nome in RECORTES.items():
        t += [f"### {nome}", ""] + bloco_resultado(sel(r0, cenario="base", recorte=rec))
    t += ["## 4. Robustezes (D21)", "", "Não entram no critério de sucesso.", ""]
    for c, _, _, titulo in CENARIOS[1:]:
        t += [f"### {titulo}", ""] + bloco_resultado(sel(r0, cenario=c, recorte="todas"))
    t += ["### Todos os cenários e recortes", "", resumo(r0), ""]
    t += ["## 5. Sementes 1 a 5 (caso base, seleção refeita)", "", "A semente 0 é a do critério.", "", sementes(res), ""]
    t += ["## 6. Tamanho do bloco (caso base)", "", blocos(r0), ""]
    t += selecoes(selecao) + calibracao(fc)
    t += ["## Verificações", "", "Ingênuo, crédito e principal refeitos aqui contra os arquivos da Fase 3 (gravados com 10 "
          "algarismos), nas mesmas chaves:", "", _md(conf), "",
          "Vazamento: dados brutos posteriores a T trocados por números aleatórios, com painel, seleção, ajuste e previsão "
          "refeitos.", "", _md(vaz), "",
          f"Maior AUROC de qualquer modelo: {num(res[(res['metrica'] == 'auroc') & (res['tipo'] == 'nivel')]['valor'].max())}.", ""]
    t += [f"Maior AUROC do Random Forest: {num(res[(res['metrica'] == 'auroc') & (res['modelo'] == 'rf')]['valor'].max())}.", ""]
    t += ["## 9. Todas as especificações rodadas (para o log de DECISIONS.md)", "",
          "Só as do Random Forest: os outros três modelos são os da Fase 3, já registrados. Nada foi rodado além desta lista; "
          "o caso base com semente 0 também foi avaliado com blocos de 3 e de 10 anos.", "", log(res), ""]
    return "\n".join(t)


def criterio(r0, crit) -> list[str]:
    f = dict(cenario="base", recorte="todas")
    a, p = um(r0, "auroc", "rf", **f), um(r0, "auroc", "principal", **f)
    ba, bp = um(r0, "brier", "rf", **f), um(r0, "brier", "principal", **f)
    d, db = um(r0, "auroc", "rf - principal", **f), um(r0, "brier", "rf - principal", **f)
    sn = {True: "**sim**", False: "**não**"}
    return ["## 3. Critério \"ML agrega valor\" (SPEC, seção 7)", "",
            "Aplicado literalmente ao caso base, semente 0, blocos de 5 anos.", "",
            f"1. AUROC do Random Forest ({num(a['valor'], 4)}) maior que o do logit principal ({num(p['valor'], 4)}): {sn[bool(crit['auroc_maior'])]}.",
            f"2. Brier do Random Forest ({num(ba['valor'], 5)}) menor que o do logit principal ({num(bp['valor'], 5)}): {sn[bool(crit['brier_menor'])]}.",
            f"3. IC de 90% da diferença de AUROC inteiramente acima de zero ({cel(d, True)}): {sn[bool(crit['ic_acima_de_zero'])]}.", "",
            f"Critério (as três condições): **{'atendido' if crit['atendido'] else 'não atendido'}**.", "",
            f"Diferença de Brier, para informação: {cel(db, True)}.", ""]


def resumo(r0) -> str:
    linhas = []
    for c, _, _, titulo in CENARIOS:
        for rec, nome in RECORTES.items():
            f = dict(cenario=c, recorte=rec)
            a = um(r0, "auroc", "rf", **f)
            linhas.append({"cenário": titulo, "recorte": nome, "obs/y=1/crises": f"{a['obs']}/{a['y1']}/{a['crises']}",
                           "AUROC RF": cel(a), "AUROC principal": cel(um(r0, "auroc", "principal", **f)),
                           "AUROC RF - principal": cel(um(r0, "auroc", "rf - principal", **f), True),
                           "Brier RF - principal": cel(um(r0, "brier", "rf - principal", **f), True)})
    return _md(pd.DataFrame(linhas))


def sementes(res) -> str:
    partes = []
    for rec, nome in RECORTES.items():
        q = sel(res, cenario="base", recorte=rec)
        linhas = []
        for s in [0] + SEMENTES:
            f = q[q["semente"] == s]
            linhas.append({"semente": s, **{f"{ROTULO[m]}": cel(um(f, m, "rf")) for m in METRICAS},
                           **{f"{ROTULO[m]} RF - principal": cel(um(f, m, "rf - principal"), True) for m in ("auroc", "brier")}})
        v = q[q["modelo"].isin(["rf", "rf - principal"]) & (q["semente"] > 0)].groupby(["modelo", "metrica"])["valor"].agg(["min", "max"])

        def faixa(mod, m, sinal=False):
            k = 5 if m == "brier" else 3
            return f"{num(v.loc[(mod, m), 'min'], k, sinal)} a {num(v.loc[(mod, m), 'max'], k, sinal)}"

        linhas.append({"semente": "faixa 1 a 5", **{ROTULO[m]: faixa("rf", m) for m in METRICAS},
                       **{f"{ROTULO[m]} RF - principal": faixa("rf - principal", m, True) for m in ("auroc", "brier")}})
        partes += [f"{nome}:", "", _md(pd.DataFrame(linhas)), ""]
    return "\n".join(partes)


def blocos(r0) -> str:
    linhas = []
    for rec, nome in RECORTES.items():
        for b in (3, 5, 10):
            f = dict(bloco=b, cenario="base", recorte=rec)
            a = um(r0, "auroc", "rf", **f)
            linhas.append({"recorte": nome, "bloco": b, "AUROC RF": cel(a),
                           **{f"AUROC {d.replace('rf', 'RF').replace('credito', 'crédito').replace('ingenuo', 'ingênuo')}":
                              cel(um(r0, "auroc", d, **f), True) for d in DIFS},
                           "Brier RF - principal": cel(um(r0, "brier", "rf - principal", **f), True),
                           "descartes": a["descartes"]})
    return _md(pd.DataFrame(linhas))


def selecoes(s) -> list[str]:
    linhas = []
    for (c, k), g in s.groupby(["cenario", "semente"], sort=False):
        livre = g[~g["fallback"]]
        linhas.append({"cenário": c, "semente": k, "origens": len(g), "regra dos 5 casos": int(g["fallback"].sum()),
                       **{f"folha {p['min_samples_leaf']}, var. {p['max_features']}":
                          int(((livre["min_samples_leaf"] == p["min_samples_leaf"])
                               & (livre["max_features"] == p["max_features"])).sum()) for p in GRADE}})
    b = s[(s["cenario"] == "base") & (s["semente"] == 0)]
    grade = [c for c in b if c.startswith("brier_")]
    det = pd.DataFrame([{"origem": r["origem"], "folha": r["min_samples_leaf"], "variáveis": r["max_features"],
                         "regra dos 5 casos": "sim" if r["fallback"] else "", "y=1 na validação": r["n_pos_val"],
                         **{c.replace("brier_", "").replace("_var", "/"): num(r[c], 5) for c in grade}}
                        for _, r in b.iterrows()])
    return ["## 7. Seleção de hiperparâmetros", "", "Número de origens por escolha. A regra dos 5 casos fixa folha 20 e 2 "
            "variáveis quando a validação interna tem menos de 5 casos y=1; essas origens aparecem só na coluna dela.", "",
            _md(pd.DataFrame(linhas)), "",
            "Caso base, semente 0, com o Brier interno de cada ponto (folha/variáveis). Todos os cenários em "
            "`fase4_selecao.csv`.", "", _md(det), ""]


def calibracao(fc) -> list[str]:
    linhas = []
    for n in NOMES4:
        for i, r in enumerate(calibration_table(fc["y"], fc["p_" + n]).itertuples(), 1):
            linhas.append({"modelo": NOMES[n], "grupo": i, "n": r.n, "y=1": int(r.y1),
                           "previsto (faixa)": f"{num(r.p_min)} a {num(r.p_max)}", "previsto médio": num(r.p_mean),
                           "observado": num(r.y_rate)})
        linhas.append({"modelo": NOMES[n], "grupo": "total", "n": len(fc), "y=1": int(fc["y"].sum()),
                       "previsto (faixa)": f"{num(fc['p_' + n].min())} a {num(fc['p_' + n].max())}",
                       "previsto médio": num(fc["p_" + n].mean()), "observado": num(fc["y"].mean())})
    return ["## 8. Calibração (D20)", "", "![Calibração](fase4_calibracao.png)", "", _md(pd.DataFrame(linhas)), ""]


def log(res) -> str:
    linhas = []
    titulos = {c: t for c, _, _, t in CENARIOS}
    for c, s in [(c, 0) for c in titulos] + [("base", s) for s in SEMENTES]:
        q = res[res["semente"] == s]
        a, b = (um(q, m, "rf", cenario=c, recorte="todas") for m in ("auroc", "brier"))
        d = um(q, "auroc", "rf - principal", cenario=c, recorte="todas")
        obs = "; ".join(f"{nome}: {num(um(q, 'auroc', 'rf', cenario=c, recorte=rec)['valor'])} / "
                        f"{num(um(q, 'brier', 'rf', cenario=c, recorte=rec)['valor'], 4)}"
                        for rec, nome in [("sem_2007_08", "sem 2007-08"), ("pre_2007", "pré-2007")])
        linhas.append({"Data": DATA, "Fase": 4, "Especificação": f"Random Forest; {titulos[c]}; amostra principal; semente {s}",
                       "Amostra (obs. / crises)": f"{a['obs']} / {a['crises']}", "AUROC": cel(a), "Brier": cel(b),
                       "Observação": f"AUROC RF - principal {cel(d, True)}. AUROC / Brier {obs}"})
    return _md(pd.DataFrame(linhas))


if __name__ == "__main__":
    main()
