# Fontes e códigos (Fase 1 da v2)

## Arquivos fixados

| arquivo | URL | acesso | bytes | SHA-256 |
|---|---|---|---|---|
| WDI_CSV.zip | https://databankfiles.worldbank.org/public/ddpext_download/WDI_CSV.zip | 2026-12-24 | 283702710 | f7354ba43bff804fcaf52592c6847b843501e6042cfdf7ae23f30dffd33a5ccb |
| OGHIST_2026_10_08.xlsx | https://ddh-openapi.worldbank.org/resources/DR0095334/download | 2026-12-24 | 115957 | a4024eb8052150155034559daf053aabbc16336d8290efeb5629e6eeb6515a60 |
| lv_wp2694.pdf | https://www.imf.org/-/media/files/publications/wp/2026/english/wpiea2026094-source-pdf.pdf | 2026-12-24 | 2340704 | 266074fede721a5254b60b2c2800e68c996cf11305fcb42e8ed005845b1bebb1 |
| WS_TC_csv_flat.zip | https://data.bis.org/static/bulk/WS_TC_csv_flat.zip | 2026-12-24 | 1823953 | b63b150dda1a9d84f30b398f0bbf2c2ca2bf785e987bd69fafe8d1f741526713 |
| bis_credit_documentation.pdf | https://www.bis.org/pages/statistics/credit-private-documentation.pdf | 2026-12-24 | 832864 | 41ba5b4396b75eb72c898cd9f815c8ab4cf13eeba88ec5380a3061a3c0129018 |
| JSTdatasetR6.xlsx (v1, sem novo download) | https://www.macrohistory.net/app/download/9834512569/JSTdatasetR6.xlsx?t=1763503850 | 2026-12-24 | 1408158 | c1bb91fe56ea50d4f27af5c0fc897d481e89ae38ce41eaecab62134c9354981d |

Os brutos ficam em `data/v2/raw/` (e o da JST em `data/raw/`), fora do git. O script confere o SHA-256 e para se o arquivo mudar. O `lv_wp2694.pdf` foi obtido da URL oficial com a ferramenta de leitura de páginas: o site do FMI responde 403 ao download por script; numa máquina sem o arquivo, baixe-o pelo navegador e salve em `data/v2/raw/`.

## Banco Mundial, World Development Indicators (arquivo em massa; data interna 2026-12-18)

A API v2, consultada em 2026-12-24, informava `lastupdated` 2026-12-16. Licença CC BY-4.0.

### `FD.AST.PRVT.GD.ZS`: Domestic credit to private sector by banks (% of GDP)

- Definição oficial: Domestic credit to private sector by banks refers to financial resources provided to the private sector by other depository corporations (deposit taking corporations except central banks), such as through loans, purchases of nonequity securities, and trade credits and other accounts receivable, that establish a claim for repayment. For some countries these claims include credit to public enterprises. This indicator is expressed as a percentage of Gross Domestic Product (GDP) which is the total income earned through the production of goods and services in an economic territory during an accounting period.
- Unidade no metadado: %
- Fonte primária: International Financial Statistics database, International Monetary Fund (IMF); World Development Indicators Database, World Bank (WB); National Accounts data files, Organisation for Economic Co-operation and Development (OECD)
- Metadado: https://api.worldbank.org/v2/sources/2/series/FD.AST.PRVT.GD.ZS/metadata
- Limitações declaradas: Credit to the private sector may sometimes include credit to state-owned or partially state-owned enterprises.

### `NY.GDP.DEFL.KD.ZG`: Inflation, GDP deflator (annual % growth)

- Definição oficial: Inflation as measured by the annual growth rate of the GDP implicit deflator shows the rate of price change in the economy as a whole. The GDP implicit deflator is the ratio of GDP in current local currency to GDP in constant local currency.
- Unidade no metadado: %
- Fonte primária: Country official statistics, National Statistical Offices (NSOs); National Accounts data files, Central Banks; Staff estimates, World Bank (WB)
- Metadado: https://api.worldbank.org/v2/sources/2/series/NY.GDP.DEFL.KD.ZG/metadata

### `SP.POP.TOTL`: Population, total

- Definição oficial: Total population is based on the de facto definition of population, which counts all residents regardless of legal status or citizenship. The values shown are midyear estimates.
- Unidade no metadado: Unit
- Fonte primária: World Population Prospects, United Nations (UN), uri: https://population.un.org/wpp/, publisher: UN Population Division; Statistical databases and publications from national statistical offices, National Statistical Offices (NSOs), uri: https://unstats.un.org/home/nso_sites/, publisher: National Statistical Offices; Eurostat: Demographic Statistics, Eurostat (ESTAT), uri: https://ec.europa.eu/eurostat/data/database?node_code=earn_ses_monthly, publisher: Eurostat; Population and Vital Statistics Report (various years), United Nations (UN), uri: https://unstats.un.org, publisher: UN Statistics Division
- Metadado: https://api.worldbank.org/v2/sources/2/series/SP.POP.TOTL/metadata
- Limitações declaradas: Current population estimates for developing countries that lack (i) reliable recent census data, and (ii) pre- and post-census estimates for countries with census data, are provided by the United Nations Population Division and other agencies. The cohort component method - a standard method for estimating and projecting population - requires fertility, mortality, and net migration data, often collected from sample surveys, which can be small or limited in coverage. Population estimates are from demographic modeling and so are susceptible to biases and errors from shortcomings in both the model

Uso no script: `credito` = `FD.AST.PRVT.GD.ZS` / 100 (fração do PIB); deflator em % ao ano, comparado com 40 (ou 25); população em pessoas. O deflator do PIB tem unidade no nome do indicador (annual %).

**Correção na Síria (D30):** `FD.AST.PRVT.GD.ZS` é dividido por 100 em todos os anos, no carregamento. A nota do país no `WDICountry.csv` diz que 100 libras antigas viraram 1 nova em 1/1/2026 e que as contas nacionais estão na moeda nova; o crédito continua na antiga (conferência com o FMI em `investigacao_fmi.md`). O script para se o SHA-256 do WDI ou essa nota mudarem.

## Classificação por renda (OGHIST)

- Planilha `OGHIST_2026_10_08.xlsx`, aba `Country Analytical History`. Página oficial: https://datahelpdesk.worldbank.org/knowledgebase/articles/906519
- Primeiro ano fiscal publicado: FY89, com dados do ano-calendário 1987; último: FY27 (dados de 2025).
- A nota da própria aba diz que a classificação é fixada em 1 de julho e vale até 30 de junho seguinte. Assim, a classe 'dados de 1987' foi publicada em julho de 1988.
- Codigos: L, LM, UM, H, `..` (sem classificação) e `LM*` (lido como LM). Renda média ou alta = tudo menos L.

## Laeven e Valencia (2026), IMF WP 26/94

- Arquivo de dados oficial: não encontrado. Buscas em imf.org (página da publicação, seu `bundle-manifest.json` e busca restrita ao domínio) só mostram PDF, Markdown e JSON do texto. Por isso as datas vêm da Tabela A1 (páginas 27 a 31 do PDF; impressas 25 a 29).
- Definição (p. impressa 4-5): crise bancária sistêmica exige sinais significativos de dificuldade no sistema bancário e intervenção de política significativa; o ano é o primeiro em que os dois critérios valem. Perdas severas (NPL acima de 20% ou fechamento de 20% dos ativos, ou custo fiscal acima de 5% do PIB) bastam.
- Limítrofe (nota 6, p. impressa 7): a definição não é cumprida, mas alguns indicadores chegam perto ou cruzam limites.

## BIS, séries longas de crédito (só registro para a Fase 4)

- Arquivo `WS_TC_csv_flat.zip` (dataflow `BIS:WS_TC(2.0)`); documentação atualizada em 7 de dezembro de 2026.
- Chave `FREQ.BORROWERS_CTY.TC_BORROWERS.TC_LENDERS.VALUATION.UNIT_TYPE.TC_ADJUST`: bancos `Q.<pais>.P.B.M.770.A`, total `Q.<pais>.P.A.M.770.A`. P = setor privado não financeiro; B = bancos domésticos; A = todos os setores; M = valor de mercado; 770 = % do PIB; A = ajustada por quebras.
- Atenção para a Fase 4 (documentação, p. 1): dados anuais na origem são interpolados para trimestres; o PIB anual, quando usado, é interpolado linearmente; a série ajustada por quebras reajusta níveis passados com cálculos do BIS, ou seja, usa informação posterior.
- Cobertura por país em `amostra_bis_cobertura.csv`.
