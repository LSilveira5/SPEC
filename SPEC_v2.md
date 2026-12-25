# Crises bancárias v2: emergentes e termômetro atual

Continuação de `SPEC.md` (v1), que fica congelada na tag `v1.0`. O que não estiver mudado aqui segue a v1 e as decisões D1 a D25. O laboratório da bolha de IA tem spec própria (`SPEC_LAB_IA.md`) e não compartilha alvo nem critério com esta.

## 1. Perguntas

1. **Transferência (principal).** O sinal de crédito estimado só com economias avançadas ordena bem o risco de crise bancária em países que o modelo nunca viu?
2. **Calibração.** Treinar com emergentes melhora as probabilidades?
3. **Termômetro.** O que o modelo diz hoje, inclusive para EUA e Brasil? É uma aplicação, não um teste.

**Fora do escopo:** novos algoritmos de ML, crises cambiais ou soberanas, bolsa, dados mensais.

## 2. O que a v2 não pode responder sobre o Brasil

O Brasil é a motivação, mas não serve de validação. Conferido em 2026-12-24:

- A série de crédito bancário do BIS começa no 4º trimestre de 1993 em moeda local e no 1º de 1996 em % do PIB, e Laeven e Valencia datam uma crise em 1994. Não há dois anos de histórico antes dela.
- A série do Banco Mundial começa em 1960, mas mostra crédito bancário de 133% do PIB em 1993. É quase certamente distorção de hiperinflação: estoque a preços de dezembro sobre PIB a preços médios do ano.

Pela regra da seção 4, os anos de inflação alta saem. A expectativa é que **nenhuma crise brasileira seja avaliável**. A probabilidade para o Brasil será extrapolação de outros países e deve ser apresentada assim.

## 3. Dados

| Uso | Fonte | Observação |
|---|---|---|
| Treino, avançadas | JST R6, mesmo arquivo da v1 | Crédito e datas de crise da JST |
| Crédito, emergentes | Banco Mundial, `FD.AST.PRVT.GD.ZS` | Crédito bancário ao setor privado, % do PIB; dividir por 100 |
| Inflação, emergentes | Banco Mundial, deflator do PIB `NY.GDP.DEFL.KD.ZG` | Código de memória, a confirmar |
| População e renda | Banco Mundial, população e classificação histórica por renda | Códigos e ano inicial a confirmar |
| Crises, emergentes | Laeven e Valencia (2026), IMF WP 26/94 | Cobre 1970-2025 |
| Termômetro | BIS, crédito ao setor privado não financeiro | Séries de bancos e total |

Fixar cada arquivo por hash e data de acesso. Não localizei um arquivo de dados de Laeven e Valencia. Se ele não existir, extrair as datas da tabela do artigo duas vezes, de forma independente, e comparar.

## 4. Amostra de emergentes

- Países fora dos 18 da JST, com população de pelo menos 1 milhão e renda média ou alta na **primeira** classificação disponível do Banco Mundial. Usar a classificação atual traria informação futura.
- Alvo da v1: crise começa em `t+1` ou `t+2`. Saem o ano de início e os quatro seguintes.
- Crises limítrofes ("borderline"): as observações cuja janela contém uma delas saem da amostra. Robustez: contá-las como crise.
- **Inflação alta:** sai a observação com deflator acima de 40% em `t`, `t-1` ou `t-2`. Robustez: limite de 25%.
- Sem interpolação. Saltos de crédito/PIB acima de 30 p.p. em um ano são listados e verificados na fonte, não corrigidos. Única correção: a unidade da Síria, por fator oficial (D30).
- **Problemas documentados na fonte** saem da amostra: Irã; Zimbábue com `t` até 2005; Equador com `t` de 1988 a 1995; Kuwait com `t` = 2020 e 2021; El Salvador com `t` = 1986 e 1987 (D31 a D33 e D37). Quebras de série conhecidas ficam e saem só como robustez (D34 e D39).
- Último `t` avaliável: 2023, sujeito à cobertura.

**Portão da Fase 1:** seguir somente se restarem ao menos 30 crises avaliáveis em 15 países. Com menos, parar e rever o desenho antes de rodar qualquer modelo.

## 5. Modelos

Variável única: variação em dois anos de crédito/PIB, como no "logit de crédito" da v1. A curva de juros fica fora por falta de juros longos comparáveis em emergentes, e a v1 não mostrou ganho claro com ela.

| Modelo | Treino em cada origem `T` |
|---|---|
| Ingênuo | Frequência de crises em emergentes, `t <= T-2` |
| **A. Transferido** | Somente avançadas, `t <= T-2` |
| B. Emergentes | Somente emergentes, `t <= T-2` |
| C. Conjunto | Os dois grupos, com intercepto próprio para emergentes |

Com uma só variável, A, B e C ordenam os países de um mesmo ano da mesma forma, desde que o coeficiente seja positivo. Por isso a pergunta 1 é julgada por ordenação e a pergunta 2 por Brier. Não apresentar o AUROC de B ou C como evidência adicional.

## 6. Validação

- Janela expansiva. A primeira origem é o primeiro ano em que o treino de emergentes tem ao menos 10 crises. As mesmas origens valem para todos os modelos.
- AUROC geral **e AUROC dentro do ano** (só pares de países do mesmo ano). O segundo é o que mede distinção entre países.
- Brier, PR-AUC, calibração e tabela de alertas nos cortes de 10% e 20%: alertas, acertos, crises captadas e perdidas.
- IC de 90% por bootstrap em blocos de 5 anos. Robustez: reamostragem por país.
- Recorte sem 1997-1998, o episódio asiático, retirando `t` de 1995 a 1997.

## 7. Critérios de sucesso

Fixados antes dos resultados, no caso base:

- **O sinal se transfere** se o IC de 90% do AUROC dentro do ano do modelo A ficar acima de 0,5.
- **Treinar com emergentes ajuda** se o Brier de B ou C for menor que o de A, com IC de 90% da diferença abaixo de zero. Como são duas comparações, usar IC de 95% em cada uma.
- **As probabilidades são úteis** se o melhor entre A, B e C, escolhido pela regra acima, tiver Brier menor que o do ingênuo com IC de 90% da diferença abaixo de zero.

Resultado negativo é reportado do mesmo jeito.

## 8. Termômetro

- Modelos congelados: logit de crédito da v1 para avançadas; para emergentes, o modelo A, salvo se a seção 7 indicar B ou C. Treino com todos os rótulos disponíveis.
- Dados: crédito **bancário** do BIS, no fim do último ano completo. Com `t = 2025`, a previsão é de crise começando em 2026 ou 2027.
- **Teste de compatibilidade:** nas 18 avançadas, comparar a variação em dois anos do BIS com a da JST no período comum. Se a mediana das correlações por país for menor que 0,8, publicar só a variação do crédito, sem probabilidade. Fazer o mesmo entre BIS e Banco Mundial para emergentes.
- Mostrar por país: probabilidade, frequência histórica do grupo e posição na própria história.
- Ao lado, sem probabilidade, a variação do crédito **total** do BIS, que inclui não bancos.
- Texto obrigatório: na v1, o modelo deu 4% aos EUA em 2006. **Valor baixo não significa ausência de bolha.** O modelo enxerga boom de crédito bancário doméstico, não contágio, bolsa ou crédito privado.

Registrar a previsão com data, versão dos dados e commit publicado em repositório remoto. Correções posteriores entram como nova versão; a original não é apagada.

## 9. Entregáveis e fases

1. **Dados e amostra.** Fontes, códigos, datas de crise, tabela de amostra e portão da seção 4. Nenhum modelo.
2. **Alvo e variáveis,** com testes: inflação alta, crises limítrofes e unidades (fração x percentual).
3. **Modelos e validação** nos emergentes.
4. **Termômetro,** começando pelo teste de compatibilidade.
5. **Relatório** e atualização do README.

Um commit por fase. Os critérios da seção 7 precisam estar publicados no repositório **antes** da Fase 3: na v1, tudo entrou em um commit só e o histórico não comprova a ordem.

Não alterar resultados da v1. Código novo em `src/v2/`, testes em `tests/v2/`, relatórios em `reports/v2/`.

## 10. Limitações

- Datas de crise da JST no treino e de Laeven e Valencia no teste: os critérios diferem.
- Definições de crédito diferem entre JST, Banco Mundial e BIS.
- Países com dados ruins ou ausentes tendem a ser os mais frágeis, o que enviesa a amostra.
- Dados revisados: pseudo tempo real.
- Muitas crises em emergentes nascem de choques externos ou fiscais, que esta variável não mede.
- Os limites de 40% de inflação, 1 milhão de habitantes, 30 crises e 0,8 de correlação são escolhas de desenho, não resultados da literatura.

## Referências

- Laeven e Valencia (2026). *Systemic Banking Crises Database: 1970-2025*. IMF WP 26/94. https://www.imf.org/-/media/files/publications/wp/2026/english/wpiea2026094-source-pdf.pdf
- BIS, documentação das séries longas de crédito. https://www.bis.org/pages/statistics/credit-private-documentation.pdf
- Banco Mundial, crédito bancário ao setor privado. https://data.worldbank.org/indicator/FD.AST.PRVT.GD.ZS
- Jordà, Schularick e Taylor (2017). https://www.macrohistory.net/database/
