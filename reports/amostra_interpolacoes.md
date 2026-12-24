# Valores interpolados, extrapolados ou emendados pela propria JST R6

Gerado por `src/load.py`. Lista completa, uma linha por ano, em `amostra_interpolacoes.csv` (coluna `decisao`).

## O que foi excluido e o que ficou (DECISIONS.md, D12 e D13)

Excluido: a variavel fica ausente para o proprio pais e para a media dos outros, e a observacao (iso, t) sai na etapa E4b. Nada e corrigido e o arquivo bruto nao muda.

| iso | origem | anos t | variavel excluida | p. | motivo |
|---|---|---|---|---|---|
| FIN | stir | 1987-2013 | inclinacao | 64 | defasagem da fonte: stir do ano t e o de t+1 |
| ITA | tloans | 1989 | d2_credito | 110 | componente de tloans e a media de 1988 e 1990 |
| IRL | tloans | 1970 | d2_credito | 103 | interpolacao linear entre 1969 e 1971 |

Em t+2 (ITA 1991, IRL 1972) o valor de t continua em uso, pois ja e passado.

Ficam na amostra, declarados (usam dado posterior a t ou podem usar):

| classe | iso | afeta | anos |
|---|---|---|---|
| so dados: possivel (isolado) | AUS | gdp | 1881 |
| so dados: possivel (isolado) | AUS | hpnom | 1939 |
| so dados: possivel (isolado) | BEL | gdp | 1942; 1944 |
| so dados: possivel (isolado) | BEL | hpnom | 1965 |
| so dados: possivel (isolado) | BEL | tloans | 1934 |
| so dados: possivel (isolado) | CAN | cpi | 1944 |
| so dados: possivel (isolado) | CHE | cpi | 2002 |
| so dados: possivel (isolado) | CHE | hpnom | 1936; 1979 |
| so dados: possivel (isolado) | CHE | stir | 1991 |
| so dados: possivel (isolado) | CHE | tloans | 1972 |
| so dados: possivel (isolado) | DEU | hpnom | 2004 |
| so dados: possivel (isolado) | DNK | cpi | 1947 |
| so dados: possivel (isolado) | DNK | hpnom | 1942; 1952 |
| so dados: possivel (isolado) | DNK | tloans | 1946 |
| so dados: possivel (isolado) | ESP | cpi | 2003 |
| so dados: possivel (isolado) | ESP | hpnom | 1979 |
| so dados: possivel (isolado) | FIN | hpnom | 1931 |
| so dados: possivel (isolado) | FRA | cpi | 1962; 1964 |
| so dados: possivel (isolado) | FRA | hpnom | 2014 |
| so dados: possivel (isolado) | GBR | cpi | 1908; 1935; 2003 |
| so dados: possivel (isolado) | IRL | gdp | 1962 |
| so dados: possivel (isolado) | ITA | cpi | 2004 |
| so dados: possivel (isolado) | JPN | cpi | 1945 |
| so dados: possivel (isolado) | NLD | cpi | 1947; 1965 |
| so dados: possivel (isolado) | NOR | cpi | 1889 |
| so dados: possivel (isolado) | PRT | cpi | 1916; 1998 |
| so dados: possivel (isolado) | SWE | cpi | 1885; 1905; 1986 |
| so dados: possivel (isolado) | SWE | hpnom | 1958; 1984; 2004 |
| so dados: possivel (isolado) | SWE | tloans | 1974 |
| so dados: provavel | AUS | stir | 1922-1924 |
| so dados: provavel | BEL | gdp | 1915-1918 |
| so dados: provavel | NLD | cpi | 1955 |
| so dados: provavel | NLD | hpnom | 1871; 1873; 1875; 1877; 1879; 1881; 1883; 1885; 1887; 1889; 1891; 1893; 1897; 1899; 1901; 1903; 1905; 1907; 1909; 1911; 1913; 1915; 1917; 1919; 1921; 1923; 1925; 1927; 1929; 1931; 1933; 1935; 1937; 1939; 1941; 1943; 1945; 1947; 1949; 1951; 1953; 1955; 1957; 1959; 1961; 1963; 1965; 1967; 1969 |
| so documento | IRL | tloans | 1968 |
| so documento | JPN | tloans | 1985; 1992 |

Componentes sem efeito em `tloans` e coincidencias plausiveis tambem ficam. As tabelas de impacto abaixo sao sobre a referencia SEM exclusao; a linha (a') corresponde ao que foi aplicado.

## Leitura da documentacao

Nas secoes dos 18 paises (p. 21-200), os blocos de tloans e componentes, gdp, stir, ltrate, hpnom, cpi e ca foram separados automaticamente pelos titulos e lidos com os enderecos web removidos. Nao e a leitura integral das secoes: ficaram fora os demais blocos (populacao, PIB real, consumo, investimento, moeda, comercio, governo, divida, cambio, peg, desemprego, salarios, divida corporativa, balancos bancarios, retornos), so pesquisados por palavra-chave, e tambem p. 1-20 e p. 201.
A nota de convencao temporal da Finlandia (p. 64) estava no texto lido e nao foi registrada na primeira versao deste relatorio. Os 36 blocos de stir e ltrate (18 paises) foram relidos depois.
Nenhuma mencao a dado bienal ou decenal nem a anos repetidos nos blocos lidos.

## Defasagem da fonte

FIN stir 1987-2013 (p. 64): 'First date of the year used as last date of previous year'. O valor em t e o de t+1.
- Confirmado em 1998-2013: igual (tolerancia relativa 1e-4) a NLD, PRT e IRL em t+1 em todos os anos, e em nenhum ano igual a eles em t.
- 1987-1997: documentado, sem igualdade exata com outro pais da base. A segunda auditoria comparou com a serie anual do FRED (IR3TIB01FIA156N): o valor em t e o de t+1 nos 27 anos, 1987-2013. Correlacao media das variacoes anuais da FIN com os outros 17 paises, 1988-1997: 0.14 no mesmo ano e 0.65 com os outros em t+1.
- O valor de 2013 e identico ao de 2014 (media anual de 2014, ja de outra fonte).
- ltrate da FIN nao tem essa nota.

### Teste de defasagem nas 7 series

Todos os pares de paises, x_i[t] = x_j[t+1] (tolerancia relativa 1e-4), ignorando igualdades tambem presentes em t e series constantes. So detecta defasagem quando outro pais tem a mesma cotacao. A sequencia ESP/CHE 1908-1910 e de taxas com poucas casas: coincidencia plausivel.

| variavel | igualdades (pares-ano) | sequencias de 3+ anos |
|---|---|---|
| tloans | 1 | nenhuma |
| gdp | 0 | nenhuma |
| stir | 131 | ESP[t] = CHE[t+1], t=1908-1910; FIN[t] = IRL[t+1], t=1998-2013; FIN[t] = NLD[t+1], t=1998-2013; FIN[t] = PRT[t+1], t=1998-2013 |
| ltrate | 32 | nenhuma |
| hpnom | 4 | nenhuma |
| cpi | 7 | nenhuma |
| ca | 2 | nenhuma |

### Suica, stir (achado da segunda auditoria, por comparacao com o banco central suico)

- 1987: a base traz 0.5625, valor de janeiro e fevereiro de 1988 na serie tomorrow-next; nenhum mes de 1987 o tem. Possivel defasagem isolada, nao confirmada (a documentacao cita o FMI). Fica na amostra; 1 observacao, y=0.
- 1989-2020: a base coincide com o valor de dezembro, nao so em 2018-2020 como diz a documentacao. Sem defasagem, mas pode diferir muito da media anual.

### Valores de fim de periodo (sem defasagem documentada)

Referem-se ao fim do proprio ano t; diferem das medias anuais, mas nao usam dado posterior a t.

| iso | variavel | anos | p. |
|---|---|---|---|
| BEL | stir | 1913-1914 | 34 |
| CAN | ltrate | 1870-1873 | 44 |
| CHE | stir | 2018-2020 | 175 |
| DEU | stir | 1875-1879 | 87 |
| DEU | stir | 1924-1940 | 88 |
| ESP | stir | 1883-1914 | 156 |
| ESP | ltrate | 1972-1978 | 157 |
| FRA | stir | 1870-1879 | 73 |
| GBR | ltrate | 2009-2020 | 184 |
| ITA | stir | 1870-1871, 1885-1914 | 106 |
| JPN | ltrate | 1914-1929 | 115 |
| NLD | stir | 1870-1872, 1913-1914 | 127 |
| PRT | stir | 1885-1914 | 146 |
| PRT | ltrate | 1926-1930 | 146 |
| USA | ltrate | 1871-1939 | 194 |

## Mencoes a interpolacao, media de vizinhos e extrapolacao

| iso | variavel | anos | p. | tipo | trecho | classe | conferencia |
|---|---|---|---|---|---|---|---|
| DEU | tmort | 1927 | 93 | interpolacao linear | 1927 is a linear interpolation | confirmado | tmort base=7.333; formula=7.333 |
| IRL | thh | 1968 | 103 | media de taxas de crescimento vizinhas | the average of the growth rates in 1967 and 1969 | so documento | thh base=0.245973; formula=0.148408 |
| IRL | thh | 1970 | 103 | interpolacao linear | filled by interpolating linearly between 1969 and 1971 | confirmado | thh base=238.788; formula=238.593 | tloans base=973.608; formula=973.608 |
| ITA | thh | 1989 | 110 | media dos anos vizinhos | 1989: average of 1988 & | confirmado | thh base=163474; formula=163474 |
| JPN | tloans | 1992 | 119 | media dos anos vizinhos | simple average of 1991 value and 1993 value | so documento | tloans base=441.302; formula=473.096 |
| JPN | tbus | 1985 | 120 | media dos anos vizinhos | simple average of 1984 value and 1986 value | so documento | tbus base=217.47; formula=221.549 |
| ESP | tmort | 1985 | 160 | media dos anos vizinhos | 1985 average of 1984 & 1986 | confirmado | tmort base=2.96876e+06; formula=2.96876e+06 |
| NOR | tmort | 1975-1977 | 140 | extrapolacao (fator fixo) | calculated using previous year*1.25 | confirmado | tmort base=32135; formula=32135; tmort base=40168.8; formula=40168.8; tmort base=50210.9; formula=50210.9 |

## Emendas, retropolacoes e trocas de fonte (nao sao interpolacao)

Encadear multiplica a serie por um fator constante calculado num ano de sobreposicao. Nao foi contado como informacao futura; note que o fator tambem escala a diferenca de credito/PIB em pontos percentuais.

| iso | variavel | anos | p. | trecho |
|---|---|---|---|---|
| AUS | tloans | 1948-1952 | 26 | growth rate calculated from International Monetary Fund |
| BEL | gdp | 1914-1919, 1940-1947 | 32 | Gaps: 1914 - 1919 & 1940 - |
| BEL | cpi | 1915-1919, 1940-1945 | 33 | Implicit CPI |
| BEL | tloans | 1885-1911 | 38 | 1885 - 1911 growth rate calculated |
| BEL | tloans | 1934-1937, 1938-1940, 1950-1960 | 38 | 1950 - 1960 growth rate calculated from Total Financial Assets |
| BEL | tbus | 1997 | 40 | 1997 corrected for break in data series |
| CAN | tloans | 2011-2020 | 49 | Chain-Linked to the previous values (1990-2010) |
| CAN | tmort | 2011-2020 | 49 | update 1990-2010 series with growth rate of |
| CHE | tloans | 1870-1905 | 178 | Chain-linked. |
| CHE | tloans | 2009-2020 | 179 | Chain-linked. |
| DEU | gdp | 1870-1969 | 85 | 1950-1969 growth rates from Sensch |
| DEU | tloans | 1870-1882 | 92 | Chainlinked. |
| DNK | tloans | 2006-2020 | 58 | 2014 - 2020 growth rate from Statistics Denmark |
| ESP | stir | 2018 | 156 | the growth rate from OECD short |
| ESP | ltrate | 1936 | 157 | linked to previous series |
| ESP | tloans | 1946-1961 | 160 | 1946 - 1961 growth rate calculated |
| FRA | gdp | 1914-1919, 1939-1949 | 71 | 1914 - 1919 & 1939 - 1949 Bordo |
| FRA | tloans | 1946-1957 | 77 | Chainlinked backwards |
| FRA | tbus | 1958-1976 | 81 | Chainlinked. |
| GBR | gdp | 1870-1947 | 182 | are retropolated |
| IRL | tloans | 1932-2002 | 102 | Chainlinked using private sector credit growth |
| IRL | hpnom | 1996-2004 | 102 | extended back using the calculated year-on-year growth |
| ITA | ltrate | 1914-1918 | 106 | Chain linked |
| JPN | gdp | 1875-1884, 1941-1959 | 113 | Chainlinked. |
| JPN | tloans | 1946-1948 | 119 | from growth rate calculated |
| JPN | hpnom | 2008-2013 | 116 | Chain-linked. |
| NOR | stir | 2017-2020 | 136 | Chain-linked. |
| PRT | tloans | 1920 | 150 | 1920 growth rate calculated |
| SWE | tloans | 1871-1974 | 169 | growth rate calculated from |

Alem disso, o cpi recente (IMF WEO) e o hpnom de 2013 em diante (OECD) sao encadeados na maioria dos paises: so mudam o nivel.

## Triagem nos dados

- Ponto medio aritmetico ou geometrico dos vizinhos com tolerancia relativa 1e-05 (arredondamento em 6 algarismos significativos), vizinhos distintos; sequencias com 3 ou mais variacoes iguais (linear ou log-linear); valores repetidos (3+ anos; 5+ em juros).
- Coincidencia plausivel: ate 4 algarismos significativos, ou serie em grade (variacoes identicas em anos nao contiguos, janela de 10 anos), ou valor repetido fora do PIB.
- Provavel: serie fina com sequencia, ou 3+ pontos medios no mesmo pais e variavel em 10 anos. Ponto medio isolado em serie fina: possivel.
- A regra e heuristica e de minha escolha. Componentes (tmort, thh, tbus) so afetam `tloans` quando a documentacao o define como soma (JPN 1949+, ITA 1950-94 e 2014+, AUS 1989+, BEL 1997+).

Contagem de anos-pais por classe e variavel:

| classe | ca | cpi | gdp | hpnom | ltrate | stir | tbus | thh | tloans | tmort |
|---|---|---|---|---|---|---|---|---|---|---|
| confirmado | 0 | 0 | 0 | 0 | 0 | 16 | 0 | 1 | 1 | 5 |
| documentado com comovimento | 0 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 0 | 0 |
| so dados: provavel | 0 | 1 | 6 | 49 | 0 | 3 | 0 | 4 | 0 | 9 |
| so documento | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 2 | 0 |
| so dados: possivel (isolado) | 0 | 19 | 4 | 13 | 0 | 1 | 1 | 6 | 4 | 15 |
| coincidencia plausivel | 5 | 84 | 4 | 34 | 35 | 187 | 0 | 0 | 2 | 9 |

## Casos (exceto coincidencias plausiveis)

`usa_futuro` = o valor no ano usa dado posterior a ele.

| classe | iso | variavel | usa_futuro | anos | n |
|---|---|---|---|---|---|
| confirmado | DEU | tmort | sim | 1927 | 1 |
| confirmado | ESP | tmort | sim | 1985 | 1 |
| confirmado | FIN | stir | sim | 1998-2013 | 16 |
| confirmado | IRL | tloans | sim | 1970 | 1 |
| confirmado | ITA | thh | sim | 1989 | 1 |
| confirmado | NOR | tmort | nao | 1975-1977 | 3 |
| documentado com comovimento | FIN | stir | sim | 1987-1997 | 11 |
| so dados: provavel | AUS | stir | sim | 1922-1924 | 3 |
| so dados: provavel | BEL | gdp | sim | 1915-1918 | 4 |
| so dados: provavel | FIN | tmort | sim | 1932-1933; 1974-1978 | 7 |
| so dados: provavel | FRA | tmort | sim | 1985-1986 | 2 |
| so dados: provavel | GBR | thh | sim | 1959-1962 | 4 |
| so dados: provavel | IRL | gdp | nao | 2019-2020 | 2 |
| so dados: provavel | NLD | cpi | sim | 1955 | 1 |
| so dados: provavel | NLD | hpnom | sim | 1871; 1873; 1875; 1877; 1879; 1881; 1883; 1885; 1887; 1889; 1891; 1893; 1897; 1899; 1901; 1903; 1905; 1907; 1909; 1911; 1913; 1915; 1917; 1919; 1921; 1923; 1925; 1927; 1929; 1931; 1933; 1935; 1937; 1939; 1941; 1943; 1945; 1947; 1949; 1951; 1953; 1955; 1957; 1959; 1961; 1963; 1965; 1967; 1969 | 49 |
| so documento | IRL | tloans | sim | 1968 | 1 |
| so documento | JPN | tbus | sim | 1985 | 1 |
| so documento | JPN | tloans | sim | 1992 | 1 |
| so dados: possivel (isolado) | AUS | gdp | sim | 1881 | 1 |
| so dados: possivel (isolado) | AUS | hpnom | sim | 1939 | 1 |
| so dados: possivel (isolado) | BEL | gdp | sim | 1942; 1944 | 2 |
| so dados: possivel (isolado) | BEL | hpnom | sim | 1965 | 1 |
| so dados: possivel (isolado) | BEL | thh | sim | 1957 | 1 |
| so dados: possivel (isolado) | BEL | tloans | sim | 1934 | 1 |
| so dados: possivel (isolado) | BEL | tmort | sim | 1957 | 1 |
| so dados: possivel (isolado) | CAN | cpi | sim | 1944 | 1 |
| so dados: possivel (isolado) | CAN | tmort | sim | 1960 | 1 |
| so dados: possivel (isolado) | CHE | cpi | sim | 2002 | 1 |
| so dados: possivel (isolado) | CHE | hpnom | sim | 1936; 1979 | 2 |
| so dados: possivel (isolado) | CHE | stir | sim | 1991 | 1 |
| so dados: possivel (isolado) | CHE | tloans | sim | 1972 | 1 |
| so dados: possivel (isolado) | DEU | hpnom | sim | 2004 | 1 |
| so dados: possivel (isolado) | DEU | tbus | sim | 1984 | 1 |
| so dados: possivel (isolado) | DEU | tmort | sim | 1967 | 1 |
| so dados: possivel (isolado) | DNK | cpi | sim | 1947 | 1 |
| so dados: possivel (isolado) | DNK | hpnom | sim | 1942; 1952 | 2 |
| so dados: possivel (isolado) | DNK | tloans | sim | 1946 | 1 |
| so dados: possivel (isolado) | ESP | cpi | sim | 2003 | 1 |
| so dados: possivel (isolado) | ESP | hpnom | sim | 1979 | 1 |
| so dados: possivel (isolado) | ESP | thh | sim | 1961; 1970 | 2 |
| so dados: possivel (isolado) | ESP | tmort | sim | 1970 | 1 |
| so dados: possivel (isolado) | FIN | hpnom | sim | 1931 | 1 |
| so dados: possivel (isolado) | FRA | cpi | sim | 1962; 1964 | 2 |
| so dados: possivel (isolado) | FRA | hpnom | sim | 2014 | 1 |
| so dados: possivel (isolado) | FRA | tmort | sim | 2005 | 1 |
| so dados: possivel (isolado) | GBR | cpi | sim | 1908; 1935; 2003 | 3 |
| so dados: possivel (isolado) | GBR | thh | sim | 1995 | 1 |
| so dados: possivel (isolado) | IRL | gdp | sim | 1962 | 1 |
| so dados: possivel (isolado) | ITA | cpi | sim | 2004 | 1 |
| so dados: possivel (isolado) | ITA | tmort | sim | 1937 | 1 |
| so dados: possivel (isolado) | JPN | cpi | sim | 1945 | 1 |
| so dados: possivel (isolado) | NLD | cpi | sim | 1947; 1965 | 2 |
| so dados: possivel (isolado) | NOR | cpi | sim | 1889 | 1 |
| so dados: possivel (isolado) | NOR | tmort | sim | 1871; 1964 | 2 |
| so dados: possivel (isolado) | PRT | cpi | sim | 1916; 1998 | 2 |
| so dados: possivel (isolado) | PRT | tmort | sim | 1928; 1930; 2018 | 3 |
| so dados: possivel (isolado) | SWE | cpi | sim | 1885; 1905; 1986 | 3 |
| so dados: possivel (isolado) | SWE | hpnom | sim | 1958; 1984; 2004 | 3 |
| so dados: possivel (isolado) | SWE | thh | sim | 1872-1873 | 2 |
| so dados: possivel (isolado) | SWE | tloans | sim | 1974 | 1 |
| so dados: possivel (isolado) | SWE | tmort | sim | 1872-1873; 1941; 1974 | 4 |

Outros pontos: JPN 1993 tem salto de 16% em tloans (p. 119-121 nao citam quebra nesse ano): possivel quebra, nao interpolacao, sem informacao futura identificada.

## Impacto sobre a referencia sem exclusao (h=2, exclusao 4)

Atingida: a variavel propria de (i,t) usa dado posterior a t (em t ou t-2; t-1 na inflacao). y1 e crises contados nas atingidas e nas restantes.

| cenario | conjunto | atingidas_obs | atingidas_y1 | atingidas_crises | restam_obs | restam_y1 | restam_crises |
|---|---|---|---|---|---|---|---|
| (a) so confirmados | principal | 18 | 1 | 1 | 1700 | 129 | 68 |
| (a) so confirmados | ampliado | 18 | 1 | 1 | 1396 | 94 | 50 |
| (a') a + FIN stir 1987-1997 | principal | 24 | 3 | 2 | 1694 | 127 | 67 |
| (a') a + FIN stir 1987-1997 | ampliado | 24 | 3 | 2 | 1390 | 92 | 49 |
| (b) confirmados + provaveis | principal | 27 | 3 | 2 | 1691 | 127 | 67 |
| (b) confirmados + provaveis | ampliado | 50 | 3 | 2 | 1364 | 92 | 49 |
| (c) sensibilidade: b + so documento | principal | 30 | 3 | 2 | 1688 | 127 | 67 |
| (c) sensibilidade: b + so documento | ampliado | 53 | 3 | 2 | 1361 | 92 | 49 |
| (d) sensibilidade: c + possiveis isolados | principal | 35 | 3 | 2 | 1683 | 127 | 67 |
| (d) sensibilidade: c + possiveis isolados | ampliado | 81 | 4 | 3 | 1333 | 91 | 49 |

### Observacoes atingidas, cenarios (a), (a') e (b)

| cenario | conjunto | variavel | iso | obs | y1 | anos t |
|---|---|---|---|---|---|---|
| (a) | principal | d2_credito | IRL | 1 | 0 | 1970 |
| (a) | principal | d2_credito | ITA | 1 | 1 | 1989 |
| (a) | principal | inclinacao | FIN | 16 | 0 | 1998-2013 |
| (a) | ampliado | d2_credito | IRL | 1 | 0 | 1970 |
| (a) | ampliado | d2_credito | ITA | 1 | 1 | 1989 |
| (a) | ampliado | inclinacao | FIN | 16 | 0 | 1998-2013 |
| (a') | principal | d2_credito | IRL | 1 | 0 | 1970 |
| (a') | principal | d2_credito | ITA | 1 | 1 | 1989 |
| (a') | principal | inclinacao | FIN | 22 | 2 | 1987-1990; 1996-2013 |
| (a') | ampliado | d2_credito | IRL | 1 | 0 | 1970 |
| (a') | ampliado | d2_credito | ITA | 1 | 1 | 1989 |
| (a') | ampliado | inclinacao | FIN | 22 | 2 | 1987-1990; 1996-2013 |
| (b) | principal | d2_credito | IRL | 1 | 0 | 1970 |
| (b) | principal | d2_credito | ITA | 1 | 1 | 1989 |
| (b) | principal | inclinacao | AUS | 3 | 0 | 1922-1924 |
| (b) | principal | inclinacao | FIN | 22 | 2 | 1987-1990; 1996-2013 |
| (b) | ampliado | d2_credito | IRL | 1 | 0 | 1970 |
| (b) | ampliado | d2_credito | ITA | 1 | 1 | 1989 |
| (b) | ampliado | inclinacao | AUS | 3 | 0 | 1922-1924 |
| (b) | ampliado | inclinacao | FIN | 22 | 2 | 1987-1990; 1996-2013 |
| (b) | ampliado | d2_imoveis_real | NLD | 23 | 0 | 1903; 1905; 1907; 1909; 1911; 1913; 1927; 1929; 1931; 1933; 1935; 1937; 1949; 1951; 1953; 1955; 1957; 1959; 1961; 1963; 1965; 1967; 1969 |
| (b) | ampliado | inflacao | NLD | 1 | 0 | 1955 |

### Medias dos outros paises (a parte; nao entram nas contagens acima)

Observacoes da amostra cuja media usa ao menos um pais com valor atingido no mesmo ano.

| cenario | conjunto | media | obs_atingidas | anos |
|---|---|---|---|---|
| (a) so confirmados | principal | d2_credito_outros | 31 | 2 |
| (a) so confirmados | principal | inclinacao_outros | 203 | 16 |
| (a) so confirmados | ampliado | d2_credito_outros | 27 | 2 |
| (a) so confirmados | ampliado | inclinacao_outros | 203 | 16 |
| (a') a + FIN stir 1987-1997 | principal | d2_credito_outros | 31 | 2 |
| (a') a + FIN stir 1987-1997 | principal | inclinacao_outros | 352 | 27 |
| (a') a + FIN stir 1987-1997 | ampliado | d2_credito_outros | 27 | 2 |
| (a') a + FIN stir 1987-1997 | ampliado | inclinacao_outros | 349 | 27 |
| (b) confirmados + provaveis | principal | d2_credito_outros | 31 | 2 |
| (b) confirmados + provaveis | principal | inclinacao_outros | 367 | 30 |
| (b) confirmados + provaveis | ampliado | d2_credito_outros | 27 | 2 |
| (b) confirmados + provaveis | ampliado | inclinacao_outros | 364 | 30 |
| (c) sensibilidade: b + so documento | principal | d2_credito_outros | 74 | 5 |
| (c) sensibilidade: b + so documento | principal | inclinacao_outros | 367 | 30 |
| (c) sensibilidade: b + so documento | ampliado | d2_credito_outros | 66 | 5 |
| (c) sensibilidade: b + so documento | ampliado | inclinacao_outros | 364 | 30 |
| (d) sensibilidade: c + possiveis isolados | principal | d2_credito_outros | 144 | 11 |
| (d) sensibilidade: c + possiveis isolados | principal | inclinacao_outros | 367 | 30 |
| (d) sensibilidade: c + possiveis isolados | ampliado | d2_credito_outros | 118 | 11 |
| (d) sensibilidade: c + possiveis isolados | ampliado | inclinacao_outros | 364 | 30 |
