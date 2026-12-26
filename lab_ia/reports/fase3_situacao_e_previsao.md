# Laboratório, Fase 3: situação atual e previsão

**Um setor ligado a IA está em alta forte em outubro de 2026: computadores.** Semicondutores e software não estão. A probabilidade registrada de queda de 40% ou mais até outubro de 2028 é de **46%**, com intervalo de 90% de **31% a 60%**.

Previsão: `lab_ia/previsoes/2026-12-26.md`. Regras: D60 a D66, publicadas antes do cálculo.

## Situação em outubro de 2026

Limites: 100% em 24 meses, 100 pontos acima do mercado, 50% em 60 meses e 10 empresas.

| Setor | Empresas | 24 meses | Acima do mercado | 60 meses | Alta forte |
|---|---|---|---|---|---|
| **Computadores (Hardw)** | 33 | **147%** | **112 p.p.** | 240% | **sim** |
| Semicondutores e eletrônicos (Chips) | 133 | 74% | 39 p.p. | 243% | não: faltam 26 e 61 pontos |
| Software (Softw) | 325 | 26% | -9 p.p. | 45% | não: abaixo do mercado |

Fora de IA, nenhum setor satisfaz a condição. O mais próximo é ouro (129%, 94 pontos acima do mercado). Os 48 setores estão em `fase3_situacao.csv`.

**Três episódios começaram depois de outubro de 2024 e seguem em aberto:** ouro (setembro de 2025), computadores (maio de 2026) e máquinas (junho de 2026). Só computadores ainda satisfaz a condição, e com folga menor do que em maio, quando estava 145 pontos acima do mercado. Ouro e máquinas entraram perto do limite, 102 pontos acima.

**Leitura:** por essa regra, só um dos três setores ligados a IA está em alta extrema, com 33 empresas. O conjunto da tecnologia não está. O módulo não mostra quanto dessa alta vem de IA. Os setores seguem código SIC e são ponderados por valor, então poucas empresas grandes podem dominar o resultado. A base não informa quais.

## Probabilidade

| Cálculo | Encerrados | Quedas | Probabilidade | IC de 90% |
|---|---|---|---|---|
| **Principal: frequência histórica, por ano** | **54** | **25** | **46%** | **31% a 60%** |
| Episódios encadeados a até 12 meses | 54 | 25 | 46% | 32% a 58% |
| Como se fossem independentes | 54 | 25 | 46% | 35% a 58% |
| Cinco anos com limite de 100% | 49 | 24 | 49% | 33% a 64% |
| Exigir 60 meses de dados | 50 | 21 | 42% | 26% a 57% |
| Perda completada até 48 meses | 53 | 36 | 68% | 54% a 80% |
| Novo episódio só a partir do 25º mês | 54 | 25 | 46% | 31% a 60% |
| Todos os meses em alta forte | 344 | 196 | 57% | 41% a 71% |

- **Comparação:** entre todos os setores e meses avaliáveis até outubro de 2024, a frequência de queda igual é de 11% (4.648 de 41.485).
- **Aproximação:** a frequência principal vale para o primeiro mês de cada episódio, e computadores está no sexto. Entre todos os meses em alta forte, a frequência é maior, 57%. Ela não foi a escolhida nas regras e dá mais peso a episódios longos.
- **Origem dos casos:** 47 dos 54 episódios são anteriores a 2013. Desde então, a queda ocorreu em 1 de 7, um número pequeno demais para mudar a leitura (Fase 2).

## O logit não substituiu a frequência

Validação temporal em 33 episódios, de 1972 a 2024, cada um previsto só com os desfechos já conhecidos:

| Modelo | Brier | Probabilidade para computadores |
|---|---|---|
| **Frequência histórica** | **0,262** | **46%** |
| Mudança de volatilidade | 0,274 | 49% (28% a 64%) |
| Aceleração | 0,276 | 44% (27% a 59%) |

Nenhuma das duas variáveis melhorou a previsão. **A própria frequência também foi fraca:** prever sempre 50% daria 0,250, um erro menor. Nesses 33 casos a queda ocorreu em 39%, e a frequência previa de 47% a 59%: houve superestimação. A história ajuda a dizer que o risco é bem maior que o habitual, mas não separa quais altas acabam em queda.

A diferença entre os três Brier é pequena, e com 33 casos não prova que as variáveis sejam inúteis. A de volatilidade é uma aproximação: o artigo usa dados por ação, e aqui há só dados por setor.

## Limites

- Os episódios são poucos e concentrados em alguns anos. O intervalo cobre a incerteza da frequência, não a de este episódio ser diferente.
- A contagem da Fase 1 (47) ficou acima da faixa de aceite da spec, e cinco episódios seguem sem explicação.
- **Computadores já estava 17% abaixo do pico de junho quando a janela começa** (caiu 15,3% em outubro). Uma perda iniciada antes só conta pela parte posterior: sem novo pico, o evento exige ficar cerca de 50% abaixo de junho.
- Novembro e dezembro de 2026 já ocorreram, mas ainda não estão na base.
- A lista de setores ligados a IA (computadores, semicondutores e software) foi fixada antes do cálculo, mas é uma escolha. Varejo, eletricidade e máquinas também podem participar do boom.
- A cesta de IA, opcional na spec, não foi calculada.

## Arquivos

`fase3_situacao.csv`, `fase3_episodios_abertos.csv`, `fase3_episodios_historicos.csv`, `fase3_probabilidades.csv`, `fase3_validacao.csv` e `fase3_brier.csv`. Para refazer: `dados.py`, `diarios.py` e `fase3.py`, em `lab_ia/src/`.
