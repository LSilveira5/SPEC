# Fase 5: comparação final

Gerado por `python src/fase5.py` a partir de `fase4_resultados.csv`. Caso base, previsões fora da amostra, IC de 90% entre colchetes.

### Todas, 1970-2018

732 observações, 47 com y=1, 24 crises.

| Modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,167 [0,083; 0,414] | 0,041 [0,021; 0,092] | 0,06086 [0,02684; 0,12133] |
| Logit só com crédito | 0,700 [0,595; 0,780] | 0,233 [0,068; 0,380] | 0,05623 [0,02809; 0,10686] |
| Logit principal | 0,716 [0,605; 0,801] | 0,290 [0,100; 0,439] | 0,05459 [0,02559; 0,10770] |
| Random Forest | 0,703 [0,574; 0,774] | 0,114 [0,046; 0,250] | 0,06035 [0,03044; 0,11334] |

### Sem 2007-2008

683 observações, 21 com y=1, 11 crises.

| Modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,344 [0,230; 0,585] | 0,024 [0,014; 0,048] | 0,03193 [0,01668; 0,05486] |
| Logit só com crédito | 0,718 [0,424; 0,817] | 0,117 [0,016; 0,316] | 0,03167 [0,01980; 0,05047] |
| Logit principal | 0,732 [0,465; 0,844] | 0,271 [0,020; 0,497] | 0,02870 [0,01728; 0,04611] |
| Random Forest | 0,666 [0,396; 0,791] | 0,064 [0,017; 0,191] | 0,03491 [0,02164; 0,05473] |

### Só até 2004

555 observações, 21 com y=1, 11 crises.

| Modelo | AUROC | PR-AUC | Brier |
| --- | --- | --- | --- |
| Ingênuo | 0,397 [0,261; 0,581] | 0,032 [0,023; 0,058] | 0,03786 [0,02184; 0,06629] |
| Logit só com crédito | 0,701 [0,422; 0,807] | 0,139 [0,022; 0,387] | 0,03738 [0,02537; 0,06014] |
| Logit principal | 0,687 [0,409; 0,797] | 0,298 [0,023; 0,512] | 0,03451 [0,02371; 0,05470] |
| Random Forest | 0,639 [0,387; 0,755] | 0,072 [0,022; 0,254] | 0,04159 [0,02864; 0,06480] |

## Estados Unidos, Reino Unido e Espanha, 1995-2010

![Probabilidades](fase5_probabilidades.png)
