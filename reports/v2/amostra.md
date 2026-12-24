# Amostra de emergentes (Fase 1 da v2)

Gerado por `python src/v2/load.py`. Nenhum modelo, correlação ou comparação entre variável e crise.

## Portão da seção 4

Exigido: ao menos 30 crises avaliáveis e ao menos 15 países com crise avaliável.

**Caso base: 48 crises avaliáveis (sim) em 41 países (sim). Portão: SIM.** Amostra: 2875 observações, 88 com y=1, 93 países.

Contando só o período que seria de avaliação pela seção 6 (T = 1988): 36 crises em 34 países. A spec não diz qual contagem vale para o portão; a seção 4 fala em crises que restam na amostra.

Pela contagem da seção 4, 11 dos 11 cenários passam (mínimo: 39 crises e 33 países). **Mas, contando só o período da seção 6, `b_renda_fy89` fica com 27 crises em 26 países, abaixo de 30.**

**Definição de crise avaliável:** basta uma observação pré-crise (t = início-1 ou início-2) que sobreviva a todos os filtros. Exigir as duas daria 40 crises.

### Combinações das opções a-d (24 = 3 x 2 x 2 x 2)

| contagem | crises (mín-máx) | países (mín-máx) | uma combinação do mínimo | combinações no mínimo | com menos de 30 crises |
|---|---|---|---|---|---|
| seção 4 | 37-50 | 31-43 | a=primeiro, b=fy89, c=sai, d=dispara | 4 | 0 |
| seção 6 (t>=T) | 25-38 | 24-36 | a=primeiro, b=fy89, c=sai, d=dispara | 4 | 12 |
| sem t 1995-1997 | 31-44 | 29-41 | a=primeiro, b=fy89, c=sai, d=dispara | 4 | 0 |

Todas as combinações, com obs., y=1 e países, em `amostra_combinacoes.csv`.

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

Em E0 a E3 o alvo só existe onde a janela é observável; 'crises' conta as sistêmicas com alguma observação pré-crise ainda presente. Todos os cenários em `amostra_filtros.csv`; por país em `amostra_por_pais.csv`.

## Pontos em aberto e robustezes

**As opções a-d do caso base são PROVISÓRIAS, pendentes de decisão do Luciano:** (a) população em t; (b) primeira classificação de cada país; (c) deflator ausente exclui; (d) limítrofe dispara a exclusão do ano de início e dos quatro seguintes.

(c) e (d) vão além da letra da spec, que só manda sair a observação com deflator acima de 40% e a observação cuja janela contém crise limítrofe. A leitura literal das duas juntas dá **2935/90/48/41** (obs./y=1/crises/países com crise).

Cada linha abaixo muda uma coisa.

| cenário | descrição | obs | y=1 | crises aval. | países c/ crise | países | portão |
|---|---|---|---|---|---|---|---|
| base | caso base: opções (*) | 2875 | 88 | 48 | 41 | 93 | sim |
| a_pop_primeiro | população no primeiro ano disponível (1960) | 2417 | 82 | 45 | 38 | 77 | sim |
| a_pop_ultimo | população no último ano disponível (2025) | 3009 | 90 | 49 | 42 | 93 | sim |
| b_renda_fy89 | só a primeira classificação publicada (FY89, dados de 1987) | 2348 | 72 | 39 | 33 | 63 | sim |
| c_defl_fica | deflator ausente em algum dos 3 anos: observação fica | 2905 | 88 | 48 | 41 | 93 | sim |
| d_lim_sem_gatilho | limítrofe não dispara a exclusão do início e 4 anos | 2905 | 90 | 48 | 41 | 93 | sim |
| r_lim_como_crise | limítrofe contada como crise | 2885 | 98 | 54 | 43 | 93 | sim |
| r_inflacao_25 | limite de inflação de 25% | 2623 | 79 | 44 | 39 | 92 | sim |
| x_datas_tabela1 | anos da Tabela 1/A2: Angola 2015, Gana 2015, Rep. do Congo 2018 | 2875 | 88 | 48 | 41 | 93 | sim |
| x_armenia_limitrofe | Armênia 1994 ('4/') tratada como limítrofe | 2875 | 88 | 48 | 41 | 93 | sim |
| x_sem_alta_renda | exclui também alta renda na primeira classificação | 2527 | 86 | 47 | 40 | 83 | sim |

## Contagem pela seção 6 (só datas)

T = primeiro ano em que o treino de emergentes (t <= T-2) contém ao menos 10 crises avaliáveis.

| cenário | crises aval. (seção 4) | T | crises no 1º treino | crises na avaliação (t>=T) | países na avaliação | obs t>=T |
|---|---|---|---|---|---|---|
| base | 48 | 1988 | 12 | 36 | 34 | 2217 |
| a_pop_primeiro | 45 | 1988 | 12 | 33 | 31 | 1809 |
| a_pop_ultimo | 49 | 1988 | 12 | 37 | 35 | 2265 |
| b_renda_fy89 | 39 | 1988 | 12 | 27 | 26 | 1690 |
| c_defl_fica | 48 | 1988 | 12 | 36 | 34 | 2232 |
| d_lim_sem_gatilho | 48 | 1988 | 12 | 36 | 34 | 2247 |
| r_lim_como_crise | 54 | 1988 | 12 | 42 | 36 | 2227 |
| r_inflacao_25 | 44 | 1988 | 10 | 34 | 32 | 2062 |
| x_datas_tabela1 | 48 | 1988 | 12 | 36 | 34 | 2217 |
| x_armenia_limitrofe | 48 | 1988 | 12 | 36 | 34 | 2217 |
| x_sem_alta_renda | 47 | 1988 | 12 | 35 | 33 | 1942 |

## Recorte sem t de 1995 a 1997

| cenário | obs | y=1 | crises | países c/ crise | países |
|---|---|---|---|---|---|
| base | 2764 | 76 | 42 | 39 | 93 |
| a_pop_primeiro | 2331 | 70 | 39 | 36 | 77 |
| a_pop_ultimo | 2892 | 78 | 43 | 40 | 93 |
| b_renda_fy89 | 2241 | 60 | 33 | 31 | 63 |
| c_defl_fica | 2794 | 76 | 42 | 39 | 93 |
| d_lim_sem_gatilho | 2789 | 78 | 42 | 39 | 93 |
| r_lim_como_crise | 2773 | 85 | 47 | 40 | 93 |
| r_inflacao_25 | 2524 | 67 | 38 | 36 | 92 |
| x_datas_tabela1 | 2764 | 76 | 42 | 39 | 93 |
| x_armenia_limitrofe | 2764 | 76 | 42 | 39 | 93 |
| x_sem_alta_renda | 2437 | 74 | 41 | 38 | 83 |

## Crises perdidas (caso base)

151 crises sistêmicas = 48 avaliáveis + 103 perdidas. Uma por linha, com o motivo, em `amostra_crises_perdidas.csv`. Primeiro filtro que eliminou a última observação pré-crise:

| etapa | filtro | crises |
|---|---|---|
| E1 | fora dos 18 países da JST | 15 |
| E2 | população de ao menos 1 milhão | 9 |
| E3 | renda média ou alta (primeira classificação) | 42 |
| E5 | sem ano de início e quatro seguintes | 2 |
| E7 | deflator presente em t, t-1, t-2 | 6 |
| E8 | deflator até o limite em t, t-1, t-2 | 25 |
| E9 | crédito/PIB em t e em t-2 | 4 |

Das 48 avaliáveis, 8 têm só uma observação pré-crise.

## Composição da amostra

**Alta renda na primeira classificação:** 10 economias, que somam 348 das 2875 observações: Austria; Bahrain; Hong Kong SAR, China; Israel; Kuwait; New Zealand; Qatar; Saudi Arabia; Singapore; United Arab Emirates.

**Já de alta renda em t:** das 2251 observações com t >= 1987, 516 são de países classificados como alta renda no próprio ano t (dados do ano-calendário t na OGHIST). São 'emergentes' só pela classificação inicial.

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

## Síria e Irã: decisões pendentes

| amostra | obs | y=1 | crises aval. | países c/ crise | países | T | crises na avaliação |
|---|---|---|---|---|---|---|---|
| caso base | 2875 | 88 | 48 | 41 | 93 | 1988 | 36 |
| sem Síria | 2832 | 88 | 48 | 41 | 92 | 1988 | 36 |
| sem Irã | 2835 | 88 | 48 | 41 | 92 | 1988 | 36 |
| sem Síria e Irã | 2792 | 88 | 48 | 41 | 91 | 1988 | 36 |

**Síria.** O desvio-padrão de d2 na amostra é 0,246 com a Síria (2875 obs.) e 0,082 sem ela (2832 obs.). Uma única série, com aparência de erro de escala, domina a dispersão da variável única da spec. **O tratamento precisa ser decidido antes de qualquer modelo.** Ela continua no caso base porque a spec não prevê esse filtro.

**Irã.** O ano fiscal termina em 20 de março, então o valor do ano t inclui meses de t+1 (40 obs.). Isso **conflita com a regra inviolável 1** (nenhuma informação posterior a t em variável). Há precedente na v1: a D12 excluiu as observações cuja variável própria usa dado posterior a t por construção da fonte. Continua no caso base até decisão do Luciano.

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

**Saltos de crédito/PIB acima de 30 p.p. em um ano:** 92 no painel inteiro (86 fora da JST); 48 deles, em 8 países, alimentam a variável d2 da amostra (93 usos; um salto entra em t=ano e t=ano+1). Por país: SYR 37, ZWE 3, CYP 2, KWT 2, KOR 1, MYS 1, NZL 1, QAT 1. Lista em `amostra_saltos.csv`. Nenhum foi corrigido.

Casos que pedem atenção:

- **Kuwait 2020:** de 92,0% para 6,0% em um ano. Uma queda desse tamanho não é plausível como variação de crédito; entra em d2 de t=2020 e t=2021.
- **Kuwait 1991:** 1990 está ausente, então a lista de saltos (ano contra ano anterior) não o vê: 73,7% em 1989, 26,7% em 1991. A variação entra em d2 de t=1991.
- **Chipre, t=2009:** observação com y=1 cujo d2 inclui o salto de 2008 (180,6% em 2007, 212,1% em 2008, 226,2% em 2009). A série tem nota de conversão ao euro.
- **4 observações com o ano do meio ausente** (d2 usa t e t-2, sem t-1, e não dá para ver salto nem quebra no intervalo): Colombia 1987, Iran, Islamic Republic of 1979, Kuwait 1991, South Africa 1992.

**Níveis implausíveis:** países com crédito/PIB acima de 300% em algum ano usado pela amostra (em t ou t-2): Syrian Arab Republic (máximo 2194%, 43 obs.). A Síria passa de 1.000% do PIB em vários anos, o que aponta para erro de escala na fonte. Não tem crise na Tabela A1, então só afeta observações com y=0.

**Verificação na fonte:** o WDI não traz nenhuma nota de rodapé (0) nem nota por país-série (0) para o crédito. Só há as notas especiais por país (denominação, euro, câmbio múltiplo, ano fiscal), anotadas na lista. Os saltos não puderam ser confirmados na fonte primária: a série IFS do FMI não foi consultada.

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
| crédito | 11 | 51 |

**Valores idênticos e trechos lineares exatos** que alimentam observações da amostra (`amostra_suspeitos.csv`):

Nenhum.

**Informação futura na construção da fonte:**

- Ano fiscal: o Banco Mundial atribui o ano fiscal ao ano-calendário com a maior parte dos meses (https://datahelpdesk.worldbank.org/knowledgebase/articles/201203). Se termina antes de 30 de junho, o ano t inclui meses de t+1. Países da amostra nessa situação: Iran, Islamic Republic of (fim em 20 de março, 40 obs.). Outros 2 países da amostra usam ano fiscal que termina em 30/06 ou depois (sem meses de t+1).
- O deflator e a população são séries revisadas (pseudo tempo real).
- População com nota de interpolação em anos da amostra (só afeta o limiar de 1 milhão): Albania, Mongolia, West Bank and Gaza.
- Classificação de renda: 627 das 2875 observações têm t anterior ao ano dos dados da classificação usada (a primeira é de 1987, publicada em 1988). Selecionar países por ela usa informação posterior nesses t. A spec pede a primeira disponível; não há alternativa dentro da fonte.
- Datas de crise começam em 1970: 197 observações com t de 1969 a 1973 podem estar em pós-crise de um episódio anterior a 1970, que a base não mostra.

## Datas de crise: duas extrações

A extração A lê o texto do PDF; a B foi feita à parte, às cegas, por leitura das imagens das páginas (`amostra_crises_lv_extracao_B.csv`, que o script lê e não altera). O script compara país, ISO3, ano e marca de limítrofe e para se houver diferença. Resultado: 164 episódios em cada uma, **nenhuma diferença**. As duas leem a mesma Tabela A1, então a concordância não resolve as divergências internas do artigo, abaixo.

## Ambiguidades e divergências (não resolvidas)

1. **Ano de início:** Angola (A1: 2016; Tabela 1 e A2: 2015), Gana (A1: 2017; T1 e A2: 2015) e República do Congo (A1: 2017; T1 e A2: 2018). O caso base usa a A1, a lista completa. Ver `x_datas_tabela1`.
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

Crédito bancário: 48 economias e agregados; total: 48. Último período das séries: 2026Q2 a 2026Q2. O Brasil, em % do PIB, começa em 1996Q1; a série em moeda local começa em 1993Q4 (a spec, seção 2, cita 1993). Detalhe em `amostra_bis_cobertura.csv`. O teste de compatibilidade da seção 8 não foi rodado.
