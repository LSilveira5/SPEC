# Previsão de crises bancárias sistêmicas: especificação da v1

## 1. Pergunta

Com dados macrofinanceiros anuais, dá para estimar fora da amostra a probabilidade de uma crise bancária sistêmica começar nos próximos dois anos? E modelos de machine learning melhoram essa previsão em relação a um logit simples?

A literatura diverge na segunda parte. Beutel, List e von Schweinitz (2018) concluem que o logit vence fora da amostra. Bluwstein et al. (2020) concluem que ML vence na maioria dos casos. Os dois resultados são possíveis aqui e ambos são publicáveis.

**Fora do escopo da v1:** recessões, quedas de bolsa, crises cambiais ou soberanas, dados mensais, Brasil, dashboard, Markov, PCA e integração com o LMF Quant.

## 2. Dados

Fonte única: Jordà-Schularick-Taylor Macrohistory Database, release 6 (`JSTdatasetR6.xlsx`), https://www.macrohistory.net/database/. São 18 economias avançadas, em frequência anual, desde 1870.

Licença CC BY-NC-SA 4.0: uso não comercial, com atribuição. Não versionar a base bruta; o repositório traz um script de download, o hash do arquivo e a data de acesso.

Os códigos abaixo foram escritos de memória e **precisam ser confirmados na documentação da R6** antes de qualquer uso, assim como a definição da variável de crise (ano de início ou duração).

| Conceito | Código esperado |
|---|---|
| País, ano | `iso`, `year` |
| Crise sistêmica | `crisisJST` |
| Empréstimos ao setor privado | `tloans` |
| PIB nominal | `gdp` |
| Juros de curto e longo prazo | `stir`, `ltrate` |
| Preço de imóveis (nominal) | `hpnom` |
| Índice de preços ao consumidor | `cpi` |
| Conta corrente | `ca` |

## 3. Alvo

`y[i,t] = 1` se uma crise começa no país `i` em `t+1` ou `t+2`; caso contrário, `0`.

Regras de amostra:

- Excluir o ano de início da crise e os quatro anos seguintes, para não confundir pré-crise com recuperação.
- Excluir 1914-1918 e 1939-1945.
- Não rotular como `0` os últimos dois anos da base: o futuro deles não é observado.
- Não preencher dados ausentes por interpolação. Registrar quantas observações e crises cada filtro elimina.

Robustez: horizonte `t+1` a `t+3` e exclusão pós-crise de dois anos.

## 4. Variáveis explicativas

Conjunto principal, definido antes de olhar resultados:

1. Variação em dois anos de crédito/PIB.
2. Inclinação da curva: `ltrate - stir`.
3. Média da variação de crédito/PIB dos outros países no mesmo ano.
4. Média da inclinação da curva dos outros países no mesmo ano.

Conjunto ampliado: variação real em dois anos do preço de imóveis, conta corrente/PIB e inflação. Ele perde observações, então os dois conjuntos devem ser comparados **na mesma amostra**.

Toda variável usa somente informação até `t`. Padronização e demais transformações são ajustadas apenas no treino.

## 5. Modelos

1. **Ingênuo:** frequência histórica de crises no treino.
2. **Logit só com crédito.**
3. **Logit principal**, com as quatro variáveis.
4. **Random Forest**, como desafiante, com grade pequena de hiperparâmetros escolhida só dentro do treino, também em ordem temporal.

Sem SMOTE nem reponderação de classes na versão principal, porque isso distorce as probabilidades estimadas.

## 6. Validação

Esquema principal: janela expansiva. Para prever a partir do ano `T`, treinar somente com observações de anos `t <= T-2`, porque o rótulo de `t` só é conhecido em `t+2`. Esse é o erro de look-ahead mais provável do projeto e precisa de teste automatizado.

Primeira origem de previsão: 1970, revista apenas se o treino tiver crises de menos; nesse caso, registrar a mudança.

**Proibido:** validação cruzada aleatória. Ela mistura anos vizinhos e países atingidos pela mesma crise global.

Métricas:

- AUROC e PR-AUC, para ordenação.
- Brier score e curva de calibração, para a qualidade da probabilidade.
- Intervalos por bootstrap em blocos de anos, porque as crises se agrupam no tempo.
- Resultados com e sem 2007-2008, para saber se tudo depende de um único episódio.

## 7. Critério de sucesso

Fixado antes de rodar os modelos:

- **Há sinal** se o logit principal superar o ingênuo no Brier score e o intervalo de 90% do seu AUROC ficar acima de 0,5.
- **ML agrega valor** se o Random Forest superar o logit principal em AUROC e Brier, com intervalo de 90% da diferença de AUROC acima de zero.
- Se nenhum dos dois ocorrer, o resultado é reportado assim mesmo, sem procurar especificações até funcionar. Toda especificação testada entra em um log.

## 8. Entregáveis

1. Repositório próprio, separado do LMF Quant, em Python com ambiente fixado.
2. Tabela de amostra: observações e crises por país e por filtro.
3. Tabela comparando os quatro modelos.
4. Gráfico da probabilidade prevista fora da amostra para EUA, Reino Unido e Espanha, de 1995 a 2010.
5. README curto com método, resultado e limitações.

Estrutura sugerida: `data/` (ignorada pelo git), `src/` (`load`, `target`, `features`, `models`, `evaluate`), `tests/`, `reports/`, `DECISIONS.md`.

Testes mínimos: alvo correto em um painel fictício; nenhuma observação de treino com `t > T-2`; variáveis em `t` inalteradas quando dados futuros são modificados; médias globais excluindo o próprio país.

## 9. Fases

Cada fase termina com uma parada para revisão.

1. **Dados:** baixar, confirmar códigos na documentação, gerar a tabela de amostra. Nenhum modelo.
2. **Alvo e variáveis:** implementar com testes.
3. **Ingênuo e logits:** validação completa.
4. **Random Forest:** comparação na mesma amostra.
5. **Relatório:** gráfico, tabelas e README.

**Depois da v1:** incluir emergentes e Brasil, combinando a datação de Laeven e Valencia (2026, cobre 1970-2025) com crédito do BIS. Só então avaliar um módulo mensal de estresse de mercado.

## 10. Limitações conhecidas

- A JST traz dados revisados, não os disponíveis em cada data. O exercício é pseudo tempo real.
- O número de crises é pequeno e elas são correlacionadas entre países; os intervalos serão largos.
- A datação de crises é feita em retrospecto e varia entre autores.
- Países avançados não representam o Brasil. A v1 não autoriza conclusões sobre ele.
- O modelo mede associação preditiva, não causalidade.

## Referências

- Jordà, Schularick e Taylor (2017). *Macrofinancial History and the New Business Cycle Facts*. NBER Macroeconomics Annual 2016.
- Bluwstein et al. (2020). *Credit growth, the yield curve and financial crisis prediction*. Bank of England Staff Working Paper 848. https://www.bankofengland.co.uk/working-paper/2020/credit-growth-the-yield-curve-and-financial-crisis-prediction-evidence-from-a-machine-learning
- Beutel, List e von Schweinitz (2018). *An evaluation of early warning models for systemic banking crises*. Bundesbank Discussion Paper 48/2018. https://econpapers.repec.org/RePEc:zbw:bubdps:482018
- Laeven e Valencia (2026). *Systemic Banking Crises Database: 1970-2025*. IMF Working Paper 26/94.
