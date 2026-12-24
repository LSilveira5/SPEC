# Conferencia dos codigos na documentacao da JST R6

Fonte: https://www.macrohistory.net/database/ (arquivos servidos pelo host para o qual o site redireciona, sfff5b3ac9317c4be.jimcontent.com).
Licenca CC BY-NC-SA 4.0. Citar Jorda, Schularick e Taylor (2017); para precos de ativos, tambem Jorda et al. (2019).

| arquivo | url | acesso | bytes | sha256 |
|---|---|---|---|---|
| JSTdatasetR6.xlsx | https://www.macrohistory.net/app/download/9834512569/JSTdatasetR6.xlsx?t=1763503850 | 2026-12-24 | 1408158 | c1bb91fe56ea50d4f27af5c0fc897d481e89ae38ce41eaecab62134c9354981d |
| JST_documentationR6.pdf | https://www.macrohistory.net/app/download/9834516169/JST_documentationR6.pdf?t=1676279836 | 2026-12-24 | 2181397 | 36b428724246409f52b760d7803bc05a1281677abc7a67d28567a21c1c44e1f2 |
| JSTcrisis_chronology.pdf | https://www.macrohistory.net/app/download/9844625569/JSTcrisis_chronology.pdf?t=1616702593 | 2026-12-24 | 279853 | 2b1a36a933883f253acef98ee3cf83f5eb9e51eb98e2becab084702bbf7a8468 |

Gerado por `src/load.py`. Paginas sao as do PDF `JST_documentationR6.pdf` (Release 6, julho de 2022).
Definicoes transcritas da lista de variaveis (pagina 6).

| codigo | definicao (documentacao) | unidade | pagina |
|---|---|---|---|
| iso | ISO 3-letter code | codigo de 3 letras | 6 |
| year | Year | ano | 6 |
| crisisJST | Systemic financial crises (0-1 dummy); included since R5 | 0/1 | 6 |
| tloans | Total loans to non-financial private sector (nominal, local currency) | moeda local, nominal (escala por pais) | 6 |
| gdp | GDP (nominal, local currency) | moeda local, nominal (escala por pais) | 6 |
| stir | Short-term interest rate (nominal, percent per year) | % ao ano | 6 |
| ltrate | Long-term interest rate (nominal, percent per year) | % ao ano | 6 |
| hpnom | House prices (nominal index, 1990=100) | indice, 1990=100 | 6 |
| cpi | Consumer prices (index, 1990=100) | indice, 1990=100 | 6 |
| ca | Current account (nominal, local currency) | moeda local, nominal (escala por pais) | 6 |

## Unidade e paginas das fontes por pais

| iso | pag_secao | unidade_da_secao | pag_tloans | pag_gdp | pag_stir | pag_ltrate | pag_hpnom | pag_cpi | pag_ca |
|---|---|---|---|---|---|---|---|---|---|
| AUS | 21 | millions AUD | 26 | 21 | 23 | 23 | 26 | 22 | 24 |
| BEL | 31 | millions BEF | 38 | 32 | 34 | 34 | 37 | 33 | 35 |
| CAN | 42 | billions CAD | 48 | 42 | 44 | 44 | 47 | 43 | 45 |
| DNK | 53 | billions DKK | 58 | 53 | 55 | 55 | 57 | 54 | 55 |
| FIN | 62 | millions FIM (New Markka) | 67 | 62 | 64 | 64 | 67 | 63 | 65 |
| FRA | 71 | billions FRF (new francs) | 77 | 71 | 73 | 73 | 76 | 72 | 74 |
| DEU | 84 | billions DM | 92 | 85 | 87 | 88 | 91 | 86 | 88 |
| IRL | 97 | millions IEP | 102 | 98 | 99 | 100 | 102 | 99 | 100 |
| ITA | 104 | billions ITL | 109 | 104 | 106 | 106 | 109 | 105 | 107 |
| JPN | 113 | trillions JPY | 119 | 113 | 115 | 115 | 116 | 114 | 116 |
| NLD | 124 | millions NLG | 131 | 125 | 127 | 127 | 130 | 126 | 128 |
| NOR | 134 | millions NOK | 140 | 135 | 136 | 136 | 139 | 135 | 136 |
| PRT | 143 | millions PTE | 150 | 144 | 146 | 146 | 149 | 145 | 147 |
| ESP | 154 | millions ESP | 160 | 155 | 156 | 156 | 159 | 155 | 157 |
| SWE | 164 | millions SEK | 169 | 164 | 166 | 166 | 168 | 165 | 166 |
| CHE | 172 | millions CHF | 178 | 173 | 174 | 175 | 178 | 174 | 175 |
| GBR | 182 | billions GBP | 186 | 182 | 184 | 184 | 186 | 183 | 184 |
| USA | 192 | billions USD | 197 | 192 | 194 | 194 | 196 | 193 | 194 |

## Definicao de crisisJST

- A documentacao R6 so diz 'Systemic financial crises (0-1 dummy)' (p. 6); nao diz se e inicio ou duracao.
- A cronologia oficial (`JSTcrisis_chronology.pdf`, datada de 25/02/2021, p. 4) define: vale 1 no primeiro ano da crise sistemica e 0 caso contrario. E o ano de inicio.
- Na base: 88 anos com 1; pares de anos consecutivos iguais a 1: 0.
- Cronologia x base: 88 episodios na narrativa; so na cronologia: nenhum; so na base: nenhum.
- crisisJST ausente:

| iso | min | max | count |
|---|---|---|---|
| IRL | 1870 | 1919 | 50 |
