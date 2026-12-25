# Amostra de emergentes (Fase 1 da v2)

Gerado por `python src/v2/load.py`. Nenhum modelo, correlação ou comparação entre variável e crise.

## Portão da seção 4

Exigido: ao menos 30 crises avaliáveis e ao menos 15 países com crise avaliável. Vale a contagem da seção 4; a do período da seção 6 é relatada ao lado (D29).

**Caso base: portão SIM.** Amostra: 2808 observações, 85 com y=1, 92 países.

| contagem | crises avaliáveis | países com crise |
|---|---|---|
| seção 4 (amostra inteira; vale para o portão) | 47 | 40 |
| seção 6 (só t >= T = 1988) | 35 | 33 |

Pela seção 4, 16 dos 16 cenários passam (mínimo: 38 crises e 32 países). Contando só o período da seção 6, ficam abaixo de 30 crises ou 15 países: `b_renda_fy89` (26 em 25).

**Definição de crise avaliável:** basta uma observação pré-crise (t = início-1 ou início-2) que sobreviva a todos os filtros. Exigir as duas daria 38 crises.

### Combinações das alternativas a D26-D28 (24 = 3 x 2 x 2 x 2)

| contagem | crises (mín-máx) | países (mín-máx) | uma combinação do mínimo | combinações no mínimo | com menos de 30 crises |
|---|---|---|---|---|---|
| seção 4 | 36-49 | 30-42 | a=primeiro, b=fy89, c=sai, d=dispara | 4 | 0 |
| seção 6 (t>=T) | 24-37 | 23-35 | a=primeiro, b=fy89, c=sai, d=dispara | 4 | 12 |
| sem t 1995-1997 | 30-43 | 28-40 | a=primeiro, b=fy89, c=sai, d=dispara | 4 | 0 |

Letras: (a) população (D26), (b) renda (D27), (c) deflator ausente e (d) gatilho da limítrofe (D28). Todas as combinações, com obs., y=1 e países, em `amostra_combinacoes.csv`; a correção D30 e as exclusões D31-D33 e D37 valem em todas.

## Filtros, na ordem (caso base)

| etapa | descrição | obs | obs saíram | y=1 | crises | crises perdidas | países | países c/ crise |
|---|---|---|---|---|---|---|---|---|
| E0 | painel: economias do WDI, t 1960-2025 | 14322 | 0 | 302 | 151 | 0 | 217 | 117 |
| E1 | fora dos 18 países da JST | 13134 | 1188 | 272 | 136 | 15 | 199 | 103 |
| E2 | população de ao menos 1 milhão | 8771 | 4363 | 254 | 127 | 9 | 142 | 96 |
| E3 | renda média ou alta (primeira classificação) | 5975 | 2796 | 170 | 85 | 42 | 97 | 64 |
| E4 | janela t+1..t+2 dentro de 1970-2025 e t <= 2023 | 5040 | 935 | 170 | 85 | 0 | 97 | 64 |
| E5 | sem ano de início e quatro seguintes | 4578 | 462 | 163 | 83 | 2 | 97 | 63 |
| E6 | janela sem crise limítrofe | 4565 | 13 | 163 | 83 | 0 | 97 | 63 |
| E7 | deflator presente em t, t-1, t-2 | 3751 | 814 | 150 | 77 | 6 | 96 | 59 |
| E8 | deflator até o limite em t, t-1, t-2 | 3352 | 399 | 96 | 52 | 25 | 96 | 45 |
| E9 | crédito/PIB em t e em t-2 | 2875 | 477 | 88 | 48 | 4 | 93 | 41 |
| E10 | sem problema documentado na fonte (D31-D33 e D37) | 2808 | 67 | 85 | 47 | 1 | 92 | 40 |

Em E0 a E3 o alvo só existe onde a janela é observável; 'crises' conta as sistêmicas com alguma observação pré-crise ainda presente. Todos os cenários em `amostra_filtros.csv`; por país em `amostra_por_pais.csv`.

## Decisões e robustezes

O caso base segue as decisões D26 a D41 de `DECISIONS.md`, aprovadas pelo Luciano antes de qualquer modelo da v2: população em t (D26); primeira classificação de renda de cada país (D27); deflator ausente exclui e a limítrofe dispara a exclusão do ano de início e dos quatro seguintes (D28); portão pela seção 4 (D29); Síria dividida por 100 (D30); Irã, Zimbábue até 2005, Equador 1988-1995 e Kuwait 2020-2021 excluídos (D31-D33); quebras de série mantidas (D34 e D39); Angola, Gana e República do Congo pela Tabela A1 (D35); texto da spec sobre o BIS corrigido (D36); El Salvador excluído em t = 1986 e 1987 (D37); Kuwait 2022-2023 mantido (D38); seção 4 da spec atualizada (D40); Nicarágua mantida, com robustez (D41).

D28 vai além da letra da spec, que só manda sair a observação com deflator acima de 40% e a observação cuja janela contém crise limítrofe. A leitura literal das duas partes juntas dá **2868/87/47/40** (obs./y=1/crises/países com crise).

Cada linha abaixo muda uma coisa.

| cenário | descrição | obs | y=1 | crises aval. | países c/ crise | países | portão |
|---|---|---|---|---|---|---|---|
| base | caso base: D26 a D41 | 2808 | 85 | 47 | 40 | 92 | sim |
| a_pop_primeiro | população no primeiro ano disponível (1960) | 2352 | 79 | 44 | 37 | 76 | sim |
| a_pop_ultimo | população no último ano disponível (2025) | 2942 | 87 | 48 | 41 | 92 | sim |
| b_renda_fy89 | só a primeira classificação publicada (FY89, dados de 1987) | 2281 | 69 | 38 | 32 | 62 | sim |
| c_defl_fica | deflator ausente em algum dos 3 anos: observação fica | 2838 | 85 | 47 | 40 | 92 | sim |
| d_lim_sem_gatilho | limítrofe não dispara a exclusão do início e 4 anos | 2838 | 87 | 47 | 40 | 92 | sim |
| r_lim_como_crise | limítrofe contada como crise | 2818 | 95 | 53 | 42 | 92 | sim |
| r_inflacao_25 | limite de inflação de 25% | 2580 | 76 | 43 | 38 | 91 | sim |
| x_datas_tabela1 | anos da Tabela 1/A2: Angola 2015, Gana 2015, Rep. do Congo 2018 | 2808 | 85 | 47 | 40 | 92 | sim |
| x_armenia_limitrofe | Armênia 1994 ('4/') tratada como limítrofe | 2808 | 85 | 47 | 40 | 92 | sim |
| r_sem_alta_renda | exclui também alta renda na primeira classificação (robustez D44) | 2462 | 83 | 46 | 39 | 82 | sim |
| r_sem_siria | Síria excluída (robustez D30) | 2765 | 85 | 47 | 40 | 91 | sim |
| r_mantem_zimbabue | Zimbábue com t até 2005 mantido (robustez D32) | 2823 | 87 | 48 | 41 | 92 | sim |
| r_sem_quebras | sem as quebras de série conhecidas, t = ano e ano+1 (robustez D34 e D39) | 2783 | 85 | 47 | 40 | 92 | sim |
| r_sem_nicaragua | Nicarágua sem t = 1979, 1980, 1983 e 1984 (robustez D41) | 2804 | 85 | 47 | 40 | 92 | sim |
| x_sem_exclusoes_fonte | sem nenhuma das exclusões por problema na fonte (D31-D33 e D37) | 2875 | 88 | 48 | 41 | 93 | sim |

## Contagem pela seção 6 (só datas)

T = primeiro ano em que o treino de emergentes (t <= T-2) contém ao menos 10 crises avaliáveis.

| cenário | crises aval. (seção 4) | T | crises no 1º treino | crises na avaliação (t>=T) | países na avaliação | obs t>=T |
|---|---|---|---|---|---|---|
| base | 47 | 1988 | 12 | 35 | 33 | 2168 |
| a_pop_primeiro | 44 | 1988 | 12 | 32 | 30 | 1762 |
| a_pop_ultimo | 48 | 1988 | 12 | 36 | 34 | 2216 |
| b_renda_fy89 | 38 | 1988 | 12 | 26 | 25 | 1641 |
| c_defl_fica | 47 | 1988 | 12 | 35 | 33 | 2183 |
| d_lim_sem_gatilho | 47 | 1988 | 12 | 35 | 33 | 2198 |
| r_lim_como_crise | 53 | 1988 | 12 | 41 | 35 | 2178 |
| r_inflacao_25 | 43 | 1988 | 10 | 33 | 31 | 2032 |
| x_datas_tabela1 | 47 | 1988 | 12 | 35 | 33 | 2168 |
| x_armenia_limitrofe | 47 | 1988 | 12 | 35 | 33 | 2168 |
| r_sem_alta_renda | 46 | 1988 | 12 | 34 | 32 | 1895 |
| r_sem_siria | 47 | 1988 | 12 | 35 | 33 | 2144 |
| r_mantem_zimbabue | 48 | 1988 | 12 | 36 | 34 | 2181 |
| r_sem_quebras | 47 | 1988 | 12 | 35 | 33 | 2144 |
| r_sem_nicaragua | 47 | 1988 | 12 | 35 | 33 | 2168 |
| x_sem_exclusoes_fonte | 48 | 1988 | 12 | 36 | 34 | 2217 |

## Recorte sem t de 1995 a 1997

| cenário | obs | y=1 | crises | países c/ crise | países |
|---|---|---|---|---|---|
| base | 2700 | 73 | 41 | 38 | 92 |
| a_pop_primeiro | 2269 | 67 | 38 | 35 | 76 |
| a_pop_ultimo | 2828 | 75 | 42 | 39 | 92 |
| b_renda_fy89 | 2177 | 57 | 32 | 30 | 62 |
| c_defl_fica | 2730 | 73 | 41 | 38 | 92 |
| d_lim_sem_gatilho | 2725 | 75 | 41 | 38 | 92 |
| r_lim_como_crise | 2709 | 82 | 46 | 39 | 92 |
| r_inflacao_25 | 2482 | 64 | 37 | 35 | 91 |
| x_datas_tabela1 | 2700 | 73 | 41 | 38 | 92 |
| x_armenia_limitrofe | 2700 | 73 | 41 | 38 | 92 |
| r_sem_alta_renda | 2375 | 71 | 40 | 37 | 82 |
| r_sem_siria | 2660 | 73 | 41 | 38 | 91 |
| r_mantem_zimbabue | 2715 | 75 | 42 | 39 | 92 |
| r_sem_quebras | 2675 | 73 | 41 | 38 | 92 |
| r_sem_nicaragua | 2696 | 73 | 41 | 38 | 92 |
| x_sem_exclusoes_fonte | 2764 | 76 | 42 | 39 | 93 |

## Crises perdidas (caso base)

151 crises sistêmicas = 47 avaliáveis + 104 perdidas. Uma por linha, com o motivo, em `amostra_crises_perdidas.csv`. Primeiro filtro que eliminou a última observação pré-crise:

| etapa | filtro | crises |
|---|---|---|
| E1 | fora dos 18 países da JST | 15 |
| E10 | sem problema documentado na fonte (D31-D33 e D37) | 1 |
| E2 | população de ao menos 1 milhão | 9 |
| E3 | renda média ou alta (primeira classificação) | 42 |
| E5 | sem ano de início e quatro seguintes | 2 |
| E7 | deflator presente em t, t-1, t-2 | 6 |
| E8 | deflator até o limite em t, t-1, t-2 | 25 |
| E9 | crédito/PIB em t e em t-2 | 4 |

Das 47 avaliáveis, 9 têm só uma observação pré-crise.

## Composição da amostra

**Alta renda na primeira classificação:** 10 economias, que somam 346 das 2808 observações: Austria; Bahrain; Hong Kong SAR, China; Israel; Kuwait; New Zealand; Qatar; Saudi Arabia; Singapore; United Arab Emirates.

**Já de alta renda em t:** das 2199 observações com t >= 1987, 514 são de países classificados como alta renda no próprio ano t (dados do ano-calendário t na OGHIST). São 'emergentes' só pela classificação inicial.

**Excluídos por baixa renda na primeira classificação:** 42 crises se perdem nesse filtro. Os países fora da JST com ao menos 50 milhões de habitantes em 2025 que saem por ele:

| país | população 2025 (milhões) | crises sistêmicas perdidas |
|---|---|---|
| India | 1464 | 1993 |
| China | 1407 | 1998 |
| Indonesia | 286 | 1997 |
| Pakistan | 255 | nenhuma |
| Nigeria | 238 | 1991, 2009 |
| Bangladesh | 176 | 1987 |
| Ethiopia | 135 | nenhuma |
| Congo, Democratic Republic of | 113 | 1983, 1991, 1994 |
| Viet Nam | 102 | 1997 |
| Tanzania | 71 | 1987 |
| Kenya | 58 | 1985, 1992 |
| Myanmar | 55 | nenhuma |
| Sudan | 52 | nenhuma |
| Uganda | 51 | 1994 |

## Síria: conversão de unidade (D30)

`FD.AST.PRVT.GD.ZS` da Síria é dividido por 100 em todos os anos. O PIB do WDI está na libra nova e o crédito, na antiga (nota do próprio WDI; conferência com o FMI em `investigacao_fmi.md`). Depois da correção, o crédito/PIB é 8,1% em 1970, 7,5% em 1990, 8,5% em 2000, 21,9% em 2010.

Desvio-padrão de d2 na amostra do caso base (2808 obs.): 0,247 com o valor da fonte e 0,076 com a correção. Robustez sem a Síria (`r_sem_siria`): 2765/85/47/40. O fator vale para o arquivo com o hash fixado; o script para se o hash ou a nota do país mudarem.

## Exclusões por problema documentado na fonte (D31-D33 e D37)

Última etapa dos filtros (E10). Perdas contadas sobre a amostra que chega a ela:

| país | t | decisão | motivo | obs saíram | y=1 | crises perdidas |
|---|---|---|---|---|---|---|
| Iran, Islamic Republic of | todos | D31 | ano fiscal termina em março: o ano t inclui meses de t+1 (regra inviolável 1) | 40 | 0 | 0 |
| Zimbabwe | até 2005 | D32 | PIB convertido por câmbio: o deflator não mede a inflação local | 15 | 2 | 1 |
| Ecuador | 1988-1995 | D32 | PIB convertido por câmbio: o deflator não mede a inflação local | 8 | 0 | 0 |
| Kuwait | 2020-2021 | D33 | crédito cai 95% em 2020 na própria fonte; a janela de dois anos cruza a quebra | 2 | 0 | 0 |
| El Salvador | 1986-1987 | D37 | PIB e crédito em dólar: a desvalorização de 1986 distorce a variação | 2 | 1 | 0 |

Total: 67 observações e 1 crise(s). Robustezes: `r_mantem_zimbabue` e `x_sem_exclusoes_fonte`. Segundo `investigacao_fmi.md` (contado na amostra anterior, de 2875 observações), 192 observações em 15 países não têm inflação ao consumidor nem no WDI nem na IFS; nelas, o problema do deflator convertido por câmbio não pôde ser testado.

## Brasil

Crises na Tabela A1: 1990 (limítrofe) e 1994 (sistêmica). Crises avaliáveis do Brasil no caso base: 0. Confere com a expectativa da seção 2 da spec.

- 1994: no caso base, t=1992 e t=1993 caem no pós-crise da limítrofe de 1990. Sem esse gatilho (cenário `d_lim_sem_gatilho`), sairiam mesmo assim pelo deflator: ambos acima de 40% (tabela abaixo).
- 1990 (se contada como crise): t=1988 e t=1989 saem pelo deflator acima de 40%.
- O Brasil tem 32 observações na amostra: 1969-1975 1999-2023.

| ano | crédito/PIB (%) | deflator (%) | d2 crédito (fração) | na amostra |
|---|---|---|---|---|
| 1988 | 105.4 | 628.0 | 0.895 | não |
| 1989 | 127.7 | 1304.4 | 1.132 | não |
| 1990 | 42.1 | 2737.0 | -0.633 | não |
| 1991 | 45.2 | 416.7 | -0.826 | não |
| 1992 | 84.5 | 969.0 | 0.424 | não |
| 1993 | 133.1 | 1996.2 | 0.879 | não |
| 1994 | 65.5 | 2240.2 | -0.189 | não |
| 1995 | 43.0 | 94.0 | -0.9 | não |
| 1996 | 40.8 | 18.5 | -0.248 | não |

A série salta de menos de 20% do PIB em 1987 para mais de 100% em 1988 e 133% em 1993, sob hiperinflação. A spec (seção 2) atribui isso, como quase certo, ao estoque em preços de dezembro sobre PIB a preços médios. O metadado do WDI não traz nota que confirme ou desminta.

## Qualidade dos dados

**Saltos de crédito/PIB acima de 30 p.p. em um ano:** 49 no painel inteiro (43 fora da JST); 7 deles, em 6 países, alimentam a variável d2 da amostra (13 usos; um salto entra em t=ano e t=ano+1). Por país: CYP 2, KOR 1, KWT 1, MYS 1, NZL 1, QAT 1. Lista em `amostra_saltos.csv`. A única correção é a de unidade da Síria (D30), já aplicada antes desta lista.

Saltos que restam na amostra, com a leitura de `investigacao_fmi.md` (investigação auditada em 2026-12-24):

| país | ano | salto (p.p.) | t atingidos | leitura |
|---|---|---|---|---|
| Cyprus | 2008 | 31.5 | 2008 2009 | movimento presente na fonte: o FMI, em euros, mostra o mesmo |
| Cyprus | 2018 | -56.4 | 2018 2019 | movimento presente na fonte: o FMI, em euros, mostra o mesmo |
| Korea | 2001 | 31.9 | 2002 | quebra: troca da série antiga pela nova no FMI (28,5 dos 31,9 p.p.) |
| Kuwait | 2015 | 30.9 | 2015 2016 | movimento real do PIB: crédito +8%, PIB -26% |
| Malaysia | 1992 | 34.5 | 1992 1993 | provável quebra: crédito +64% dentro da série do FMI; BIS estável |
| New Zealand | 1988 | 40.7 | 1988 1989 | provável quebra: crédito +163% dentro da série do FMI; BIS estável |
| Qatar | 2020 | 36.7 | 2020 2021 | movimento real do PIB: crédito +13%, PIB -17% |

**Quebras de série abaixo ou acima de 30 p.p. (D34 e D39):** 13 anos em 10 países ficam no caso base e saem só em `r_sem_quebras`: Korea 2001; Malaysia 1990, 1992; New Zealand 1988; Hungary 1987; South Africa 2002; Trinidad and Tobago 2001; Poland 2002, 2004; Tajikistan 2004, 2006; Kyrgyz Republic 2007; Jordan 2008. Abaixo do limiar, o FMI mostra: na Malásia 1990 e na África do Sul 2002, queda dentro da própria série, que o BIS não mostra; na Hungria 1987, crédito que passa do banco central para os bancos comerciais; em Trinidad e Tobago 2001, troca de série; na Polônia 2002 e 2004 e no Tajiquistão 2004, série nova que cai e volta sem a antiga acompanhar (2006 é a recuperação do Tajiquistão). Quirguistão 2007 e Jordânia 2008 são quebras possíveis. A busca de quebras não foi exaustiva.

Casos que pedem atenção:

- **Kuwait 1991:** 1990 está ausente, então a lista de saltos (ano contra ano anterior) não o vê: 73,7% em 1989, 26,7% em 1991. A variação entra em d2 de t=1991.
- **Chipre, t=2009:** observação com y=1 cujo d2 inclui o salto de 2008 (180,6% em 2007, 212,1% em 2008, 226,2% em 2009). A série tem nota de conversão ao euro.
- **3 observações com o ano do meio ausente** (d2 usa t e t-2, sem t-1, e não dá para ver salto nem quebra no intervalo): Colombia 1987, Kuwait 1991, South Africa 1992.

**Níveis altos:** países com crédito/PIB acima de 300% em algum ano usado pela amostra (em t ou t-2): nenhum.

**Verificação na fonte:** o WDI não traz nenhuma nota de rodapé (0) nem nota por país-série (0) para o crédito. Só há as notas especiais por país (denominação, euro, câmbio múltiplo, ano fiscal), anotadas na lista. A comparação com as séries do FMI está em `investigacao_fmi.md`.

**Verificação auxiliar com o BIS** (crédito bancário, % do PIB, 4º trimestre; só países da amostra com série e anos que entram em alguma observação: 675 pares país-ano comparáveis). Regra de listagem, escolhida aqui: variação do WDI acima de 15 p.p. e variação do BIS menor que a metade dela. Não é o teste da seção 8, nada foi corrigido, e a série do BIS é ajustada por quebras com cálculos próprios. Lista em `amostra_saltos_bis.csv`:

| país | ano | variação WDI (p.p.) | variação BIS (p.p.) |
|---|---|---|---|
| Hungary | 1987 | 29.5 | 0.3 |
| Korea | 2001 | 31.9 | -4.5 |
| Malaysia | 1990 | -26.2 | 9.5 |
| Malaysia | 1992 | 34.5 | -0.8 |
| New Zealand | 1988 | 40.7 | 0.0 |
| South Africa | 2002 | -16.7 | -4.4 |

Síria, Zimbábue, Chipre, Kuwait e Catar não têm série no BIS, então a maior parte dos saltos fica sem verificação.

**Lacunas internas** (países fora da JST com observações na amostra; `amostra_cobertura.csv`):

| variável | países | anos em lacuna |
|---|---|---|
| crédito | 10 | 50 |

**Valores idênticos e trechos lineares exatos** que alimentam observações da amostra (`amostra_suspeitos.csv`):

Nenhum.

**Informação futura na construção da fonte:**

- O fator da Síria (D30) vem de uma troca de moeda de 2026. É conversão de unidade aplicada a todos os anos, não informação sobre a economia.
- Ano fiscal: o Banco Mundial atribui o ano fiscal ao ano-calendário com a maior parte dos meses (https://datahelpdesk.worldbank.org/knowledgebase/articles/201203). Se termina antes de 30 de junho, o ano t inclui meses de t+1. Países da amostra nessa situação: nenhum. Outros 2 países da amostra usam ano fiscal que termina em 30/06 ou depois (sem meses de t+1).
- O deflator e a população são séries revisadas (pseudo tempo real).
- População com nota de interpolação em anos da amostra (só afeta o limiar de 1 milhão): Albania, Mongolia, West Bank and Gaza.
- Classificação de renda: 612 das 2808 observações têm t anterior ao ano dos dados da classificação usada (a primeira é de 1987, publicada em 1988). Selecionar países por ela usa informação posterior nesses t. A spec pede a primeira disponível; não há alternativa dentro da fonte.
- Datas de crise começam em 1970: 192 observações com t de 1969 a 1973 podem estar em pós-crise de um episódio anterior a 1970, que a base não mostra.

## Datas de crise: duas extrações

A extração A lê o texto do PDF; a B foi feita à parte, às cegas, por leitura das imagens das páginas (`amostra_crises_lv_extracao_B.csv`, que o script lê e não altera). O script compara país, ISO3, ano e marca de limítrofe e para se houver diferença. Resultado: 164 episódios em cada uma, **nenhuma diferença**. As duas leem a mesma Tabela A1, então a concordância não resolve as divergências internas do artigo, abaixo.

## Ambiguidades e divergências (não resolvidas)

1. **Ano de início:** Angola (A1: 2016; Tabela 1 e A2: 2015), Gana (A1: 2017; T1 e A2: 2015) e República do Congo (A1: 2017; T1 e A2: 2018). O caso base usa a A1, a lista completa (D35). Ver `x_datas_tabela1`.
2. **Figura 2 contra a A1:** a Figura 2 (p. 14 do PDF), que inclui limítrofes, mostra 4 crises em 2015 e 1 em 2017; a A1 tem 3 e 2. Apontada pela segunda extração/auditoria e conferida nas coordenadas vetoriais da figura. A figura não nomeia países; é compatível com Gana em 2015, como dizem a Tabela 1 e a A2.
3. **Sri Lanka:** a Tabela A2 traz 'Jun-05'; a A1 não tem episódio em 2005 (tem 1989 e 2023). Não incluído.
4. **Marca de limítrofe:** a legenda da A1 define limítrofe como '6/', mas os países aparecem com '5/' (que na legenda é o truncamento da duração). Lidos '5/' como limítrofe: 13 casos, inclusive os 3 que o texto declara (Nicarágua 2018, Vietnã 2022, Sri Lanka 2023).
5. **Armênia 1994** aparece com '4/' (na legenda, NPL em % dos empréstimos). Mantida como sistêmica. Ver `x_armenia_limitrofe`.
6. **Totais:** o artigo declara 164 episódios incluindo limítrofes; extraídos 164 (151 sistêmicos e 13 limítrofes). 'Mais de duas crises' confere (Argentina 4; Chade, R. D. Congo, Nicarágua e Ucrânia 3). O texto diz 'past 53 years' para 1970-2025.
7. **Mês/ano:** a A2 data por mês só parte dos episódios; usado só o ano. Uma crise de dezembro (Brasil, Dec-94) é tratada como do ano inteiro.
8. **Crises próximas** no mesmo país (até 5 anos): BRA 1990*/1994, CHL 1976/1981, COD 1991/1994 (* limítrofe). A segunda pode ficar sem observação pré-crise por causa do pós-crise da primeira.
9. **Países extintos ou fundidos:** nenhum episódio da A1 é de país extinto. A OGHIST tem linhas para Iugoslávia, URSS e Tchecoslováquia, que não são usadas: países sucessores usam a sua primeira classificação.
10. **Deflator e crédito:** 'deflator ausente' foi contado antes de 'acima do limite' (etapas E7 e E8). Com `c_defl_fica`, basta um dos anos presentes acima de 40% para excluir.

## BIS (registro para a Fase 4)

Crédito bancário: 48 economias e agregados; total: 48. Último período das séries: 2026Q2 a 2026Q2. O Brasil, em % do PIB, começa em 1996Q1; a série em moeda local começa em 1993Q4, como diz a seção 2 da spec depois da D36. Detalhe em `amostra_bis_cobertura.csv`. O teste de compatibilidade da seção 8 não foi rodado.
