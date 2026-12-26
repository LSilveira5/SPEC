# Laboratório, Fase 1: replicação até 2012

**O critério de aceite não foi atendido.** A regra encontra **47 episódios**, acima da faixa de 35 a 45. A frequência de queda forte é de **51%** (24 de 47), dentro da faixa de 45% a 60%. O artigo tem 40 episódios e 21 quedas (52,5%). As regras não foram ajustadas.

Nada posterior a 2014 entrou em cálculo, e nenhuma probabilidade foi calculada. Regras: D46 a D54 em `DECISIONS.md`.

## Dados

Kenneth French, 49 Industry Portfolios e fatores mensais, versão com dados CRSP até outubro de 2026. O arquivo traz o número de empresas por mês, usado no mínimo de 10. URLs e hashes estão em `lab_ia/fontes.json`; os dados não são redistribuídos. Os retornos começam em julho de 1926, então o primeiro mês avaliável é junho de 1928.

## Resultado

Contagens até dezembro de 2012. Até março de 2012, fim da amostra do artigo, são as mesmas.

| Cenário | Episódios | Em aberto | Quedas | Frequência |
|---|---|---|---|---|
| **Caso base** | **47** | 0 | **24** | **51%** |
| Cinco anos com limite de 100% | 43 | 0 | 23 | 53% |
| Exigir 60 meses de dados | 43 | 0 | 20 | 47% |
| Perda completada até 48 meses | 47 | 1 | 34 | 74% |
| Novo episódio só a partir do 25º mês | 47 | 0 | 24 | 51% |

Dois cenários cairiam na faixa de aceite. Eles eram sensibilidades fixadas antes e **não substituem o caso base**: trocar agora seria ajustar a regra para acertar o número. O de 48 meses fica com um episódio em aberto porque a leitura para em 2014.

Os 47 episódios não são independentes. Eles se concentram em poucos anos: 1967 e 1968 têm oito, 1980 tem sete.

## Por que a contagem difere

Comparação com a Tabela 1 do artigo, por setor e com até 12 meses de diferença (`fase1_comparacao.csv`):

| Grupo | Episódios |
|---|---|
| Nos dois | 30, **todos com o mesmo desfecho**; 19 no mesmo mês, 6 a um mês de distância, 5 entre dois e oito meses |
| Só no artigo | 10 |
| Só aqui | 17 |

**Só no artigo.** Em nove, a condição não vale em nenhum mês próximo com os dados de French. O que falta é sempre o retorno acima do mercado, que chega a 87% a 99,7%, contra os 100% exigidos. O décimo (carvão, 2008) atinge a condição, mas cai nos 24 meses de um episódio de 2006 que o artigo não tem.

**Só aqui.** Os 17 dividem-se assim:

- **Perto do limite (6):** o retorno acima do mercado nunca passa de 111% nos 24 meses seguintes. São automóveis 1936, borracha 1968, atacado 1968, mineração 1980, carvão 2006 e máquinas 2011.
- **Setor com 10 a 12 empresas (4, além de carvão 2006):** bebidas alcoólicas 1946, carvão 1975 e refrigerantes 1997 e 2010. Se a classificação do artigo contasse menos de 10, eles não entrariam. O artigo só informa o número de empresas dos episódios que lista, então não dá para confirmar.
- **Possível mesmo episódio com outra data (2):** construção 2004 e mineração 2006, ambos a 14 meses dos que o artigo data de outubro de 2003 e fevereiro de 2005, com o mesmo desfecho. Com folga de 14 meses, seriam 32 em comum, 8 só no artigo e 15 só aqui.
- **Sem explicação (5):** software 1980, produtos de metal 1980, mineração 2008 e 2010 e carvão 2010.

**Causa provável:** as carteiras são diferentes. O artigo reclassifica as empresas todo mês e inclui as recém-listadas; French reclassifica uma vez por ano. Os autores relatam correlação de 97,6% entre os retornos.

**Teste dessa explicação, feito depois dos resultados e com ruído simulado:** somei aos retornos de French um ruído com essa correlação e refiz a contagem 500 vezes. Em 90% das réplicas, de 35 a 42 dos 47 episódios permanecem, e o total fica entre 51 e 64. Ou seja, diferenças pequenas de carteira bastam para trocar vários episódios. Mas o ruído eleva o total, e o artigo tem menos episódios que nós, não mais. **A diferença de carteiras pode explicar a troca de episódios, mas não o total menor do artigo.** O ruído é independente entre setores e meses, uma simplificação.

**Ponto a favor da regra de queda:** nas 40 datas do artigo, os dados de French dão o mesmo desfecho em todas (21 com queda, 19 sem), segundo o recálculo do auditor. A divergência está na condição de alta.

## O que isso permite dizer

- O fato central do artigo se repete com dados públicos: cerca de metade das altas fortes foi seguida de queda de 40% ou mais em dois anos.
- A **lista** de episódios é instável, e a **frequência** também varia. Nos cenários com janela de 24 meses ela vai de 47% a 53%, mas eles compartilham quase todos os episódios. Com o ruído simulado, vai de 40% a 54% (90% das réplicas) e fica abaixo dos 45% do critério em 32% delas.
- A definição da janela pesa muito mais: com 48 meses para completar a perda, a frequência sobe a 74%. Toda frase sobre o resultado precisa dizer "em dois anos".

## Limites

- As definições vêm da versão de fevereiro de 2017. A publicada em 2019 não pôde ser baixada nem lida.
- Essa versão se contradiz no limite de cinco anos: 50% no texto, 100% na legenda da tabela. O caso base usa 50%, como a spec.
- A base de French é revisada, e os números podem mudar em versões futuras.
- As regras foram registradas em commit local antes do cálculo. Só a publicação no repositório remoto comprovaria a ordem.

## Arquivos

`fase1_episodios.csv` (lista completa), `fase1_resumo.csv`, `fase1_comparacao.csv`, `fase1_ruido.csv`. Para refazer: `lab_ia/src/dados.py`, `fase1.py`, `fase1_diferencas.py` e `fase1_ruido.py`, nessa ordem.
