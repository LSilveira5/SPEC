# Decisões e especificações testadas

Editado somente pela sessão principal.

## Decisões

D1 a D13 aprovadas pelo Luciano em 2026-12-24. D14 a D24 foram tomadas sob a autorização geral e aprovadas por ele em 2026-12-24, depois de conhecidos os resultados e o teste da D25. Efeitos em observações / y=1 / crises; referência, após a D12: principal 1694/127/67, ampliado 1390/92/49 (antes: 1718/130/68 e 1414/95/50).

| Data | Fase | Decisão | Motivo | Aprovada por |
|---|---|---|---|---|
| 2026-12-24 | 1 | D1. Fonte fixada pelo SHA-256 do xlsx da JST R6: `c1bb91fe56ea50d4f27af5c0fc897d481e89ae38ce41eaecab62134c9354981d` | O arquivo servido é de julho de 2024 e a documentação, de julho de 2022; o hash garante a mesma versão | Luciano |
| 2026-12-24 | 1 | D2. `crisisJST` tratada como ano de início | Cronologia oficial (p. 4); 88 inícios na base, sem anos consecutivos, iguais aos 88 da cronologia | Luciano |
| 2026-12-24 | 1 | D3. Guerra exclui só `t` dentro da guerra | Leitura literal. Excluir também `t` cuja janela futura entra em guerra daria 1639/126/67 e 1345/92/49 | Luciano |
| 2026-12-24 | 1 | D4. Com h=3, excluir os três últimos anos | A SPEC diz "dois", mas 2018 teria futuro não observado. Efeito: 1677 em vez de 1694 obs. no principal e 1373 em vez de 1390 no ampliado | Luciano |
| 2026-12-24 | 1 | D5. Rótulo não observável por `crisisJST` ausente (Irlanda, 1870-1919) sai da amostra | Não tratar ausente como 0. Efeito: 44 obs. a menos antes do filtro de variáveis | Luciano |
| 2026-12-24 | 1 | D6. y=1 se houver crise observada na janela, mesmo com outro ano da janela ausente | Uma crise observada basta para definir o rótulo. Sem efeito no caso base, medido pelo auditor | Luciano |
| 2026-12-24 | 1 | D7. Médias globais usam os outros países com dado no ano, inclusive os que estão fora da amostra naquele ano | Exigir os 17 daria 579/9/5 e 512/9/5 | Luciano |
| 2026-12-24 | 1 | D8. Crédito/PIB como diferença simples em dois anos; imóveis reais como variação percentual em dois anos | A SPEC não define a forma. Não altera as contagens, mas altera a variável | Luciano |
| 2026-12-24 | 1 | D9. Inflação em um ano | A SPEC não define o prazo. Dois anos não altera as contagens | Luciano |
| 2026-12-24 | 1 | D10. Valores suspeitos mantidos sem correção | Regra 4 do CLAUDE.md e limites do agente `dados` | Luciano |
| 2026-12-24 | 1 | D11. Ambiente em Python 3.12, versões em `requirements.txt` | SPEC, seção 8 | Luciano |
| 2026-12-24 | 1 | D12. Excluir as observações cuja variável própria usa dado posterior a `t` por construção da fonte: Finlândia 1987-2013 (`stir`), Itália 1989 e Irlanda 1970 (`tloans`). Os valores atingidos saem também das médias dos outros países. Robustez: Finlândia com `stir` realinhada em um ano | Regra 1 do CLAUDE.md. Remove 24 obs. / 3 com y=1 no caso base, em cada conjunto (26 obs. com exclusão pós-crise de 2 anos), e perde a crise finlandesa de 1991. Robustez realinhada: 1715/129/68 e 1411/94/50 | Luciano |
| 2026-12-24 | 1 | D13. Em `t+2` (Itália 1991, Irlanda 1972), o valor interpolado de `t` continua em uso | Em `t+2` o dado usado na interpolação já é passado; não há vazamento. Irlanda 1972 está na amostra; Itália 1991 está na janela pós-crise e só entra na média dos outros países | Luciano |
| 2026-12-24 | 3 | D14. Origens anuais T = 1970 a 2018. A cada origem, tudo é reajustado com `t <= T-h` e a previsão é feita para as observações de `t = T`. Métricas calculadas sobre o conjunto de todas as previsões fora da amostra | SPEC, seção 6. A primeira origem tem 43 crises no treino, então 1970 é mantido | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 3 | D15. Logit por máxima verossimilhança, sem penalização. Padronização com média e desvio só do treino. Falha de convergência ou separação é relatada, não contornada: a previsão da última iteração entra nas métricas, a origem é sinalizada e as métricas são repetidas sem ela para todos os modelos | SPEC, seções 4 e 5 | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 3 | D16. Ingênuo = proporção de y=1 no treino de cada origem | SPEC, seção 5 | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 3 | D17. Comparação principal: ingênuo, logit de crédito e logit principal na amostra principal. Comparação secundária: os mesmos e o logit ampliado (7 variáveis), todos na amostra ampliada, inclusive no treino | SPEC, seção 4: mesma amostra | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 3 | D18. Bootstrap de blocos móveis de anos de previsão, com todos os países do ano: blocos de 5 anos, 2.000 réplicas, semente 20261224, intervalo percentil de 90%, sem reestimar modelos. Réplica sem y=1 é descartada, sorteada de novo e contada. Com anos retirados, os blocos são formados na sequência dos anos restantes. O AUROC do ingênuo é sempre mostrado ao lado, porque pode diferir de 0,5 no conjunto das origens. Diferenças entre modelos são pareadas. Sensibilidade: blocos de 3 e de 10 anos | SPEC, seção 6, não fixa o tamanho do bloco | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 3 | D19. Sem 2007-2008: retirar da avaliação todos os anos cuja janela futura inclui 2007 ou 2008 (t = 2005 a 2007; com h=3, 2004 a 2007). Diagnóstico adicional: só origens T <= 2006-h (2004 com h=2; 2003 com h=3), em que esse episódio não está no treino nem na avaliação | SPEC, seção 6 | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 3 | D20. PR-AUC = precisão média. Calibração em 5 grupos por quantis da probabilidade prevista, com contagens; valores empatados ficam no mesmo grupo, mesmo que restem menos de 5 | SPEC, seção 6 | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 3 | D21. Lista fechada de robustezes: h=3; pós-crise de 2 anos; Finlândia realinhada; winsorização em 1% e 99% das variáveis finais (depois das médias dos outros países), com limites só do treino. Valem para todos os modelos, inclusive o Random Forest. O critério de sucesso é avaliado apenas no caso base, amostra principal, blocos de 5 anos | Evita procurar especificações. A winsorização responde aos extremos vistos na Fase 2, antes de rodar modelos | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 4 | D22. Random Forest: 500 árvores, sem reponderação; grade `min_samples_leaf` em {5, 20, 50} e `max_features` em {1, 2}. Profundidade livre, critério gini, demais parâmetros no padrão. Escolha a cada origem, só no treino, por Brier sobre todas as observações de três blocos sucessivos de 10 anos que terminam em T-h, cada um previsto com treino até o início do bloco menos h. Com menos de 5 casos y=1 na validação, usa-se `min_samples_leaf`=20 e `max_features`=2, porque o Brier sem positivos só premia a menor probabilidade. Empate: maior `min_samples_leaf`, depois menor `max_features`. Semente 0 vale para o critério de sucesso; sensibilidade com sementes 1 a 5 | SPEC, seção 5 | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 4 | D23. Random Forest usa as quatro variáveis principais e roda só na amostra principal, a mesma do logit principal, no caso base e nas quatro robustezes. Comparações pareadas: com o logit principal (critério), o ingênuo e o logit de crédito, com os mesmos recortes e blocos da Fase 3. Com winsorização, os limites da validação interna vêm do treino de cada bloco. As sementes 1 a 5 refazem também a escolha de hiperparâmetros, só no caso base. O relatório mostra a escolha de cada origem e quantas usaram a regra dos 5 casos | SPEC, seção 7: comparação na mesma amostra | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 5 | D24. O gráfico de EUA, Reino Unido e Espanha (1995-2010) inclui previsões para anos fora da amostra de avaliação, como pós-crise, sinalizados e sem entrar nas métricas. Mostra ingênuo, logit principal e Random Forest | A linha teria lacunas justamente depois das crises | Autorização geral; aprovada pelo Luciano depois dos resultados |
| 2026-12-24 | 4 | D25. Teste posterior aos resultados: Random Forest com folhas de 100 e 200 acrescentadas à grade da D22 ({5, 20, 50, 100, 200} x {1, 2}). Todo o resto fica igual, inclusive a regra dos 5 casos. Caso base, sementes 0 a 5, blocos de 5 anos, três recortes; leitura pela semente 0. Não substitui o resultado oficial, seja qual for o resultado, e nenhuma outra grade será testada na v1 | De 1984 a 2006, a escolha ficou no limite da grade (folha 50, 1 variável). Desenho registrado antes de rodar o teste | Luciano |
| 2026-12-24 | v2, 1 | D26. População mínima de 1 milhão medida no próprio ano `t` | Q7. O último ano da série traria informação futura | Luciano |
| 2026-12-24 | v2, 1 | D27. Renda pela primeira classificação publicada de cada país | Q8. Leitura da SPEC_v2, seção 4. Entram 10 economias de alta renda, declaradas no relatório | Luciano |
| 2026-12-24 | v2, 1 | D28. Deflator ausente em `t`, `t-1` ou `t-2` exclui a observação; a crise limítrofe também exclui o ano de início e os quatro seguintes | Q9. Vai além da letra da spec. Leitura literal fica como cenário | Luciano |
| 2026-12-24 | v2, 1 | D29. O portão usa a contagem da seção 4; a contagem do período da seção 6 é sempre relatada ao lado | Q10 | Luciano |
| 2026-12-24 | v2, 1 | D30. Síria: `FD.AST.PRVT.GD.ZS` dividido por 100 em todos os anos. Robustez: excluir a Síria | Q11. O PIB do WDI está na libra nova (100 antigas = 1 nova, nota do próprio WDI) e o crédito, na antiga. Conversão de unidade por fator oficial, conferida com o FMI. Vale para o arquivo com o hash fixado; se a fonte corrigir a série, o fator sai | Luciano |
| 2026-12-24 | v2, 1 | D31. Irã excluído por inteiro | Q12. O ano fiscal termina em março e `t` inclui meses de `t+1`: regra inviolável 1, precedente D12 | Luciano |
| 2026-12-24 | v2, 1 | D32. Excluídos o Zimbábue com `t` até 2005 e o Equador com `t` de 1988 a 1995. Robustez: manter o Zimbábue | Q15. PIB convertido por câmbio: o deflator não mede a inflação local e o filtro de 40% não funciona. Custa a crise do Zimbábue de 1995 | Luciano |
| 2026-12-24 | v2, 1 | D33. Kuwait excluído em `t` = 2020 e 2021 | Q16. O crédito cai 95% em 2020 na própria fonte; a janela de dois anos cruza a quebra | Luciano |
| 2026-12-24 | v2, 1 | D34. Quebras de série conhecidas ficam no caso base e saem só como robustez, em `t` = ano da quebra e o seguinte: Coreia 2001, Malásia 1990 e 1992, Nova Zelândia 1988, Hungria 1987, África do Sul 2002, Trinidad e Tobago 2001, Polônia 2002 e 2004, Tajiquistão 2004 | Q16. A busca de quebras não foi exaustiva; retirá-las do caso base seria seletivo | Luciano |
| 2026-12-24 | v2, 1 | D35. Angola, Gana e República do Congo com os anos da Tabela A1 | Q13. Não altera as contagens | Luciano |
| 2026-12-24 | v2, 1 | D36. Corrigido o texto da SPEC_v2, seção 2, sobre o início da série do BIS para o Brasil | Q14 | Luciano |
| 2026-12-24 | v2, 1 | D37. El Salvador excluído em `t` = 1986 e 1987 | Q17. PIB e crédito em dólar: a desvalorização de 1986 distorce a variação de dois anos. Os outros anos em dólar, até 2000, ficam. Não perde crise | Luciano |
| 2026-12-24 | v2, 1 | D38. Kuwait mantido em `t` = 2022 e 2023 | Q18. A variável só usa valores posteriores à quebra | Luciano |
| 2026-12-24 | v2, 1 | D39. A robustez da D34 passa a incluir Quirguistão 2007, Jordânia 2008 e a recuperação do Tajiquistão (`t` = 2006 e 2007) | Q19 | Luciano |
| 2026-12-24 | v2, 1 | D40. Seção 4 da SPEC_v2 cita a correção da Síria, as exclusões e o tratamento das quebras | Q20. A spec dizia que nada era corrigido | Luciano |
| 2026-12-24 | v2, 1 | D41. Nicarágua mantida no caso base. Robustez: sem `t` = 1979, 1980, 1983 e 1984 | Q21. Saltos sem causa encontrada, presentes também no FMI | Luciano |
| 2026-12-24 | v2, 3 | D42. Desenho da Fase 3 como descrito na Q22, com a robustez da D41 acrescentada à lista fechada | Q22. Fixado antes de rodar qualquer modelo da v2 | Luciano |
| 2026-12-25 | v2, 3 | D43. As sete regras da Q23 completam o desenho da Fase 3 (D42) | Q23. Lacunas apontadas pelo auditor; aprovadas como propostas, antes de rodar qualquer modelo da v2 | Luciano |
| 2026-12-25 | v2, 3 | D44. (a) O cenário `x_sem_alta_renda`, hoje `r_sem_alta_renda`, entra na lista fechada de robustezes da Fase 3: sem os países de alta renda na primeira classificação (critério da D27), aplicado aos emergentes no treino e na avaliação. 2462/83/46/39. (b) O relatório da Fase 3 declara que, em simulação com dados fictícios, o critério do AUROC dentro do ano passou em 10% a 12% dos casos sem sinal, acima dos 5% nominais. O critério não muda | (a) Dez economias de alta renda somam 346 das 2808 observações do caso base (Q8). O critério de sucesso continua só no caso base. (b) Resultado informado pelo Luciano; o código da simulação não está neste repositório. Registrada antes de rodar qualquer modelo da v2 | Luciano |

D26 a D44 foram aprovadas antes de rodar qualquer modelo da v2. Contagem esperada do caso base: 2808/85/47/40 (2810/86/47/40 antes da D37).

D14 a D24 foram fixadas antes de rodar qualquer modelo. D15, D18 a D22 e D24 foram completadas depois do parecer da Fase 2, também antes de qualquer modelo. D23 foi completada depois da Fase 3 e antes de rodar o Random Forest.

**Autorização geral (2026-12-24):** o Luciano pediu para seguir sem parar entre as fases e aprovar automaticamente. As decisões tomadas a partir daqui sem consulta a ele aparecem como "Autorização geral". Ele as revisou e aprovou todas (D14 a D24) em 2026-12-24, sem alterações. As regras invioláveis, a SPEC e o critério de sucesso não foram alterados por essa autorização.

## Questões abertas (Fase 1)

Investigação de 2026-12-24, pedida pelo Luciano. Detalhe em `reports/amostra_interpolacoes.md`. Contagens em observações / y=1 / crises.

- **Q1. Valores da fonte que usam dado posterior a `t`.** Contrariam a regra 1 do CLAUDE.md e a seção 4 da SPEC.
  - `stir` da Finlândia, 1987-2013: adiantado em um ano. Nota na p. 64 da documentação; igual a Holanda, Portugal e Irlanda em t+1 em todos os anos de 1998 a 2013. O auditor comparou com a série do FRED citada na nota e a igualdade com t+1 vale nos 27 anos. Atinge também a média da inclinação dos demais países em 1987-2013 (352 obs. no principal, 349 no ampliado).
  - `tloans` da Itália em 1989 e da Irlanda em 1970: interpolados com o ano seguinte.
  - Sem as 24 observações atingidas: principal 1694/127/67, ampliado 1390/92/49. Perde-se a crise finlandesa de 1991.
  - **Resolvida pela D12.**
- **Q2. Só na documentação.** Japão, 1985 e 1992, e Irlanda, 1968: a nota descreve médias com o ano seguinte, mas a base não as reproduz. 3 obs., sem y=1.
- **Q3. Holanda, `hpnom`, anos ímpares de 1871 a 1969.** Padrão compatível com dado bienal interpolado, não documentado. 23 obs. do ampliado, sem y=1.
- **Q4. Japão, 1993.** `tloans` sobe 16%, contra 2% em 1992 e 0,3% em 1994: possível quebra, sem nota na documentação.
- **Q5. Irlanda, 2018-2020.** PIB idêntico nos três anos. A observação de 2018 está na amostra rotulada.
- **Q6. Suíça, `stir` de 1987.** O valor (0,5625) aparece em janeiro e fevereiro de 1988 na série do banco central suíço, e em nenhum mês de 1987. Possível defasagem isolada, não confirmada. 1 obs., y=0. **Mantida na amostra e declarada, por decisão do Luciano.** De 1989 a 2020 a série é o valor de dezembro, sem defasagem, mas às vezes longe da média anual.
- **Limite do levantamento:** o auditor comparou `stir` e `ltrate` com séries do FRED, a partir de 1950 conforme o país, e só a Finlândia aparece adiantada de forma sistemática. Antes disso, e nas outras variáveis, uma defasagem sem nota pode não ter sido detectada.

## Questões abertas (v2, Fase 1)

Registradas em 2026-12-24, no portão da seção 4 da `SPEC_v2.md`. **Resolvidas pelo Luciano em 2026-12-24: ver D26 a D36.** O texto abaixo registra a situação antes da decisão. Contagens em observações / y=1 / crises avaliáveis / países com crise. Caso base: 2875/88/48/41, em 93 países. Detalhe em `reports/v2/amostra.md`.

- **Q7. População mínima.** Provisório: 1 milhão no próprio ano `t`. No primeiro ano da série: 2417/82/45/38. No último ano: 3009/90/49/42, com informação futura.
- **Q8. Primeira classificação de renda.** Provisório: a primeira de cada país. Só a primeira publicada (FY89, dados de 1987): 2348/72/39/33. Nas duas, 10 economias de alta renda entram (348 obs.), e Índia, China, Indonésia e outras saem por baixa renda. Sem as de alta renda: 2527/86/47/40.
- **Q9. Deflator ausente e crise limítrofe.** Provisório: deflator ausente exclui, e a limítrofe também exclui o ano de início e os quatro seguintes. As duas opções vão além da letra da spec. Leitura literal das duas: 2935/90/48/41.
- **Q10. Contagem do portão.** Pela seção 4 (crises na amostra): 48 em 41, e as 24 combinações de Q7 a Q9 passam (mínimo 37 em 31). Só no período de avaliação da seção 6 (T = 1988): 36 em 34, e 12 das 24 ficam abaixo de 30 (mínimo 25 em 24).
- **Q11. Síria.** Crédito de até 2.194% do PIB, provável erro na fonte. 43 obs., todas y=0; o desvio-padrão da variável vai de 0,082 para 0,246 com elas. Sem a Síria: 2832/88/48/41.
- **Q12. Irã.** O ano fiscal termina em março, e o dado de `t` inclui meses de `t+1`. Conflita com a regra inviolável 1; a D12 é o precedente. 40 obs., todas y=0. Sem o Irã: 2835/88/48/41. Sem Síria e Irã: 2792/88/48/41.
- **Q13. Anos divergentes no artigo.** Angola, Gana e República do Congo têm anos diferentes na Tabela A1 e nas Tabelas 1 e A2. Provisório: A1. As contagens não mudam.
- **Q14. Texto da `SPEC_v2.md`, seção 2.** A série do BIS para o Brasil começa no 4º trimestre de 1993 em moeda local, mas só no 1º de 1996 em % do PIB. Corrigir a spec depende de aprovação.
- **Saltos na fonte.** 48 saltos de crédito acima de 30 p.p. alimentam a amostra, 37 deles da Síria. Em alguns países, o BIS não mostra o salto, o que sugere quebra na série do Banco Mundial. Nada foi corrigido. A série do FMI foi consultada depois: ver Q11, Q15 e Q16.
- **Investigação com o FMI (2026-12-24, a pedido do Luciano).** Nada mudou na amostra. Detalhe em `reports/v2/investigacao_fmi.md`.
  - **Q11, causa encontrada.** O PIB da Síria no WDI está na libra nova (100 antigas = 1 nova, desde 1/1/2026), e o crédito, na antiga. Opções: dividir a razão por 100 (2875/88/48/41, desvio-padrão 0,081) ou excluir (2832/88/48/41).
  - **Q15. PIB convertido por câmbio.** No Equador (1988 a 1995, 8 obs., y=0) e no Zimbábue (até 2005, 15 obs., duas y=1, uma crise), o deflator não mede a inflação local, e o filtro de 40% não funciona. Sem os dois, com a Síria corrigida e sem o Irã: 2812/86/47/40.
  - **Q16. Kuwait 2020 e quebras de série.** O crédito do Kuwait cai 95% em 2020 na própria fonte: excluir `t` = 2020 e 2021 (2 obs., y=0) leva a 2810/86/47/40. Outras 19 obs., todas y=0, cruzam quebras conhecidas em 8 países: retirá-las como robustez dá 2791/86/47/40.
- **Q17. El Salvador.** PIB e crédito em dólar até 2000, como no Equador; a desvalorização de 1986 distorce `t` = 1986 e 1987 (este com y=1). Está na amostra. Sem os dois: 2808/85/47/40. Sem todo `t` até 2000: 2783/84/46/39. **Resolvida: D37.**
- **Q18. Kuwait 2022 e 2023.** A variável usa só valores posteriores à quebra de 2020, com outra cobertura. 2 obs., y=0. **Resolvida: D38.**
- **Q19. Robustez da D34.** Acrescentar Quirguistão 2007 e Jordânia 2008, e, quando a série cai e volta, também os anos da recuperação (Tajiquistão, `t` = 2006 e 2007). Todas y=0. **Resolvida: D39.**
- **Q20. Seção 4 da SPEC_v2.** Citar D30 a D33, porque hoje ela diz que saltos não são corrigidos. **Resolvida: D40.**
- **Q21. Nicarágua, 1979 e 1983.** O crédito nominal sobe 80% e cai 41% em um ano, também na série do FMI. Causa não encontrada. Atinge `t` = 1979, 1980, 1983 e 1984, todas y=0. O país responde por 24% da soma de quadrados da variável na primeira janela de treino dos emergentes. **Resolvida: D41.**
- **Q22. Desenho da Fase 3.** Fixado antes de rodar qualquer modelo. **Aprovado: D42.**
  - Origens T = 1988 a 2023, iguais para todos os modelos e robustezes; tudo reajustado a cada origem. As datas da JST acabam em `t` = 2018, então o treino das avançadas para de crescer em T = 2020.
  - Avançadas: a amostra principal da v1 (1694/127/67).
  - AUROC dentro do ano: junta os pares de todos os anos, empate vale 1/2; anos sem as duas classes não entram.
  - Bootstrap: D18 (blocos móveis de 5 anos, 2.000 réplicas, semente 20261224), com pares só dentro da mesma cópia do ano. Por país, como robustez: sorteio de países inteiros.
  - Modelo C: inclinação comum, intercepto próprio, sem pesos. Estimação como na D15.
  - Sinal do coeficiente relatado por origem; se for negativo, A, B e C deixam de ordenar igual.
  - "Melhor entre A, B e C": A, salvo se B ou C passar no teste de 95%; se os dois passarem, o de menor Brier.
  - Alertas: probabilidade prevista de ao menos 10% e 20%; crise captada = ao menos um alerta em um dos dois anos anteriores.
  - Recorte sem `t` de 1995 a 1997 só na avaliação. Recorte sem 2007-2008 como diagnóstico, fora do critério.
  - PR-AUC e calibração como na D20.
  - Robustezes, lista fechada: limítrofe como crise, inflação de 25%, sem Síria, mantém Zimbábue, sem quebras, sem os quatro anos da Nicarágua (D41), sem alta renda (D44), h=3, pós-crise de 2 anos, winsorização de 1% e 99% só no treino e bootstrap por país. O critério de sucesso vale só para o caso base.
- **Q23. Lacunas da Q22,** apontadas pelo auditor em 2026-12-24. Proposta da sessão principal, fechada antes de rodar qualquer modelo. **Aprovada: D43.**
  - h=3 e pós-crise de 2 anos valem para os dois grupos, no treino e na avaliação.
  - Winsorização: limites do treino de cada modelo (no C, dos dois grupos juntos), aplicados também às observações previstas.
  - Recorte sem 2007-2008: como na D19, inclusive o diagnóstico pré-2007.
  - Bootstrap por país: 2.000 réplicas, semente e percentis da D18.
  - Réplica sem y=1, ou sem nenhum par válido no AUROC dentro do ano: descartada, sorteada de novo e contada, como na D18.
  - Blocos de 3 e 10 anos: só como sensibilidade do caso base, como na D18.
  - Com h=3: última origem 2022, crise captada nos três anos anteriores e recorte asiático sem `t` de 1994 a 1997.

## Auditoria

| Data | Fase | Parecer | Ressalvas |
|---|---|---|---|
| 2026-12-24 | 1 | Aprovado com ressalvas; nenhum problema bloqueante | Interpolações na fonte, Japão 1993 e Holanda não relatados; texto impreciso sobre h=3. Tratadas depois em `reports/amostra_interpolacoes.md` e `src/load.py`. A defasagem da Finlândia não foi vista nessa auditoria; foi achada depois pela sessão principal e recalculada por `dados` |
| 2026-12-24 | 1 (após a D12) | Aprovado com ressalvas; nenhum problema bloqueante. Contagens recalculadas sem diferença | Suíça 1987 (Q6) e textos desatualizados. Textos corrigidos pela sessão principal depois do parecer, sem alterar nenhum número da amostra |
| 2026-12-24 | 2 | Aprovado com ressalvas; nenhum problema bloqueante. Variáveis, alvo e contagens recalculados sem diferença | Testes não detectam preenchimento de `gdp`, `ltrate` e `ca`, nem a retirada de três validações de entrada: enviados ao agente `testes`. Lacunas em D14 a D24: fechadas acima |
| 2026-12-24 | 3 | Aprovado com ressalvas; nenhum problema bloqueante. Previsões, métricas e intervalos refeitos sem divergência; critério "há sinal" atendido na leitura literal | Sem 2007-2008, o resultado é inconclusivo e depende do tamanho do bloco. Faltam testes das colunas de convergência, de `src/fase3.py` e da calibração. Dois trechos da leitura a corrigir |
| 2026-12-24 | 4 | Aprovado com ressalvas; nenhum problema bloqueante. Seleção, previsões, métricas e intervalos refeitos sem divergência; critério "ML agrega valor" não atendido, nas três condições | `src/fase4.py` sem testes e trechos da leitura imprecisos: corrigidos depois do parecer, sem alterar números. A regra dos 5 casos (D22) pode prejudicar o Random Forest: vale em 14 das 49 origens |
| 2026-12-24 | 5 | Aprovado com ressalvas; nenhum problema bloqueante. Números do README, previsões do gráfico e instalação em ambiente novo conferidos | Quatro ajustes de texto no README e teste de `src/fase5.py`: feitos depois do parecer, sem nova auditoria. O repositório git (SPEC, seção 8, item 1) foi criado depois do parecer; por isso o histórico não comprova a ordem entre desenho e resultados |
| 2026-12-24 | v2, 1 | Aprovado com ressalvas; nenhum problema bloqueante. Caso base, alternativas e datas de crise refeitos com código próprio, sem diferença | Nove ressalvas de texto, registro e ambiente: tratadas depois do parecer, sem mudar o caso base e sem nova auditoria. As decisões pendentes estão em Q7 a Q14 |
| 2026-12-24 | v2, 1 (após D26 a D36) | Aprovado com ressalvas; nenhum problema bloqueante. Caso base, 15 cenários e 24 combinações refeitos sem diferença; séries do FMI baixadas de novo | El Salvador, Kuwait, lista de quebras e texto da spec: Q17 a Q20. Erro sobre Chipre e omissões na investigação do FMI: corrigidos depois do parecer, sem mudar a amostra |
| 2026-12-24 | v2, 2 | Aprovado com ressalvas; nenhum problema bloqueante. Painéis refeitos dos brutos em 12 cenários e nas avançadas, sem diferença; 53 de 64 erros introduzidos foram detectados pelos testes | Lacunas nos testes e dois textos: corrigidos depois do parecer, sem nova auditoria. Nicarágua: Q21 |
| 2026-12-24 | v2, 1 e 2 (após D37 a D42) | Aprovado com ressalvas; nenhum problema bloqueante. 16 cenários e 24 combinações refeitos dos brutos, sem diferença; 24 de 30 erros introduzidos foram detectados pelos testes | Desenho da Fase 3 com lacunas: Q23. Testes de `load.py` e textos: corrigidos depois do parecer, sem nova auditoria e sem mudar a amostra |

Os agentes `dados` e `auditor` não estavam registrados na sessão. Foram executados por agentes genéricos instruídos a seguir `.claude/agents/`, nos modelos ali indicados; as restrições de ferramentas valeram só por instrução.

## Especificações testadas

Inclui as que não funcionaram. Nenhum modelo foi rodado nas Fases 1 e 2 da v1, nem nas Fases 1 e 2 da v2.

| Data | Fase | Especificação | Amostra (obs. / crises) | AUROC | Brier | Observação |
|---|---|---|---|---|---|---|
| 2026-12-24 | 3 | Ingênuo; Caso base (h=2, pós-crise 4); amostra principal | 732 / 24 | 0,167 [0,083; 0,414] | 0,06086 [0,02684; 0,12133] | AUROC / Brier sem 2007-08: 0,344 / 0,0319; pré-2007: 0,397 / 0,0379 |
| 2026-12-24 | 3 | Logit de crédito; Caso base (h=2, pós-crise 4); amostra principal | 732 / 24 | 0,700 [0,595; 0,780] | 0,05623 [0,02809; 0,10686] | AUROC / Brier sem 2007-08: 0,718 / 0,0317; pré-2007: 0,701 / 0,0374 |
| 2026-12-24 | 3 | Logit principal; Caso base (h=2, pós-crise 4); amostra principal | 732 / 24 | 0,716 [0,605; 0,801] | 0,05459 [0,02559; 0,10770] | AUROC / Brier sem 2007-08: 0,732 / 0,0287; pré-2007: 0,687 / 0,0345 |
| 2026-12-24 | 3 | Ingênuo; Caso base (h=2, pós-crise 4); amostra ampliada | 707 / 24 | 0,149 [0,084; 0,351] | 0,06278 [0,02641; 0,12559] | AUROC / Brier sem 2007-08: 0,287 / 0,0320; pré-2007: 0,360 / 0,0386 |
| 2026-12-24 | 3 | Logit de crédito; Caso base (h=2, pós-crise 4); amostra ampliada | 707 / 24 | 0,698 [0,589; 0,772] | 0,05772 [0,02761; 0,11089] | AUROC / Brier sem 2007-08: 0,710 / 0,0317; pré-2007: 0,698 / 0,0379 |
| 2026-12-24 | 3 | Logit principal; Caso base (h=2, pós-crise 4); amostra ampliada | 707 / 24 | 0,706 [0,592; 0,795] | 0,05708 [0,02627; 0,11190] | AUROC / Brier sem 2007-08: 0,723 / 0,0298; pré-2007: 0,676 / 0,0360 |
| 2026-12-24 | 3 | Logit ampliado; Caso base (h=2, pós-crise 4); amostra ampliada | 707 / 24 | 0,697 [0,589; 0,788] | 0,05775 [0,02637; 0,11392] | AUROC / Brier sem 2007-08: 0,721 / 0,0300; pré-2007: 0,675 / 0,0364 |
| 2026-12-24 | 3 | Ingênuo; Horizonte h=3; amostra principal | 715 / 24 | 0,150 [0,088; 0,342] | 0,09089 [0,04505; 0,16973] | AUROC / Brier sem 2007-08: 0,290 / 0,0506; pré-2007: 0,335 / 0,0584 |
| 2026-12-24 | 3 | Logit de crédito; Horizonte h=3; amostra principal | 715 / 24 | 0,696 [0,615; 0,767] | 0,08180 [0,04705; 0,14273] | AUROC / Brier sem 2007-08: 0,714 / 0,0504; pré-2007: 0,703 / 0,0575 |
| 2026-12-24 | 3 | Logit principal; Horizonte h=3; amostra principal | 715 / 24 | 0,737 [0,635; 0,798] | 0,07945 [0,04318; 0,14474] | AUROC / Brier sem 2007-08: 0,728 / 0,0466; pré-2007: 0,688 / 0,0547 |
| 2026-12-24 | 3 | Ingênuo; Horizonte h=3; amostra ampliada | 690 / 24 | 0,162 [0,094; 0,325] | 0,09400 [0,04442; 0,17714] | AUROC / Brier sem 2007-08: 0,255 / 0,0508; pré-2007: 0,312 / 0,0594 |
| 2026-12-24 | 3 | Logit de crédito; Horizonte h=3; amostra ampliada | 690 / 24 | 0,695 [0,611; 0,760] | 0,08399 [0,04651; 0,14796] | AUROC / Brier sem 2007-08: 0,706 / 0,0505; pré-2007: 0,699 / 0,0584 |
| 2026-12-24 | 3 | Logit principal; Horizonte h=3; amostra ampliada | 690 / 24 | 0,729 [0,627; 0,790] | 0,08195 [0,04298; 0,14939] | AUROC / Brier sem 2007-08: 0,722 / 0,0470; pré-2007: 0,681 / 0,0554 |
| 2026-12-24 | 3 | Logit ampliado; Horizonte h=3; amostra ampliada | 690 / 24 | 0,718 [0,623; 0,783] | 0,08330 [0,04319; 0,15222] | AUROC / Brier sem 2007-08: 0,718 / 0,0471; pré-2007: 0,675 / 0,0558 |
| 2026-12-24 | 3 | Ingênuo; Exclusão pós-crise de 2 anos; amostra principal | 780 / 24 | 0,178 [0,085; 0,447] | 0,05745 [0,02522; 0,11326] | AUROC / Brier sem 2007-08: 0,370 / 0,0302; pré-2007: 0,426 / 0,0366 |
| 2026-12-24 | 3 | Logit de crédito; Exclusão pós-crise de 2 anos; amostra principal | 780 / 24 | 0,708 [0,605; 0,787] | 0,05306 [0,02603; 0,10017] | AUROC / Brier sem 2007-08: 0,727 / 0,0298; pré-2007: 0,707 / 0,0361 |
| 2026-12-24 | 3 | Logit principal; Exclusão pós-crise de 2 anos; amostra principal | 780 / 24 | 0,681 [0,572; 0,796] | 0,05239 [0,02354; 0,10331] | AUROC / Brier sem 2007-08: 0,733 / 0,0269; pré-2007: 0,681 / 0,0336 |
| 2026-12-24 | 3 | Ingênuo; Exclusão pós-crise de 2 anos; amostra ampliada | 755 / 24 | 0,149 [0,081; 0,354] | 0,05902 [0,02452; 0,11763] | AUROC / Brier sem 2007-08: 0,293 / 0,0301; pré-2007: 0,377 / 0,0371 |
| 2026-12-24 | 3 | Logit de crédito; Exclusão pós-crise de 2 anos; amostra ampliada | 755 / 24 | 0,705 [0,600; 0,780] | 0,05429 [0,02545; 0,10310] | AUROC / Brier sem 2007-08: 0,720 / 0,0296; pré-2007: 0,704 / 0,0365 |
| 2026-12-24 | 3 | Logit principal; Exclusão pós-crise de 2 anos; amostra ampliada | 755 / 24 | 0,688 [0,574; 0,795] | 0,05406 [0,02380; 0,10646] | AUROC / Brier sem 2007-08: 0,728 / 0,0277; pré-2007: 0,671 / 0,0346 |
| 2026-12-24 | 3 | Logit ampliado; Exclusão pós-crise de 2 anos; amostra ampliada | 755 / 24 | 0,681 [0,572; 0,794] | 0,05449 [0,02398; 0,10730] | AUROC / Brier sem 2007-08: 0,734 / 0,0278; pré-2007: 0,678 / 0,0349 |
| 2026-12-24 | 3 | Ingênuo; Finlândia realinhada; amostra principal | 753 / 25 | 0,167 [0,085; 0,387] | 0,06159 [0,02773; 0,11875] | AUROC / Brier sem 2007-08: 0,320 / 0,0337; pré-2007: 0,372 / 0,0402 |
| 2026-12-24 | 3 | Logit de crédito; Finlândia realinhada; amostra principal | 753 / 25 | 0,702 [0,595; 0,781] | 0,05704 [0,02902; 0,10509] | AUROC / Brier sem 2007-08: 0,723 / 0,0335; pré-2007: 0,709 / 0,0397 |
| 2026-12-24 | 3 | Logit principal; Finlândia realinhada; amostra principal | 753 / 25 | 0,734 [0,621; 0,819] | 0,05445 [0,02595; 0,10474] | AUROC / Brier sem 2007-08: 0,754 / 0,0298; pré-2007: 0,712 / 0,0359 |
| 2026-12-24 | 3 | Ingênuo; Finlândia realinhada; amostra ampliada | 728 / 25 | 0,171 [0,091; 0,341] | 0,06349 [0,02723; 0,12333] | AUROC / Brier sem 2007-08: 0,265 / 0,0340; pré-2007: 0,334 / 0,0411 |
| 2026-12-24 | 3 | Logit de crédito; Finlândia realinhada; amostra ampliada | 728 / 25 | 0,700 [0,591; 0,772] | 0,05854 [0,02871; 0,10898] | AUROC / Brier sem 2007-08: 0,715 / 0,0336; pré-2007: 0,705 / 0,0404 |
| 2026-12-24 | 3 | Logit principal; Finlândia realinhada; amostra ampliada | 728 / 25 | 0,725 [0,610; 0,810] | 0,05699 [0,02705; 0,10908] | AUROC / Brier sem 2007-08: 0,742 / 0,0312; pré-2007: 0,700 / 0,0377 |
| 2026-12-24 | 3 | Logit ampliado; Finlândia realinhada; amostra ampliada | 728 / 25 | 0,719 [0,609; 0,809] | 0,05757 [0,02697; 0,11076] | AUROC / Brier sem 2007-08: 0,743 / 0,0313; pré-2007: 0,701 / 0,0380 |
| 2026-12-24 | 3 | Ingênuo; Winsorização 1%/99%; amostra principal | 732 / 24 | 0,167 [0,083; 0,414] | 0,06086 [0,02684; 0,12133] | AUROC / Brier sem 2007-08: 0,344 / 0,0319; pré-2007: 0,397 / 0,0379 |
| 2026-12-24 | 3 | Logit de crédito; Winsorização 1%/99%; amostra principal | 732 / 24 | 0,698 [0,592; 0,779] | 0,05801 [0,02837; 0,11198] | AUROC / Brier sem 2007-08: 0,716 / 0,0320; pré-2007: 0,701 / 0,0375 |
| 2026-12-24 | 3 | Logit principal; Winsorização 1%/99%; amostra principal | 732 / 24 | 0,723 [0,615; 0,806] | 0,05650 [0,02563; 0,11332] | AUROC / Brier sem 2007-08: 0,733 / 0,0288; pré-2007: 0,690 / 0,0346 |
| 2026-12-24 | 3 | Ingênuo; Winsorização 1%/99%; amostra ampliada | 707 / 24 | 0,149 [0,084; 0,351] | 0,06278 [0,02641; 0,12559] | AUROC / Brier sem 2007-08: 0,287 / 0,0320; pré-2007: 0,360 / 0,0386 |
| 2026-12-24 | 3 | Logit de crédito; Winsorização 1%/99%; amostra ampliada | 707 / 24 | 0,698 [0,589; 0,772] | 0,05947 [0,02809; 0,11557] | AUROC / Brier sem 2007-08: 0,710 / 0,0321; pré-2007: 0,698 / 0,0380 |
| 2026-12-24 | 3 | Logit principal; Winsorização 1%/99%; amostra ampliada | 707 / 24 | 0,715 [0,601; 0,796] | 0,05881 [0,02597; 0,11742] | AUROC / Brier sem 2007-08: 0,721 / 0,0298; pré-2007: 0,676 / 0,0357 |
| 2026-12-24 | 3 | Logit ampliado; Winsorização 1%/99%; amostra ampliada | 707 / 24 | 0,710 [0,592; 0,785] | 0,05890 [0,02543; 0,11857] | AUROC / Brier sem 2007-08: 0,708 / 0,0296; pré-2007: 0,662 / 0,0357 |
| 2026-12-24 | 3 | Todas as 35 especificações acima; intervalos do caso base também com blocos de 3 e 10 anos (D18) | as mesmas | ver `reports/fase3_resultados.md`, seção 5 | idem | Sensibilidade; não altera estimativas pontuais |
| 2026-12-24 | 4 | Random Forest; Caso base (h=2, pós-crise 4); amostra principal; semente 0 | 732 / 24 | 0,703 [0,574; 0,774] | 0,06035 [0,03044; 0,11334] | AUROC RF - principal -0,013 [-0,082; +0,033]. AUROC / Brier sem 2007-08: 0,666 / 0,0349; pré-2007: 0,639 / 0,0416 |
| 2026-12-24 | 4 | Random Forest; Horizonte h=3; amostra principal; semente 0 | 715 / 24 | 0,664 [0,570; 0,747] | 0,08870 [0,04881; 0,15736] | AUROC RF - principal -0,073 [-0,103; -0,019]. AUROC / Brier sem 2007-08: 0,674 / 0,0532; pré-2007: 0,651 / 0,0623 |
| 2026-12-24 | 4 | Random Forest; Exclusão pós-crise de 2 anos; amostra principal; semente 0 | 780 / 24 | 0,719 [0,584; 0,791] | 0,05618 [0,02752; 0,10532] | AUROC RF - principal +0,038 [-0,073; +0,107]. AUROC / Brier sem 2007-08: 0,674 / 0,0322; pré-2007: 0,648 / 0,0393 |
| 2026-12-24 | 4 | Random Forest; Finlândia realinhada; amostra principal; semente 0 | 753 / 25 | 0,721 [0,582; 0,791] | 0,06058 [0,03090; 0,11004] | AUROC RF - principal -0,013 [-0,088; +0,039]. AUROC / Brier sem 2007-08: 0,679 / 0,0366; pré-2007: 0,655 / 0,0437 |
| 2026-12-24 | 4 | Random Forest; Winsorização 1%/99%; amostra principal; semente 0 | 732 / 24 | 0,703 [0,574; 0,774] | 0,06035 [0,03044; 0,11334] | AUROC RF - principal -0,020 [-0,082; +0,023]. AUROC / Brier sem 2007-08: 0,666 / 0,0349; pré-2007: 0,639 / 0,0416 |
| 2026-12-24 | 4 | Random Forest; Caso base (h=2, pós-crise 4); amostra principal; semente 1 | 732 / 24 | 0,705 [0,570; 0,775] | 0,06017 [0,03047; 0,11272] | AUROC RF - principal -0,012 [-0,081; +0,033]. AUROC / Brier sem 2007-08: 0,667 / 0,0349; pré-2007: 0,640 / 0,0416 |
| 2026-12-24 | 4 | Random Forest; Caso base (h=2, pós-crise 4); amostra principal; semente 2 | 732 / 24 | 0,710 [0,575; 0,778] | 0,05999 [0,03022; 0,11274] | AUROC RF - principal -0,006 [-0,079; +0,038]. AUROC / Brier sem 2007-08: 0,673 / 0,0347; pré-2007: 0,647 / 0,0414 |
| 2026-12-24 | 4 | Random Forest; Caso base (h=2, pós-crise 4); amostra principal; semente 3 | 732 / 24 | 0,705 [0,574; 0,773] | 0,06012 [0,03056; 0,11277] | AUROC RF - principal -0,011 [-0,082; +0,033]. AUROC / Brier sem 2007-08: 0,666 / 0,0349; pré-2007: 0,639 / 0,0416 |
| 2026-12-24 | 4 | Random Forest; Caso base (h=2, pós-crise 4); amostra principal; semente 4 | 732 / 24 | 0,717 [0,573; 0,791] | 0,05995 [0,03075; 0,11144] | AUROC RF - principal +0,001 [-0,084; +0,057]. AUROC / Brier sem 2007-08: 0,664 / 0,0351; pré-2007: 0,637 / 0,0419 |
| 2026-12-24 | 4 | Random Forest; Caso base (h=2, pós-crise 4); amostra principal; semente 5 | 732 / 24 | 0,705 [0,574; 0,776] | 0,06011 [0,03028; 0,11310] | AUROC RF - principal -0,011 [-0,082; +0,034]. AUROC / Brier sem 2007-08: 0,669 / 0,0347; pré-2007: 0,645 / 0,0413 |
| 2026-12-24 | 4 | Random Forest, caso base, semente 0: intervalos também com blocos de 3 e 10 anos (D18) | 732 / 24 | ver `reports/fase4_resultados.md`, seção 6 | idem | Sensibilidade; não altera estimativas pontuais |
| 2026-12-24 | 4 | **Diagnóstico do auditor, feito depois dos resultados e fora da lista fechada:** Random Forest, caso base, sem a regra dos 5 casos. Não substitui o resultado oficial | 732 / 24 | 0,716; diferença para o principal -0,000 [-0,071; +0,034] | diferença para o principal +0,00396 [+0,00094; +0,00828] | O critério continuaria não atendido |
| 2026-12-24 | 3 | **Diagnóstico do auditor, feito depois dos resultados e fora da lista fechada:** AUROC só entre países do mesmo ano, 411 pares, sem intervalo | 732 / 24 | principal 0,664; crédito 0,637 | não se aplica | Boa parte da ordenação vem de distinguir anos, não países |
| 2026-12-24 | 4 | **Teste posterior (D25), não oficial:** Random Forest com folhas de 100 e 200 na grade; caso base; semente 0 | 732 / 24 | 0,681 [0,549; 0,773] | 0,06177 [0,02945; 0,11834] | AUROC RF - principal -0,035 [-0,104; +0,035]. AUROC / Brier sem 2007-08: 0,650 / 0,0346; pré-2007: 0,618 / 0,0412. Critério não atendido |
| 2026-12-24 | 4 | **Teste posterior (D25), não oficial:** Random Forest com folhas de 100 e 200 na grade; caso base; semente 1 | 732 / 24 | 0,676 [0,552; 0,766] | 0,06175 [0,02936; 0,11827] | AUROC RF - principal -0,040 [-0,101; +0,019]. AUROC / Brier sem 2007-08: 0,655 / 0,0345; pré-2007: 0,622 / 0,0412. Critério não atendido |
| 2026-12-24 | 4 | **Teste posterior (D25), não oficial:** Random Forest com folhas de 100 e 200 na grade; caso base; semente 2 | 732 / 24 | 0,682 [0,558; 0,771] | 0,06166 [0,02927; 0,11813] | AUROC RF - principal -0,034 [-0,102; +0,031]. AUROC / Brier sem 2007-08: 0,654 / 0,0346; pré-2007: 0,621 / 0,0412. Critério não atendido |
| 2026-12-24 | 4 | **Teste posterior (D25), não oficial:** Random Forest com folhas de 100 e 200 na grade; caso base; semente 3 | 732 / 24 | 0,682 [0,556; 0,771] | 0,06168 [0,02936; 0,11817] | AUROC RF - principal -0,034 [-0,098; +0,029]. AUROC / Brier sem 2007-08: 0,655 / 0,0345; pré-2007: 0,623 / 0,0411. Critério não atendido |
| 2026-12-24 | 4 | **Teste posterior (D25), não oficial:** Random Forest com folhas de 100 e 200 na grade; caso base; semente 4 | 732 / 24 | 0,677 [0,549; 0,769] | 0,06202 [0,02942; 0,11874] | AUROC RF - principal -0,039 [-0,110; +0,029]. AUROC / Brier sem 2007-08: 0,647 / 0,0348; pré-2007: 0,613 / 0,0415. Critério não atendido |
| 2026-12-24 | 4 | **Teste posterior (D25), não oficial:** Random Forest com folhas de 100 e 200 na grade; caso base; semente 5 | 732 / 24 | 0,667 [0,539; 0,760] | 0,06201 [0,02943; 0,11902] | AUROC RF - principal -0,049 [-0,116; +0,016]. AUROC / Brier sem 2007-08: 0,643 / 0,0348; pré-2007: 0,610 / 0,0414. Critério não atendido |
