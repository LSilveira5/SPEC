# Relatório final da v2: emergentes e termômetro

A v1 mediu, em 18 economias avançadas, se o crescimento do crédito ajuda a prever crises bancárias. A v2 pergunta se isso vale em países que o modelo nunca viu e o que ele diz com dados de 2025. Desenho em [SPEC_v2.md](../../SPEC_v2.md); decisões e pareceres em [DECISIONS.md](../../DECISIONS.md).

## 1. Respostas

| Pergunta | Resposta | Evidência (caso base) |
|---|---|---|
| O sinal de crédito das avançadas ordena o risco nos emergentes? | **Sim, pelo critério fixado antes**, com ressalvas | AUROC dentro do ano do modelo A: 0,722, IC de 90% [0,682; 0,785]. Exigido: IC acima de 0,5 |
| Treinar com emergentes melhora as probabilidades? | **Sim, em relação ao modelo só com avançadas** | Diferença de Brier C − A: -0,00489, IC de 95% [-0,00645; -0,00226] |
| As probabilidades são melhores que a frequência histórica? | **Não comprovado** | Diferença de Brier C − ingênuo: -0,00024, IC de 90% [-0,00146; +0,00048] |
| O que o modelo diz com dados de 2025? | EUA 4,1% e Brasil 3,0% de chance de uma crise começar em 2026 ou 2027 | Aplicação, não teste. Frequência histórica dos grupos: 7,5% e 3,0% |

Em resumo: a variação do crédito ajuda a dizer **quais países têm mais risco que outros** no mesmo ano. Não ficou comprovado que ajude a dizer **quanto risco** cada um tem.

## 2. Dados e desenho

- **Alvo:** uma crise bancária começa em `t+1` ou `t+2`. Datas da JST nas avançadas e de Laeven e Valencia (2026) nos emergentes.
- **Variável única:** variação do crédito bancário/PIB em dois anos.
- **Emergentes:** países fora dos 18 da JST, com ao menos 1 milhão de habitantes e renda média ou alta na primeira classificação do Banco Mundial. São "emergentes" por essa regra: 10 economias já eram de alta renda, como Singapura e Nova Zelândia. China, Índia e Indonésia ficam fora, porque a primeira classificação delas era de baixa renda.
- **Amostra:** 2.808 observações de 92 países, com 47 crises avaliáveis em 40 países. O mínimo para seguir era de 30 crises em 15 países.
- **Validação:** janela expansiva. Para prever a partir de `T`, o treino usa só `t <= T-2`. A avaliação vai de 1988 a 2023: 2.168 observações, 61 com crise à frente, 35 crises.
- **Exclusões:** inflação acima de 40% em `t`, `t-1` ou `t-2`; crises limítrofes; anos logo após uma crise; e problemas documentados na fonte. Detalhes em [amostra.md](amostra.md).

| Modelo | Treino |
|---|---|
| Ingênuo | Repete a frequência histórica de crises nos emergentes |
| A. Transferido | Só avançadas |
| B. Emergentes | Só emergentes |
| C. Conjunto | Os dois grupos, com a mesma inclinação e intercepto próprio |

## 3. Resultados nos emergentes

Entre colchetes, IC de 90%. AUROC: maior é melhor. Brier: menor é melhor.

| Modelo | AUROC dentro do ano | Brier | Probabilidade média (observado: 2,8%) |
|---|---|---|---|
| Ingênuo | 0,500 por construção | 0,02750 [0,01749; 0,04325] | 4,2% |
| A. Transferido | 0,722 [0,682; 0,785] | 0,03215 [0,02292; 0,04550] | 8,0% |
| B. Emergentes | 0,652 [0,525; 0,765] | 0,02758 [0,01740; 0,04364] | 4,2% |
| C. Conjunto | 0,722 [0,682; 0,785] | 0,02727 [0,01751; 0,04220] | 4,3% |

- **Ordem.** O AUROC dentro do ano só compara países do mesmo ano. Em 72% desses pares, o modelo A dá risco maior ao país com crise à frente. A e C têm o mesmo valor porque ordenam os países da mesma forma; não são duas evidências. O B fica abaixo porque, nas nove primeiras origens (1988 a 1996), seu coeficiente é negativo e ele ordena ao contrário.
- **Nível.** O modelo A exagera: prevê 8,0% em média, e seu Brier é pior que o do ingênuo. O C corrige boa parte disso, mas não supera de forma comprovada a frequência histórica. Isso é inconclusivo, não prova de igualdade.
- **B contra A.** Treinar só com emergentes também melhora o Brier no caso base: -0,00457, IC de 95% [-0,00658; -0,00046]. Mas o resultado é frágil: o intervalo inclui zero em sete das onze robustezes. O de C − A exclui zero nas onze.
- **Alertas.** Com corte de 10%, o modelo A capta 17 das 35 crises, e 371 dos 400 alertas são falsos. O C capta 5, com 60 falsos em 69. Nenhum dos dois serve como alarme isolado.

![Calibração dos modelos](fase3_calibracao.png)

### O que enfraquece o "sim" das duas primeiras perguntas

1. **O primeiro critério aprova por acaso mais do que deveria.** Em simulação com dados fictícios e sem sinal, ele passou em 10% a 12% dos casos, acima dos 5% nominais (D44). O resultado foi informado pelo Luciano, e o código não está no repositório. Outra simulação, feita na auditoria, deu 9% a 12%.
2. **Poucos episódios.** São 35 crises, e cinco anos (2006, 2007 e 2013 a 2015) concentram 49% dos pares comparados.
3. **O ganho de C sobre A depende do período.** Só com origens até 2004, o IC da diferença inclui zero.
4. **Os intervalos são otimistas.** Eles não incluem a incerteza de estimação dos modelos.

A favor: o IC do AUROC dentro do ano do modelo A fica acima de 0,5 em todas as robustezes e recortes testados, inclusive sem o episódio asiático de 1997-1998. Mas esses testes usam quase as mesmas crises e não são confirmações independentes. Todos os números estão em [fase3_resultados.md](fase3_resultados.md).

## 4. Termômetro com dados até 2025

O termômetro usa crédito do BIS, e os modelos foram treinados com outras fontes. Por isso, a probabilidade só sai se as fontes andarem juntas: mediana das correlações por país de ao menos 0,8. Os dois grupos passaram, com 0,876 nas avançadas e 0,897 nos emergentes. Ainda assim, 13 dos 39 países ficam abaixo de 0,8 individualmente.

| País | Modelo | Crédito bancário em dois anos | Crédito total em dois anos | Probabilidade | Frequência histórica do grupo |
|---|---|---|---|---|---|
| Estados Unidos | A | -3,5 p.p. do PIB | -5,4 p.p. | 4,1% | 7,5% |
| Brasil | C | +4,0 p.p. do PIB | +7,5 p.p. | 3,0% | 3,0% |

- **Valor baixo não significa ausência de bolha.** Na v1, o modelo principal deu 4% aos EUA em 2006, e a crise começou em 2007. O modelo enxerga boom de crédito bancário doméstico, não contágio, bolsa ou crédito privado fora dos bancos.
- **Estados Unidos.** O número abaixo da frequência histórica não é um sinal próprio do país: 16 das 18 avançadas estão na mesma situação. A probabilidade também não é mais confiável que a do Brasil: na v1, o modelo só com crédito não superou de forma comprovada a frequência histórica nas avançadas (diferença de Brier de -0,00463, IC de 90% [-0,01449; +0,00190]) e previa demais, 8,4% em média contra 6,4% observados.
- **Brasil.** É uma extrapolação de outros países. Nenhuma crise brasileira é avaliável na amostra, então não há como conferir se o modelo funciona para o Brasil. O resultado é praticamente a frequência do grupo.
- **Não use como ranking.** As probabilidades não têm margem de erro, e as de grupos diferentes não são comparáveis.

A tabela com os 43 países está em [fase4_termometro.md](fase4_termometro.md); 37 têm probabilidade. A previsão foi publicada no repositório em 25 de dezembro de 2026, em [termometro_t2025.csv](termometro_t2025.csv), e só poderá ser conferida quando 2026 e 2027 estiverem completos e as crises, datadas.

## 5. O que este trabalho não mostra

- **Causalidade.** São associações preditivas.
- **Desempenho em tempo real.** Os dados são revisados, e as crises são datadas depois.
- **Risco de choques externos ou fiscais,** que originam muitas crises em emergentes e não entram nesta variável.
- **Países de baixa renda ou sem dados.** O filtro de renda retira 42 crises, e o de inflação, 25. Os países que faltam tendem a ser os mais frágeis.
- **Equivalência entre fontes.** JST, Banco Mundial e BIS definem crédito de formas diferentes, e as datas de crise seguem critérios diferentes em cada grupo.
- **Limites validados pela literatura.** Os cortes de 40% de inflação, 1 milhão de habitantes, 30 crises e 0,8 de correlação são escolhas de desenho.

## 6. O que comprova a ordem das decisões

- **Fase 3:** desenho e critérios foram publicados no repositório antes de rodar os modelos.
- **Fase 4:** o desenho tem commit anterior aos cálculos, mas foi publicado junto com eles e aprovado depois dos resultados (D45). Aqui, o repositório não comprova a ordem de forma independente.

Todas as especificações testadas estão em [DECISIONS.md](../../DECISIONS.md), inclusive as que não deram certo.

## Fontes

Source: BIS total credit statistics. Jordà, Schularick e Taylor (2017), Macrohistory Database R6, licença CC BY-NC-SA 4.0. Banco Mundial, World Development Indicators e classificação histórica por renda. Laeven e Valencia (2026), *Systemic Banking Crises Database: 1970-2025*, IMF WP 26/94.
