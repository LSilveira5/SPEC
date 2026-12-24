# Robustez: stir da Finlandia realinhada em um ano (somente contagens)

Para t de 1988 a 2013, stir(t) = valor registrado na base em t-1; t=1987 fica ausente; de 2014 em diante, o valor original. ITA 1989 e IRL 1970 continuam excluidos. Nao altera a amostra principal nem o arquivo bruto.

Celulas: obs / y=1 / crises.

| etapa | base_h2_pos4 | robustez_h3_pos4 | robustez_h2_pos2 |
|---|---|---|---|
| E0 | 2718/171/86 | 2718/256/86 | 2718/171/86 |
| E1 | 2283/157/81 | 2283/228/81 | 2454/166/84 |
| E2 | 2078/154/81 | 2078/219/81 | 2243/163/84 |
| E3 | 2042/154/81 | 2024/219/81 | 2207/163/84 |
| E4 | 1998/154/81 | 1980/219/81 | 2163/163/84 |
| E4b | 1996/153/81 | 1978/218/81 | 2161/162/84 |
| E5 | 1715/129/68 | 1698/185/68 | 1858/137/71 |
| E6 | 1411/94/50 | 1394/137/50 | 1518/97/51 |

## Finlandia (h=2, pos 4)

| etapa | descricao | obs | y1 | crises |
|---|---|---|---|---|
| E0 | base bruta | 151 | 10 | 5 |
| E1 | sem pos-crise | 126 | 10 | 5 |
| E2 | sem guerras | 114 | 10 | 5 |
| E3 | sem os 2 ultimos anos (h=3: 3) | 112 | 10 | 5 |
| E4 | rotulo observavel (crisisJST ausente) | 112 | 10 | 5 |
| E4b | sem dado posterior a t (D12) | 112 | 10 | 5 |
| E5 | conjunto principal | 107 | 10 | 5 |
| E6 | conjunto ampliado | 82 | 6 | 3 |

## Treino antes de 1970 e de 1970 em diante

| cenario | conjunto | treino_t_ate | treino_obs | treino_y1 | treino_crises | t1970_obs | t1970_y1 | t1970_crises | t1970_crises_sem_2007_08 |
|---|---|---|---|---|---|---|---|---|---|
| base_h2_pos4 | principal | 1968 | 944 | 80 | 43 | 753 | 49 | 25 | 12 |
| base_h2_pos4 | ampliado | 1968 | 668 | 45 | 25 | 728 | 49 | 25 | 12 |
| robustez_h3_pos4 | principal | 1967 | 926 | 111 | 43 | 736 | 74 | 25 | 12 |
| robustez_h3_pos4 | ampliado | 1967 | 653 | 63 | 25 | 711 | 74 | 25 | 12 |
| robustez_h2_pos2 | principal | 1968 | 1037 | 88 | 46 | 803 | 49 | 25 | 12 |
| robustez_h2_pos2 | ampliado | 1968 | 725 | 48 | 26 | 778 | 49 | 25 | 12 |

## Menor numero de outros paises nas medias (h=2)

| conjunto | min_paises_credito | min_paises_inclinacao |
|---|---|---|
| principal | 8 | 10 |
| ampliado | 8 | 10 |
