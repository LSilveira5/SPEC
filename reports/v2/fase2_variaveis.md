# Fase 2 da v2: alvo e variável

Gerado por `python src/v2/features.py`. Descrição incondicional: a variável não é cruzada com crises, nenhum modelo foi rodado e nenhum valor foi cortado ou transformado.

Dados: Banco Mundial (WDI e classificação de renda), Laeven e Valencia (2026) e JST R6 (CC BY-NC-SA 4.0), com os hashes da Fase 1.

## Fórmula e unidade

- **Variável:** `d2_credito` = crédito/PIB em t menos crédito/PIB em t-2, por ano de calendário. **Fração do PIB:** 0,10 = 10 pontos percentuais.
- **Emergentes:** `FD.AST.PRVT.GD.ZS` dividido por 100, com a Síria já corrigida (D30). **Avançadas:** `tloans/gdp` da JST, a mesma variável da v1.
- **Alvo:** y = 1 se uma crise começa em t+1 ou t+2.
- **Deflator:** em percentual na fonte; os limites de 40% e 25% entram como 0,40 e 0,25.

## Contagens contra a Fase 1

Emergentes, contra `amostra_alternativas.csv`:

| cenário | obs/y=1/crises/países | Fase 1 | primeira origem T (crises no treino) | origem na Fase 1 | ok |
| --- | --- | --- | --- | --- | --- |
| base | 2808/85/47/40 | 2808/85/47/40 | 1988 (12) | 1988 (12) | sim |
| r_lim_como_crise | 2818/95/53/42 | 2818/95/53/42 | 1988 (12) | 1988 (12) | sim |
| r_inflacao_25 | 2580/76/43/38 | 2580/76/43/38 | 1988 (10) | 1988 (10) | sim |
| r_sem_siria | 2765/85/47/40 | 2765/85/47/40 | 1988 (12) | 1988 (12) | sim |
| r_mantem_zimbabue | 2823/87/48/41 | 2823/87/48/41 | 1988 (12) | 1988 (12) | sim |
| r_sem_quebras | 2783/85/47/40 | 2783/85/47/40 | 1988 (12) | 1988 (12) | sim |
| r_sem_nicaragua | 2804/85/47/40 | 2804/85/47/40 | 1988 (12) | 1988 (12) | sim |
| r_sem_alta_renda | 2462/83/46/39 | 2462/83/46/39 | 1988 (12) | 1988 (12) | sim |
| x_sem_exclusoes_fonte | 2875/88/48/41 | 2875/88/48/41 | 1988 (12) | 1988 (12) | sim |

| painel | obs/y=1/crises | Fase 1 da v1 | esperado | ok |
| --- | --- | --- | --- | --- |
| avançadas (v1, principal) | 1694/127/67 | 1694/127/67 | 1694/127/67 | sim |

Por país, no caso base: 0 divergências nos 217 países do WDI e 0 nos 18 da JST. Tabelas no fim.

Cenários da Fase 1 fora desta tabela: os que mudam a definição de população, de renda ou das datas, o de deflator ausente que fica e o de limítrofe sem gatilho. Nenhum parâmetro de `build_panel` os cobre.

## Comparação linha a linha

Emergentes contra `filtros()` e `preparar()` de `src/v2/load.py`; avançadas contra `variaveis()`, `rotular()` e `mascaras()` de `src/load.py`. Valores ausentes ou infinitos nos painéis: 0.

| painel | chaves só em um lado | y diferentes | maior diferença em d2_credito | linhas iguais |
| --- | --- | --- | --- | --- |
| base | 0 | 0 | 0.0e+00 | sim |
| r_lim_como_crise | 0 | 0 | 0.0e+00 | sim |
| r_inflacao_25 | 0 | 0 | 0.0e+00 | sim |
| r_sem_siria | 0 | 0 | 0.0e+00 | sim |
| r_mantem_zimbabue | 0 | 0 | 0.0e+00 | sim |
| r_sem_quebras | 0 | 0 | 0.0e+00 | sim |
| r_sem_nicaragua | 0 | 0 | 0.0e+00 | sim |
| r_sem_alta_renda | 0 | 0 | 0.0e+00 | sim |
| x_sem_exclusoes_fonte | 0 | 0 | 0.0e+00 | sim |
| avançadas | 0 | 0 | 0.0e+00 | sim |

## Vazamento na base real

Para cada corte t, muda-se tudo o que é posterior a t e recalculam-se variável, máscara e y. Exige igualdade exata até t.

| o que muda depois de t | cortes | cortes com mudança até t (variável / máscara / y) | controle: cortes com mudança depois de t | ok |
| --- | --- | --- | --- | --- |
| dados trocados por números aleatórios | 1960 a 2024 (65) | 0 / 0 / 0 | 65 / 63 / 0 | sim |
| dados apagados | 1960 a 2024 (65) | 0 / 0 / 0 | 65 / 63 / 0 | sim |
| linhas removidas | 1960 a 2024 (65) | 0 / 0 / 0 | não se aplica | sim |
| crises posteriores a t+2 apagadas | 1960 a 2024 (65) | 0 / 0 / 0 | 0 / 57 / 57 | sim |

- A máscara em t usa datas de crise até t+2 (limítrofe na janela), como o próprio y. Nenhum outro dado posterior a t entra.
- A classe de renda é fixa por país e não foi alterada no teste. Nas 612 observações anteriores à primeira classificação do país (609 antes de 1987 e três da Sérvia: 1999, 2004 e 2005) ela é informação posterior, como registra `amostra.md`.
- O teste cobre o código, não a fonte: não detecta séries revisadas nem valores que já embutem dados futuros.
- Nas avançadas, a mesma verificação está em `reports/fase2_variaveis.md`, da v1.

## Descritivas de d2_credito

| estatística | emergentes | avançadas | emergentes, t <= 1986 | avançadas, t <= 1986 |
| --- | --- | --- | --- | --- |
| n | 2808 | 1694 | 609 | 1254 |
| média | 0.0180 | 0.0189 | 0.0190 | 0.0166 |
| desvio-padrão | 0.0756 | 0.0635 | 0.0474 | 0.0493 |
| mínimo | -0.8508 | -0.5146 | -0.3768 | -0.2937 |
| p1 | -0.2056 | -0.1549 | -0.0793 | -0.1379 |
| p5 | -0.0804 | -0.0755 | -0.0365 | -0.0605 |
| p25 | -0.0122 | -0.0084 | -0.0053 | -0.0059 |
| mediana | 0.0151 | 0.0161 | 0.0154 | 0.0152 |
| p75 | 0.0468 | 0.0461 | 0.0375 | 0.0411 |
| p95 | 0.1319 | 0.1169 | 0.1026 | 0.0889 |
| p99 | 0.2401 | 0.1987 | 0.1665 | 0.1460 |
| máximo | 0.5678 | 0.4025 | 0.2658 | 0.3387 |
| países | 92 | 18 | 49 | 18 |
| anos | 1969 a 2023 | 1872 a 2018 | 1969 a 1986 | 1872 a 1986 |

A primeira janela de treino dos emergentes vai até t = 1986 (origem T = 1988).

## Peso dos extremos

Parcela da soma dos quadrados dos desvios em relação à média do painel. Mede só a posição da variável, sem olhar y.

| painel | n | mais distante | distância em desvios-padrão | % da soma de quadrados: 1 obs. | 5 obs. | 1% das obs. | país com maior peso | obs. a mais de 5 desvios | desvio sem as 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| emergentes | 2808 | CYP 2019 | 11.5 | 4.7 | 14.1 | 33.4 (29 obs.) | CYP: 17.2% (15 obs.) | 12 | 0.0701 |
| avançadas | 1694 | IRL 2015 | 8.4 | 4.2 | 12.1 | 26.7 (17 obs.) | IRL: 16.4% (72 obs.) | 8 | 0.0597 |
| emergentes, t <= 1986 | 609 | NIC 1984 | 8.4 | 11.5 | 28.2 | 32.4 (7 obs.) | NIC: 24.3% (16 obs.) | 3 | 0.0403 |
| avançadas, t <= 1986 | 1254 | CHE 1922 | 6.5 | 3.4 | 13.2 | 22.5 (13 obs.) | CHE: 18.3% (86 obs.) | 3 | 0.0461 |

**Extrapolação:** 14 de 2168 observações emergentes com t >= 1988 ficam fora do intervalo entre mínimo e máximo das avançadas no treino da mesma origem (t <= T-2).

## Observações extremas

As mais distantes da média de cada painel. "Não investigada" quer dizer que os relatórios da Fase 1 não trazem causa.

### Emergentes, amostra inteira

| país | t | d2_credito | desvios da média | causa registrada |
| --- | --- | --- | --- | --- |
| CYP | 2019 | -0.8508 | -11.5 | crédito −24% em 2018; o FMI mostra o mesmo |
| CYP | 2018 | -0.8090 | -10.9 | crédito −24% em 2018; o FMI mostra o mesmo |
| QAT | 2020 | 0.5678 | +7.3 | PIB −17% e crédito +13% em 2020 |
| CYP | 2017 | -0.5161 | -7.1 | não investigada |
| KWT | 1991 | -0.4698 | -6.5 | 1990 ausente na fonte; variação de 1989 a 1991 sem verificação |
| CYP | 2008 | 0.4929 | +6.3 | crédito +28% em 2008; o FMI mostra o mesmo |
| CYP | 2009 | 0.4568 | +5.8 | crédito +28% em 2008; o FMI mostra o mesmo |
| NZL | 1988 | 0.4419 | +5.6 | provável quebra de série em 1988 (D34) |
| NZL | 1989 | 0.4399 | +5.6 | provável quebra de série em 1988 (D34) |
| NIC | 1984 | -0.3768 | -5.2 | crédito nominal −41% em 1983, também no FMI; causa não encontrada (D41) |
| KOR | 2002 | 0.4104 | +5.2 | quebra de série em 2001 (D34) |
| QAT | 2022 | -0.3727 | -5.2 | não investigada |
| CYP | 2022 | -0.3577 | -5.0 | não investigada |
| CYP | 2016 | -0.3557 | -4.9 | não investigada |
| HKG | 2020 | 0.3899 | +4.9 | não investigada |
| MYS | 1992 | 0.3884 | +4.9 | provável quebra de série em 1992 (D34) |
| KWT | 2015 | 0.3876 | +4.9 | PIB −26% e crédito +8% em 2015 |
| KWT | 2016 | 0.3755 | +4.7 | PIB −26% e crédito +8% em 2015 |
| EST | 2006 | 0.3594 | +4.5 | não investigada |
| HKG | 1992 | -0.3102 | -4.3 | não investigada |
| QAT | 2016 | 0.3362 | +4.2 | não investigada |
| CYP | 2020 | -0.2884 | -4.1 | não investigada |
| GRC | 2022 | -0.2877 | -4.0 | não investigada |
| MYS | 1993 | 0.3195 | +4.0 | provável quebra de série em 1992 (D34) |
| CYP | 2023 | -0.2810 | -4.0 | não investigada |

### Emergentes, t <= 1986

| país | t | d2_credito | desvios da média | causa registrada |
| --- | --- | --- | --- | --- |
| NIC | 1984 | -0.3768 | -8.4 | crédito nominal −41% em 1983, também no FMI; causa não encontrada (D41) |
| NIC | 1983 | -0.2454 | -5.6 | crédito nominal −41% em 1983, também no FMI; causa não encontrada (D41) |
| MYS | 1986 | 0.2658 | +5.2 | não investigada |
| NIC | 1979 | 0.2541 | +5.0 | crédito nominal +80% em 1979, também no FMI; causa não encontrada (D41) |
| NIC | 1980 | 0.2246 | +4.3 | crédito nominal +80% em 1979, também no FMI; causa não encontrada (D41) |
| DZA | 1972 | 0.1953 | +3.7 | não investigada |
| MYS | 1985 | 0.1825 | +3.5 | não investigada |
| MEX | 1978 | -0.1292 | -3.1 | não investigada |
| JOR | 1979 | 0.1670 | +3.1 | não investigada |
| DZA | 1969 | 0.1668 | +3.1 | não investigada |
| MYS | 1981 | 0.1628 | +3.0 | não investigada |
| KWT | 1977 | 0.1579 | +2.9 | não investigada |

### Avançadas, amostra inteira

| país | t | d2_credito | desvios da média | causa registrada |
| --- | --- | --- | --- | --- |
| IRL | 2015 | -0.5146 | -8.4 | PIB nominal +35% em 2015 (v1, Fase 2) |
| ESP | 2006 | 0.4025 | +6.0 | não investigada |
| IRL | 2006 | 0.3996 | +6.0 | não investigada |
| IRL | 2005 | 0.3855 | +5.8 | não investigada |
| IRL | 2016 | -0.3214 | -5.4 | PIB nominal +35% em 2015 (v1, Fase 2) |
| IRL | 2014 | -0.3071 | -5.1 | não investigada |
| ESP | 2007 | 0.3398 | +5.1 | não investigada |
| CHE | 1922 | 0.3387 | +5.0 | não investigada |
| IRL | 2007 | 0.3341 | +5.0 | não investigada |
| CHE | 1937 | -0.2937 | -4.9 | não investigada |
| DEU | 1920 | -0.2905 | -4.9 | PIB nominal multiplicado por 2,7 em um ano (v1, Fase 2) |
| ESP | 2005 | 0.2969 | +4.4 | não investigada |

### Avançadas, t <= 1986

| país | t | d2_credito | desvios da média | causa registrada |
| --- | --- | --- | --- | --- |
| CHE | 1922 | 0.3387 | +6.5 | não investigada |
| CHE | 1937 | -0.2937 | -6.3 | não investigada |
| DEU | 1920 | -0.2905 | -6.2 | PIB nominal multiplicado por 2,7 em um ano (v1, Fase 2) |
| CHE | 1938 | -0.2255 | -4.9 | não investigada |
| DNK | 1931 | 0.2370 | +4.5 | não investigada |
| JPN | 1933 | -0.1958 | -4.3 | não investigada |
| DNK | 1932 | 0.2186 | +4.1 | não investigada |
| JPN | 1986 | 0.2089 | +3.9 | não investigada |
| DNK | 1927 | 0.2068 | +3.9 | não investigada |
| DNK | 1986 | 0.1977 | +3.7 | não investigada |
| USA | 1935 | -0.1623 | -3.6 | não investigada |
| DNK | 1934 | -0.1584 | -3.5 | não investigada |

## Pontos que podem dominar um logit

Nada foi cortado nem transformado. O peso acima é uma indicação: a influência real também depende de y, que não foi olhado.

- **Primeira janela dos emergentes (t <= 1986):** é a mais concentrada. Cinco observações somam 28% da soma de quadrados, e a Nicarágua, com 16 observações, 24%. O crédito/PIB do país vai de 25,9% (1978) a 48,0% (1979) e de 55,2% (1982) a 28,0% (1983): saltos abaixo do limiar de 30 p.p., por isso fora da lista da Fase 1 e sem causa registrada. O crédito em moeda local do FMI mostra os mesmos movimentos (+80% em 1979 e −41% em 1983). Esses pontos estão em todas as janelas de treino dos modelos B e C e pesam mais nas primeiras. Os quatro da Nicarágua saem na robustez da D41.
- **Chipre:** 15 observações somam 17% da soma de quadrados da amostra inteira. O FMI confirma os movimentos de 2008 e 2018, e os demais anos não foram investigados. Os valores de 2016 em diante só entram no treino a partir de T = 2018.
- **Quebras da D34 e da D39:** Nova Zelândia 1988-1989, Coreia 2002 e Malásia 1992-1993 estão entre os 25 maiores e saem só na robustez. **Kuwait 1991** também é extremo e não está na lista.
- **Avançadas (treino do modelo A):** Suíça 1922 e 1937 e Alemanha 1920 são os maiores até 1986. Irlanda e Espanha 2005-2007 e Irlanda 2014-2016 só entram depois.

## Casos decididos em D37 a D41

Valor de `d2_credito` e, entre parênteses, a posição por distância da média na amostra inteira. As mantidas continuam no caso base.

- **D37, El Salvador** em t = 1986 e 1987 (PIB e crédito em dólar): fora da amostra.
- **D38, Kuwait** (depois da quebra de 2020; mantido): KWT 2022: -0.024 (1053ª); KWT 2023: -0.001 (1864ª).
- **D39, só na robustez sem quebras:** KGZ 2007: -0.017 (1227ª); KGZ 2008: +0.031 (2074ª); JOR 2008: -0.224 (47ª); JOR 2009: -0.261 (30ª); TJK 2006: +0.029 (2236ª); TJK 2007: +0.055 (1159ª).
- **D41, só na robustez sem esses anos:** NIC 1979: +0.254 (51ª); NIC 1980: +0.225 (65ª); NIC 1983: -0.245 (35ª); NIC 1984: -0.377 (10ª).

## Contagens por país

### Emergentes (caso base)

| iso | obs/y=1/crises | Fase 1 |
| --- | --- | --- |
| AGO | 11/2/1 | 11/2/1 |
| ALB | 25/0/0 | 25/0/0 |
| ARE | 44/0/0 | 44/0/0 |
| ARG | 12/1/1 | 12/1/1 |
| ARM | 25/0/0 | 25/0/0 |
| AUT | 16/2/1 | 16/2/1 |
| AZE | 19/2/1 | 19/2/1 |
| BGR | 23/0/0 | 23/0/0 |
| BHR | 9/0/0 | 9/0/0 |
| BIH | 25/0/0 | 25/0/0 |
| BLR | 13/0/0 | 13/0/0 |
| BOL | 37/2/1 | 37/2/1 |
| BRA | 32/0/0 | 32/0/0 |
| BWA | 42/0/0 | 42/0/0 |
| CHL | 37/0/0 | 37/0/0 |
| CIV | 45/2/1 | 45/2/1 |
| CMR | 39/2/1 | 39/2/1 |
| COG | 42/4/2 | 42/4/2 |
| COL | 40/4/2 | 40/4/2 |
| CRI | 39/2/1 | 39/2/1 |
| CYP | 15/2/1 | 15/2/1 |
| CZE | 23/0/0 | 23/0/0 |
| DJI | 8/0/0 | 8/0/0 |
| DOM | 44/2/1 | 44/2/1 |
| DZA | 47/2/1 | 47/2/1 |
| ECU | 34/4/2 | 34/4/2 |
| EGY | 50/2/1 | 50/2/1 |
| EST | 18/0/0 | 18/0/0 |
| GAB | 26/0/0 | 26/0/0 |
| GEO | 25/0/0 | 25/0/0 |
| GRC | 16/2/1 | 16/2/1 |
| GTM | 49/0/0 | 49/0/0 |
| HKG | 32/0/0 | 32/0/0 |
| HND | 55/0/0 | 55/0/0 |
| HRV | 10/0/0 | 10/0/0 |
| HUN | 28/2/1 | 28/2/1 |
| IRQ | 20/0/0 | 20/0/0 |
| ISR | 43/0/0 | 43/0/0 |
| JAM | 45/0/0 | 45/0/0 |
| JOR | 40/2/1 | 40/2/1 |
| KAZ | 14/1/1 | 14/1/1 |
| KGZ | 24/0/0 | 24/0/0 |
| KOR | 50/2/1 | 50/2/1 |
| KWT | 35/0/0 | 35/0/0 |
| LBN | 23/1/1 | 23/1/1 |
| LBY | 49/0/0 | 49/0/0 |
| LTU | 12/0/0 | 12/0/0 |
| LVA | 11/0/0 | 11/0/0 |
| MAR | 44/2/1 | 44/2/1 |
| MDA | 22/2/1 | 22/2/1 |
| MEX | 38/2/2 | 38/2/2 |
| MKD | 26/0/0 | 26/0/0 |
| MNG | 21/2/1 | 21/2/1 |
| MUS | 41/0/0 | 41/0/0 |
| MYS | 50/2/1 | 50/2/1 |
| NAM | 32/0/0 | 32/0/0 |
| NIC | 31/2/1 | 31/2/1 |
| NZL | 51/0/0 | 51/0/0 |
| OMN | 38/0/0 | 38/0/0 |
| PAN | 50/2/1 | 50/2/1 |
| PER | 37/0/0 | 37/0/0 |
| PHL | 45/4/2 | 45/4/2 |
| PNG | 46/0/0 | 46/0/0 |
| POL | 27/0/0 | 27/0/0 |
| PRY | 50/2/1 | 50/2/1 |
| PSE | 26/0/0 | 26/0/0 |
| QAT | 18/0/0 | 18/0/0 |
| ROU | 21/0/0 | 21/0/0 |
| RUS | 12/0/0 | 12/0/0 |
| SAU | 46/0/0 | 46/0/0 |
| SEN | 50/2/1 | 50/2/1 |
| SGP | 52/0/0 | 52/0/0 |
| SLV | 48/1/1 | 48/1/1 |
| SRB | 21/0/0 | 21/0/0 |
| SSD | 1/0/0 | 1/0/0 |
| SVK | 16/0/0 | 16/0/0 |
| SVN | 13/2/1 | 13/2/1 |
| SWZ | 24/0/0 | 24/0/0 |
| SYR | 43/0/0 | 43/0/0 |
| THA | 45/4/2 | 45/4/2 |
| TJK | 18/2/1 | 18/2/1 |
| TTO | 50/0/0 | 50/0/0 |
| TUN | 50/2/1 | 50/2/1 |
| TUR | 26/0/0 | 26/0/0 |
| UKR | 11/3/2 | 11/3/2 |
| URY | 22/2/1 | 22/2/1 |
| UZB | 9/0/0 | 9/0/0 |
| VEN | 30/1/1 | 30/1/1 |
| XKX | 13/0/0 | 13/0/0 |
| YEM | 15/1/1 | 15/1/1 |
| ZAF | 53/0/0 | 53/0/0 |
| ZWE | 5/0/0 | 5/0/0 |

### Avançadas

| iso | obs/y=1/crises | Fase 1 |
| --- | --- | --- |
| AUS | 121/4/2 | 121/4/2 |
| BEL | 89/5/3 | 89/5/3 |
| CAN | 78/0/0 | 78/0/0 |
| CHE | 108/8/4 | 108/8/4 |
| DEU | 101/9/5 | 101/9/5 |
| DNK | 102/12/6 | 102/12/6 |
| ESP | 75/9/5 | 75/9/5 |
| FIN | 86/8/4 | 86/8/4 |
| FRA | 90/4/2 | 90/4/2 |
| GBR | 105/8/4 | 105/8/4 |
| IRL | 72/2/1 | 72/2/1 |
| ITA | 80/10/6 | 80/10/6 |
| JPN | 86/10/6 | 86/10/6 |
| NLD | 92/2/1 | 92/2/1 |
| NOR | 112/8/4 | 112/8/4 |
| PRT | 93/6/3 | 93/6/3 |
| SWE | 104/12/6 | 104/12/6 |
| USA | 100/10/5 | 100/10/5 |
