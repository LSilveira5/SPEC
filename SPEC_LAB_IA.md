# Laboratório: o boom de IA à luz de altas setoriais passadas

Módulo separado da previsão de crises bancárias. Começa depois da v2.

## 1. Pergunta

Entre os setores que subiram muito em pouco tempo, quantos caíram 40% ou mais nos dois anos seguintes? O boom de IA se enquadra nessa definição e, se sim, que probabilidade a história atribui a uma queda assim?

"É uma bolha" **não é premissa**. O alvo é a queda, que se observa. O módulo não estima quando será o topo, não prevê crise bancária e não é recomendação de investimento.

## 2. Base de comparação

Referência: Greenwood, Shleifer e You, *Bubbles for Fama*. Definições do working paper de 2017 (NBER 23191), a conferir na versão publicada (JFE, 2019):

- **Alta forte:** retorno do setor, ponderado por valor, de ao menos 100% em dois anos, tanto bruto quanto acima do mercado, e de ao menos 50% bruto em cinco anos.
- **Queda forte:** perda de 40% ou mais a partir de um ponto dentro dos dois anos seguintes à identificação.
- **Universo:** 48 dos 49 setores de Fama-French, sem "Other", com ao menos 10 empresas.
- **Resultado nos EUA:** 40 episódios entre 1928 e 2012; 21 tiveram queda forte.

## 3. Dados

| Uso | Fonte | Observação |
|---|---|---|
| Retornos setoriais | Kenneth French, 49 Industry Portfolios, mensal e diário | Conferir último mês e se há número de empresas |
| Mercado | Kenneth French, fatores | Retorno total do mercado |
| Contexto de financiamento | BIS Bulletins 120 e 143 e fontes primárias | Somente descritivo |

Os termos da Data Library permitem uso acadêmico e **proíbem redistribuir os dados**. O repositório traz script de download e hash, nunca os dados brutos nem séries que permitam reconstruí-los.

## 4. Regras

- Avaliar a condição de alta todo fim de mês, só com dados até aquele mês.
- O episódio começa no primeiro mês em que a condição vale. O mesmo setor só gera outro episódio depois de 24 meses. O artigo não traz essa regra de forma clara no trecho consultado; se a versão publicada trouxer, vale a dela.
- Queda calculada com retornos mensais. Fixar antes de rodar, conforme o artigo, a janela para completar os 40%.
- Episódio sem o desfecho completo é marcado como **em aberto** e fica fora das frequências.
- Nenhum setor é escolhido por ser "de IA" na análise principal: quem se enquadra é decidido pela regra.

## 5. Etapas e critérios

**A. Replicação, até 2012.** Aceita se encontrar entre 35 e 45 episódios, com 45% a 60% de quedas fortes. Fora disso, explicar a diferença antes de seguir. Não ajustar regras para acertar o número.

**B. Teste fora da amostra, a partir de 2013.** Aplicar as mesmas regras a episódios posteriores à amostra do artigo e com desfecho completo. Comparar a frequência de queda após altas com a de todos os setores e meses do período. Mostrar a lista completa. Se houver menos de 10 episódios, declarar que o teste é inconclusivo, seja qual for a diferença.

**C. Situação atual.** Verificar quais setores satisfazem a condição no último mês disponível.

- Se algum setor ligado a IA satisfizer, passa à etapa D.
- Se nenhum satisfizer, **esse é o resultado**: o boom não é uma alta setorial extrema por essa definição. Relatar a distância até o limite e não afrouxar a regra.

**D. Previsão registrada.** Probabilidade de queda de 40% ou mais, com intervalo:

1. **Principal:** frequência histórica entre todos os episódios encerrados (A e B), com IC de 90% que agrupe episódios simultâneos.
2. **Secundária:** logit com uma variável por vez, entre duas possíveis: mudança de volatilidade e aceleração da alta. Só substitui a principal se tiver Brier menor em validação temporal. Com cerca de 40 episódios, não há espaço para mais variáveis nem para ML.

## 6. Setores e IA

Os setores de Fama-French seguem código SIC, não tema. As empresas do boom se espalham por semicondutores, hardware, software e até varejo, e uma alta concentrada pode ficar diluída.

Análise complementar permitida: uma cesta de IA com composição e data fixadas em `DECISIONS.md` antes do cálculo. Ela é escolhida **depois** da alta e, por isso, serve só para descrição. Não recebe probabilidade nem entra nas etapas A, B ou D.

## 7. Contexto de financiamento

Painel qualitativo de uma página: quem financia, quanto passa por bancos, quanto por crédito privado e fora de balanço. Cada número traz fonte primária, data e definição, porque as estimativas de "dívida de IA" variam muito conforme o que incluem. Notícias servem para localizar a fonte, não para substituí-la.

O painel não altera a probabilidade. Se sugerir ajuste, isso é escrito como opinião, separado do número do modelo.

## 8. Registro e acompanhamento

- Previsão em `lab_ia/previsoes/AAAA-MM-DD.md`: definição do evento, setores, probabilidade, intervalo, fim da janela, hash dos dados e commit.
- Publicar em repositório remoto no mesmo dia. Data de commit local pode ser alterada e não comprova nada.
- Atualização trimestral em arquivo novo. A previsão original nunca é editada.
- Quando a janela fechar, reportar o resultado e o Brier, acertando ou não.
- Uma previsão só não valida nem refuta o método. O texto final precisa dizer isso.

## 9. Entregáveis e fases

1. Dados e replicação (A).
2. Fora da amostra (B).
3. Situação atual e previsão registrada (C e D).
4. Relatório curto, com lista de episódios, gráfico das trajetórias alinhadas pelo mês de identificação e painel de financiamento.

Parar para revisão ao fim de cada fase. Código em `lab_ia/src/`, testes em `lab_ia/tests/`.

Testes mínimos: condição de alta e queda em séries fictícias; nenhum dado posterior ao mês de avaliação; intervalo de 24 meses entre episódios; episódio em aberto fora das frequências.

## 10. Limitações

- Poucos episódios, e vários simultâneos: a incerteza real é maior que a de 40 casos independentes.
- Os limites de 100% e 40% são convenções.
- A base da Data Library é revisada e pode diferir da usada no artigo.
- Queda forte não prova que havia bolha, e ausência de queda não prova que não havia.

## Referências

- Greenwood, Shleifer e You (2019). *Bubbles for Fama*. Journal of Financial Economics 131(1). https://www.nber.org/system/files/working_papers/w23191/w23191.pdf
- Kenneth French Data Library. https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
- BIS Bulletin 120 (jan. 2026), *Financing the AI boom: from cash flows to debt*. https://www.bis.org/publ/bisbull120.pdf
- BIS Bulletin 143 (dez. 2026), *Who is funding the AI build-out and who bears the risk?* https://www.bis.org/publications/bulletin-143-who-funding-ai-build-out-and-who-bears-risk.pdf
