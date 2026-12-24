# Fase 4: Random Forest

Gerado por `python src/fase4.py`. Especificações fixadas em D21 a D23 antes de rodar o modelo.

500 árvores, quatro variáveis principais, amostra principal. Hiperparâmetros escolhidos a cada origem, só no treino, pelo Brier em três blocos de 10 anos em ordem temporal. Origens de 1970 a 2018 (2017 com h=3). Entre colchetes, IC de 90% por bootstrap de blocos móveis de 5 anos (2000 réplicas, semente 20261224), sem reestimar os modelos. AUROC e PR-AUC: maior é melhor. Brier: menor é melhor; diferença negativa favorece o primeiro modelo.

Dados: Jordà, Schularick e Taylor (2017), JST Macrohistory Database R6, CC BY-NC-SA 4.0.

## 3. Critério "ML agrega valor" (SPEC, seção 7)

Aplicado literalmente ao caso base, semente 0, blocos de 5 anos.

1. AUROC do Random Forest (0,7029) maior que o do logit principal (0,7161): **não**.
2. Brier do Random Forest (0,06035) menor que o do logit principal (0,05459): **não**.
3. IC de 90% da diferença de AUROC inteiramente acima de zero (-0,013 [-0,082; +0,033]): **não**.

Critério (as três condições): **não atendido**.

Diferença de Brier, para informação: +0,00576 [+0,00213; +0,00972].

## Leitura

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

## 1 e 2. Quatro modelos no caso base e diferenças pareadas

### Todas as origens

Avaliação: 732 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,167 [0,083; 0,414] | 0,041 [0,021; 0,092] | 0,06086 [0,02684; 0,12133] |
| Logit de crédito | 0,700 [0,595; 0,780] | 0,233 [0,068; 0,380] | 0,05623 [0,02809; 0,10686] |
| Logit principal | 0,716 [0,605; 0,801] | 0,290 [0,100; 0,439] | 0,05459 [0,02559; 0,10770] |
| Random Forest | 0,703 [0,574; 0,774] | 0,114 [0,046; 0,250] | 0,06035 [0,03044; 0,11334] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,549 [+0,229; +0,659] | +0,249 [+0,078; +0,388] | -0,00627 [-0,01501; +0,00015] |
| Logit de crédito - Ingênuo | +0,532 [+0,226; +0,612] | +0,192 [+0,044; +0,302] | -0,00463 [-0,01449; +0,00190] |
| Logit principal - Logit de crédito | +0,016 [-0,049; +0,081] | +0,057 [-0,046; +0,221] | -0,00164 [-0,00627; +0,00339] |
| Random Forest - Logit principal | -0,013 [-0,082; +0,033] | -0,176 [-0,278; -0,045] | +0,00576 [+0,00213; +0,00972] |
| Random Forest - Ingênuo | +0,536 [+0,185; +0,659] | +0,073 [+0,021; +0,167] | -0,00051 [-0,00787; +0,00488] |
| Random Forest - Logit de crédito | +0,003 [-0,088; +0,085] | -0,119 [-0,200; -0,001] | +0,00412 [-0,00031; +0,00911] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Random Forest: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier pior, IC exclui zero.
- Random Forest - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Random Forest - Logit de crédito: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.

### Sem 2007-2008

Avaliação: 683 observações, 21 com y=1, 11 crises, 46 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,344 [0,230; 0,585] | 0,024 [0,014; 0,048] | 0,03193 [0,01668; 0,05486] |
| Logit de crédito | 0,718 [0,424; 0,817] | 0,117 [0,016; 0,316] | 0,03167 [0,01980; 0,05047] |
| Logit principal | 0,732 [0,465; 0,844] | 0,271 [0,020; 0,497] | 0,02870 [0,01728; 0,04611] |
| Random Forest | 0,666 [0,396; 0,791] | 0,064 [0,017; 0,191] | 0,03491 [0,02164; 0,05473] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,388 [-0,077; +0,571] | +0,247 [+0,000; +0,451] | -0,00323 [-0,01037; +0,00241] |
| Logit de crédito - Ingênuo | +0,373 [-0,116; +0,548] | +0,093 [-0,003; +0,271] | -0,00026 [-0,00493; +0,00399] |
| Logit principal - Logit de crédito | +0,015 [-0,052; +0,105] | +0,154 [-0,027; +0,295] | -0,00297 [-0,00722; +0,00121] |
| Random Forest - Logit principal | -0,067 [-0,140; -0,001] | -0,207 [-0,337; -0,003] | +0,00621 [+0,00261; +0,01037] |
| Random Forest - Ingênuo | +0,322 [-0,128; +0,502] | +0,040 [-0,002; +0,148] | +0,00298 [-0,00149; +0,00716] |
| Random Forest - Logit de crédito | -0,052 [-0,127; +0,049] | -0,052 [-0,185; +0,014] | +0,00324 [-0,00077; +0,00727] |

- Ingênuo: o IC do AUROC inclui 0,5.
- Logit de crédito: o IC do AUROC inclui 0,5.
- Logit principal: o IC do AUROC inclui 0,5.
- Random Forest: o IC do AUROC inclui 0,5.
- Logit principal - Ingênuo: AUROC IC inclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit principal: AUROC pior, IC exclui zero; PR-AUC pior, IC exclui zero; Brier pior, IC exclui zero.
- Random Forest - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Origens pré-crise de 2007

Avaliação: 555 observações, 21 com y=1, 11 crises, 35 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,397 [0,261; 0,581] | 0,032 [0,023; 0,058] | 0,03786 [0,02184; 0,06629] |
| Logit de crédito | 0,701 [0,422; 0,807] | 0,139 [0,022; 0,387] | 0,03738 [0,02537; 0,06014] |
| Logit principal | 0,687 [0,409; 0,797] | 0,298 [0,023; 0,512] | 0,03451 [0,02371; 0,05470] |
| Random Forest | 0,639 [0,387; 0,755] | 0,072 [0,022; 0,254] | 0,04159 [0,02864; 0,06480] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,290 [-0,142; +0,475] | +0,266 [-0,005; +0,459] | -0,00335 [-0,01267; +0,00301] |
| Logit de crédito - Ingênuo | +0,304 [-0,131; +0,504] | +0,107 [-0,007; +0,340] | -0,00049 [-0,00663; +0,00418] |
| Logit principal - Logit de crédito | -0,014 [-0,085; +0,057] | +0,159 [-0,061; +0,295] | -0,00287 [-0,00810; +0,00235] |
| Random Forest - Logit principal | -0,048 [-0,084; +0,028] | -0,226 [-0,339; -0,001] | +0,00708 [+0,00258; +0,01177] |
| Random Forest - Ingênuo | +0,243 [-0,153; +0,428] | +0,041 [-0,006; +0,202] | +0,00373 [-0,00193; +0,00798] |
| Random Forest - Logit de crédito | -0,062 [-0,130; +0,045] | -0,067 [-0,247; +0,039] | +0,00421 [-0,00022; +0,00849] |

- Ingênuo: o IC do AUROC inclui 0,5.
- Logit de crédito: o IC do AUROC inclui 0,5.
- Logit principal: o IC do AUROC inclui 0,5.
- Random Forest: o IC do AUROC inclui 0,5.
- Logit principal - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier pior, IC exclui zero.
- Random Forest - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

## 4. Robustezes (D21)

Não entram no critério de sucesso.

### Horizonte h=3

Avaliação: 715 observações, 71 com y=1, 24 crises, 48 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,150 [0,088; 0,342] | 0,061 [0,033; 0,130] | 0,09089 [0,04505; 0,16973] |
| Logit de crédito | 0,696 [0,615; 0,767] | 0,297 [0,099; 0,471] | 0,08180 [0,04705; 0,14273] |
| Logit principal | 0,737 [0,635; 0,798] | 0,340 [0,170; 0,466] | 0,07945 [0,04318; 0,14474] |
| Random Forest | 0,664 [0,570; 0,747] | 0,161 [0,086; 0,304] | 0,08870 [0,04881; 0,15736] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,587 [+0,321; +0,679] | +0,279 [+0,130; +0,358] | -0,01145 [-0,02592; -0,00074] |
| Logit de crédito - Ingênuo | +0,546 [+0,315; +0,613] | +0,236 [+0,064; +0,354] | -0,00909 [-0,02655; +0,00251] |
| Logit principal - Logit de crédito | +0,041 [-0,037; +0,098] | +0,043 [-0,051; +0,157] | -0,00235 [-0,00713; +0,00373] |
| Random Forest - Logit principal | -0,073 [-0,103; -0,019] | -0,179 [-0,210; -0,065] | +0,00926 [+0,00443; +0,01377] |
| Random Forest - Ingênuo | +0,515 [+0,273; +0,615] | +0,100 [+0,046; +0,196] | -0,00219 [-0,01348; +0,00527] |
| Random Forest - Logit de crédito | -0,032 [-0,095; +0,040] | -0,136 [-0,214; +0,011] | +0,00690 [-0,00026; +0,01561] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Random Forest: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier melhor, IC exclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit principal: AUROC pior, IC exclui zero; PR-AUC pior, IC exclui zero; Brier pior, IC exclui zero.
- Random Forest - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Random Forest - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Exclusão pós-crise de 2 anos

Avaliação: 780 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,178 [0,085; 0,447] | 0,039 [0,021; 0,085] | 0,05745 [0,02522; 0,11326] |
| Logit de crédito | 0,708 [0,605; 0,787] | 0,230 [0,064; 0,376] | 0,05306 [0,02603; 0,10017] |
| Logit principal | 0,681 [0,572; 0,796] | 0,273 [0,087; 0,426] | 0,05239 [0,02354; 0,10331] |
| Random Forest | 0,719 [0,584; 0,791] | 0,117 [0,048; 0,255] | 0,05618 [0,02752; 0,10532] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,504 [+0,207; +0,626] | +0,234 [+0,061; +0,376] | -0,00506 [-0,01185; -0,00004] |
| Logit de crédito - Ingênuo | +0,530 [+0,204; +0,622] | +0,191 [+0,039; +0,301] | -0,00439 [-0,01323; +0,00151] |
| Logit principal - Logit de crédito | -0,027 [-0,089; +0,055] | +0,043 [-0,063; +0,222] | -0,00067 [-0,00524; +0,00492] |
| Random Forest - Logit principal | +0,038 [-0,073; +0,107] | -0,156 [-0,257; -0,026] | +0,00379 [-0,00008; +0,00717] |
| Random Forest - Ingênuo | +0,541 [+0,165; +0,677] | +0,078 [+0,022; +0,178] | -0,00127 [-0,00787; +0,00329] |
| Random Forest - Logit de crédito | +0,011 [-0,084; +0,096] | -0,113 [-0,191; +0,005] | +0,00312 [-0,00038; +0,00718] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Random Forest: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier melhor, IC exclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.
- Random Forest - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Random Forest - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Finlândia realinhada

Avaliação: 753 observações, 49 com y=1, 25 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,167 [0,085; 0,387] | 0,041 [0,021; 0,090] | 0,06159 [0,02773; 0,11875] |
| Logit de crédito | 0,702 [0,595; 0,781] | 0,223 [0,068; 0,369] | 0,05704 [0,02902; 0,10509] |
| Logit principal | 0,734 [0,621; 0,819] | 0,308 [0,103; 0,461] | 0,05445 [0,02595; 0,10474] |
| Random Forest | 0,721 [0,582; 0,791] | 0,123 [0,046; 0,250] | 0,06058 [0,03090; 0,11004] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,567 [+0,276; +0,669] | +0,266 [+0,079; +0,406] | -0,00714 [-0,01679; -0,00005] |
| Logit de crédito - Ingênuo | +0,536 [+0,261; +0,607] | +0,182 [+0,043; +0,291] | -0,00455 [-0,01415; +0,00202] |
| Logit principal - Logit de crédito | +0,032 [-0,032; +0,094] | +0,085 [-0,027; +0,245] | -0,00259 [-0,00764; +0,00244] |
| Random Forest - Logit principal | -0,013 [-0,088; +0,039] | -0,185 [-0,298; -0,050] | +0,00613 [+0,00233; +0,01051] |
| Random Forest - Ingênuo | +0,554 [+0,224; +0,669] | +0,081 [+0,022; +0,168] | -0,00101 [-0,00896; +0,00491] |
| Random Forest - Logit de crédito | +0,018 [-0,079; +0,104] | -0,100 [-0,184; -0,001] | +0,00354 [-0,00084; +0,00818] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Random Forest: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier melhor, IC exclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier pior, IC exclui zero.
- Random Forest - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Random Forest - Logit de crédito: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.

### Winsorização 1%/99%

Avaliação: 732 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,167 [0,083; 0,414] | 0,041 [0,021; 0,092] | 0,06086 [0,02684; 0,12133] |
| Logit de crédito | 0,698 [0,592; 0,779] | 0,154 [0,058; 0,301] | 0,05801 [0,02837; 0,11198] |
| Logit principal | 0,723 [0,615; 0,806] | 0,222 [0,072; 0,424] | 0,05650 [0,02563; 0,11332] |
| Random Forest | 0,703 [0,574; 0,774] | 0,114 [0,046; 0,250] | 0,06035 [0,03044; 0,11334] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,556 [+0,233; +0,664] | +0,181 [+0,042; +0,380] | -0,00436 [-0,01163; +0,00094] |
| Logit de crédito - Ingênuo | +0,531 [+0,223; +0,608] | +0,114 [+0,032; +0,222] | -0,00285 [-0,00945; +0,00198] |
| Logit principal - Logit de crédito | +0,025 [-0,044; +0,090] | +0,068 [-0,042; +0,263] | -0,00150 [-0,00616; +0,00374] |
| Random Forest - Logit principal | -0,020 [-0,082; +0,023] | -0,108 [-0,287; -0,003] | +0,00385 [-0,00168; +0,00827] |
| Random Forest - Ingênuo | +0,536 [+0,185; +0,659] | +0,073 [+0,021; +0,167] | -0,00051 [-0,00787; +0,00488] |
| Random Forest - Logit de crédito | +0,005 [-0,088; +0,089] | -0,040 [-0,124; +0,036] | +0,00234 [-0,00162; +0,00628] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Random Forest: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Random Forest - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.
- Random Forest - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Random Forest - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Todos os cenários e recortes

| cenário | recorte | obs/y=1/crises | AUROC RF | AUROC principal | AUROC RF - principal | Brier RF - principal |
| --- | --- | --- | --- | --- | --- | --- |
| Caso base (h=2, pós-crise 4) | Todas as origens | 732/47/24 | 0,703 [0,574; 0,774] | 0,716 [0,605; 0,801] | -0,013 [-0,082; +0,033] | +0,00576 [+0,00213; +0,00972] |
| Caso base (h=2, pós-crise 4) | Sem 2007-2008 | 683/21/11 | 0,666 [0,396; 0,791] | 0,732 [0,465; 0,844] | -0,067 [-0,140; -0,001] | +0,00621 [+0,00261; +0,01037] |
| Caso base (h=2, pós-crise 4) | Origens pré-crise de 2007 | 555/21/11 | 0,639 [0,387; 0,755] | 0,687 [0,409; 0,797] | -0,048 [-0,084; +0,028] | +0,00708 [+0,00258; +0,01177] |
| Horizonte h=3 | Todas as origens | 715/71/24 | 0,664 [0,570; 0,747] | 0,737 [0,635; 0,798] | -0,073 [-0,103; -0,019] | +0,00926 [+0,00443; +0,01377] |
| Horizonte h=3 | Sem 2007-2008 | 649/32/11 | 0,674 [0,498; 0,781] | 0,728 [0,521; 0,826] | -0,054 [-0,088; +0,011] | +0,00661 [+0,00246; +0,00900] |
| Horizonte h=3 | Origens pré-crise de 2007 | 538/32/11 | 0,651 [0,493; 0,751] | 0,688 [0,483; 0,782] | -0,037 [-0,061; +0,033] | +0,00764 [+0,00264; +0,01040] |
| Exclusão pós-crise de 2 anos | Todas as origens | 780/47/24 | 0,719 [0,584; 0,791] | 0,681 [0,572; 0,796] | +0,038 [-0,073; +0,107] | +0,00379 [-0,00008; +0,00717] |
| Exclusão pós-crise de 2 anos | Sem 2007-2008 | 731/21/11 | 0,674 [0,403; 0,799] | 0,733 [0,495; 0,843] | -0,060 [-0,146; -0,003] | +0,00532 [+0,00239; +0,00858] |
| Exclusão pós-crise de 2 anos | Origens pré-crise de 2007 | 577/21/11 | 0,648 [0,392; 0,763] | 0,681 [0,411; 0,789] | -0,033 [-0,072; +0,030] | +0,00575 [+0,00206; +0,00948] |
| Finlândia realinhada | Todas as origens | 753/49/25 | 0,721 [0,582; 0,791] | 0,734 [0,621; 0,819] | -0,013 [-0,088; +0,039] | +0,00613 [+0,00233; +0,01051] |
| Finlândia realinhada | Sem 2007-2008 | 701/23/12 | 0,679 [0,390; 0,797] | 0,754 [0,470; 0,859] | -0,074 [-0,144; -0,013] | +0,00680 [+0,00318; +0,01130] |
| Finlândia realinhada | Origens pré-crise de 2007 | 567/23/12 | 0,655 [0,387; 0,764] | 0,712 [0,419; 0,819] | -0,057 [-0,090; +0,012] | +0,00774 [+0,00319; +0,01305] |
| Winsorização 1%/99% | Todas as origens | 732/47/24 | 0,703 [0,574; 0,774] | 0,723 [0,615; 0,806] | -0,020 [-0,082; +0,023] | +0,00385 [-0,00168; +0,00827] |
| Winsorização 1%/99% | Sem 2007-2008 | 683/21/11 | 0,666 [0,396; 0,791] | 0,733 [0,463; 0,844] | -0,068 [-0,138; -0,005] | +0,00608 [+0,00262; +0,00992] |
| Winsorização 1%/99% | Origens pré-crise de 2007 | 555/21/11 | 0,639 [0,387; 0,755] | 0,690 [0,413; 0,801] | -0,051 [-0,087; +0,022] | +0,00696 [+0,00275; +0,01140] |

## 5. Sementes 1 a 5 (caso base, seleção refeita)

A semente 0 é a do critério.

Todas as origens:

| semente | AUROC | PR-AUC | Brier | AUROC RF - principal | Brier RF - principal |
| --- | --- | --- | --- | --- | --- |
| 0 | 0,703 [0,574; 0,774] | 0,114 [0,046; 0,250] | 0,06035 [0,03044; 0,11334] | -0,013 [-0,082; +0,033] | +0,00576 [+0,00213; +0,00972] |
| 1 | 0,705 [0,570; 0,775] | 0,117 [0,048; 0,256] | 0,06017 [0,03047; 0,11272] | -0,012 [-0,081; +0,033] | +0,00557 [+0,00193; +0,00930] |
| 2 | 0,710 [0,575; 0,778] | 0,120 [0,050; 0,258] | 0,05999 [0,03022; 0,11274] | -0,006 [-0,079; +0,038] | +0,00540 [+0,00185; +0,00926] |
| 3 | 0,705 [0,574; 0,773] | 0,118 [0,047; 0,256] | 0,06012 [0,03056; 0,11277] | -0,011 [-0,082; +0,033] | +0,00553 [+0,00189; +0,00934] |
| 4 | 0,717 [0,573; 0,791] | 0,120 [0,045; 0,255] | 0,05995 [0,03075; 0,11144] | +0,001 [-0,084; +0,057] | +0,00536 [+0,00145; +0,00937] |
| 5 | 0,705 [0,574; 0,776] | 0,117 [0,049; 0,253] | 0,06011 [0,03028; 0,11310] | -0,011 [-0,082; +0,034] | +0,00552 [+0,00202; +0,00928] |
| faixa 1 a 5 | 0,705 a 0,717 | 0,117 a 0,120 | 0,05995 a 0,06017 | -0,012 a +0,001 | +0,00536 a +0,00557 |

Sem 2007-2008:

| semente | AUROC | PR-AUC | Brier | AUROC RF - principal | Brier RF - principal |
| --- | --- | --- | --- | --- | --- |
| 0 | 0,666 [0,396; 0,791] | 0,064 [0,017; 0,191] | 0,03491 [0,02164; 0,05473] | -0,067 [-0,140; -0,001] | +0,00621 [+0,00261; +0,01037] |
| 1 | 0,667 [0,383; 0,791] | 0,066 [0,018; 0,198] | 0,03490 [0,02166; 0,05447] | -0,066 [-0,140; -0,001] | +0,00620 [+0,00263; +0,01008] |
| 2 | 0,673 [0,392; 0,795] | 0,069 [0,019; 0,197] | 0,03467 [0,02149; 0,05438] | -0,059 [-0,136; +0,008] | +0,00597 [+0,00246; +0,01003] |
| 3 | 0,666 [0,388; 0,787] | 0,066 [0,017; 0,193] | 0,03490 [0,02171; 0,05452] | -0,066 [-0,139; -0,002] | +0,00619 [+0,00265; +0,01023] |
| 4 | 0,664 [0,380; 0,788] | 0,063 [0,017; 0,174] | 0,03512 [0,02189; 0,05489] | -0,069 [-0,144; -0,003] | +0,00641 [+0,00296; +0,01052] |
| 5 | 0,669 [0,388; 0,794] | 0,069 [0,019; 0,197] | 0,03470 [0,02156; 0,05429] | -0,063 [-0,142; +0,004] | +0,00600 [+0,00257; +0,00995] |
| faixa 1 a 5 | 0,664 a 0,673 | 0,063 a 0,069 | 0,03467 a 0,03512 | -0,069 a -0,059 | +0,00597 a +0,00641 |

Origens pré-crise de 2007:

| semente | AUROC | PR-AUC | Brier | AUROC RF - principal | Brier RF - principal |
| --- | --- | --- | --- | --- | --- |
| 0 | 0,639 [0,387; 0,755] | 0,072 [0,022; 0,254] | 0,04159 [0,02864; 0,06480] | -0,048 [-0,084; +0,028] | +0,00708 [+0,00258; +0,01177] |
| 1 | 0,640 [0,387; 0,759] | 0,075 [0,022; 0,269] | 0,04164 [0,02885; 0,06465] | -0,048 [-0,085; +0,025] | +0,00713 [+0,00269; +0,01144] |
| 2 | 0,647 [0,394; 0,762] | 0,079 [0,023; 0,260] | 0,04137 [0,02863; 0,06459] | -0,040 [-0,079; +0,036] | +0,00686 [+0,00252; +0,01143] |
| 3 | 0,639 [0,388; 0,754] | 0,074 [0,021; 0,253] | 0,04161 [0,02886; 0,06464] | -0,048 [-0,082; +0,027] | +0,00710 [+0,00265; +0,01155] |
| 4 | 0,637 [0,382; 0,753] | 0,070 [0,022; 0,211] | 0,04187 [0,02895; 0,06508] | -0,050 [-0,089; +0,022] | +0,00736 [+0,00311; +0,01200] |
| 5 | 0,645 [0,388; 0,765] | 0,078 [0,023; 0,261] | 0,04135 [0,02869; 0,06445] | -0,042 [-0,083; +0,031] | +0,00684 [+0,00257; +0,01118] |
| faixa 1 a 5 | 0,637 a 0,647 | 0,070 a 0,079 | 0,04135 a 0,04187 | -0,050 a -0,040 | +0,00684 a +0,00736 |


## 6. Tamanho do bloco (caso base)

| recorte | bloco | AUROC RF | AUROC RF - principal | AUROC RF - ingênuo | AUROC RF - crédito | Brier RF - principal | descartes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Todas as origens | 3 | 0,703 [0,567; 0,774] | -0,013 [-0,083; +0,035] | +0,536 [+0,187; +0,653] | +0,003 [-0,093; +0,078] | +0,00576 [+0,00205; +0,00964] | 0 |
| Todas as origens | 5 | 0,703 [0,574; 0,774] | -0,013 [-0,082; +0,033] | +0,536 [+0,185; +0,659] | +0,003 [-0,088; +0,085] | +0,00576 [+0,00213; +0,00972] | 0 |
| Todas as origens | 10 | 0,703 [0,595; 0,756] | -0,013 [-0,062; +0,032] | +0,536 [+0,238; +0,667] | +0,003 [-0,087; +0,095] | +0,00576 [+0,00307; +0,00892] | 0 |
| Sem 2007-2008 | 3 | 0,666 [0,431; 0,795] | -0,067 [-0,133; -0,003] | +0,322 [-0,068; +0,490] | -0,052 [-0,144; +0,039] | +0,00621 [+0,00243; +0,01052] | 0 |
| Sem 2007-2008 | 5 | 0,666 [0,396; 0,791] | -0,067 [-0,140; -0,001] | +0,322 [-0,128; +0,502] | -0,052 [-0,127; +0,049] | +0,00621 [+0,00261; +0,01037] | 0 |
| Sem 2007-2008 | 10 | 0,666 [0,415; 0,756] | -0,067 [-0,123; +0,000] | +0,322 [-0,159; +0,443] | -0,052 [-0,118; +0,054] | +0,00621 [+0,00364; +0,00957] | 2 |
| Origens pré-crise de 2007 | 3 | 0,639 [0,428; 0,757] | -0,048 [-0,085; +0,022] | +0,243 [-0,111; +0,409] | -0,062 [-0,147; +0,025] | +0,00708 [+0,00260; +0,01192] | 1 |
| Origens pré-crise de 2007 | 5 | 0,639 [0,387; 0,755] | -0,048 [-0,084; +0,028] | +0,243 [-0,153; +0,428] | -0,062 [-0,130; +0,045] | +0,00708 [+0,00258; +0,01177] | 0 |
| Origens pré-crise de 2007 | 10 | 0,639 [0,446; 0,727] | -0,048 [-0,075; +0,020] | +0,243 [-0,064; +0,432] | -0,062 [-0,141; +0,033] | +0,00708 [+0,00374; +0,01114] | 0 |

## 7. Seleção de hiperparâmetros

Número de origens por escolha. A regra dos 5 casos fixa folha 20 e 2 variáveis quando a validação interna tem menos de 5 casos y=1; essas origens aparecem só na coluna dela.

| cenário | semente | origens | regra dos 5 casos | folha 5, var. 1 | folha 5, var. 2 | folha 20, var. 1 | folha 20, var. 2 | folha 50, var. 1 | folha 50, var. 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | 0 | 49 | 14 | 0 | 0 | 2 | 10 | 23 | 0 |
| h3 | 0 | 48 | 8 | 0 | 0 | 7 | 0 | 31 | 2 |
| pos2 | 0 | 49 | 14 | 0 | 0 | 6 | 10 | 19 | 0 |
| fin | 0 | 49 | 14 | 0 | 0 | 7 | 11 | 17 | 0 |
| winsor | 0 | 49 | 14 | 0 | 0 | 2 | 10 | 23 | 0 |
| base | 1 | 49 | 14 | 0 | 0 | 1 | 10 | 24 | 0 |
| base | 2 | 49 | 14 | 0 | 0 | 1 | 10 | 24 | 0 |
| base | 3 | 49 | 14 | 0 | 0 | 3 | 10 | 22 | 0 |
| base | 4 | 49 | 14 | 0 | 0 | 3 | 11 | 21 | 0 |
| base | 5 | 49 | 14 | 0 | 0 | 2 | 10 | 23 | 0 |

Caso base, semente 0, com o Brier interno de cada ponto (folha/variáveis). Todos os cenários em `fase4_selecao.csv`.

| origem | folha | variáveis | regra dos 5 casos | y=1 na validação | folha5/1 | folha5/2 | folha20/1 | folha20/2 | folha50/1 | folha50/2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1970 | 20 | 2 | sim | 0 | 0,01145 | 0,01378 | 0,00892 | 0,00986 | 0,00811 | 0,00836 |
| 1971 | 20 | 2 | sim | 0 | 0,00970 | 0,01171 | 0,00842 | 0,00921 | 0,00783 | 0,00731 |
| 1972 | 20 | 2 | sim | 0 | 0,01151 | 0,01492 | 0,00874 | 0,01051 | 0,00791 | 0,00827 |
| 1973 | 20 | 2 | sim | 0 | 0,01154 | 0,01517 | 0,00862 | 0,01020 | 0,00771 | 0,00794 |
| 1974 | 20 | 2 | sim | 1 | 0,01345 | 0,01714 | 0,01057 | 0,01239 | 0,00951 | 0,00981 |
| 1975 | 20 | 2 | sim | 2 | 0,01593 | 0,02008 | 0,01325 | 0,01484 | 0,01189 | 0,01232 |
| 1976 | 20 | 2 | sim | 2 | 0,01756 | 0,02249 | 0,01424 | 0,01602 | 0,01250 | 0,01289 |
| 1977 | 20 | 2 | sim | 3 | 0,01930 | 0,02433 | 0,01532 | 0,01743 | 0,01376 | 0,01435 |
| 1978 | 20 | 2 | sim | 4 | 0,02025 | 0,02507 | 0,01663 | 0,01846 | 0,01525 | 0,01573 |
| 1979 | 20 | 2 | sim | 4 | 0,01943 | 0,02300 | 0,01612 | 0,01748 | 0,01487 | 0,01520 |
| 1980 | 20 | 2 | sim | 4 | 0,01839 | 0,02198 | 0,01588 | 0,01699 | 0,01491 | 0,01560 |
| 1981 | 20 | 2 | sim | 4 | 0,01869 | 0,02175 | 0,01629 | 0,01740 | 0,01524 | 0,01570 |
| 1982 | 20 | 2 | sim | 4 | 0,01866 | 0,02177 | 0,01619 | 0,01741 | 0,01499 | 0,01582 |
| 1983 | 20 | 2 | sim | 4 | 0,01879 | 0,02151 | 0,01593 | 0,01702 | 0,01487 | 0,01573 |
| 1984 | 50 | 1 |  | 5 | 0,02035 | 0,02308 | 0,01730 | 0,01859 | 0,01637 | 0,01727 |
| 1985 | 50 | 1 |  | 6 | 0,02259 | 0,02562 | 0,01979 | 0,02086 | 0,01835 | 0,01942 |
| 1986 | 50 | 1 |  | 6 | 0,02191 | 0,02455 | 0,01946 | 0,02046 | 0,01826 | 0,01905 |
| 1987 | 50 | 1 |  | 7 | 0,02268 | 0,02521 | 0,02021 | 0,02147 | 0,01945 | 0,02045 |
| 1988 | 50 | 1 |  | 9 | 0,02551 | 0,02814 | 0,02314 | 0,02413 | 0,02227 | 0,02323 |
| 1989 | 50 | 1 |  | 11 | 0,02890 | 0,03171 | 0,02656 | 0,02785 | 0,02570 | 0,02676 |
| 1990 | 50 | 1 |  | 13 | 0,03318 | 0,03683 | 0,03042 | 0,03165 | 0,02959 | 0,03067 |
| 1991 | 50 | 1 |  | 16 | 0,03728 | 0,04090 | 0,03473 | 0,03575 | 0,03407 | 0,03495 |
| 1992 | 50 | 1 |  | 19 | 0,04058 | 0,04416 | 0,03853 | 0,03943 | 0,03822 | 0,03895 |
| 1993 | 50 | 1 |  | 19 | 0,04032 | 0,04340 | 0,03863 | 0,03952 | 0,03855 | 0,03924 |
| 1994 | 50 | 1 |  | 19 | 0,04115 | 0,04466 | 0,03944 | 0,04008 | 0,03936 | 0,04004 |
| 1995 | 50 | 1 |  | 19 | 0,04197 | 0,04621 | 0,04047 | 0,04162 | 0,04016 | 0,04106 |
| 1996 | 50 | 1 |  | 19 | 0,04271 | 0,04614 | 0,04087 | 0,04194 | 0,04057 | 0,04132 |
| 1997 | 50 | 1 |  | 20 | 0,04413 | 0,04847 | 0,04264 | 0,04394 | 0,04261 | 0,04357 |
| 1998 | 50 | 1 |  | 21 | 0,04650 | 0,05007 | 0,04493 | 0,04623 | 0,04471 | 0,04587 |
| 1999 | 50 | 1 |  | 21 | 0,04639 | 0,04982 | 0,04517 | 0,04679 | 0,04493 | 0,04617 |
| 2000 | 50 | 1 |  | 21 | 0,04845 | 0,05315 | 0,04624 | 0,04773 | 0,04565 | 0,04707 |
| 2001 | 50 | 1 |  | 21 | 0,04858 | 0,05360 | 0,04659 | 0,04798 | 0,04567 | 0,04702 |
| 2002 | 50 | 1 |  | 21 | 0,04904 | 0,05322 | 0,04665 | 0,04789 | 0,04568 | 0,04672 |
| 2003 | 50 | 1 |  | 21 | 0,04975 | 0,05339 | 0,04673 | 0,04774 | 0,04586 | 0,04704 |
| 2004 | 50 | 1 |  | 20 | 0,04716 | 0,05105 | 0,04478 | 0,04521 | 0,04400 | 0,04522 |
| 2005 | 50 | 1 |  | 19 | 0,04523 | 0,04911 | 0,04293 | 0,04375 | 0,04220 | 0,04332 |
| 2006 | 50 | 1 |  | 19 | 0,04391 | 0,04629 | 0,04187 | 0,04256 | 0,04171 | 0,04273 |
| 2007 | 20 | 1 |  | 20 | 0,04498 | 0,04809 | 0,04355 | 0,04439 | 0,04357 | 0,04481 |
| 2008 | 20 | 1 |  | 32 | 0,06206 | 0,06404 | 0,06084 | 0,06088 | 0,06174 | 0,06190 |
| 2009 | 20 | 2 |  | 43 | 0,07964 | 0,08121 | 0,07782 | 0,07706 | 0,07892 | 0,07797 |
| 2010 | 20 | 2 |  | 43 | 0,08102 | 0,08304 | 0,07911 | 0,07777 | 0,08023 | 0,07931 |
| 2011 | 20 | 2 |  | 43 | 0,08274 | 0,08543 | 0,08118 | 0,08049 | 0,08251 | 0,08123 |
| 2012 | 20 | 2 |  | 43 | 0,08560 | 0,08723 | 0,08295 | 0,08213 | 0,08467 | 0,08297 |
| 2013 | 20 | 2 |  | 43 | 0,08700 | 0,08966 | 0,08639 | 0,08467 | 0,08742 | 0,08534 |
| 2014 | 20 | 2 |  | 42 | 0,08829 | 0,08971 | 0,08643 | 0,08446 | 0,08767 | 0,08604 |
| 2015 | 20 | 2 |  | 41 | 0,08568 | 0,08676 | 0,08437 | 0,08267 | 0,08578 | 0,08400 |
| 2016 | 20 | 2 |  | 41 | 0,08650 | 0,08737 | 0,08402 | 0,08288 | 0,08597 | 0,08363 |
| 2017 | 20 | 2 |  | 40 | 0,08464 | 0,08567 | 0,08169 | 0,07967 | 0,08385 | 0,08139 |
| 2018 | 20 | 2 |  | 38 | 0,07701 | 0,07816 | 0,07594 | 0,07415 | 0,07767 | 0,07595 |

## 8. Calibração (D20)

![Calibração](fase4_calibracao.png)

| modelo | grupo | n | y=1 | previsto (faixa) | previsto médio | observado |
| --- | --- | --- | --- | --- | --- | --- |
| Ingênuo | 1 | 148 | 30 | 0,067 a 0,070 | 0,069 | 0,203 |
| Ingênuo | 2 | 140 | 10 | 0,071 a 0,073 | 0,072 | 0,071 |
| Ingênuo | 3 | 149 | 3 | 0,073 a 0,076 | 0,074 | 0,020 |
| Ingênuo | 4 | 154 | 2 | 0,076 a 0,079 | 0,078 | 0,013 |
| Ingênuo | 5 | 141 | 2 | 0,080 a 0,085 | 0,081 | 0,014 |
| Ingênuo | total | 732 | 47 | 0,067 a 0,085 | 0,075 | 0,064 |
| Logit de crédito | 1 | 146 | 7 | 0,000 a 0,046 | 0,032 | 0,048 |
| Logit de crédito | 2 | 147 | 1 | 0,046 a 0,062 | 0,055 | 0,007 |
| Logit de crédito | 3 | 146 | 7 | 0,062 a 0,077 | 0,070 | 0,048 |
| Logit de crédito | 4 | 147 | 9 | 0,077 a 0,107 | 0,091 | 0,061 |
| Logit de crédito | 5 | 146 | 23 | 0,107 a 0,627 | 0,172 | 0,158 |
| Logit de crédito | total | 732 | 47 | 0,000 a 0,627 | 0,084 | 0,064 |
| Logit principal | 1 | 146 | 3 | 0,000 a 0,011 | 0,007 | 0,021 |
| Logit principal | 2 | 147 | 2 | 0,011 a 0,024 | 0,017 | 0,014 |
| Logit principal | 3 | 146 | 11 | 0,024 a 0,047 | 0,034 | 0,075 |
| Logit principal | 4 | 147 | 10 | 0,047 a 0,097 | 0,068 | 0,068 |
| Logit principal | 5 | 146 | 21 | 0,097 a 0,590 | 0,190 | 0,144 |
| Logit principal | total | 732 | 47 | 0,000 a 0,590 | 0,063 | 0,064 |
| Random Forest | 1 | 146 | 3 | 0,000 a 0,017 | 0,008 | 0,021 |
| Random Forest | 2 | 147 | 3 | 0,017 a 0,041 | 0,027 | 0,020 |
| Random Forest | 3 | 146 | 8 | 0,042 a 0,085 | 0,062 | 0,055 |
| Random Forest | 4 | 147 | 10 | 0,085 a 0,141 | 0,112 | 0,068 |
| Random Forest | 5 | 146 | 23 | 0,141 a 0,365 | 0,197 | 0,158 |
| Random Forest | total | 732 | 47 | 0,000 a 0,365 | 0,081 | 0,064 |

## Verificações

Ingênuo, crédito e principal refeitos aqui contra os arquivos da Fase 3 (gravados com 10 algarismos), nas mesmas chaves:

| cenário | diferença máxima (ingênuo, crédito, principal) |
| --- | --- |
| Caso base (h=2, pós-crise 4) | 5.0e-11 |
| Horizonte h=3 | 5.0e-11 |
| Exclusão pós-crise de 2 anos | 5.0e-11 |
| Finlândia realinhada | 5.0e-11 |
| Winsorização 1%/99% | 5.0e-11 |

Vazamento: dados brutos posteriores a T trocados por números aleatórios, com painel, seleção, ajuste e previsão refeitos.

| origem | mudança máxima na previsão | seleção e Brier internos idênticos | muda se T-1 e T também são trocados (controle) | ok |
| --- | --- | --- | --- | --- |
| 1970 | 0.0e+00 | sim | sim | sim |
| 1980 | 0.0e+00 | sim | sim | sim |
| 1990 | 0.0e+00 | sim | sim | sim |
| 2000 | 0.0e+00 | sim | sim | sim |
| 2007 | 0.0e+00 | sim | sim | sim |
| 2018 | 0.0e+00 | sim | sim | sim |

Maior AUROC de qualquer modelo: 0,754.

Maior AUROC do Random Forest: 0,721.

## 9. Todas as especificações rodadas (para o log de DECISIONS.md)

Só as do Random Forest: os outros três modelos são os da Fase 3, já registrados. Nada foi rodado além desta lista; o caso base com semente 0 também foi avaliado com blocos de 3 e de 10 anos.

| Data | Fase | Especificação | Amostra (obs. / crises) | AUROC | Brier | Observação |
| --- | --- | --- | --- | --- | --- | --- |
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
