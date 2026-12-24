# Fase 3: ingênuo e logits

Gerado por `python src/evaluate.py`. Especificações fixadas em D14 a D21 antes de rodar qualquer modelo.

Origens anuais de 1970 a 2018; treino com t <= T-h, tudo reajustado a cada origem (com h=3, a última origem é 2017, porque o rótulo de 2018 não é observado). Entre colchetes, IC de 90% por bootstrap de blocos móveis de 5 anos (2000 réplicas, semente 20261224, percentil), sem reestimar os modelos: ele não inclui a incerteza de estimação. AUROC e PR-AUC: maior é melhor. Brier: menor é melhor. Diferenças pareadas; no Brier, valor negativo favorece o primeiro modelo.

Dados: Jordà, Schularick e Taylor (2017), JST Macrohistory Database R6, CC BY-NC-SA 4.0.

## Critério "há sinal" (SPEC, seção 7)

Aplicado literalmente ao caso base, amostra principal, blocos de 5 anos.

1. Brier do logit principal (0,05459) menor que o do ingênuo (0,06086): **sim**.
2. Limite inferior do IC de 90% do AUROC do logit principal acima de 0,5 (0,716 [0,605; 0,801]): **sim**.
3. Critério (as duas condições): **atendido**.

Para qualificar, sem mudar o critério:

- Diferença de Brier (principal - ingênuo): -0,00627 [-0,01501; +0,00015]; o IC inclui zero.
- AUROC do ingênuo: 0,167 [0,083; 0,414].
- Sem 2007-2008: AUROC do principal 0,732 [0,465; 0,844]; diferença de Brier -0,00323 [-0,01037; +0,00241]. Pelo mesmo teste, as condições seriam atendida (Brier) e não atendida (AUROC).

## Leitura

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

## 1. Caso base, amostra principal

Avaliação: 732 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,167 [0,083; 0,414] | 0,041 [0,021; 0,092] | 0,06086 [0,02684; 0,12133] |
| Logit de crédito | 0,700 [0,595; 0,780] | 0,233 [0,068; 0,380] | 0,05623 [0,02809; 0,10686] |
| Logit principal | 0,716 [0,605; 0,801] | 0,290 [0,100; 0,439] | 0,05459 [0,02559; 0,10770] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,549 [+0,229; +0,659] | +0,249 [+0,078; +0,388] | -0,00627 [-0,01501; +0,00015] |
| Logit de crédito - Ingênuo | +0,532 [+0,226; +0,612] | +0,192 [+0,044; +0,302] | -0,00463 [-0,01449; +0,00190] |
| Logit principal - Logit de crédito | +0,016 [-0,049; +0,081] | +0,057 [-0,046; +0,221] | -0,00164 [-0,00627; +0,00339] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

## 2. Sem 2007-2008 e origens pré-crise (D19)

### Sem 2007-2008 (retira t = 2005 a 2007)

Avaliação: 683 observações, 21 com y=1, 11 crises, 46 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,344 [0,230; 0,585] | 0,024 [0,014; 0,048] | 0,03193 [0,01668; 0,05486] |
| Logit de crédito | 0,718 [0,424; 0,817] | 0,117 [0,016; 0,316] | 0,03167 [0,01980; 0,05047] |
| Logit principal | 0,732 [0,465; 0,844] | 0,271 [0,020; 0,497] | 0,02870 [0,01728; 0,04611] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,388 [-0,077; +0,571] | +0,247 [+0,000; +0,451] | -0,00323 [-0,01037; +0,00241] |
| Logit de crédito - Ingênuo | +0,373 [-0,116; +0,548] | +0,093 [-0,003; +0,271] | -0,00026 [-0,00493; +0,00399] |
| Logit principal - Logit de crédito | +0,015 [-0,052; +0,105] | +0,154 [-0,027; +0,295] | -0,00297 [-0,00722; +0,00121] |

- Ingênuo: o IC do AUROC inclui 0,5.
- Logit de crédito: o IC do AUROC inclui 0,5.
- Logit principal: o IC do AUROC inclui 0,5.
- Logit principal - Ingênuo: AUROC IC inclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Só origens até 2004

Avaliação: 555 observações, 21 com y=1, 11 crises, 35 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,397 [0,261; 0,581] | 0,032 [0,023; 0,058] | 0,03786 [0,02184; 0,06629] |
| Logit de crédito | 0,701 [0,422; 0,807] | 0,139 [0,022; 0,387] | 0,03738 [0,02537; 0,06014] |
| Logit principal | 0,687 [0,409; 0,797] | 0,298 [0,023; 0,512] | 0,03451 [0,02371; 0,05470] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,290 [-0,142; +0,475] | +0,266 [-0,005; +0,459] | -0,00335 [-0,01267; +0,00301] |
| Logit de crédito - Ingênuo | +0,304 [-0,131; +0,504] | +0,107 [-0,007; +0,340] | -0,00049 [-0,00663; +0,00418] |
| Logit principal - Logit de crédito | -0,014 [-0,085; +0,057] | +0,159 [-0,061; +0,295] | -0,00287 [-0,00810; +0,00235] |

- Ingênuo: o IC do AUROC inclui 0,5.
- Logit de crédito: o IC do AUROC inclui 0,5.
- Logit principal: o IC do AUROC inclui 0,5.
- Logit principal - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

## 3. Amostra ampliada (D17)

Os quatro modelos treinados e avaliados nas mesmas observações.

### Todas as origens

Avaliação: 707 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,149 [0,084; 0,351] | 0,041 [0,019; 0,095] | 0,06278 [0,02641; 0,12559] |
| Logit de crédito | 0,698 [0,589; 0,772] | 0,235 [0,068; 0,382] | 0,05772 [0,02761; 0,11089] |
| Logit principal | 0,706 [0,592; 0,795] | 0,277 [0,087; 0,418] | 0,05708 [0,02627; 0,11190] |
| Logit ampliado | 0,697 [0,589; 0,788] | 0,246 [0,077; 0,383] | 0,05775 [0,02637; 0,11392] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,557 [+0,285; +0,655] | +0,236 [+0,061; +0,364] | -0,00570 [-0,01564; +0,00168] |
| Logit de crédito - Ingênuo | +0,549 [+0,284; +0,608] | +0,193 [+0,045; +0,300] | -0,00506 [-0,01560; +0,00189] |
| Logit principal - Logit de crédito | +0,008 [-0,058; +0,079] | +0,043 [-0,054; +0,192] | -0,00064 [-0,00587; +0,00483] |
| Logit ampliado - Ingênuo | +0,549 [+0,289; +0,643] | +0,205 [+0,051; +0,321] | -0,00503 [-0,01356; +0,00139] |
| Logit ampliado - Logit principal | -0,008 [-0,017; +0,005] | -0,031 [-0,069; -0,005] | +0,00067 [-0,00045; +0,00211] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit ampliado: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit ampliado - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit ampliado - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.

### Sem 2007-2008

Avaliação: 658 observações, 21 com y=1, 11 crises, 46 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,287 [0,206; 0,494] | 0,022 [0,012; 0,047] | 0,03205 [0,01558; 0,05652] |
| Logit de crédito | 0,710 [0,411; 0,810] | 0,115 [0,016; 0,315] | 0,03165 [0,01861; 0,05215] |
| Logit principal | 0,723 [0,464; 0,834] | 0,233 [0,022; 0,461] | 0,02982 [0,01791; 0,04823] |
| Logit ampliado | 0,721 [0,473; 0,829] | 0,176 [0,020; 0,405] | 0,03000 [0,01766; 0,04894] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,436 [-0,001; +0,596] | +0,211 [+0,005; +0,415] | -0,00223 [-0,01074; +0,00422] |
| Logit de crédito - Ingênuo | +0,423 [-0,048; +0,563] | +0,093 [+0,000; +0,268] | -0,00039 [-0,00534; +0,00398] |
| Logit principal - Logit de crédito | +0,013 [-0,057; +0,116] | +0,118 [-0,032; +0,248] | -0,00183 [-0,00704; +0,00297] |
| Logit ampliado - Ingênuo | +0,434 [+0,007; +0,590] | +0,154 [+0,004; +0,361] | -0,00205 [-0,00933; +0,00368] |
| Logit ampliado - Logit principal | -0,002 [-0,010; +0,011] | -0,058 [-0,093; -0,001] | +0,00017 [-0,00090; +0,00145] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC inclui 0,5.
- Logit principal: o IC do AUROC inclui 0,5.
- Logit ampliado: o IC do AUROC inclui 0,5.
- Logit principal - Ingênuo: AUROC IC inclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC IC inclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit ampliado - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit ampliado - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.

### Origens pré-crise de 2007

Avaliação: 530 observações, 21 com y=1, 11 crises, 35 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,360 [0,255; 0,527] | 0,031 [0,022; 0,060] | 0,03859 [0,02110; 0,06937] |
| Logit de crédito | 0,698 [0,416; 0,803] | 0,138 [0,023; 0,393] | 0,03792 [0,02463; 0,06265] |
| Logit principal | 0,676 [0,404; 0,788] | 0,272 [0,026; 0,489] | 0,03601 [0,02445; 0,05710] |
| Logit ampliado | 0,675 [0,410; 0,780] | 0,222 [0,023; 0,447] | 0,03635 [0,02429; 0,05850] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,316 [-0,093; +0,490] | +0,241 [-0,001; +0,436] | -0,00258 [-0,01372; +0,00487] |
| Logit de crédito - Ingênuo | +0,338 [-0,090; +0,501] | +0,106 [-0,005; +0,338] | -0,00067 [-0,00719; +0,00423] |
| Logit principal - Logit de crédito | -0,022 [-0,089; +0,060] | +0,135 [-0,065; +0,263] | -0,00191 [-0,00843; +0,00410] |
| Logit ampliado - Ingênuo | +0,315 [-0,091; +0,482] | +0,191 [-0,003; +0,391] | -0,00224 [-0,01221; +0,00428] |
| Logit ampliado - Logit principal | -0,001 [-0,010; +0,012] | -0,050 [-0,090; -0,001] | +0,00034 [-0,00100; +0,00199] |

- Ingênuo: o IC do AUROC inclui 0,5.
- Logit de crédito: o IC do AUROC inclui 0,5.
- Logit principal: o IC do AUROC inclui 0,5.
- Logit ampliado: o IC do AUROC inclui 0,5.
- Logit principal - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit ampliado - Ingênuo: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit ampliado - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.

## 4. Robustezes (D21)

Não entram no critério de sucesso. Réplicas e blocos como no caso base.

### Horizonte h=3, amostra principal

Avaliação: 715 observações, 71 com y=1, 24 crises, 48 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,150 [0,088; 0,342] | 0,061 [0,033; 0,130] | 0,09089 [0,04505; 0,16973] |
| Logit de crédito | 0,696 [0,615; 0,767] | 0,297 [0,099; 0,471] | 0,08180 [0,04705; 0,14273] |
| Logit principal | 0,737 [0,635; 0,798] | 0,340 [0,170; 0,466] | 0,07945 [0,04318; 0,14474] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,587 [+0,321; +0,679] | +0,279 [+0,130; +0,358] | -0,01145 [-0,02592; -0,00074] |
| Logit de crédito - Ingênuo | +0,546 [+0,315; +0,613] | +0,236 [+0,064; +0,354] | -0,00909 [-0,02655; +0,00251] |
| Logit principal - Logit de crédito | +0,041 [-0,037; +0,098] | +0,043 [-0,051; +0,157] | -0,00235 [-0,00713; +0,00373] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier melhor, IC exclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Horizonte h=3, amostra ampliada

Avaliação: 690 observações, 71 com y=1, 24 crises, 48 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,162 [0,094; 0,325] | 0,064 [0,033; 0,139] | 0,09400 [0,04442; 0,17714] |
| Logit de crédito | 0,695 [0,611; 0,760] | 0,300 [0,096; 0,477] | 0,08399 [0,04651; 0,14796] |
| Logit principal | 0,729 [0,627; 0,790] | 0,347 [0,169; 0,475] | 0,08195 [0,04298; 0,14939] |
| Logit ampliado | 0,718 [0,623; 0,783] | 0,327 [0,153; 0,464] | 0,08330 [0,04319; 0,15222] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,567 [+0,331; +0,657] | +0,283 [+0,130; +0,364] | -0,01205 [-0,02820; -0,00016] |
| Logit de crédito - Ingênuo | +0,533 [+0,330; +0,596] | +0,236 [+0,062; +0,348] | -0,01001 [-0,02904; +0,00270] |
| Logit principal - Logit de crédito | +0,034 [-0,037; +0,089] | +0,047 [-0,045; +0,169] | -0,00204 [-0,00721; +0,00416] |
| Logit ampliado - Ingênuo | +0,556 [+0,328; +0,645] | +0,263 [+0,111; +0,340] | -0,01070 [-0,02517; +0,00003] |
| Logit ampliado - Logit principal | -0,011 [-0,022; +0,004] | -0,020 [-0,056; -0,001] | +0,00135 [-0,00015; +0,00347] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit ampliado: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier melhor, IC exclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit ampliado - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit ampliado - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.

### Exclusão pós-crise de 2 anos, amostra principal

Avaliação: 780 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,178 [0,085; 0,447] | 0,039 [0,021; 0,085] | 0,05745 [0,02522; 0,11326] |
| Logit de crédito | 0,708 [0,605; 0,787] | 0,230 [0,064; 0,376] | 0,05306 [0,02603; 0,10017] |
| Logit principal | 0,681 [0,572; 0,796] | 0,273 [0,087; 0,426] | 0,05239 [0,02354; 0,10331] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,504 [+0,207; +0,626] | +0,234 [+0,061; +0,376] | -0,00506 [-0,01185; -0,00004] |
| Logit de crédito - Ingênuo | +0,530 [+0,204; +0,622] | +0,191 [+0,039; +0,301] | -0,00439 [-0,01323; +0,00151] |
| Logit principal - Logit de crédito | -0,027 [-0,089; +0,055] | +0,043 [-0,063; +0,222] | -0,00067 [-0,00524; +0,00492] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier melhor, IC exclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Exclusão pós-crise de 2 anos, amostra ampliada

Avaliação: 755 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,149 [0,081; 0,354] | 0,039 [0,018; 0,088] | 0,05902 [0,02452; 0,11763] |
| Logit de crédito | 0,705 [0,600; 0,780] | 0,225 [0,062; 0,370] | 0,05429 [0,02545; 0,10310] |
| Logit principal | 0,688 [0,574; 0,795] | 0,255 [0,083; 0,399] | 0,05406 [0,02380; 0,10646] |
| Logit ampliado | 0,681 [0,572; 0,794] | 0,233 [0,077; 0,371] | 0,05449 [0,02398; 0,10730] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,539 [+0,288; +0,650] | +0,217 [+0,058; +0,352] | -0,00496 [-0,01291; +0,00088] |
| Logit de crédito - Ingênuo | +0,556 [+0,287; +0,624] | +0,186 [+0,041; +0,292] | -0,00473 [-0,01398; +0,00142] |
| Logit principal - Logit de crédito | -0,017 [-0,083; +0,065] | +0,031 [-0,063; +0,196] | -0,00023 [-0,00487; +0,00483] |
| Logit ampliado - Ingênuo | +0,532 [+0,297; +0,640] | +0,195 [+0,055; +0,311] | -0,00453 [-0,01167; +0,00076] |
| Logit ampliado - Logit principal | -0,007 [-0,019; +0,014] | -0,022 [-0,065; +0,001] | +0,00043 [-0,00042; +0,00143] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit ampliado: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit ampliado - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit ampliado - Logit principal: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Finlândia realinhada, amostra principal

Avaliação: 753 observações, 49 com y=1, 25 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,167 [0,085; 0,387] | 0,041 [0,021; 0,090] | 0,06159 [0,02773; 0,11875] |
| Logit de crédito | 0,702 [0,595; 0,781] | 0,223 [0,068; 0,369] | 0,05704 [0,02902; 0,10509] |
| Logit principal | 0,734 [0,621; 0,819] | 0,308 [0,103; 0,461] | 0,05445 [0,02595; 0,10474] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,567 [+0,276; +0,669] | +0,266 [+0,079; +0,406] | -0,00714 [-0,01679; -0,00005] |
| Logit de crédito - Ingênuo | +0,536 [+0,261; +0,607] | +0,182 [+0,043; +0,291] | -0,00455 [-0,01415; +0,00202] |
| Logit principal - Logit de crédito | +0,032 [-0,032; +0,094] | +0,085 [-0,027; +0,245] | -0,00259 [-0,00764; +0,00244] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier melhor, IC exclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Finlândia realinhada, amostra ampliada

Avaliação: 728 observações, 49 com y=1, 25 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,171 [0,091; 0,341] | 0,043 [0,020; 0,097] | 0,06349 [0,02723; 0,12333] |
| Logit de crédito | 0,700 [0,591; 0,772] | 0,230 [0,067; 0,374] | 0,05854 [0,02871; 0,10898] |
| Logit principal | 0,725 [0,610; 0,810] | 0,281 [0,092; 0,425] | 0,05699 [0,02705; 0,10908] |
| Logit ampliado | 0,719 [0,609; 0,809] | 0,260 [0,082; 0,407] | 0,05757 [0,02697; 0,11076] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,554 [+0,313; +0,659] | +0,238 [+0,066; +0,361] | -0,00650 [-0,01729; +0,00146] |
| Logit de crédito - Ingênuo | +0,528 [+0,293; +0,595] | +0,187 [+0,044; +0,288] | -0,00495 [-0,01525; +0,00209] |
| Logit principal - Logit de crédito | +0,026 [-0,039; +0,093] | +0,051 [-0,047; +0,195] | -0,00154 [-0,00717; +0,00399] |
| Logit ampliado - Ingênuo | +0,548 [+0,319; +0,651] | +0,217 [+0,056; +0,341] | -0,00592 [-0,01553; +0,00120] |
| Logit ampliado - Logit principal | -0,006 [-0,015; +0,007] | -0,021 [-0,047; -0,001] | +0,00057 [-0,00049; +0,00185] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit ampliado: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit ampliado - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit ampliado - Logit principal: AUROC IC inclui zero; PR-AUC pior, IC exclui zero; Brier IC inclui zero.

### Winsorização 1%/99%, amostra principal

Avaliação: 732 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,167 [0,083; 0,414] | 0,041 [0,021; 0,092] | 0,06086 [0,02684; 0,12133] |
| Logit de crédito | 0,698 [0,592; 0,779] | 0,154 [0,058; 0,301] | 0,05801 [0,02837; 0,11198] |
| Logit principal | 0,723 [0,615; 0,806] | 0,222 [0,072; 0,424] | 0,05650 [0,02563; 0,11332] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,556 [+0,233; +0,664] | +0,181 [+0,042; +0,380] | -0,00436 [-0,01163; +0,00094] |
| Logit de crédito - Ingênuo | +0,531 [+0,223; +0,608] | +0,114 [+0,032; +0,222] | -0,00285 [-0,00945; +0,00198] |
| Logit principal - Logit de crédito | +0,025 [-0,044; +0,090] | +0,068 [-0,042; +0,263] | -0,00150 [-0,00616; +0,00374] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Winsorização 1%/99%, amostra ampliada

Avaliação: 707 observações, 47 com y=1, 24 crises, 49 anos. Réplicas descartadas e sorteadas de novo: 0.

| modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,149 [0,084; 0,351] | 0,041 [0,019; 0,095] | 0,06278 [0,02641; 0,12559] |
| Logit de crédito | 0,698 [0,589; 0,772] | 0,163 [0,058; 0,310] | 0,05947 [0,02809; 0,11557] |
| Logit principal | 0,715 [0,601; 0,796] | 0,204 [0,067; 0,400] | 0,05881 [0,02597; 0,11742] |
| Logit ampliado | 0,710 [0,592; 0,785] | 0,210 [0,064; 0,394] | 0,05890 [0,02543; 0,11857] |

| diferença | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Logit principal - Ingênuo | +0,567 [+0,285; +0,660] | +0,162 [+0,040; +0,353] | -0,00396 [-0,01240; +0,00201] |
| Logit de crédito - Ingênuo | +0,549 [+0,284; +0,608] | +0,121 [+0,035; +0,230] | -0,00331 [-0,01088; +0,00223] |
| Logit principal - Logit de crédito | +0,017 [-0,050; +0,082] | +0,041 [-0,056; +0,225] | -0,00066 [-0,00581; +0,00505] |
| Logit ampliado - Ingênuo | +0,562 [+0,273; +0,652] | +0,168 [+0,038; +0,342] | -0,00388 [-0,01108; +0,00120] |
| Logit ampliado - Logit principal | -0,005 [-0,020; +0,008] | +0,006 [-0,018; +0,021] | +0,00008 [-0,00095; +0,00130] |

- Ingênuo: o IC do AUROC fica abaixo de 0,5.
- Logit de crédito: o IC do AUROC fica acima de 0,5.
- Logit principal: o IC do AUROC fica acima de 0,5.
- Logit ampliado: o IC do AUROC fica acima de 0,5.
- Logit principal - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit de crédito - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit principal - Logit de crédito: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.
- Logit ampliado - Ingênuo: AUROC melhor, IC exclui zero; PR-AUC melhor, IC exclui zero; Brier IC inclui zero.
- Logit ampliado - Logit principal: AUROC IC inclui zero; PR-AUC IC inclui zero; Brier IC inclui zero.

### Robustezes sem 2007-2008 e pré-crise

| robustez | amostra | recorte | obs/y=1/crises | AUROC ingênuo | AUROC principal | Brier principal - ingênuo | AUROC ampliado |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Horizonte h=3 | principal | Sem 2007-2008 | 649/32/11 | 0,290 [0,200; 0,551] | 0,728 [0,521; 0,826] | -0,00403 [-0,01196; +0,00332] | - |
| Horizonte h=3 | principal | Origens pré-crise de 2007 | 538/32/11 | 0,335 [0,227; 0,560] | 0,688 [0,483; 0,782] | -0,00370 [-0,01430; +0,00388] | - |
| Horizonte h=3 | ampliada | Sem 2007-2008 | 624/32/11 | 0,255 [0,166; 0,517] | 0,722 [0,518; 0,818] | -0,00378 [-0,01401; +0,00480] | 0,718 [0,517; 0,811] |
| Horizonte h=3 | ampliada | Origens pré-crise de 2007 | 513/32/11 | 0,312 [0,227; 0,570] | 0,681 [0,481; 0,776] | -0,00405 [-0,01775; +0,00500] | 0,675 [0,474; 0,763] |
| Exclusão pós-crise de 2 anos | principal | Sem 2007-2008 | 731/21/11 | 0,370 [0,238; 0,614] | 0,733 [0,495; 0,843] | -0,00327 [-0,00915; +0,00137] | - |
| Exclusão pós-crise de 2 anos | principal | Origens pré-crise de 2007 | 577/21/11 | 0,426 [0,274; 0,613] | 0,681 [0,411; 0,789] | -0,00308 [-0,01091; +0,00244] | - |
| Exclusão pós-crise de 2 anos | ampliada | Sem 2007-2008 | 706/21/11 | 0,293 [0,203; 0,495] | 0,728 [0,488; 0,836] | -0,00240 [-0,00908; +0,00276] | 0,734 [0,503; 0,840] |
| Exclusão pós-crise de 2 anos | ampliada | Origens pré-crise de 2007 | 552/21/11 | 0,377 [0,262; 0,537] | 0,671 [0,408; 0,779] | -0,00254 [-0,01164; +0,00369] | 0,678 [0,422; 0,780] |
| Finlândia realinhada | principal | Sem 2007-2008 | 701/23/12 | 0,320 [0,218; 0,570] | 0,754 [0,470; 0,859] | -0,00392 [-0,01237; +0,00234] | - |
| Finlândia realinhada | principal | Origens pré-crise de 2007 | 567/23/12 | 0,372 [0,250; 0,571] | 0,712 [0,419; 0,819] | -0,00432 [-0,01543; +0,00285] | - |
| Finlândia realinhada | ampliada | Sem 2007-2008 | 676/23/12 | 0,265 [0,190; 0,481] | 0,742 [0,466; 0,849] | -0,00280 [-0,01235; +0,00423] | 0,743 [0,478; 0,847] |
| Finlândia realinhada | ampliada | Origens pré-crise de 2007 | 542/23/12 | 0,334 [0,240; 0,533] | 0,700 [0,418; 0,806] | -0,00345 [-0,01617; +0,00474] | 0,701 [0,425; 0,805] |
| Winsorização 1%/99% | principal | Sem 2007-2008 | 683/21/11 | 0,344 [0,230; 0,585] | 0,733 [0,463; 0,844] | -0,00310 [-0,01013; +0,00250] | - |
| Winsorização 1%/99% | principal | Origens pré-crise de 2007 | 555/21/11 | 0,397 [0,261; 0,581] | 0,690 [0,413; 0,801] | -0,00323 [-0,01238; +0,00318] | - |
| Winsorização 1%/99% | ampliada | Sem 2007-2008 | 658/21/11 | 0,287 [0,206; 0,494] | 0,721 [0,451; 0,833] | -0,00229 [-0,01051; +0,00411] | 0,708 [0,436; 0,819] |
| Winsorização 1%/99% | ampliada | Origens pré-crise de 2007 | 530/21/11 | 0,360 [0,255; 0,527] | 0,676 [0,399; 0,785] | -0,00288 [-0,01366; +0,00449] | 0,662 [0,393; 0,766] |

## 5. Sensibilidade ao tamanho do bloco

Caso base. Os valores pontuais não mudam; só os intervalos.

| amostra | recorte | bloco | AUROC principal | AUROC principal - ingênuo | Brier principal - ingênuo | descartes |
| --- | --- | --- | --- | --- | --- | --- |
| principal | Todas as origens | 3 | 0,716 [0,607; 0,800] | +0,549 [+0,244; +0,648] | -0,00627 [-0,01422; +0,00025] | 0 |
| principal | Todas as origens | 5 | 0,716 [0,605; 0,801] | +0,549 [+0,229; +0,659] | -0,00627 [-0,01501; +0,00015] | 0 |
| principal | Todas as origens | 10 | 0,716 [0,612; 0,771] | +0,549 [+0,287; +0,665] | -0,00627 [-0,01494; -0,00058] | 0 |
| principal | Sem 2007-2008 | 3 | 0,732 [0,505; 0,846] | +0,388 [+0,006; +0,555] | -0,00323 [-0,01025; +0,00222] | 0 |
| principal | Sem 2007-2008 | 5 | 0,732 [0,465; 0,844] | +0,388 [-0,077; +0,571] | -0,00323 [-0,01037; +0,00241] | 0 |
| principal | Sem 2007-2008 | 10 | 0,732 [0,482; 0,817] | +0,388 [-0,112; +0,510] | -0,00323 [-0,01064; +0,00232] | 2 |
| principal | Origens pré-crise de 2007 | 3 | 0,687 [0,452; 0,797] | +0,290 [-0,079; +0,458] | -0,00335 [-0,01265; +0,00302] | 1 |
| principal | Origens pré-crise de 2007 | 5 | 0,687 [0,409; 0,797] | +0,290 [-0,142; +0,475] | -0,00335 [-0,01267; +0,00301] | 0 |
| principal | Origens pré-crise de 2007 | 10 | 0,687 [0,475; 0,762] | +0,290 [-0,055; +0,469] | -0,00335 [-0,01377; +0,00281] | 0 |
| ampliada | Todas as origens | 3 | 0,706 [0,598; 0,793] | +0,557 [+0,301; +0,649] | -0,00570 [-0,01486; +0,00168] | 0 |
| ampliada | Todas as origens | 5 | 0,706 [0,592; 0,795] | +0,557 [+0,285; +0,655] | -0,00570 [-0,01564; +0,00168] | 0 |
| ampliada | Todas as origens | 10 | 0,706 [0,598; 0,759] | +0,557 [+0,298; +0,646] | -0,00570 [-0,01542; +0,00086] | 0 |
| ampliada | Sem 2007-2008 | 3 | 0,723 [0,495; 0,839] | +0,436 [+0,083; +0,601] | -0,00223 [-0,01045; +0,00409] | 0 |
| ampliada | Sem 2007-2008 | 5 | 0,723 [0,464; 0,834] | +0,436 [-0,001; +0,596] | -0,00223 [-0,01074; +0,00422] | 0 |
| ampliada | Sem 2007-2008 | 10 | 0,723 [0,482; 0,806] | +0,436 [-0,026; +0,541] | -0,00223 [-0,01112; +0,00426] | 2 |
| ampliada | Origens pré-crise de 2007 | 3 | 0,676 [0,443; 0,790] | +0,316 [-0,025; +0,477] | -0,00258 [-0,01332; +0,00468] | 1 |
| ampliada | Origens pré-crise de 2007 | 5 | 0,676 [0,404; 0,788] | +0,316 [-0,093; +0,490] | -0,00258 [-0,01372; +0,00487] | 0 |
| ampliada | Origens pré-crise de 2007 | 10 | 0,676 [0,472; 0,753] | +0,316 [-0,012; +0,443] | -0,00258 [-0,01507; +0,00484] | 0 |

## 6. Calibração (D20)

Cinco grupos por quantis da probabilidade prevista; empates ficam juntos.

![Calibração](fase3_calibracao.png)

Caso base, amostra principal:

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

Caso base, amostra ampliada:

| modelo | grupo | n | y=1 | previsto (faixa) | previsto médio | observado |
| --- | --- | --- | --- | --- | --- | --- |
| Ingênuo | 1 | 145 | 32 | 0,054 a 0,056 | 0,056 | 0,221 |
| Ingênuo | 2 | 137 | 9 | 0,057 a 0,059 | 0,058 | 0,066 |
| Ingênuo | 3 | 137 | 3 | 0,060 a 0,062 | 0,061 | 0,022 |
| Ingênuo | 4 | 150 | 3 | 0,062 a 0,066 | 0,063 | 0,020 |
| Ingênuo | 5 | 138 | 0 | 0,067 a 0,073 | 0,070 | 0,000 |
| Ingênuo | total | 707 | 47 | 0,054 a 0,073 | 0,062 | 0,066 |
| Logit de crédito | 1 | 141 | 8 | 0,000 a 0,035 | 0,024 | 0,057 |
| Logit de crédito | 2 | 142 | 1 | 0,035 a 0,049 | 0,042 | 0,007 |
| Logit de crédito | 3 | 141 | 7 | 0,049 a 0,062 | 0,055 | 0,050 |
| Logit de crédito | 4 | 142 | 7 | 0,062 a 0,090 | 0,075 | 0,049 |
| Logit de crédito | 5 | 141 | 24 | 0,090 a 0,673 | 0,162 | 0,170 |
| Logit de crédito | total | 707 | 47 | 0,000 a 0,673 | 0,071 | 0,066 |
| Logit principal | 1 | 141 | 3 | 0,000 a 0,007 | 0,004 | 0,021 |
| Logit principal | 2 | 142 | 2 | 0,007 a 0,015 | 0,011 | 0,014 |
| Logit principal | 3 | 141 | 12 | 0,016 a 0,033 | 0,023 | 0,085 |
| Logit principal | 4 | 142 | 11 | 0,034 a 0,082 | 0,054 | 0,077 |
| Logit principal | 5 | 141 | 19 | 0,082 a 0,590 | 0,188 | 0,135 |
| Logit principal | total | 707 | 47 | 0,000 a 0,590 | 0,056 | 0,066 |
| Logit ampliado | 1 | 141 | 3 | 0,000 a 0,005 | 0,003 | 0,021 |
| Logit ampliado | 2 | 142 | 4 | 0,005 a 0,012 | 0,008 | 0,028 |
| Logit ampliado | 3 | 141 | 10 | 0,012 a 0,028 | 0,019 | 0,071 |
| Logit ampliado | 4 | 142 | 11 | 0,028 a 0,069 | 0,045 | 0,077 |
| Logit ampliado | 5 | 141 | 19 | 0,070 a 0,590 | 0,168 | 0,135 |
| Logit ampliado | total | 707 | 47 | 0,000 a 0,590 | 0,049 | 0,066 |

## 7. Convergência e separação (D15)

| cenário | amostra | modelo | origens | sem convergência | separação completa | separação quase completa |
| --- | --- | --- | --- | --- | --- | --- |
| base | principal | Logit de crédito | 49 | 0 | 0 | 0 |
| base | principal | Logit principal | 49 | 0 | 0 | 0 |
| base | ampliada | Logit de crédito | 49 | 0 | 0 | 0 |
| base | ampliada | Logit principal | 49 | 0 | 0 | 0 |
| base | ampliada | Logit ampliado | 49 | 0 | 0 | 0 |
| h3 | principal | Logit de crédito | 48 | 0 | 0 | 0 |
| h3 | principal | Logit principal | 48 | 0 | 0 | 0 |
| h3 | ampliada | Logit de crédito | 48 | 0 | 0 | 0 |
| h3 | ampliada | Logit principal | 48 | 0 | 0 | 0 |
| h3 | ampliada | Logit ampliado | 48 | 0 | 0 | 0 |
| pos2 | principal | Logit de crédito | 49 | 0 | 0 | 0 |
| pos2 | principal | Logit principal | 49 | 0 | 0 | 0 |
| pos2 | ampliada | Logit de crédito | 49 | 0 | 0 | 0 |
| pos2 | ampliada | Logit principal | 49 | 0 | 0 | 0 |
| pos2 | ampliada | Logit ampliado | 49 | 0 | 0 | 0 |
| fin | principal | Logit de crédito | 49 | 0 | 0 | 0 |
| fin | principal | Logit principal | 49 | 0 | 0 | 0 |
| fin | ampliada | Logit de crédito | 49 | 0 | 0 | 0 |
| fin | ampliada | Logit principal | 49 | 0 | 0 | 0 |
| fin | ampliada | Logit ampliado | 49 | 0 | 0 | 0 |
| winsor | principal | Logit de crédito | 49 | 0 | 0 | 0 |
| winsor | principal | Logit principal | 49 | 0 | 0 | 0 |
| winsor | ampliada | Logit de crédito | 49 | 0 | 0 | 0 |
| winsor | ampliada | Logit principal | 49 | 0 | 0 | 0 |
| winsor | ampliada | Logit ampliado | 49 | 0 | 0 | 0 |

Nenhuma origem sinalizada; não há métricas a repetir.

## 8. Coeficientes padronizados (caso base)

Efeito de um desvio-padrão do treino sobre o log da razão de chances. Associação preditiva, não causal. Todos os anos em `fase3_coeficientes.csv`.

| amostra | modelo | variável | T=1970 | T=1990 | T=2005 | T=2018 | mínimo | máximo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| principal | Logit de crédito | d2_credito | +0,41 | +0,48 | +0,46 | +0,58 | +0,41 | +0,58 |
| principal | Logit principal | d2_credito | +0,39 | +0,47 | +0,48 | +0,41 | +0,38 | +0,54 |
| principal | Logit principal | inclinacao | -0,68 | -0,61 | -0,65 | -0,64 | -0,70 | -0,61 |
| principal | Logit principal | d2_credito_outros | -0,14 | -0,07 | -0,11 | +0,62 | -0,15 | +0,62 |
| principal | Logit principal | inclinacao_outros | -0,52 | -0,47 | -0,46 | -0,48 | -0,54 | -0,41 |
| ampliada | Logit de crédito | d2_credito | +0,47 | +0,56 | +0,54 | +0,67 | +0,47 | +0,67 |
| ampliada | Logit principal | d2_credito | +0,54 | +0,59 | +0,60 | +0,46 | +0,42 | +0,68 |
| ampliada | Logit principal | inclinacao | -0,96 | -0,64 | -0,69 | -0,66 | -0,96 | -0,63 |
| ampliada | Logit principal | d2_credito_outros | -0,33 | -0,15 | -0,18 | +0,78 | -0,34 | +0,78 |
| ampliada | Logit principal | inclinacao_outros | -0,49 | -0,44 | -0,43 | -0,46 | -0,53 | -0,36 |
| ampliada | Logit ampliado | d2_credito | +0,49 | +0,54 | +0,54 | +0,41 | +0,37 | +0,64 |
| ampliada | Logit ampliado | inclinacao | -0,97 | -0,62 | -0,69 | -0,64 | -0,97 | -0,62 |
| ampliada | Logit ampliado | d2_credito_outros | -0,40 | -0,18 | -0,20 | +0,83 | -0,42 | +0,83 |
| ampliada | Logit ampliado | inclinacao_outros | -0,47 | -0,40 | -0,40 | -0,45 | -0,51 | -0,34 |
| ampliada | Logit ampliado | d2_imoveis_real | +0,08 | +0,09 | +0,08 | -0,01 | -0,02 | +0,13 |
| ampliada | Logit ampliado | ca_pib | -0,14 | -0,25 | -0,24 | -0,18 | -0,27 | -0,14 |
| ampliada | Logit ampliado | inflacao | -0,18 | -0,14 | -0,14 | -0,03 | -0,31 | -0,03 |

## 9. Verificações

Vazamento: todos os dados brutos posteriores a T são trocados por números aleatórios (inclusive as crises), e painel, treino e previsão de T são refeitos.

| amostra | origens | mesmas observações em T | mudança máxima na previsão de T | origens que mudam se T-1 e T também são trocados (controle) | ok |
| --- | --- | --- | --- | --- | --- |
| principal | 49 | sim | 0.0e+00 | 49 | sim |
| ampliada | 49 | sim | 0.0e+00 | 49 | sim |

Coeficientes conferidos com um otimizador independente (scipy, trust-exact):

| amostra | origem | modelo | diferença máxima | ok |
| --- | --- | --- | --- | --- |
| principal | 1970 | credito | 3.1e-08 | sim |
| principal | 1970 | principal | 7.6e-08 | sim |
| principal | 1990 | credito | 3.1e-09 | sim |
| principal | 1990 | principal | 9.7e-09 | sim |
| principal | 2018 | credito | 1.1e-07 | sim |
| principal | 2018 | principal | 1.2e-08 | sim |
| ampliada | 1970 | credito | 7.2e-08 | sim |
| ampliada | 1970 | principal | 1.1e-07 | sim |
| ampliada | 1970 | ampliado | 4.0e-07 | sim |
| ampliada | 1990 | credito | 7.4e-09 | sim |
| ampliada | 1990 | principal | 1.5e-08 | sim |
| ampliada | 1990 | ampliado | 1.2e-07 | sim |
| ampliada | 2018 | credito | 7.1e-09 | sim |
| ampliada | 2018 | principal | 2.2e-08 | sim |
| ampliada | 2018 | ampliado | 1.1e-07 | sim |

Maior AUROC em qualquer especificação ou recorte: 0,754.

## 10. Todas as especificações rodadas (para o log de DECISIONS.md)

Obs. / crises da avaliação. Nada foi rodado além desta lista; o caso base também foi avaliado com blocos de 3 e de 10 anos.

| Data | Fase | Especificação | Amostra (obs. / crises) | AUROC | Brier | Observação |
| --- | --- | --- | --- | --- | --- | --- |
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
