# Fase 2: alvo e variaveis

Gerado por `python src/features.py`. Descricao incondicional: nenhuma variavel e cruzada com crises e nenhum valor e cortado, transformado ou excluido alem das exclusoes D12.

Dados: Jorda, Schularick e Taylor (2017), JST Macrohistory Database R6, CC BY-NC-SA 4.0.

## Formulas e unidades

| variavel | conjunto | formula | unidade |
| --- | --- | --- | --- |
| d2_credito | principal | tloans/gdp em t menos tloans/gdp em t-2 (D8) | fracao do PIB (0,10 = 10 p.p. do PIB) |
| inclinacao | principal | ltrate - stir em t | pontos percentuais (1 = 1 p.p.) |
| d2_credito_outros | principal | media simples de d2_credito dos outros paises com dado em t (D7) | fracao do PIB |
| inclinacao_outros | principal | media simples de inclinacao dos outros paises com dado em t (D7) | pontos percentuais |
| d2_imoveis_real | ampliado | (hpnom/cpi em t) / (hpnom/cpi em t-2) - 1 (D8) | fracao (0,10 = 10% em dois anos) |
| ca_pib | ampliado | ca/gdp em t | fracao do PIB |
| inflacao | ampliado | cpi em t / cpi em t-1 - 1 (D9) | fracao (0,10 = 10% ao ano) |

Defasagens por ano de calendario. As unidades diferem entre variaveis: inclinacao esta em pontos percentuais e as demais em fracao.

## Contagens

Confronto com a tabela de amostra da Fase 1, total e por pais.

| cenario | conjunto | obs / y=1 / crises | total esperado | celulas por pais divergentes | ok |
| --- | --- | --- | --- | --- | --- |
| base_h2_pos4 | principal | 1694/127/67 | 1694/127/67 | 0 | sim |
| base_h2_pos4 | ampliado | 1390/92/49 | 1390/92/49 | 0 | sim |
| robustez_h3_pos4 | principal | 1677/182/67 | 1677/182/67 | 0 | sim |
| robustez_h3_pos4 | ampliado | 1373/134/49 | 1373/134/49 | 0 | sim |
| robustez_h2_pos2 | principal | 1835/135/70 | 1835/135/70 | 0 | sim |
| robustez_h2_pos2 | ampliado | 1495/95/50 | 1495/95/50 | 0 | sim |

Caso base por pais (obs / y=1 / crises):

| iso | principal | ampliado |
| --- | --- | --- |
| AUS | 121/4/2 | 121/4/2 |
| BEL | 89/5/3 | 89/5/3 |
| CAN | 78/0/0 | 68/0/0 |
| CHE | 108/8/4 | 74/6/3 |
| DEU | 101/9/5 | 85/9/5 |
| DNK | 102/12/6 | 98/8/4 |
| ESP | 75/9/5 | 36/4/2 |
| FIN | 86/8/4 | 61/4/2 |
| FRA | 90/4/2 | 90/4/2 |
| GBR | 105/8/4 | 89/6/3 |
| IRL | 72/2/1 | 66/2/1 |
| ITA | 80/10/6 | 36/3/2 |
| JPN | 86/10/6 | 60/5/3 |
| NLD | 92/2/1 | 91/2/1 |
| NOR | 112/8/4 | 112/8/4 |
| PRT | 93/6/3 | 24/2/1 |
| SWE | 104/12/6 | 100/11/6 |
| USA | 100/10/5 | 90/9/5 |
| TOTAL | 1694/127/67 | 1390/92/49 |

## Comparacao com a implementacao de src/load.py

Base inteira, 2718 linhas. Valores infinitos: 0.

| variavel | n | ausencias divergentes | diferenca absoluta maxima | ok |
| --- | --- | --- | --- | --- |
| d2_credito | 2384 | 0 | 0.00e+00 | sim |
| inclinacao | 2464 | 0 | 0.00e+00 | sim |
| d2_credito_outros | 2682 | 0 | 2.78e-17 | sim |
| inclinacao_outros | 2718 | 0 | 8.88e-16 | sim |
| d2_imoveis_real | 2003 | 0 | 0.00e+00 | sim |
| ca_pib | 2484 | 0 | 0.00e+00 | sim |
| inflacao | 2648 | 0 | 0.00e+00 | sim |

## Verificacao de vazamento na base real

Para cada corte t, os dados posteriores a t sao trocados por numeros aleatorios, apagados ou removidos. As variaveis ate t nao podem mudar: mesmas ausencias e diferenca de no maximo 1e-12 (arredondamento da soma nas medias). O controle mostra que a troca chega as variaveis posteriores.

| modo | cortes | n de cortes | cortes com mudanca ate t | diferenca maxima ate t | cortes com mudanca depois de t (controle) | ok |
| --- | --- | --- | --- | --- | --- | --- |
| altera | 1870 a 2019 | 150 | 0 | 0.0e+00 | 150 | sim |
| ausente | 1870 a 2019 | 150 | 0 | 0.0e+00 | 150 | sim |
| remove | 1870 a 2019 | 150 | 0 | 4.4e-16 | nao se aplica | sim |

A verificacao cobre o codigo, nao a fonte: um valor da base que ja embute dado futuro (como nos casos da D12) nao e detectado aqui.

## Estatisticas descritivas

### Amostra principal (h=2, pos 4)

| variavel | n | media | desvio | min | p1 | p5 | p25 | p50 | p75 | p95 | p99 | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| d2_credito | 1694 | 0.0189 | 0.0635 | -0.5146 | -0.1549 | -0.0755 | -0.0084 | 0.0161 | 0.0461 | 0.1169 | 0.1987 | 0.4025 |
| inclinacao | 1694 | 0.7423 | 1.7288 | -6.8405 | -4.2915 | -1.8698 | -0.2106 | 0.7550 | 1.6685 | 3.2288 | 6.3565 | 14.1500 |
| d2_credito_outros | 1694 | 0.0175 | 0.0300 | -0.0682 | -0.0585 | -0.0403 | 0.0062 | 0.0186 | 0.0324 | 0.0636 | 0.1054 | 0.1151 |
| inclinacao_outros | 1694 | 0.8197 | 0.8617 | -1.6706 | -1.0577 | -0.6690 | 0.1472 | 0.9509 | 1.4767 | 2.0750 | 2.4239 | 2.9566 |

| variavel | 5 menores | 5 maiores |
| --- | --- | --- |
| d2_credito | IRL 2015: -0.5146; IRL 2016: -0.3214; IRL 2014: -0.3071; CHE 1937: -0.2937; DEU 1920: -0.2905 | ESP 2006: 0.4025; IRL 2006: 0.3996; IRL 2005: 0.3855; ESP 2007: 0.3398; CHE 1922: 0.3387 |
| inclinacao | JPN 1900: -6.8405; JPN 1897: -6.5390; JPN 1898: -6.1885; FIN 1984: -6.0125; FIN 1983: -5.1042 | FIN 1961: 14.1500; FIN 1960: 9.6500; FIN 1959: 9.0500; FIN 1955: 8.4500; PRT 1898: 8.3200 |
| d2_credito_outros | CAN 2011: -0.0682; GBR 1937: -0.0681; IRL 1937: -0.0676; PRT 1937: -0.0663; FIN 1937: -0.0660 | DEU 2007: 0.1151; CHE 2007: 0.1143; NLD 2007: 0.1140; DEU 2006: 0.1131; CHE 2006: 0.1121 |
| inclinacao_outros | AUS 1907: -1.6706; FRA 1907: -1.6341; ESP 1907: -1.6323; FIN 1907: -1.5676; DEU 1907: -1.5563 | AUS 2011: 2.9566; NOR 2011: 2.9452; JPN 2011: 2.9032; JPN 2009: 2.8557; NOR 2009: 2.8358 |

| variavel | mais distante | distancia em desvios-padrao | distancia da mediana em amplitudes interquartis | % da soma de quadrados: 1 obs. | % 5 obs. | obs. a mais de 5 desvios |
| --- | --- | --- | --- | --- | --- | --- |
| d2_credito | IRL 2015 | 8.4 | 9.7 | 4.2 | 12.1 | 8 |
| inclinacao | FIN 1961 | 7.8 | 7.1 | 3.6 | 8.8 | 2 |
| d2_credito_outros | DEU 2007 | 3.3 | 3.7 | 0.6 | 3.0 | 0 |
| inclinacao_outros | AUS 1907 | 2.9 | 2.0 | 0.5 | 2.4 | 0 |

### Amostra ampliada (h=2, pos 4)

| variavel | n | media | desvio | min | p1 | p5 | p25 | p50 | p75 | p95 | p99 | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| d2_credito | 1390 | 0.0192 | 0.0668 | -0.5146 | -0.1585 | -0.0770 | -0.0110 | 0.0159 | 0.0471 | 0.1213 | 0.2070 | 0.4025 |
| inclinacao | 1390 | 0.7843 | 1.6237 | -6.0125 | -3.1919 | -1.6523 | -0.1672 | 0.7983 | 1.6653 | 3.1536 | 5.1559 | 14.1500 |
| d2_credito_outros | 1390 | 0.0179 | 0.0316 | -0.0682 | -0.0586 | -0.0404 | 0.0054 | 0.0184 | 0.0345 | 0.0660 | 0.1058 | 0.1151 |
| inclinacao_outros | 1390 | 0.8598 | 0.8565 | -1.6706 | -1.0549 | -0.6459 | 0.2010 | 1.0062 | 1.5136 | 2.1016 | 2.5371 | 2.9566 |
| d2_imoveis_real | 1390 | 0.0609 | 0.1628 | -0.5086 | -0.2563 | -0.1502 | -0.0216 | 0.0457 | 0.1184 | 0.3011 | 0.5621 | 1.8903 |
| ca_pib | 1390 | -0.0026 | 0.0407 | -0.1934 | -0.1130 | -0.0663 | -0.0243 | -0.0007 | 0.0190 | 0.0631 | 0.1092 | 0.1598 |
| inflacao | 1390 | 0.0338 | 0.0498 | -0.1845 | -0.0767 | -0.0274 | 0.0087 | 0.0241 | 0.0503 | 0.1211 | 0.1780 | 0.5863 |

| variavel | 5 menores | 5 maiores |
| --- | --- | --- |
| d2_credito | IRL 2015: -0.5146; IRL 2016: -0.3214; IRL 2014: -0.3071; CHE 1937: -0.2937; ESP 2013: -0.2563 | ESP 2006: 0.4025; IRL 2006: 0.3996; IRL 2005: 0.3855; ESP 2007: 0.3398; CHE 1922: 0.3387 |
| inclinacao | FIN 1984: -6.0125; FIN 1983: -5.1042; IRL 1992: -4.8521; ITA 1974: -4.6992; CHE 1989: -4.4900 | FIN 1961: 14.1500; FIN 1960: 9.6500; FIN 1959: 9.0500; FIN 1955: 8.4500; FIN 1958: 8.2500 |
| d2_credito_outros | CAN 2011: -0.0682; GBR 1937: -0.0681; FIN 1937: -0.0660; JPN 2011: -0.0652; SWE 1937: -0.0643 | DEU 2007: 0.1151; CHE 2007: 0.1143; NLD 2007: 0.1140; DEU 2006: 0.1131; CHE 2006: 0.1121 |
| inclinacao_outros | AUS 1907: -1.6706; FRA 1907: -1.6341; FIN 1907: -1.5676; DEU 1907: -1.5563; GBR 1907: -1.5476 | AUS 2011: 2.9566; NOR 2011: 2.9452; JPN 2011: 2.9032; JPN 2009: 2.8557; NOR 2009: 2.8358 |
| d2_imoveis_real | FIN 1919: -0.5086; NLD 1936: -0.4054; FIN 1913: -0.3625; FRA 1948: -0.3547; FIN 1938: -0.3388 | FIN 1927: 1.8903; FIN 1926: 1.5161; BEL 1922: 1.1941; FIN 1928: 1.1624; AUS 1951: 1.0743 |
| ca_pib | FIN 1919: -0.1934; AUS 1921: -0.1733; NOR 1919: -0.1726; AUS 1930: -0.1688; FRA 1948: -0.1487 | NOR 2005: 0.1598; NOR 2006: 0.1589; NOR 2008: 0.1539; NOR 2000: 0.1518; NOR 2001: 0.1508 |
| inflacao | SWE 1921: -0.1845; CHE 1922: -0.1800; DNK 1926: -0.1463; GBR 1922: -0.1400; BEL 1904: -0.1236 | FRA 1948: 0.5863; FIN 1948: 0.3464; JPN 1919: 0.3305; FRA 1926: 0.3043; FRA 1937: 0.2625 |

| variavel | mais distante | distancia em desvios-padrao | distancia da mediana em amplitudes interquartis | % da soma de quadrados: 1 obs. | % 5 obs. | obs. a mais de 5 desvios |
| --- | --- | --- | --- | --- | --- | --- |
| d2_credito | IRL 2015 | 8.0 | 9.1 | 4.6 | 13.3 | 5 |
| inclinacao | FIN 1961 | 8.2 | 7.3 | 4.9 | 12.0 | 3 |
| d2_credito_outros | DEU 2007 | 3.1 | 3.3 | 0.7 | 3.3 | 0 |
| inclinacao_outros | AUS 1907 | 3.0 | 2.0 | 0.6 | 3.0 | 0 |
| d2_imoveis_real | FIN 1927 | 11.2 | 13.2 | 9.1 | 24.4 | 7 |
| ca_pib | FIN 1919 | 4.7 | 4.4 | 1.6 | 6.4 | 0 |
| inflacao | FRA 1948 | 11.1 | 13.5 | 8.9 | 17.9 | 4 |

### Base inteira, apos a D12, sem filtro de amostra

| variavel | n | media | desvio | min | p1 | p5 | p25 | p50 | p75 | p95 | p99 | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| d2_credito | 2384 | 0.0134 | 0.0704 | -0.5277 | -0.2170 | -0.0914 | -0.0144 | 0.0139 | 0.0453 | 0.1170 | 0.2062 | 0.4025 |
| inclinacao | 2464 | 0.7780 | 1.9449 | -10.9248 | -4.2340 | -1.8660 | -0.2085 | 0.7300 | 1.6862 | 3.2496 | 7.1477 | 17.8218 |
| d2_credito_outros | 2682 | 0.0126 | 0.0367 | -0.1345 | -0.0866 | -0.0565 | -0.0016 | 0.0176 | 0.0317 | 0.0667 | 0.1042 | 0.1151 |
| inclinacao_outros | 2718 | 0.7677 | 0.8615 | -1.6706 | -1.0553 | -0.6468 | 0.0958 | 0.7671 | 1.4094 | 2.0972 | 2.7464 | 2.9566 |
| d2_imoveis_real | 2003 | 0.0491 | 0.4050 | -0.9006 | -0.3703 | -0.1888 | -0.0427 | 0.0316 | 0.1086 | 0.3032 | 0.6151 | 16.3433 |
| ca_pib | 2484 | -0.0050 | 0.0443 | -0.2193 | -0.1285 | -0.0806 | -0.0272 | -0.0032 | 0.0178 | 0.0644 | 0.1165 | 0.1897 |
| inflacao | 2648 | 399205.7549 | 20542615.0525 | -0.3768 | -0.1190 | -0.0500 | 0.0020 | 0.0221 | 0.0524 | 0.1722 | 0.4875 | 1057096703.2434 |

| variavel | 5 menores | 5 maiores |
| --- | --- | --- |
| d2_credito | IRL 2011: -0.5277; IRL 2015: -0.5146; CHE 1917: -0.3925; JPN 1946: -0.3739; DNK 1916: -0.3453 | ESP 2006: 0.4025; IRL 2006: 0.3996; IRL 2005: 0.3855; ESP 2007: 0.3398; CHE 1922: 0.3387 |
| inclinacao | ESP 1978: -10.9248; USA 1873: -8.7608; ESP 1977: -7.0117; JPN 1900: -6.8405; JPN 1897: -6.5390 | ESP 1877: 17.8218; ESP 1876: 17.7154; ESP 1874: 17.3463; ESP 1873: 16.6074; ESP 1878: 15.3388 |
| d2_credito_outros | AUS 1916: -0.1345; ESP 1916: -0.1335; JPN 1916: -0.1324; ITA 1916: -0.1291; FRA 1916: -0.1290 | DEU 2007: 0.1151; CHE 2007: 0.1143; NLD 2007: 0.1140; DEU 2006: 0.1131; CHE 2006: 0.1121 |
| inclinacao_outros | AUS 1907: -1.6706; FRA 1907: -1.6341; ESP 1907: -1.6323; ITA 1907: -1.6111; PRT 1907: -1.5803 | AUS 2011: 2.9566; NOR 2011: 2.9452; SWE 2011: 2.9088; JPN 2011: 2.9032; CHE 2011: 2.8806 |
| d2_imoveis_real | JPN 1945: -0.9006; DEU 1922: -0.8774; JPN 1946: -0.8430; FIN 1918: -0.8195; FIN 1917: -0.5880 | DEU 1924: 16.3433; FIN 1927: 1.8903; FIN 1926: 1.5161; BEL 1922: 1.1941; JPN 1953: 1.1867 |
| ca_pib | FRA 1919: -0.2193; IRL 2019: -0.2168; FIN 1917: -0.2104; FIN 1919: -0.1934; FIN 1916: -0.1915 | NLD 1886: 0.1897; NLD 1887: 0.1725; NLD 1893: 0.1665; NOR 2005: 0.1598; NLD 1890: 0.1591 |
| inflacao | BEL 1919: -0.3768; JPN 1872: -0.2691; BEL 1945: -0.2350; ESP 1921: -0.1942; SWE 1921: -0.1845 | DEU 1923: 1057096703.2434; DEU 1922: 10.2371; JPN 1945: 9.7564; DEU 1924: 7.2918; ITA 1944: 3.4439 |

| variavel | mais distante | distancia em desvios-padrao | distancia da mediana em amplitudes interquartis | % da soma de quadrados: 1 obs. | % 5 obs. | obs. a mais de 5 desvios |
| --- | --- | --- | --- | --- | --- | --- |
| d2_credito | IRL 2011 | 7.7 | 9.1 | 2.5 | 8.8 | 8 |
| inclinacao | ESP 1877 | 8.8 | 9.0 | 3.1 | 14.1 | 10 |
| d2_credito_outros | AUS 1916 | 4.0 | 4.6 | 0.6 | 2.9 | 0 |
| inclinacao_outros | AUS 1907 | 2.8 | 1.9 | 0.3 | 1.4 | 0 |
| d2_imoveis_real | DEU 1924 | 40.2 | 107.8 | 80.9 | 83.3 | 1 |
| ca_pib | FRA 1919 | 4.8 | 4.8 | 0.9 | 4.2 | 0 |
| inflacao | DEU 1923 | 51.4 | 20964030990.0 | 100.0 | 100.0 | 1 |

### Peso dos extremos na primeira janela de treino (t <= 1968, origem 1970)

Principal, 944 observacoes:

| variavel | mais distante | distancia em desvios-padrao | distancia da mediana em amplitudes interquartis | % da soma de quadrados: 1 obs. | % 5 obs. | obs. a mais de 5 desvios |
| --- | --- | --- | --- | --- | --- | --- |
| d2_credito | CHE 1922 | 6.5 | 7.3 | 4.5 | 17.2 | 3 |
| inclinacao | FIN 1961 | 7.5 | 7.5 | 6.0 | 15.0 | 2 |
| d2_credito_outros | GBR 1937 | 3.4 | 4.8 | 1.2 | 6.0 | 0 |
| inclinacao_outros | AUS 1907 | 2.7 | 1.7 | 0.8 | 3.7 | 0 |

Ampliada, 668 observacoes:

| variavel | mais distante | distancia em desvios-padrao | distancia da mediana em amplitudes interquartis | % da soma de quadrados: 1 obs. | % 5 obs. | obs. a mais de 5 desvios |
| --- | --- | --- | --- | --- | --- | --- |
| d2_credito | CHE 1922 | 6.2 | 6.6 | 5.8 | 19.3 | 2 |
| inclinacao | FIN 1961 | 8.2 | 8.2 | 10.0 | 24.9 | 3 |
| d2_credito_outros | GBR 1937 | 3.2 | 4.3 | 1.6 | 7.4 | 0 |
| inclinacao_outros | AUS 1907 | 2.8 | 1.8 | 1.1 | 5.3 | 0 |
| d2_imoveis_real | FIN 1927 | 9.3 | 13.3 | 13.1 | 35.1 | 5 |
| ca_pib | FIN 1919 | 4.8 | 4.7 | 3.4 | 13.3 | 0 |
| inflacao | FRA 1948 | 10.3 | 14.8 | 16.1 | 33.1 | 4 |

## Extremos que podem dominar um logit

Nada foi cortado, transformado ou excluido. As causas citadas vem dos proprios componentes na base.

- **Hiperinflacao alema: fora das duas amostras.** A inflacao de 1923 (1,06 bilhao, em fracao) domina a base inteira,
  mas DEU 1921-1925 nao tem `tloans` em t ou t-2 e sai pelo filtro de variaveis. DEU 1920 esta na amostra
  principal (d2_credito -0,29, com o PIB nominal multiplicado por 2,7 em um ano). O imovel real de DEU 1924 (+1634%)
  tambem fica fora. Isso depende do conjunto: um modelo so com inflacao, sem exigir `d2_credito`, incluiria esses anos.
- **d2_imoveis_real (ampliado): FIN 1926-1928.** FIN 1927 (+189%) esta a 11 desvios; `hpnom` passa de 0,077 em 1924 para
  0,386 em 1927. Tambem BEL 1922 (+119%), FIN 1952 (+92%) e AUS 1950-1951 (+96% e +107%). E a variavel mais concentrada: cinco
  observacoes somam 24% da soma de quadrados.
- **inflacao (ampliado): FRA 1948 (+59%)**, a 11 desvios; depois FIN 1948, JPN 1919, FRA 1926 e FRA 1937.
- **inclinacao: FIN 1955-1961.** FIN 1961 (14,15 p.p.) vem de `ltrate` de 16,4 em 1960, 20,9 em 1961 e 10,6 em 1962,
  com `stir` parado em 6,75. O salto ja constava em `reports/amostra_suspeitos.csv` e foi mantido (D10).
  No outro extremo, JPN 1897-1900 (ate -6,8 p.p.).
- **d2_credito: IRL 2014-2016 (ate -0,51) e IRL e ESP 2005-2007 (ate +0,40).** Em IRL 2015 o PIB nominal sobe 35% em um
  ano, de modo que parte da queda vem do denominador, e nao do credito.
- **Medias dos outros:** sem observacao isolada extrema (maximo de 3,4 desvios), mas quase iguais entre paises no mesmo
  ano. Os extremos chegam em blocos (1907, 1937, 2006-2007, 2009-2011) e nao sao observacoes independentes.

Os extremos anteriores a 1969 estao em todas as janelas de treino e pesam mais nas primeiras, que sao menores. A
padronizacao ajustada no treino muda a escala, mas nao reduz o peso relativo desses pontos.