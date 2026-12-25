# Termômetro de crédito com dados até 2025 (Fase 4 da v2)

Calculado em 2026-12-25. Dados do BIS até o 4º trimestre de 2025. A pergunta é se uma crise bancária começa em 2026 ou 2027. Isto é uma **aplicação** dos modelos a dados novos, não um teste deles: ainda não se sabe o que vai acontecer.

## 1. Teste de compatibilidade

Os modelos foram treinados com dados da JST e do Banco Mundial, e o termômetro usa dados do BIS. Antes de calcular qualquer probabilidade, comparei as variações em dois anos das fontes, país por país. O grupo só recebe probabilidade se a mediana das correlações for de pelo menos 0,8. Na Itália, 1989 fica de fora, porque o valor da JST é interpolado (D12).

| Grupo | BIS comparado com | Países na mediana | Mediana | Resultado | Só nas observações da amostra (países) |
|---|---|---|---|---|---|
| Avançadas | JST | 18 | 0,876 | passou | 0,893 (18) |
| Emergentes | Banco Mundial | 21 | 0,897 | passou | 0,920 (20) |

A última coluna é informativa e não decide nada.

- Avançadas: 6 de 18 países têm correlação própria abaixo de 0,8: Bélgica (0,360), Suíça (0,528), Canadá (0,591), Japão (0,717), Reino Unido (0,790), Noruega (0,795).
- Emergentes: 7 de 21 países têm correlação própria abaixo de 0,8: Coreia do Sul (0,291), Nova Zelândia (0,496), Malásia (0,713), Hungria (0,715), Polônia (0,735), México (0,744), África do Sul (0,790).

O portão é por grupo, então esses países mantêm a probabilidade, mas neles a ligação entre o BIS e a fonte do treino é mais fraca. Na Nova Zelândia, as maiores diferenças vêm de um salto da série do Banco Mundial (1988 e 1989) que o BIS não mostra. Na Coreia do Sul, vêm de um salto do Banco Mundial em 2001 e, em 2000, de uma queda que só o BIS mostra. A mediana aceita até metade do grupo com ligação fraca. A correlação mede se as séries andam juntas, não se têm o mesmo tamanho. Tabela completa em `fase4_compatibilidade.csv`.

## 2. Como ler

**Na v1, o modelo deu 4% aos EUA em 2006, e a crise americana começou em 2007. Valor baixo não significa ausência de bolha.** O modelo enxerga boom de crédito bancário doméstico, não contágio, bolsa ou crédito privado (fora dos bancos).

- Os 4% são do modelo principal da v1. O modelo só com crédito, que é o usado aqui, dava 6,4% aos EUA em 2006, um pouco abaixo da frequência histórica da época (6,7%).
- **As probabilidades não superaram a frequência histórica.** Na Fase 3, o critério 3 não foi atendido: nos emergentes, o erro do modelo C não foi comprovadamente menor que o de repetir a frequência histórica. Nas avançadas, na v1, a diferença do modelo de crédito para o ingênuo também foi inconclusiva. A frequência do grupo é a referência, não um detalhe.
- **O nível tende a ser alto demais.** Nos emergentes, fora da amostra, o modelo A previa em média 8,0% e o C 4,3%, contra 2,8% observados. O C, usado aqui, exagera menos que o A, mas também exagera. Nas avançadas, na v1, o modelo de crédito previa 8,4% contra 6,4% observados.
- As probabilidades não trazem margem de erro. Diferenças pequenas entre países não significam nada, e a tabela está em ordem alfabética de propósito: ela não classifica países por perigo.
- Probabilidades de grupos diferentes não são comparáveis: vêm de modelos e de definições de crise diferentes.
- Isto não é recomendação de investimento.

## 3. Estados Unidos e Brasil

- **Estados Unidos:** entre o fim de 2023 e o fim de 2025, o crédito bancário variou -3,5 p.p. do PIB, e o total, -5,4 p.p. Em 12% dos 77 anos da série do país, a variação bancária foi menor ou igual a essa. O modelo A dá **4,1%** para o início de uma crise em 2026 ou 2027; a frequência histórica do grupo é 7,5%. Ficar abaixo da frequência histórica não é um sinal próprio dos EUA: com variação zero, o modelo A já dá 5,6%, e ele só passa de 7,5% com alta acima de 3,4 p.p. Das 18 avançadas, 16 estão abaixo. O número não diz nada sobre bolsa, crédito fora dos bancos ou contágio. Em 2006 o modelo também dava um valor baixo, e a crise veio.
- **Brasil:** entre o fim de 2023 e o fim de 2025, o crédito bancário variou +4,0 p.p. do PIB, e o total, +7,5 p.p. Em 61% dos 28 anos da série do país, a variação bancária foi menor ou igual a essa. O modelo C dá **3,0%** para o início de uma crise em 2026 ou 2027; a frequência histórica do grupo é 3,0%. É uma **extrapolação de outros países**: o Brasil não tem nenhuma crise avaliável na amostra (as 25 observações de avaliação são todas sem crise), então não há como conferir se o modelo funciona para ele. O valor é praticamente a frequência do grupo.

## 4. Tabela por país

Variações em pontos percentuais do PIB. "Posição" é a parte dos anos da série do país com variação bancária menor ou igual à atual, com o número de anos entre parênteses. O crédito total aparece só ao lado e não entra em modelo algum.

### Avançadas (modelo A)

| País | Crédito bancário | Crédito total | Probabilidade | Frequência do grupo | Posição | Observação |
|---|---|---|---|---|---|---|
| Alemanha | -3,1 | -3,6 | 4,2% | 7,5% | 19% (64) |  |
| Austrália | +6,8 | +7,7 | 10,0% | 7,5% | 75% (64) |  |
| Bélgica | -1,6 | -7,4 | 4,8% | 7,5% | 37% (54) |  |
| Canadá | -2,0 | -1,3 | 4,6% | 7,5% | 7% (69) |  |
| Dinamarca | -8,9 | -3,3 | 2,5% | 7,5% | 10% (58) |  |
| Espanha | -5,8 | -10,9 | 3,3% | 7,5% | 30% (54) |  |
| Estados Unidos | -3,5 | -5,4 | 4,1% | 7,5% | 12% (77) |  |
| Finlândia | -2,1 | -4,4 | 4,6% | 7,5% | 18% (50) |  |
| França | -5,7 | +1,2 | 3,3% | 7,5% | 5% (55) |  |
| Irlanda | -1,6 | -35,5 | 4,8% | 7,5% | 45% (53) |  |
| Itália | -3,1 | -3,6 | 4,2% | 7,5% | 36% (50) |  |
| Japão | -1,3 | -1,1 | 4,9% | 7,5% | 34% (61) |  |
| Noruega | +4,0 | +5,1 | 7,9% | 7,5% | 66% (64) |  |
| Países Baixos | -2,2 | -21,3 | 4,6% | 7,5% | 21% (63) |  |
| Portugal | -2,8 | -7,6 | 4,3% | 7,5% | 33% (64) |  |
| Reino Unido | -2,5 | -9,3 | 4,4% | 7,5% | 20% (61) |  |
| Suécia | -6,2 | -10,8 | 3,2% | 7,5% | 11% (63) |  |
| Suíça | -0,4 | -4,8 | 5,4% | 7,5% | 27% (64) |  |

### Emergentes da v2 (modelo C)

| País | Crédito bancário | Crédito total | Probabilidade | Frequência do grupo | Posição | Observação |
|---|---|---|---|---|---|---|
| África do Sul | +0,1 | -0,6 | 2,3% | 3,0% | 53% (59) |  |
| Arábia Saudita | +11,6 | +12,5 | 5,3% | 3,0% | 87% (31) |  |
| Argentina | +3,8 | -5,9 | sem probabilidade | 3,0% | 92% (40) | deflator acima de 40% em 2023; deflator acima de 40% em 2024 |
| Áustria | -4,5 | -9,5 | 1,6% | 3,0% | 8% (64) |  |
| Brasil | +4,0 | +7,5 | 3,0% | 3,0% | 61% (28) |  |
| Chile | -9,5 | -11,1 | 1,1% | 3,0% | 5% (41) |  |
| Colômbia | -2,3 | -3,0 | 1,9% | 3,0% | 23% (30) |  |
| Coreia do Sul | -4,1 | -8,0 | 1,7% | 3,0% | 23% (62) |  |
| Grécia | -0,4 | +4,4 | 2,2% | 3,0% | 50% (54) |  |
| Hong Kong | -26,5 | -34,7 | 0,3% | 3,0% | 4% (46) |  |
| Hungria | +0,1 | -2,1 | 2,3% | 3,0% | 46% (54) |  |
| Israel | +1,6 | +3,2 | 2,6% | 3,0% | 53% (34) |  |
| Malásia | -0,1 | -0,1 | 2,3% | 3,0% | 28% (60) |  |
| México | +1,7 | +1,6 | 2,6% | 3,0% | 75% (44) |  |
| Nova Zelândia | +0,1 | +2,1 | 2,3% | 3,0% | 30% (64) |  |
| Polônia | -1,5 | -2,8 | 2,0% | 3,0% | 31% (32) |  |
| Rússia | +1,9 | +5,2 | 2,6% | 3,0% | 38% (29) |  |
| Singapura | -3,1 | -1,4 | 1,8% | 3,0% | 35% (54) |  |
| Tailândia | -7,1 | -11,5 | 1,4% | 3,0% | 13% (54) |  |
| Tchéquia | +0,6 | +1,9 | 2,4% | 3,0% | 52% (31) |  |
| Turquia | -5,6 | -7,6 | sem probabilidade | 3,0% | 16% (38) | deflator acima de 40% em 2023; deflator acima de 40% em 2024 |

### No BIS, mas fora da população da v2 (só variação)

| País | Crédito bancário | Crédito total | Probabilidade | Frequência do grupo | Posição | Observação |
|---|---|---|---|---|---|---|
| China | +8,5 | +7,7 | sem probabilidade |  | 54% (39) | fora da população da v2 |
| Índia | +5,2 | +8,5 | sem probabilidade |  | 93% (73) | fora da população da v2 |
| Indonésia | +1,1 | +1,7 | sem probabilidade |  | 56% (48) | fora da população da v2 |
| Luxemburgo | -12,3 | +0,9 | sem probabilidade |  | 10% (21) | fora da população da v2 |

Países com variação fora do intervalo visto no treino: 0.

![Variação do crédito por país](fase4_termometro.png)

## 5. Modelos usados

| Modelo | Aplicado a | Observações de treino | Anos | Intercepto | Adicional dos emergentes | Inclinação | Convergiu, sem separação |
|---|---|---|---|---|---|---|---|
| A | avançadas | 1694 (127 com y=1) | 1872 a 2018 | -2,834 |  | 9,372 | sim |
| C | emergentes | 4502 (212 com y=1) | 1872 a 2023 | -2,747 | -1,011 | 7,461 | sim |

Os dois são logits sem penalização, só com a variação do crédito bancário em dois anos (em fração do PIB). O C junta avançadas e emergentes, com a mesma inclinação e intercepto próprio. Desenho completo na D45 e na Q24 de `DECISIONS.md`.

## 6. Limites

- **Fontes diferentes:** o treino usa JST e Banco Mundial, e a previsão usa BIS. As definições de crédito, de bancos e de PIB não são iguais, e passar no teste de correlação não elimina diferença de escala.
- **Informação posterior na série do BIS:** a série ajustada por quebras reajusta níveis passados com cálculos feitos depois. Isso afeta o teste de compatibilidade e a posição na própria história. Os dados recentes também podem ser revisados.
- **Arredondamento:** o BIS publica % do PIB com uma casa decimal, então cada variação pode errar em até 0,1 p.p.
- **O PIB também mexe na conta:** crédito/PIB cai quando o PIB nominal cresce mais rápido que o crédito, mesmo com crédito em alta.
- **Crises recentes:** a JST vai até 2020. Para 2021 a 2025, usei Laeven e Valencia, com outra definição de crise. Nenhum país do BIS ficou sem probabilidade por esse motivo.
- **Definições de crise diferentes nos dois grupos:** JST nas avançadas, Laeven e Valencia nos emergentes.

## 7. Registro

A previsão está em `termometro_t2025.csv`, e as versões dos dados, em `termometro_t2025_meta.json`. O programa se recusa a gravar por cima com valores diferentes. Correção futura entra como nova versão, e a original fica. A previsão só conta como registrada quando o commit indicado nos metadados estiver publicado no repositório remoto.

Source: BIS total credit statistics. Outras fontes: Jordà-Schularick-Taylor Macrohistory Database (R6), Banco Mundial (WDI), Laeven e Valencia (2026).
