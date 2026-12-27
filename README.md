# Previsão de crises bancárias sistêmicas

Dá para estimar, com dados macrofinanceiros anuais, a probabilidade de uma crise bancária sistêmica começar nos próximos dois anos? E um modelo de machine learning faz isso melhor do que um logit simples?

O projeto tem duas partes. A **v1** testa a ideia em 18 economias avançadas, de 1870 a 2020. A **v2** leva o sinal de crédito a países que o modelo nunca viu e o aplica a dados de 2025.

## Resposta curta

**v1, economias avançadas**

- **Há sinal, pelo critério fixado antes de rodar os modelos, mas a evidência é frágil.** O logit principal tem AUROC fora da amostra de 0,716 (IC de 90%: 0,605 a 0,801) e Brier menor que o do modelo ingênuo. Sem o episódio de 2007-2008, o resultado é inconclusivo: 0,732, com intervalo de 0,465 a 0,844.
- **O Random Forest não agregou valor.** Suas probabilidades foram piores que as do logit (Brier maior), e a diferença de AUROC é inconclusiva.
- **As variáveis além do crédito não mostraram ganho claro.** O logit só com crédito tem AUROC de 0,700, e a diferença para o principal não se distingue de zero.

**v2, emergentes e termômetro**

- **O crédito ajuda a ordenar países que o modelo nunca viu.** Treinado só com avançadas, ele acerta a ordem em 72% dos pares de países do mesmo ano, um com crise à frente e outro sem (IC de 90%: 68% a 78%).
- **As probabilidades não superaram de forma comprovada a frequência histórica.** Incluir emergentes no treino melhora o nível, mas a diferença para o modelo ingênuo é inconclusiva. Nas avançadas, o modelo só com crédito, usado para os EUA, tem a mesma limitação.
- **Com dados de 2025, o modelo dá 4,1% aos Estados Unidos e 3,0% ao Brasil** para uma crise que comece em 2026 ou 2027. As frequências históricas dos grupos são 7,5% e 3,0%. **Valor baixo não significa ausência de bolha:** o modelo principal da v1 deu 4% aos EUA em 2006, e a crise veio em 2007.

**Laboratório separado: o boom de IA**

- **O setor de computadores dos EUA está em alta extrema; semicondutores e software não.** Depois de altas assim, desde 1928, 25 de 54 episódios tiveram queda de 40% ou mais em dois anos. A previsão registrada é de 46% até outubro de 2028 (IC de 90%: 31% a 60%).
- **Os 46% não são a probabilidade de a "bolha de IA" estourar.** São a frequência histórica de quedas de 40% ou mais, em dois anos, depois de altas parecidas em um setor. Aqui valem só para o setor de computadores: não cobrem semicondutores, software nem as ações de IA em conjunto, e a base não informa quanto da alta vem de IA.
- **Computadores é uma parte pequena do mercado** (diagnóstico posterior à previsão, sem efeito nela). O setor representa cerca de 2% do valor de mercado da base em outubro de 2026; semicondutores e eletrônicos, cerca de 23%. Este chegou a 97 pontos acima do mercado em 24 meses em dezembro de 2024, sem atingir o limite de 100.
- **É um exercício frágil:** a replicação do artigo de referência achou 47 episódios, fora da faixa de aceite de 35 a 45, o teste desde 2013 foi inconclusivo, e o método separa mal quais altas acabam em queda. Detalhes em [lab_ia/reports/relatorio.md](lab_ia/reports/relatorio.md).

## Resultados da v2

Emergentes, previsões fora da amostra de 1988 a 2023: 2.168 observações, 61 com crise à frente, 35 crises. Critérios fixados e publicados antes de rodar os modelos.

| Critério | Resultado | Condição |
|---|---|---|
| **O sinal se transfere** | Sim: AUROC dentro do ano de 0,722, IC de 90% [0,682; 0,785] | IC acima de 0,5 |
| **Treinar com emergentes ajuda** | Sim: diferença de Brier para o modelo só com avançadas de -0,00489, IC de 95% [-0,00645; -0,00226] | IC abaixo de zero |
| **As probabilidades são úteis** | Não: diferença de Brier para o ingênuo de -0,00024, IC de 90% [-0,00146; +0,00048] | IC abaixo de zero |

Cinco ressalvas:

1. Em simulação com dados fictícios e sem sinal, o primeiro critério passou em 10% a 12% dos casos, acima dos 5% nominais. O resultado foi informado pelo autor do projeto, e o código não está neste repositório.
2. São poucas crises, e cinco anos concentram 49% dos pares comparados.
3. Como alarme, o modelo falha muito: com corte de 10%, a versão só com avançadas capta 17 das 35 crises, e 371 dos 400 alertas são falsos.
4. Só com previsões até 2004, o ganho de treinar com emergentes é inconclusivo.
5. Os intervalos não incluem a incerteza de estimação dos modelos, então são otimistas.

O número do Brasil é **extrapolação de outros países**: nenhuma crise brasileira é avaliável na amostra. O relatório completo está em [reports/v2/relatorio.md](reports/v2/relatorio.md), e o termômetro por país, em [reports/v2/fase4_termometro.md](reports/v2/fase4_termometro.md).

## Resultados da v1

Previsões fora da amostra de 1970 a 2018: 732 observações, 47 com crise à frente, 24 crises. Entre colchetes, IC de 90%. AUROC e PR-AUC: maior é melhor. Brier: menor é melhor.

| Modelo | AUROC | PR-AUC | Brier |
|---|---|---|---|
| Ingênuo | 0,167 [0,083; 0,414] | 0,041 [0,021; 0,092] | 0,0609 [0,0268; 0,1213] |
| Logit só com crédito | 0,700 [0,595; 0,780] | 0,233 [0,068; 0,380] | 0,0562 [0,0281; 0,1069] |
| Logit principal | 0,716 [0,605; 0,801] | 0,290 [0,100; 0,439] | 0,0546 [0,0256; 0,1077] |
| Random Forest | 0,703 [0,574; 0,774] | 0,114 [0,046; 0,250] | 0,0603 [0,0304; 0,1133] |

Sem 2007-2008: 683 observações, 21 com crise à frente, 11 crises.

| Modelo | AUROC | PR-AUC | Brier |
|---|---|---|---|
| Ingênuo | 0,344 [0,230; 0,585] | 0,024 [0,014; 0,048] | 0,0319 [0,0167; 0,0549] |
| Logit só com crédito | 0,718 [0,424; 0,817] | 0,117 [0,016; 0,316] | 0,0317 [0,0198; 0,0505] |
| Logit principal | 0,732 [0,465; 0,844] | 0,271 [0,020; 0,497] | 0,0287 [0,0173; 0,0461] |
| Random Forest | 0,666 [0,396; 0,791] | 0,064 [0,017; 0,191] | 0,0349 [0,0216; 0,0547] |

O AUROC do ingênuo fica abaixo de 0,5 porque sua previsão é igual para todos os países e, ao longo do tempo, ordena os anos ao contrário. A referência relevante é 0,5.

### Critérios de sucesso da v1, fixados na SPEC

| Critério | Condição | Resultado |
|---|---|---|
| **Há sinal** | Brier do logit principal menor que o do ingênuo | Sim: 0,0546 contra 0,0609 |
| | IC de 90% do AUROC acima de 0,5 | Sim: a partir de 0,605 |
| **ML agrega valor** | AUROC do Random Forest maior que o do logit principal | Não: 0,703 contra 0,716 |
| | Brier do Random Forest menor | Não: 0,0603 contra 0,0546 |
| | IC de 90% da diferença de AUROC acima de zero | Não: -0,082 a +0,033 |

Três ressalvas acompanham o "há sinal":

1. O intervalo da diferença de Brier contra o ingênuo inclui zero, por pouco: -0,0063 [-0,0150; +0,0001].
2. Sem 2007-2008, o intervalo do AUROC inclui 0,5 com blocos de 5 e 10 anos, mas não com blocos de 3.
3. Os intervalos não incluem a incerteza de estimação dos modelos, então são otimistas.

### Estados Unidos, Reino Unido e Espanha

![Probabilidade prevista, 1995-2010](reports/fase5_probabilidades.png)

O desempenho médio esconde diferenças grandes. Em 2006, o logit principal dava 50% à Espanha, 8% ao Reino Unido e **4% aos Estados Unidos**, abaixo da taxa histórica de 7%. Ou seja, ele não sinalizou a crise americana de 2007. O Random Forest dava 15%, 16% e 10%, nessa ordem: mais alto que o logit nos dois últimos, mas ainda longe de um alerta claro. Os picos de 2008 e 2009, nos dois modelos, já não antecipam essas crises: vêm no ano em que elas começam ou depois.

## Método

### v1

- **Dados:** Jordà-Schularick-Taylor Macrohistory Database, release 6, com 18 economias avançadas e dados anuais de 1870 a 2020.
- **Alvo:** 1 se uma crise começa no país em `t+1` ou `t+2`. Saem da amostra o ano de início e os quatro seguintes, as guerras mundiais e os anos finais sem rótulo observável.
- **Variáveis principais:** variação em dois anos do crédito/PIB, inclinação da curva de juros e a média de cada uma nos outros países.
- **Validação:** janela expansiva. Para prever a partir de `T`, o treino usa só `t <= T-2`. Padronização e hiperparâmetros são escolhidos só no treino.
- **Intervalos:** bootstrap em blocos de cinco anos, com todos os países do ano juntos.
- **Exclusão de dados com informação futura:** a série de juros curtos da Finlândia está adiantada em um ano na fonte, de 1987 a 2013, e dois valores de crédito (Itália 1989, Irlanda 1970) são interpolados com o ano seguinte. Essas 24 observações saíram da amostra, e os valores atingidos saíram também das médias dos outros países.

A amostra principal tem 1.694 observações e 67 crises. Filtros e contagens por país estão em [reports/amostra.md](reports/amostra.md).

### v2

- **Países:** fora dos 18 da JST, com ao menos 1 milhão de habitantes e renda média ou alta na primeira classificação do Banco Mundial. A amostra tem 2.808 observações de 92 países e 47 crises avaliáveis.
- **Dados:** crédito, inflação e população do Banco Mundial; datas de crise de Laeven e Valencia (2026); crédito do BIS no termômetro.
- **Modelos:** logit só com a variação do crédito bancário/PIB em dois anos, treinado com avançadas, com emergentes ou com os dois.
- **Validação:** a mesma da v1, com o AUROC calculado também só entre países do mesmo ano.
- **Exclusões:** inflação acima de 40%, crises limítrofes e problemas documentados na fonte. Detalhes em [reports/v2/amostra.md](reports/v2/amostra.md).

## Limitações

- **Poucas crises, muito concentradas.** Na v1, das 24 crises avaliadas, 13 são de 2007-2008.
- **Na v1, distinguir anos é mais fácil que distinguir países.** Um diagnóstico da auditoria, feito depois dos resultados, indica que boa parte da ordenação vem de separar anos de risco global.
- **Pseudo tempo real.** A base traz dados revisados, não os disponíveis em cada data, e as crises são datadas em retrospecto, com datas que variam entre autores.
- **O Random Forest foi testado com um desenho restrito:** grade pequena e quatro variáveis. Nas 14 primeiras origens, havia poucas crises para escolher hiperparâmetros e valeu uma regra fixa, que pode prejudicá-lo. Um teste feito depois dos resultados, com folhas maiores na grade, também não superou o logit: AUROC de 0,681 e Brier de 0,0618 ([reports/fase4_grade.md](reports/fase4_grade.md)). O resultado não vale para ML em geral.
- **A fonte pode ter outros problemas não documentados.** Alguns valores suspeitos ficaram na amostra e estão declarados em [reports/amostra_interpolacoes.md](reports/amostra_interpolacoes.md).
- **Na v2, as fontes diferem.** O treino usa JST e Banco Mundial, e o termômetro, BIS. As datas de crise seguem critérios diferentes nas avançadas e nos emergentes.
- **Os países que faltam tendem a ser os mais frágeis.** Na v2, os filtros de renda e de inflação retiram 67 crises.
- **Os limites da v2 são escolhas de desenho,** não resultados da literatura: 40% de inflação, 1 milhão de habitantes, 30 crises e correlação de 0,8.
- **Associação preditiva, não causalidade.** Nada aqui valida o modelo para o Brasil, e nada é recomendação de investimento.

## Como reproduzir

Python 3.12, a partir da raiz do projeto, no PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src\load.py
.venv\Scripts\python src\features.py
.venv\Scripts\python src\evaluate.py
.venv\Scripts\python src\fase4.py
.venv\Scripts\python src\fase4_grade.py
.venv\Scripts\python src\fase5.py
.venv\Scripts\python src\v2\load.py
.venv\Scripts\python src\v2\features.py
.venv\Scripts\python src\v2\fase3.py
.venv\Scripts\python src\v2\termometro.py
.venv\Scripts\python -m pytest -q
```

O laboratório roda à parte, com os scripts de `lab_ia\src` nesta ordem: `dados.py`, `diarios.py`, `fase1.py`, `fase1_diferencas.py`, `fase1_ruido.py`, `fase2.py`, `fase3.py`, `fase4_grafico.py` e `financiamento.py`. O diagnóstico posterior está em `diagnostico_peso.py`. O último comando acima já roda os testes das três partes; só os do laboratório: `.venv\Scripts\python -m pytest lab_ia\tests -q`.

`src\load.py` baixa a base do site oficial e confere o SHA-256. `fase4.py` levou cerca de 9 minutos com 12 processos, e `fase4_grade.py` (teste posterior), 7; os demais da v1, menos de 2 minutos cada.

Na v2, `src\v2\load.py` também baixa as fontes e confere cada SHA-256. Dois cuidados:

- **O site do FMI recusa downloads automáticos.** Baixe o [artigo de Laeven e Valencia](https://www.imf.org/-/media/files/publications/wp/2026/english/wpiea2026094-source-pdf.pdf) pelo navegador e salve em `data\v2\raw\lv_wp2694.pdf`.
- **Banco Mundial e BIS atualizam os arquivos no mesmo endereço.** Depois de uma atualização, o hash muda e o programa para. Reproduzir os números exatos exige as versões usadas aqui, que não são redistribuídas.

## Onde está cada coisa

| Arquivo | Conteúdo |
|---|---|
| [SPEC.md](SPEC.md) e [SPEC_v2.md](SPEC_v2.md) | Pergunta, alvo, validação e critério de sucesso de cada parte |
| [DECISIONS.md](DECISIONS.md) | Decisões, pareceres da auditoria e todas as especificações testadas |
| [reports/fase3_resultados.md](reports/fase3_resultados.md) | Ingênuo e logits, com robustezes |
| [reports/fase4_resultados.md](reports/fase4_resultados.md) | Random Forest, com robustezes |
| [reports/fase4_grade.md](reports/fase4_grade.md) | Teste posterior: Random Forest com grade maior |
| [reports/fase5_resultados.md](reports/fase5_resultados.md) | Comparação final da v1 |
| [reports/v2/relatorio.md](reports/v2/relatorio.md) | Relatório final da v2 |
| [reports/v2/fase3_resultados.md](reports/v2/fase3_resultados.md) | Modelos nos emergentes, com robustezes |
| [reports/v2/fase4_termometro.md](reports/v2/fase4_termometro.md) | Termômetro com dados até 2025 |
| [reports/v2/termometro_t2025.csv](reports/v2/termometro_t2025.csv) | Previsão registrada |
| [SPEC_LAB_IA.md](SPEC_LAB_IA.md) e [lab_ia/reports/relatorio.md](lab_ia/reports/relatorio.md) | Laboratório do boom de IA: regras e relatório |
| [lab_ia/previsoes/2026-12-26.md](lab_ia/previsoes/2026-12-26.md) | Previsão registrada do laboratório |

## Dados e licença

| O quê | Licença |
|---|---|
| Código e testes (`src/`, `tests/`, `lab_ia/src/`, `lab_ia/tests/`) | [MIT](LICENSE) |
| Textos, relatórios, tabelas, gráficos e previsões, no que é autoria deste projeto | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-br): atribuição, uso não comercial e mesma licença |
| Dados e publicações de terceiros | **Nenhuma das duas.** Valem os termos de cada fonte |

Quem baixar os dados com este código precisa respeitar esses termos. A base JST proíbe o uso comercial, e Kenneth French não permite redistribuir os dados dele.

**Fontes**

Jordà, Ò., Schularick, M. e Taylor, A. M. (2017). *Macrofinancial History and the New Business Cycle Facts*. NBER Macroeconomics Annual 2016. Base em https://www.macrohistory.net/database/, licença CC BY-NC-SA 4.0: uso não comercial, com atribuição.

- Banco Mundial: World Development Indicators e classificação histórica por renda.
- Laeven, L. e Valencia, F. (2026). *Systemic Banking Crises Database: 1970-2025*. IMF WP 26/94.
- Source: BIS total credit statistics.
- Laboratório: Kenneth French Data Library, balanços na SEC e BIS Bulletins 120, 140 e 143.

Nenhuma base bruta é redistribuída aqui.
