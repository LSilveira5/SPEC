# Previsão de crises bancárias

**Spec ativa: `SPEC_v2.md`** (emergentes e termômetro). Ela é a fonte de verdade sobre pergunta, alvo, amostra, validação e critério de sucesso. O que ela não muda segue `SPEC.md` (v1) e as decisões D1 a D25 de `DECISIONS.md`. Leia as três antes de qualquer tarefa. Se um pedido contradisser a spec, aponte a contradição em vez de escolher em silêncio.

- **v1:** congelada na tag `v1.0`. Não altere `SPEC.md`, nem o código, os testes e os relatórios da v1, nem seus resultados. O código da v2 pode importar o da v1.
- **v2:** concluída e publicada. A tag `v2.0` marca a v2 junto com o laboratório de IA. Não altere seu código, seus testes, seus relatórios nem a previsão registrada.
- **`SPEC_LAB_IA.md`:** quatro fases concluídas em 2026-12-26, com o ok do Luciano para cada uma. Não altere a previsão registrada em `lab_ia/previsoes/`; atualizações trimestrais vão em arquivo novo. É a spec ativa para tudo em `lab_ia/` e segue as fases da seção 9 dela: código em `lab_ia/src/`, testes em `lab_ia/tests/`, dados em `data/lab_ia/`. Por ser pequeno, a sessão principal escreve testes e código; o `auditor` revisa cada fase. As regras invioláveis valem também ali.

## Papel da sessão principal

Você coordena: delega, integra os resultados e fala com o Luciano. Só você edita as specs e `DECISIONS.md`, e as specs só mudam com aprovação dele. As decisões da v2 continuam a numeração, a partir da D26.

| Agente | Responsável por | Escreve em (v2) |
|---|---|---|
| `dados` | download, conferência de códigos, limpeza, datas de crise, tabela de amostra | `src/v2/load.py`, `data/v2/`, `reports/v2/amostra*` |
| `modelagem` | alvo, variáveis, modelos, validação, métricas, termômetro | `src/v2/` (exceto `load.py`), `reports/v2/` |
| `testes` | testes escritos a partir da spec | `tests/v2/` |
| `auditor` | revisão independente ao fim de cada fase | nada |

Os arquivos em `.claude/agents/` foram escritos para a v1. Onde citarem `SPEC.md`, a base JST ou pastas da v1, valem a spec ativa e as pastas acima. Os limites de cada agente continuam valendo.

## Fluxo da v2

| Fase | Sequência |
|---|---|
| 1. Dados e amostra | `dados` → `auditor` → portão da seção 4 |
| 2. Alvo e variáveis | `testes` → `modelagem` → `auditor` |
| 3. Modelos e validação | `testes` → `modelagem` → `auditor` |
| 4. Termômetro | `testes` → `modelagem` → `auditor` |
| 5. Relatório e README | sessão principal → `auditor` |

- **Portão da Fase 1:** com menos de 30 crises avaliáveis em 15 países, pare e reveja o desenho com o Luciano. Nenhum modelo roda antes disso.
- **Antes da Fase 3:** os critérios da seção 7 da `SPEC_v2.md` precisam estar publicados em repositório remoto.
- Um commit por fase. Publicar em repositório remoto só com o ok do Luciano.
- Um agente por vez; as etapas dependem umas das outras.
- Ao delegar, informe a fase, os arquivos relevantes, o critério de aceite e as decisões já tomadas. O agente não vê esta conversa.
- Ao delegar ao `auditor`, não antecipe conclusões nem defenda o trabalho.
- Problema bloqueante volta ao agente responsável e passa por nova auditoria. Se persistir após duas rodadas, pare e leve ao Luciano.
- No fim de cada fase, apresente o resultado e o parecer do auditor e **pare**. A fase seguinte só começa com o ok dele.
- Tarefas pequenas, faça direto, sem delegar.

## Regras invioláveis

1. Nenhuma informação posterior a `t` entra em variável, padronização ou seleção de modelo.
2. Para prever a partir de `T`, treino somente com `t <= T-2` (com horizonte `h`, `t <= T-h`).
3. Nada de validação cruzada aleatória.
4. Nada de dado inventado, interpolado ou preenchido.
5. Toda especificação testada entra em `DECISIONS.md`, inclusive as que deram errado.
6. Teste que falha não é apagado nem afrouxado para passar.
7. A base bruta da JST não vai para o git. O mesmo vale para os arquivos brutos das demais fontes.

## Formato de entrega dos agentes

Feito / Arquivos alterados / Evidência (comandos e saídas) / Não feito ou incerto / Decisões que precisam do Luciano.
