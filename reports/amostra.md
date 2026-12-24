# Tabela de amostra (Fase 1)

Fonte: https://www.macrohistory.net/database/ (arquivos servidos pelo host para o qual o site redireciona, sfff5b3ac9317c4be.jimcontent.com).
Licenca CC BY-NC-SA 4.0. Citar Jorda, Schularick e Taylor (2017); para precos de ativos, tambem Jorda et al. (2019).

| arquivo | url | acesso | bytes | sha256 |
|---|---|---|---|---|
| JSTdatasetR6.xlsx | https://www.macrohistory.net/app/download/9834512569/JSTdatasetR6.xlsx?t=1763503850 | 2026-12-24 | 1408158 | c1bb91fe56ea50d4f27af5c0fc897d481e89ae38ce41eaecab62134c9354981d |
| JST_documentationR6.pdf | https://www.macrohistory.net/app/download/9834516169/JST_documentationR6.pdf?t=1676279836 | 2026-12-24 | 2181397 | 36b428724246409f52b760d7803bc05a1281677abc7a67d28567a21c1c44e1f2 |
| JSTcrisis_chronology.pdf | https://www.macrohistory.net/app/download/9844625569/JSTcrisis_chronology.pdf?t=1616702593 | 2026-12-24 | 279853 | 2b1a36a933883f253acef98ee3cf83f5eb9e51eb98e2becab084702bbf7a8468 |

Celulas por pais: **obs / obs com y=1 / crises distintas com ao menos um ano pre-crise na amostra**.
Etapas cumulativas: E0 = base bruta; E1 = sem pos-crise; E2 = sem guerras; E3 = sem os 2 ultimos anos (h=3: 3); E4 = rotulo observavel (crisisJST ausente); E4b = sem dado posterior a t (D12); E5 = conjunto principal; E6 = conjunto ampliado.
Base: 2718 linhas, 18 paises, 1870-2020, 88 inicios de crise. Em E0, y=1 usa qualquer inicio observado.
E4b exclui as observacoes cuja variavel propria usa dado posterior a t (DECISIONS.md, D12 e D13; lista em `amostra_interpolacoes.md`).

## base_h2_pos4 (h=2, exclusao: inicio + 4 anos)

| iso | E0 | E1 | E2 | E3 | E4 | E4b | E5 | E6 |
|---|---|---|---|---|---|---|---|---|
| AUS | 151/4/2 | 141/4/2 | 129/4/2 | 127/4/2 | 127/4/2 | 127/4/2 | 121/4/2 | 121/4/2 |
| BEL | 151/14/7 | 113/8/5 | 106/8/5 | 104/8/5 | 104/8/5 | 104/8/5 | 89/5/3 | 89/5/3 |
| CAN | 151/2/1 | 146/2/1 | 134/2/1 | 132/2/1 | 132/2/1 | 132/2/1 | 78/0/0 | 68/0/0 |
| CHE | 151/8/4 | 126/8/4 | 115/8/4 | 113/8/4 | 113/8/4 | 113/8/4 | 108/8/4 | 74/6/3 |
| DEU | 151/10/5 | 126/10/5 | 114/10/5 | 112/10/5 | 112/10/5 | 112/10/5 | 101/9/5 | 85/9/5 |
| DNK | 151/12/6 | 121/12/6 | 109/12/6 | 107/12/6 | 107/12/6 | 107/12/6 | 102/12/6 | 98/8/4 |
| ESP | 151/16/8 | 112/14/7 | 104/13/7 | 102/13/7 | 102/13/7 | 102/13/7 | 75/9/5 | 36/4/2 |
| FIN | 151/10/5 | 126/10/5 | 114/10/5 | 112/10/5 | 112/10/5 | 90/8/4 | 86/8/4 | 61/4/2 |
| FRA | 151/8/4 | 131/8/4 | 119/8/4 | 117/8/4 | 117/8/4 | 117/8/4 | 90/4/2 | 90/4/2 |
| GBR | 151/8/4 | 131/8/4 | 119/8/4 | 117/8/4 | 117/8/4 | 117/8/4 | 105/8/4 | 89/6/3 |
| IRL | 151/2/1 | 146/2/1 | 134/2/1 | 132/2/1 | 88/2/1 | 87/2/1 | 72/2/1 | 66/2/1 |
| ITA | 151/18/9 | 106/15/8 | 95/15/8 | 93/15/8 | 93/15/8 | 92/14/8 | 80/10/6 | 36/3/2 |
| JPN | 151/13/7 | 116/12/7 | 104/11/7 | 102/11/7 | 102/11/7 | 102/11/7 | 86/10/6 | 60/5/3 |
| NLD | 151/4/2 | 141/4/2 | 129/4/2 | 127/4/2 | 127/4/2 | 127/4/2 | 92/2/1 | 91/2/1 |
| NOR | 151/8/4 | 131/8/4 | 119/8/4 | 117/8/4 | 117/8/4 | 117/8/4 | 112/8/4 | 112/8/4 |
| PRT | 151/10/5 | 128/8/4 | 116/7/4 | 114/7/4 | 114/7/4 | 114/7/4 | 93/6/3 | 24/2/1 |
| SWE | 151/12/6 | 121/12/6 | 109/12/6 | 107/12/6 | 107/12/6 | 107/12/6 | 104/12/6 | 100/11/6 |
| USA | 151/12/6 | 121/12/6 | 109/12/6 | 107/12/6 | 107/12/6 | 107/12/6 | 100/10/5 | 90/9/5 |
| TOTAL | 2718/171/86 | 2283/157/81 | 2078/154/81 | 2042/154/81 | 1998/154/81 | 1974/151/80 | 1694/127/67 | 1390/92/49 |

| etapa | descricao | obs | y1 | crises |
|---|---|---|---|---|
| E0 | base bruta | 2718 | 171 | 86 |
| E1 | sem pos-crise | 2283 | 157 | 81 |
| E2 | sem guerras | 2078 | 154 | 81 |
| E3 | sem os 2 ultimos anos (h=3: 3) | 2042 | 154 | 81 |
| E4 | rotulo observavel (crisisJST ausente) | 1998 | 154 | 81 |
| E4b | sem dado posterior a t (D12) | 1974 | 151 | 80 |
| E5 | conjunto principal | 1694 | 127 | 67 |
| E6 | conjunto ampliado | 1390 | 92 | 49 |

## robustez_h3_pos4 (h=3, exclusao: inicio + 4 anos)

| iso | E0 | E1 | E2 | E3 | E4 | E4b | E5 | E6 |
|---|---|---|---|---|---|---|---|---|
| AUS | 151/6/2 | 141/6/2 | 129/6/2 | 126/6/2 | 126/6/2 | 126/6/2 | 120/6/2 | 120/6/2 |
| BEL | 151/21/7 | 113/11/5 | 106/11/5 | 103/11/5 | 103/11/5 | 103/11/5 | 88/7/3 | 88/7/3 |
| CAN | 151/3/1 | 146/3/1 | 134/3/1 | 131/3/1 | 131/3/1 | 131/3/1 | 77/0/0 | 67/0/0 |
| CHE | 151/12/4 | 126/12/4 | 115/12/4 | 112/12/4 | 112/12/4 | 112/12/4 | 107/12/4 | 73/9/3 |
| DEU | 151/15/5 | 126/15/5 | 114/15/5 | 111/15/5 | 111/15/5 | 111/15/5 | 100/13/5 | 84/13/5 |
| DNK | 151/18/6 | 121/18/6 | 109/17/6 | 106/17/6 | 106/17/6 | 106/17/6 | 101/16/6 | 97/12/4 |
| ESP | 151/24/8 | 112/18/7 | 104/17/7 | 101/17/7 | 101/17/7 | 101/17/7 | 74/12/5 | 35/6/2 |
| FIN | 151/15/5 | 126/15/5 | 114/14/5 | 111/14/5 | 111/14/5 | 89/11/4 | 85/11/4 | 60/5/2 |
| FRA | 151/12/4 | 131/11/4 | 119/11/4 | 116/11/4 | 116/11/4 | 116/11/4 | 89/6/2 | 89/6/2 |
| GBR | 151/12/4 | 131/12/4 | 119/12/4 | 116/12/4 | 116/12/4 | 116/12/4 | 104/12/4 | 88/9/3 |
| IRL | 151/3/1 | 146/3/1 | 134/3/1 | 131/3/1 | 87/3/1 | 86/3/1 | 71/3/1 | 65/3/1 |
| ITA | 151/27/9 | 106/22/8 | 95/21/8 | 92/21/8 | 92/21/8 | 91/20/8 | 79/14/6 | 35/5/2 |
| JPN | 151/19/7 | 116/16/7 | 104/14/7 | 101/14/7 | 101/14/7 | 101/14/7 | 86/13/6 | 60/6/3 |
| NLD | 151/6/2 | 141/6/2 | 129/5/2 | 126/5/2 | 126/5/2 | 126/5/2 | 91/3/1 | 90/3/1 |
| NOR | 151/12/4 | 131/12/4 | 119/12/4 | 116/12/4 | 116/12/4 | 116/12/4 | 111/12/4 | 111/12/4 |
| PRT | 151/15/5 | 128/12/4 | 116/10/4 | 113/10/4 | 113/10/4 | 113/10/4 | 92/9/3 | 23/3/1 |
| SWE | 151/18/6 | 121/18/6 | 109/18/6 | 106/18/6 | 106/18/6 | 106/18/6 | 103/18/6 | 99/16/6 |
| USA | 151/18/6 | 121/18/6 | 109/18/6 | 106/18/6 | 106/18/6 | 106/18/6 | 99/15/5 | 89/13/5 |
| TOTAL | 2718/256/86 | 2283/228/81 | 2078/219/81 | 2024/219/81 | 1980/219/81 | 1956/215/80 | 1677/182/67 | 1373/134/49 |

| etapa | descricao | obs | y1 | crises |
|---|---|---|---|---|
| E0 | base bruta | 2718 | 256 | 86 |
| E1 | sem pos-crise | 2283 | 228 | 81 |
| E2 | sem guerras | 2078 | 219 | 81 |
| E3 | sem os 2 ultimos anos (h=3: 3) | 2024 | 219 | 81 |
| E4 | rotulo observavel (crisisJST ausente) | 1980 | 219 | 81 |
| E4b | sem dado posterior a t (D12) | 1956 | 215 | 80 |
| E5 | conjunto principal | 1677 | 182 | 67 |
| E6 | conjunto ampliado | 1373 | 134 | 49 |

## robustez_h2_pos2 (h=2, exclusao: inicio + 2 anos)

| iso | E0 | E1 | E2 | E3 | E4 | E4b | E5 | E6 |
|---|---|---|---|---|---|---|---|---|
| AUS | 151/4/2 | 145/4/2 | 133/4/2 | 131/4/2 | 131/4/2 | 131/4/2 | 125/4/2 | 125/4/2 |
| BEL | 151/14/7 | 127/12/6 | 118/12/6 | 116/12/6 | 116/12/6 | 116/12/6 | 97/8/4 | 97/8/4 |
| CAN | 151/2/1 | 148/2/1 | 136/2/1 | 134/2/1 | 134/2/1 | 134/2/1 | 78/0/0 | 68/0/0 |
| CHE | 151/8/4 | 136/8/4 | 124/8/4 | 122/8/4 | 122/8/4 | 122/8/4 | 115/8/4 | 80/6/3 |
| DEU | 151/10/5 | 136/10/5 | 124/10/5 | 122/10/5 | 122/10/5 | 122/10/5 | 111/9/5 | 95/9/5 |
| DNK | 151/12/6 | 133/12/6 | 121/12/6 | 119/12/6 | 119/12/6 | 119/12/6 | 114/12/6 | 110/8/4 |
| ESP | 151/16/8 | 127/15/8 | 117/14/8 | 115/14/8 | 115/14/8 | 115/14/8 | 84/10/6 | 40/4/2 |
| FIN | 151/10/5 | 136/10/5 | 124/10/5 | 122/10/5 | 122/10/5 | 98/8/4 | 94/8/4 | 65/4/2 |
| FRA | 151/8/4 | 139/8/4 | 127/8/4 | 125/8/4 | 125/8/4 | 125/8/4 | 94/4/2 | 94/4/2 |
| GBR | 151/8/4 | 139/8/4 | 127/8/4 | 125/8/4 | 125/8/4 | 125/8/4 | 113/8/4 | 95/6/3 |
| IRL | 151/2/1 | 148/2/1 | 136/2/1 | 134/2/1 | 90/2/1 | 89/2/1 | 74/2/1 | 68/2/1 |
| ITA | 151/18/9 | 124/18/9 | 112/18/9 | 110/18/9 | 110/18/9 | 109/17/9 | 95/13/7 | 40/3/2 |
| JPN | 151/13/7 | 130/13/7 | 118/12/7 | 116/12/7 | 116/12/7 | 116/12/7 | 98/11/6 | 65/5/3 |
| NLD | 151/4/2 | 145/4/2 | 133/4/2 | 131/4/2 | 131/4/2 | 131/4/2 | 96/2/1 | 95/2/1 |
| NOR | 151/8/4 | 139/8/4 | 127/8/4 | 125/8/4 | 125/8/4 | 125/8/4 | 120/8/4 | 120/8/4 |
| PRT | 151/10/5 | 136/8/4 | 124/7/4 | 122/7/4 | 122/7/4 | 122/7/4 | 101/6/3 | 26/2/1 |
| SWE | 151/12/6 | 133/12/6 | 121/12/6 | 119/12/6 | 119/12/6 | 119/12/6 | 116/12/6 | 112/11/6 |
| USA | 151/12/6 | 133/12/6 | 121/12/6 | 119/12/6 | 119/12/6 | 119/12/6 | 110/10/5 | 100/9/5 |
| TOTAL | 2718/171/86 | 2454/166/84 | 2243/163/84 | 2207/163/84 | 2163/163/84 | 2137/160/83 | 1835/135/70 | 1495/95/50 |

| etapa | descricao | obs | y1 | crises |
|---|---|---|---|---|
| E0 | base bruta | 2718 | 171 | 86 |
| E1 | sem pos-crise | 2454 | 166 | 84 |
| E2 | sem guerras | 2243 | 163 | 84 |
| E3 | sem os 2 ultimos anos (h=3: 3) | 2207 | 163 | 84 |
| E4 | rotulo observavel (crisisJST ausente) | 2163 | 163 | 84 |
| E4b | sem dado posterior a t (D12) | 2137 | 160 | 83 |
| E5 | conjunto principal | 1835 | 135 | 70 |
| E6 | conjunto ampliado | 1495 | 95 | 50 |

## Crises perdidas no cenario base

| etapa | iso | inicio | motivo |
|---|---|---|---|
| E0 | BEL | 1870 | sem ano anterior na base |
| E0 | CHE | 1870 | sem ano anterior na base |
| E1 | BEL | 1934 | anos 1932/1933 na janela pos-crise de 1931 |
| E1 | BEL | 1939 | anos 1937/1938 na janela pos-crise de 1934 |
| E1 | ESP | 1924 | anos 1922/1923 na janela pos-crise de 1920 |
| E1 | ITA | 1935 | anos 1933/1934 na janela pos-crise de 1930 |
| E1 | PRT | 1923 | anos 1921/1922 na janela pos-crise de 1920 |
| E4b | FIN | 1991 | anos 1989/1990 excluidos (D12) |
| E5 | BEL | 1876 | falta 1875: d2_credito |
| E5 | BEL | 1885 | falta 1883: d2_credito; 1884: d2_credito |
| E5 | CAN | 1907 | falta 1905: inclinacao; 1906: inclinacao |
| E5 | ESP | 1883 | falta 1881: d2_credito; 1882: d2_credito |
| E5 | ESP | 1890 | falta 1888: d2_credito; 1889: d2_credito |
| E5 | FRA | 1882 | falta 1880: d2_credito; 1881: d2_credito |
| E5 | FRA | 1889 | falta 1887: d2_credito; 1888: d2_credito |
| E5 | ITA | 1873 | falta 1871: d2_credito,d2_credito_outros; 1872: inclinacao |
| E5 | ITA | 1921 | falta 1919: inclinacao; 1920: inclinacao |
| E5 | JPN | 1871 | falta 1870: d2_credito,inclinacao,d2_credito_outros |
| E5 | NLD | 1921 | falta 1919: d2_credito; 1920: d2_credito |
| E5 | PRT | 1920 | falta 1919: d2_credito |
| E5 | USA | 1873 | falta 1871: d2_credito,d2_credito_outros; 1872: d2_credito |
| E6 | CHE | 1910 | falta 1908: ca_pib; 1909: ca_pib |
| E6 | DNK | 1877 | falta 1875: d2_imoveis_real; 1876: d2_imoveis_real |
| E6 | DNK | 1921 | falta 1919: ca_pib; 1920: ca_pib |
| E6 | ESP | 1913 | falta 1911: d2_imoveis_real; 1912: d2_imoveis_real |
| E6 | ESP | 1920 | falta 1919: d2_imoveis_real,ca_pib |
| E6 | ESP | 1931 | falta 1929: d2_imoveis_real,ca_pib; 1930: d2_imoveis_real,ca_pib |
| E6 | FIN | 1877 | falta 1875: d2_imoveis_real; 1876: d2_imoveis_real |
| E6 | FIN | 1900 | falta 1898: d2_imoveis_real; 1899: d2_imoveis_real |
| E6 | GBR | 1890 | falta 1888: d2_imoveis_real; 1889: d2_imoveis_real |
| E6 | ITA | 1887 | falta 1885: d2_imoveis_real; 1886: d2_imoveis_real |
| E6 | ITA | 1893 | falta 1892: d2_imoveis_real |
| E6 | ITA | 1907 | falta 1905: d2_imoveis_real; 1906: d2_imoveis_real |
| E6 | ITA | 1930 | falta 1928: d2_imoveis_real; 1929: d2_imoveis_real |
| E6 | JPN | 1890 | falta 1888: d2_imoveis_real; 1889: d2_imoveis_real |
| E6 | JPN | 1901 | falta 1899: d2_imoveis_real; 1900: d2_imoveis_real |
| E6 | JPN | 1907 | falta 1906: d2_imoveis_real |
| E6 | PRT | 1890 | falta 1888: d2_imoveis_real; 1889: d2_imoveis_real |
| E6 | PRT | 1931 | falta 1929: d2_imoveis_real; 1930: d2_imoveis_real |

Robustezes: ver `amostra_crises_perdidas.csv`.

## Treino antes da primeira origem (1970) e de 1970 em diante

Treino: t <= 1970 - h. Avaliacao: t >= 1970. Ficam fora das duas t=1969 com h=2 e t=1968 e 1969 com h=3. Sem modelagem.

| cenario | conjunto | treino_t_ate | treino_obs | treino_y1 | treino_crises | t1970_obs | t1970_y1 | t1970_crises | t1970_crises_sem_2007_08 |
|---|---|---|---|---|---|---|---|---|---|
| base_h2_pos4 | principal | 1968 | 944 | 80 | 43 | 732 | 47 | 24 | 11 |
| base_h2_pos4 | ampliado | 1968 | 668 | 45 | 25 | 707 | 47 | 24 | 11 |
| robustez_h3_pos4 | principal | 1967 | 926 | 111 | 43 | 715 | 71 | 24 | 11 |
| robustez_h3_pos4 | ampliado | 1967 | 653 | 63 | 25 | 690 | 71 | 24 | 11 |
| robustez_h2_pos2 | principal | 1968 | 1037 | 88 | 46 | 780 | 47 | 24 | 11 |
| robustez_h2_pos2 | ampliado | 1968 | 725 | 48 | 26 | 755 | 47 | 24 | 11 |

## Efeito de leituras alternativas (nao adotadas)

| alternativa | princ_obs | princ_y1 | princ_crises | ampl_obs | ampl_y1 | ampl_crises |
|---|---|---|---|---|---|---|
| leitura adotada | 1694 | 127 | 67 | 1390 | 92 | 49 |
| guerra: excluir tambem t com janela t+1..t+h em guerra | 1639 | 126 | 67 | 1345 | 92 | 49 |
| crisisJST ausente: excluir t sem dado ou com janela pos-crise incerta | 1694 | 127 | 67 | 1390 | 92 | 49 |
| inflacao em 2 anos (em vez de 1) | 1694 | 127 | 67 | 1390 | 92 | 49 |
| medias globais exigem os 17 outros paises | 579 | 9 | 5 | 512 | 9 | 5 |
| leitura adotada h=3 | 1677 | 182 | 67 | 1373 | 134 | 49 |
| h=3: excluir so 2 ultimos anos (2018 vira y=0) | 1694 | 182 | 67 | 1390 | 134 | 49 |

Menor numero de outros paises nas medias globais dentro da amostra (h=2):

| conjunto | min_paises_credito | min_paises_inclinacao |
|---|---|---|
| principal | 8 | 10 |
| ampliado | 8 | 10 |

Com a exclusao D12, os paises fora a Finlandia tem no maximo 16 outros com inclinacao em 1987-2013; por isso a leitura 'exigem os 17' elimina tambem esses anos.

## Referencia: sem a exclusao D12

Mesmas regras, sem a etapa E4b e com os valores nas medias. CSVs: `amostra_por_pais_sem_exclusao.csv` e `amostra_crises_perdidas_sem_exclusao.csv`.

| etapa | base_h2_pos4 | robustez_h3_pos4 | robustez_h2_pos2 |
|---|---|---|---|
| E0 | 2718/171/86 | 2718/256/86 | 2718/171/86 |
| E1 | 2283/157/81 | 2283/228/81 | 2454/166/84 |
| E2 | 2078/154/81 | 2078/219/81 | 2243/163/84 |
| E3 | 2042/154/81 | 2024/219/81 | 2207/163/84 |
| E4 | 1998/154/81 | 1980/219/81 | 2163/163/84 |
| E5 | 1718/130/68 | 1701/186/68 | 1861/138/71 |
| E6 | 1414/95/50 | 1397/138/50 | 1521/98/51 |

Por pais, h=2 (obs/y1/crises):

| iso | E0 | E1 | E2 | E3 | E4 | E5 | E6 |
|---|---|---|---|---|---|---|---|
| AUS | 151/4/2 | 141/4/2 | 129/4/2 | 127/4/2 | 127/4/2 | 121/4/2 | 121/4/2 |
| BEL | 151/14/7 | 113/8/5 | 106/8/5 | 104/8/5 | 104/8/5 | 89/5/3 | 89/5/3 |
| CAN | 151/2/1 | 146/2/1 | 134/2/1 | 132/2/1 | 132/2/1 | 78/0/0 | 68/0/0 |
| CHE | 151/8/4 | 126/8/4 | 115/8/4 | 113/8/4 | 113/8/4 | 108/8/4 | 74/6/3 |
| DEU | 151/10/5 | 126/10/5 | 114/10/5 | 112/10/5 | 112/10/5 | 101/9/5 | 85/9/5 |
| DNK | 151/12/6 | 121/12/6 | 109/12/6 | 107/12/6 | 107/12/6 | 102/12/6 | 98/8/4 |
| ESP | 151/16/8 | 112/14/7 | 104/13/7 | 102/13/7 | 102/13/7 | 75/9/5 | 36/4/2 |
| FIN | 151/10/5 | 126/10/5 | 114/10/5 | 112/10/5 | 112/10/5 | 108/10/5 | 83/6/3 |
| FRA | 151/8/4 | 131/8/4 | 119/8/4 | 117/8/4 | 117/8/4 | 90/4/2 | 90/4/2 |
| GBR | 151/8/4 | 131/8/4 | 119/8/4 | 117/8/4 | 117/8/4 | 105/8/4 | 89/6/3 |
| IRL | 151/2/1 | 146/2/1 | 134/2/1 | 132/2/1 | 88/2/1 | 73/2/1 | 67/2/1 |
| ITA | 151/18/9 | 106/15/8 | 95/15/8 | 93/15/8 | 93/15/8 | 81/11/6 | 37/4/2 |
| JPN | 151/13/7 | 116/12/7 | 104/11/7 | 102/11/7 | 102/11/7 | 86/10/6 | 60/5/3 |
| NLD | 151/4/2 | 141/4/2 | 129/4/2 | 127/4/2 | 127/4/2 | 92/2/1 | 91/2/1 |
| NOR | 151/8/4 | 131/8/4 | 119/8/4 | 117/8/4 | 117/8/4 | 112/8/4 | 112/8/4 |
| PRT | 151/10/5 | 128/8/4 | 116/7/4 | 114/7/4 | 114/7/4 | 93/6/3 | 24/2/1 |
| SWE | 151/12/6 | 121/12/6 | 109/12/6 | 107/12/6 | 107/12/6 | 104/12/6 | 100/11/6 |
| USA | 151/12/6 | 121/12/6 | 109/12/6 | 107/12/6 | 107/12/6 | 100/10/5 | 90/9/5 |
| TOTAL | 2718/171/86 | 2283/157/81 | 2078/154/81 | 2042/154/81 | 1998/154/81 | 1718/130/68 | 1414/95/50 |

| cenario | conjunto | treino_t_ate | treino_obs | treino_y1 | treino_crises | t1970_obs | t1970_y1 | t1970_crises | t1970_crises_sem_2007_08 |
|---|---|---|---|---|---|---|---|---|---|
| base_h2_pos4 | principal | 1968 | 944 | 80 | 43 | 756 | 50 | 25 | 12 |
| base_h2_pos4 | ampliado | 1968 | 668 | 45 | 25 | 731 | 50 | 25 | 12 |
| robustez_h3_pos4 | principal | 1967 | 926 | 111 | 43 | 739 | 75 | 25 | 12 |
| robustez_h3_pos4 | ampliado | 1967 | 653 | 63 | 25 | 714 | 75 | 25 | 12 |
| robustez_h2_pos2 | principal | 1968 | 1037 | 88 | 46 | 806 | 50 | 25 | 12 |
| robustez_h2_pos2 | ampliado | 1968 | 725 | 48 | 26 | 781 | 50 | 25 | 12 |

| conjunto | min_paises_credito | min_paises_inclinacao |
|---|---|---|
| principal | 8 | 10 |
| ampliado | 8 | 10 |

Robustez com a Finlandia realinhada: `amostra_robustez_fin.md`.
