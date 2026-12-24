# Previsão de crises bancárias sistêmicas

Dá para estimar, com dados macrofinanceiros anuais, a probabilidade de uma crise bancária sistêmica começar nos próximos dois anos? E um modelo de machine learning faz isso melhor do que um logit simples?

## Resposta curta

- **Há sinal, pelo critério fixado antes de rodar os modelos, mas a evidência é frágil.** O logit principal tem AUROC fora da amostra de 0,716 (IC de 90%: 0,605 a 0,801) e Brier menor que o do modelo ingênuo. Sem o episódio de 2007-2008, o resultado é inconclusivo: 0,732, com intervalo de 0,465 a 0,844.
- **O Random Forest não agregou valor.** Suas probabilidades foram piores que as do logit (Brier maior), e a diferença de AUROC é inconclusiva.
- **As variáveis além do crédito não mostraram ganho claro.** O logit só com crédito tem AUROC de 0,700, e a diferença para o principal não se distingue de zero.

## Resultados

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

### Critérios de sucesso, fixados na SPEC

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

- **Dados:** Jordà-Schularick-Taylor Macrohistory Database, release 6, com 18 economias avançadas e dados anuais de 1870 a 2020.
- **Alvo:** 1 se uma crise começa no país em `t+1` ou `t+2`. Saem da amostra o ano de início e os quatro seguintes, as guerras mundiais e os anos finais sem rótulo observável.
- **Variáveis principais:** variação em dois anos do crédito/PIB, inclinação da curva de juros e a média de cada uma nos outros países.
- **Validação:** janela expansiva. Para prever a partir de `T`, o treino usa só `t <= T-2`. Padronização e hiperparâmetros são escolhidos só no treino.
- **Intervalos:** bootstrap em blocos de cinco anos, com todos os países do ano juntos.
- **Exclusão de dados com informação futura:** a série de juros curtos da Finlândia está adiantada em um ano na fonte, de 1987 a 2013, e dois valores de crédito (Itália 1989, Irlanda 1970) são interpolados com o ano seguinte. Essas 24 observações saíram da amostra, e os valores atingidos saíram também das médias dos outros países.

A amostra principal tem 1.694 observações e 67 crises. Filtros e contagens por país estão em [reports/amostra.md](reports/amostra.md).

## Limitações

- **Poucas crises, muito concentradas.** Das 24 crises avaliadas, 13 são de 2007-2008.
- **Distinguir anos é mais fácil que distinguir países.** Um diagnóstico da auditoria, feito depois dos resultados, indica que boa parte da ordenação vem de separar anos de risco global.
- **Pseudo tempo real.** A base traz dados revisados, não os disponíveis em cada data, e as crises são datadas em retrospecto, com datas que variam entre autores.
- **O Random Forest foi testado com um desenho restrito:** grade pequena e quatro variáveis. Nas 14 primeiras origens, havia poucas crises para escolher hiperparâmetros e valeu uma regra fixa, que pode prejudicá-lo. Um teste feito depois dos resultados, com folhas maiores na grade, também não superou o logit: AUROC de 0,681 e Brier de 0,0618 ([reports/fase4_grade.md](reports/fase4_grade.md)). O resultado não vale para ML em geral.
- **A fonte pode ter outros problemas não documentados.** Alguns valores suspeitos ficaram na amostra e estão declarados em [reports/amostra_interpolacoes.md](reports/amostra_interpolacoes.md).
- **Associação preditiva, não causalidade.** Nada aqui autoriza conclusões sobre o Brasil ou outras economias emergentes.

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
.venv\Scripts\python -m pytest -q
```

`load.py` baixa a base do site oficial e confere o SHA-256. `fase4.py` levou cerca de 9 minutos com 12 processos, e `fase4_grade.py` (teste posterior), 7; os demais, menos de 2 minutos cada.

## Onde está cada coisa

| Arquivo | Conteúdo |
|---|---|
| [SPEC.md](SPEC.md) | Pergunta, alvo, validação e critério de sucesso |
| [DECISIONS.md](DECISIONS.md) | Decisões, pareceres da auditoria e todas as especificações testadas |
| [reports/fase3_resultados.md](reports/fase3_resultados.md) | Ingênuo e logits, com robustezes |
| [reports/fase4_resultados.md](reports/fase4_resultados.md) | Random Forest, com robustezes |
| [reports/fase4_grade.md](reports/fase4_grade.md) | Teste posterior: Random Forest com grade maior |
| [reports/fase5_resultados.md](reports/fase5_resultados.md) | Comparação final |

## Dados e licença

Jordà, Ò., Schularick, M. e Taylor, A. M. (2017). *Macrofinancial History and the New Business Cycle Facts*. NBER Macroeconomics Annual 2016. Base em https://www.macrohistory.net/database/, licença CC BY-NC-SA 4.0: uso não comercial, com atribuição. A base bruta não é redistribuída aqui.
