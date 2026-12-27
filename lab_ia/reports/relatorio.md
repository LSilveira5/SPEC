# O boom de IA à luz de altas setoriais passadas

**Pela regra deste laboratório, o setor de computadores dos EUA está em alta extrema; semicondutores e software não.** Depois de altas assim, desde 1928, 25 de 54 episódios tiveram queda de 40% ou mais em dois anos. A previsão registrada para computadores é de **46%** até outubro de 2028, com intervalo de 90% de 31% a 60%.

Isso não diz que há uma bolha, nem quando seria o topo. Uma previsão só não valida nem refuta o método, e nada aqui é recomendação de investimento.

## O que foi feito

Um setor está em **alta forte** quando sobe ao menos 100% em 24 meses, em valor bruto e acima do mercado, e 50% em cinco anos, com ao menos 10 empresas. A **queda forte** é uma perda de 40% ou mais a partir de um pico nos dois anos seguintes. As definições são de Greenwood, Shleifer e You, *Bubbles for Fama*, e os dados, de Kenneth French.

| Etapa | Resultado |
|---|---|
| Replicação, 1928 a 2012 | 47 episódios, 24 com queda (51%). O artigo tem 40 e 21. **O critério de 35 a 45 episódios não foi atendido**, e cinco casos seguem sem explicação |
| Teste desde 2013 | **Inconclusivo:** 7 episódios, 1 com queda. A spec exigia 10 |
| Situação em outubro de 2026 | Só computadores atende à regra: 147% em 24 meses, 112 pontos acima do mercado |
| Previsão | **46%** (31% a 60%). Entre todos os setores e meses, uma queda igual ocorreu em 11% |

### Diagnóstico posterior: o peso de cada setor

Calculado em 27 de dezembro de 2026, depois da previsão registrada. Não altera regra, resultado nem probabilidade.

- **Computadores representa cerca de 2% do valor de mercado da base em outubro de 2026; semicondutores e eletrônicos, cerca de 23%.** A previsão cobre, portanto, uma parte pequena do mercado e deixa de fora o maior dos dois setores.
- **Semicondutores chegou perto da regra, sem atingi-la.** Em dezembro de 2024, estava 97 pontos acima do mercado em 24 meses, e o limite é 100. Foi o valor mais alto desde 2023; em dezembro de 2020, tinha chegado a 99.

O peso é o número de empresas vezes o tamanho médio, sobre o total dos 49 setores. O tamanho que a base traz para outubro corresponde ao início do mês. Ajustado pelo retorno de outubro, o peso no fim do mês seria de cerca de 2% e 21%. Os números saem de `lab_ia/src/diagnostico_peso.py`.

## Trajetórias

![Trajetórias dos episódios](fase4_trajetorias.png)

- **Antes da identificação, os dois grupos são parecidos.** O gráfico não permite saber em qual painel computadores vai terminar.
- **Depois, a mediana dos casos com queda fica perto de 100 por cerca de sete meses** e então recua até perto de 60. A dos demais sobe a 133.
- **Computadores subiu mais tarde e mais rápido que as duas medianas**, e está em 89 no quinto mês. A aceleração da alta foi testada e não melhorou a previsão.
- **A janela do gráfico não é a da previsão.** O gráfico conta a partir de maio de 2026, mês da identificação; a previsão, a partir de outubro. Uma queda medida desde junho não conta para ela.

## Quem financia o boom

Este painel é descritivo e não altera a probabilidade. As estimativas de "dívida de IA" variam conforme o que incluem.

### O investimento está alcançando o caixa

Soma de Alphabet, Amazon, Meta, Microsoft e Oracle, em US$ bilhões, dos balanços na SEC:

| 12 meses até | Investimento em imobilizado | Caixa das operações | Investimento / caixa | Dívida de longo prazo |
|---|---|---|---|---|
| Setembro de 2024 | 207 | 442 | 47% | 232 |
| Setembro de 2025 | 357 | 558 | 64% | 242 |
| Setembro de 2026 | **691** | **724** | **95%** | **551** |

Oracle usa trimestres encerrados em agosto. O investimento é o total de cada empresa, e não só o de IA. A dívida inclui a parcela corrente e exclui commercial paper e leasing. **O investimento também deixa de fora o que foi obtido por leasing**, então os dois números subestimam a expansão. As ressalvas por empresa estão em `fase4_financiamento.csv`. No conjunto, o caixa ainda cobre o investimento, mas Amazon e Oracle já investem mais do que geram de caixa.

### Quem empresta

| Pergunta | Número | Data | Definição | Fonte |
|---|---|---|---|---|
| Quanto é a dívida? | US$ 1,2 trilhão; cerca de 1,5 em meados de 2026 | Fim de 2025 | 81 empresas abertas do mundo e veículos de data centers. Exclui leasing, garantias e empresas fechadas | BIS 143 |
| Quanto passa por bancos? | Cerca de 30%, **junto com crédito privado** | Fim de 2025 | Os empréstimos não puderam ser separados entre os dois. A parcela tende a estar subestimada | BIS 143 |
| Quanto é crédito privado? | Mais de US$ 200 bilhões | Publicado em janeiro de 2026 | Empréstimos diretos a empresas de IA, big data e nuvem. **Outra definição: não some com a linha acima** | BIS 120 |
| Quem mais? | Seguradoras 18%, fundos de investimento 16%, fundos de pensão e outros dos EUA 11%, outros de fora dos EUA 8% | Fim de 2025 | Parte medida, parte estimada. As porcentagens da tabela somam 101% por arredondamento | BIS 143 |
| E o que não se sabe? | 18% sem credor identificável | Fim de 2025 | Títulos de empresas de fora dos EUA | BIS 143 |

### Fora do balanço

- **Aluguéis de data centers já contratados e não iniciados:** cerca de US$ 1,2 trilhão para as cinco maiores empresas de nuvem, mais que o dobro da dívida delas (BIS 143, documentos mais recentes). O BIS 140, citando a Moody's, dá US$ 1,2 trilhão para o **total** de aluguéis em meados de 2026, dos quais US$ 820 bilhões não iniciados. As fontes não explicam a diferença, e as datas não são as mesmas.
- **Títulos de veículos fora do balanço:** US$ 75 a 100 bilhões colocados em 2026 até a publicação, em outubro, segundo fontes de mercado (BIS 140).
- **Como funciona:** um veículo separado é dono do data center e se endivida com base no aluguel pago por uma empresa de tecnologia. O risco continua dependendo de poucas empresas.

### Se der errado

Os autores do BIS 143 simularam perdas nas seguradoras americanas com as exposições do fim de 2025. No cenário mais severo, inspirado na quebra das empresas de internet, as de vida perderiam cerca de 2,6% do capital, somando dívida e ações de empresas de IA (só com a dívida, cerca de 2%). As perdas são moderadas no conjunto, mas **relevantes para algumas seguradoras**. Os autores dizem que elas, sozinhas, não apontam ameaça sistêmica, com ressalvas: isso depende de quanta dívida ainda será emitida e da concentração em poucas empresas, e efeitos próprios de IA podem ampliar muito as perdas.

### Opinião, separada do número

O boom depende cada vez mais de dívida. Isso pode tornar uma queda mais dolorosa para credores. Mas o laboratório não testou se altas financiadas por dívida caem mais, então **o painel não justifica ajustar os 46%**.

## Limites

- **O setor já estava 17% abaixo do pico de junho quando a janela da previsão começou.** Sem novo pico, o evento exige ficar cerca de 50% abaixo de junho.
- **Os 46% valem para o primeiro mês de uma alta**, e computadores estava no sexto. Entre todos os meses em alta forte, a frequência é de 57%.
- **O método separa mal os casos.** Na validação, o erro (Brier de 0,262) foi maior que o de prever sempre 50% (0,250).
- **São poucos episódios, e vários simultâneos.** Os limites de 100% e 40% são convenções.
- **Setor não é tema.** A classificação segue código SIC e é ponderada por valor: poucas empresas grandes podem dominar, e a base não informa quais nem quanto da alta vem de IA.
- **A referência é a versão de 2017 do artigo.** A publicada em 2019 não pôde ser lida.
- Queda forte não prova que havia bolha, e ausência de queda não prova que não havia.

## Acompanhamento

A [previsão registrada](../previsoes/2026-12-26.md) não será editada. A spec prevê atualização trimestral em arquivo novo e a avaliação quando houver dados até outubro de 2028, acertando ou não.

## Os 54 episódios encerrados

| Setor | Início | Empresas | Alta em 24 meses | Acima do mercado | Maior perda em dois anos | Queda de 40% |
|---|---|---|---|---|---|---|
| Automóveis | 1928-06 | 40 | 172% | 114 p.p. | 55% | **sim** |
| Equipamento elétrico | 1928-12 | 12 | 186% | 102 p.p. | 66% | **sim** |
| Química | 1929-01 | 17 | 202% | 109 p.p. | 54% | **sim** |
| Eletricidade e gás | 1929-06 | 22 | 189% | 104 p.p. | 51% | **sim** |
| Máquinas | 1936-05 | 33 | 165% | 105 p.p. | 55% | **sim** |
| Automóveis | 1936-07 | 43 | 193% | 102 p.p. | 62% | **sim** |
| Siderurgia | 1937-02 | 57 | 241% | 130 p.p. | 63% | **sim** |
| Aeronaves | 1939-10 | 12 | 139% | 123 p.p. | 26% | não |
| Bebidas alcoólicas | 1946-07 | 11 | 248% | 187 p.p. | 52% | **sim** |
| Aeronaves | 1954-12 | 19 | 176% | 124 p.p. | 17% | não |
| Farmacêutico | 1958-11 | 17 | 132% | 104 p.p. | 14% | não |
| Aeronaves | 1965-11 | 31 | 134% | 100 p.p. | 26% | não |
| Mineração | 1966-01 | 29 | 132% | 102 p.p. | 27% | não |
| Construção | 1967-06 | 17 | 127% | 105 p.p. | 22% | não |
| Instrumentos de medição | 1967-06 | 26 | 132% | 110 p.p. | 21% | não |
| Entretenimento | 1967-08 | 26 | 125% | 104 p.p. | 37% | não |
| Restaurantes e hotéis | 1967-12 | 22 | 120% | 103 p.p. | 19% | não |
| Serviços pessoais | 1968-05 | 11 | 142% | 112 p.p. | 74% | **sim** |
| Imobiliário | 1968-06 | 24 | 138% | 105 p.p. | 54% | **sim** |
| Borracha e plástico | 1968-10 | 27 | 148% | 101 p.p. | 52% | **sim** |
| Atacado | 1968-10 | 48 | 155% | 108 p.p. | 60% | **sim** |
| Entretenimento | 1972-05 | 23 | 163% | 107 p.p. | 60% | **sim** |
| Carvão | 1975-07 | 12 | 223% | 234 p.p. | 18% | não |
| Aeronaves | 1976-12 | 35 | 185% | 109 p.p. | 22% | não |
| Saúde | 1978-04 | 36 | 113% | 101 p.p. | 25% | não |
| Software | 1978-08 | 14 | 179% | 157 p.p. | 33% | não |
| Ouro | 1980-01 | 16 | 160% | 109 p.p. | 54% | **sim** |
| Mineração | 1980-02 | 32 | 153% | 102 p.p. | 34% | não |
| Saúde | 1980-04 | 37 | 129% | 104 p.p. | 32% | não |
| Software | 1980-09 | 20 | 148% | 107 p.p. | 38% | não |
| Construção | 1980-10 | 55 | 217% | 156 p.p. | 61% | **sim** |
| Petróleo e gás | 1980-10 | 280 | 166% | 105 p.p. | 49% | **sim** |
| Produtos de metal | 1980-11 | 29 | 195% | 122 p.p. | 51% | **sim** |
| Bens recreativos | 1992-09 | 40 | 153% | 103 p.p. | 11% | não |
| Refrigerantes | 1997-07 | 10 | 198% | 129 p.p. | 36% | não |
| Software | 1999-03 | 492 | 193% | 125 p.p. | 59% | **sim** |
| Computadores | 1999-11 | 167 | 171% | 124 p.p. | 81% | **sim** |
| Semicondutores e eletrônicos | 1999-12 | 318 | 187% | 131 p.p. | 73% | **sim** |
| Construção | 2004-12 | 47 | 150% | 102 p.p. | 26% | não |
| Mineração | 2006-04 | 10 | 134% | 109 p.p. | 23% | não |
| Carvão | 2006-07 | 10 | 133% | 110 p.p. | 24% | não |
| Siderurgia | 2007-05 | 41 | 148% | 113 p.p. | 75% | **sim** |
| Mineração | 2008-05 | 16 | 129% | 115 p.p. | 65% | **sim** |
| Mineração | 2010-10 | 21 | 150% | 118 p.p. | 45% | **sim** |
| Refrigerantes | 2010-11 | 10 | 165% | 121 p.p. | 8% | não |
| Carvão | 2010-12 | 16 | 189% | 138 p.p. | 68% | **sim** |
| Máquinas | 2011-02 | 107 | 202% | 109 p.p. | 31% | não |
| Entretenimento | 2018-06 | 43 | 145% | 106 p.p. | 27% | não |
| Automóveis | 2020-08 | 48 | 151% | 126 p.p. | 39,2% | não |
| Bens recreativos | 2020-12 | 23 | 192% | 130 p.p. | 71% | **sim** |
| Siderurgia | 2022-02 | 28 | 160% | 107 p.p. | 34% | não |
| Mineração | 2022-03 | 16 | 228% | 146 p.p. | 35% | não |
| Petróleo e gás | 2022-05 | 102 | 166% | 129 p.p. | 17% | não |
| Construção | 2024-09 | 51 | 177% | 113 p.p. | 26% | não |

## Fontes e arquivos

- Greenwood, R., Shleifer, A. e You, Y. *Bubbles for Fama*, [versão de fevereiro de 2017](https://jacobslevycenter.wharton.upenn.edu/wp-content/uploads/2018/08/Bubbles-for-Fama.pdf).
- Kenneth French Data Library, versão com CRSP até outubro de 2026.
- BIS Bulletin [120](https://www.bis.org/publications/bulletin-120-financing-ai-boom-cash-flows-debt) (7 de janeiro de 2026), [140](https://www.bis.org/publications/bulletin-140-building-ai-credit-structures-and-spillovers.pdf) (27 de outubro de 2026) e [143](https://www.bis.org/publications/bulletin-143-who-funding-ai-build-out-and-who-bears-risk) (16 de dezembro de 2026). As opiniões são dos autores, não do BIS.
- SEC, balanços em XBRL. Cada número tem o documento de origem em `fase4_financiamento.csv`.

Relatórios por fase: [1](fase1_replicacao.md), [2](fase2_fora_da_amostra.md) e [3](fase3_situacao_e_previsao.md). Regras: D46 a D69 em `DECISIONS.md`. Para refazer: `fase4_grafico.py` e `financiamento.py`, em `lab_ia/src/`.
