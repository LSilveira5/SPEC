# Laboratório, Fase 2: teste fora da amostra, a partir de 2013

**O teste é inconclusivo.** De janeiro de 2013 a outubro de 2024 houve **7 episódios** de alta forte com desfecho completo, menos que os 10 exigidos pela spec. **Um** foi seguido de queda de 40% ou mais em dois anos (14%). O número não confirma nem refuta o resultado histórico.

Regras: D47 a D52, iguais às da Fase 1, e D55 a D59, fixadas antes do cálculo, em `DECISIONS.md`.

## Os sete episódios

| Setor | Identificação | Empresas | Retorno em 24 meses | Acima do mercado | Perda máxima em dois anos | Queda forte |
|---|---|---|---|---|---|---|
| Entretenimento (Fun) | 2018-06 | 43 | 145% | 106 p.p. | 27% | não |
| Automóveis (Autos) | 2020-08 | 48 | 151% | 126 p.p. | **39,2%** | não, por menos de 1 p.p. |
| Bens recreativos (Toys) | 2020-12 | 23 | 192% | 130 p.p. | **71%** | **sim**, no 13º mês |
| Siderurgia (Steel) | 2022-02 | 28 | 160% | 107 p.p. | 34% | não |
| Mineração (Mines) | 2022-03 | 16 | 228% | 146 p.p. | 35% | não |
| Petróleo e gás (Oil) | 2022-05 | 102 | 166% | 129 p.p. | 17% | não |
| Construção (Cnstr) | 2024-09 | 51 | 177% | 113 p.p. | 26% | não |

Três dos sete são de fevereiro a maio de 2022. Os episódios não são independentes, e a informação efetiva é menor que a de sete casos.

## Comparação com todos os setores e meses

| | Etapa B (2013-01 a 2024-10) | Etapa A (até 2012-12), contexto |
|---|---|---|
| Queda forte após alta forte | 1 de 7 (**14%**) | 24 de 47 (51%) |
| IC de 90%, como se fossem independentes | 0,7% a 52% | 38% a 64% |
| Queda forte em todos os setores e meses | **5,0%** (286 de 5.733) | 12,2% |
| Diferença | 9 p.p. | 39 p.p. |
| IC de 90% da diferença, por anos inteiros | -6 a 33 p.p. | 24 a 53 p.p. |
| Demais setores nos mesmos meses dos episódios | 7,3% | 25,5% |

- **Etapa B:** a diferença é positiva, mas o intervalo inclui zero, e a regra dos 10 episódios já impede qualquer conclusão.
- **Um caso pesa muito na frequência:** Automóveis ficou a menos de 1 p.p. do limite. Com ele, seriam 2 de 7 (29%), e o teste continuaria inconclusivo.
- **Compatível com a história?** O intervalo de 0,7% a 52% inclui os 51% da etapa A, mas por pouco. Também inclui os 5% da base. Sete episódios não distinguem um do outro.
- **Etapa A não é teste:** ela replica a amostra em que o padrão foi descrito. A comparação com todos os setores mostra que os 51% estão bem acima do habitual, inclusive diante dos demais setores nos mesmos meses.

## Sensibilidades

| Cenário | Encerrados | Em aberto | Quedas | Frequência | Base |
|---|---|---|---|---|---|
| **Caso base** | **7** | 0 | **1** | **14%** | 5,0% |
| Cinco anos com limite de 100% | 6 | 0 | 1 | 17% | 5,0% |
| Exigir 60 meses de dados | 7 | 0 | 1 | 14% | 5,0% |
| Perda completada até 48 meses | 6 | 1 | 2 | 33% | 12,4% |
| Novo episódio só a partir do 25º mês | 7 | 0 | 1 | 14% | 5,0% |

Todos ficam abaixo de 10 episódios. No de 48 meses, a queda adicional é a de Automóveis, completada no 27º mês; Construção fica em aberto.

## O que isso permite dizer

- As altas fortes por essa regra continuam raras: 7 em quase 12 anos.
- O período recente **não oferece um teste** do resultado histórico. Quem usar os 51% precisa dizer que eles vêm só de episódios identificados até 2012.
- O período também teve poucas quedas fortes em geral (5,0% contra 12,2%), então uma frequência menor após altas não surpreende.

## Limites

- Os retornos são mensais: uma perda de 40% dentro do mês não aparece.
- Entram na base 45 dos 48 setores. Fumo, têxteis e produtos de metal nunca tiveram 10 empresas no período; outros oito ficaram abaixo desse número em parte dele.
- As janelas de desfecho se sobrepõem entre meses vizinhos e atravessam anos. Os intervalos da diferença podem ser estreitos demais. Com blocos de três anos, o auditor obteve faixas um pouco mais estreitas (-4 a 28 p.p. na etapa B), mas com 12 anos esse teste também é fraco.
- Condições de alta a partir de novembro de 2024 não foram mostradas nem contadas. O script passa por esses meses internamente, mas descarta o resultado sem exibir nem gravar. Elas pertencem à Fase 3, cujas regras ainda não foram fixadas.
- As regras D46 a D54 foram publicadas no repositório remoto antes deste cálculo (commit `d086699`). D55 a D59 foram registradas antes, mas só em commit local (`d8b5794`).

## Arquivos

`fase2_episodios.csv` (lista completa) e `fase2_resumo.csv`. Para refazer: `lab_ia/src/dados.py` e `lab_ia/src/fase2.py`.
