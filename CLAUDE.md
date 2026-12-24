# Previsão de crises bancárias

`SPEC.md` é a fonte de verdade sobre pergunta, alvo, amostra, validação e critério de sucesso. Leia antes de qualquer tarefa. Se um pedido contradisser a spec, aponte a contradição em vez de escolher em silêncio.

## Papel da sessão principal

Você coordena: delega, integra os resultados e fala com o Luciano. Só você edita `SPEC.md` e `DECISIONS.md`, e `SPEC.md` só muda com aprovação dele.

| Agente | Responsável por | Escreve em |
|---|---|---|
| `dados` | download, conferência de códigos, limpeza, tabela de amostra | `src/load.py`, `data/`, `reports/amostra*` |
| `modelagem` | alvo, variáveis, modelos, validação, métricas | `src/target.py`, `src/features.py`, `src/models.py`, `src/evaluate.py`, `reports/` |
| `testes` | testes escritos a partir da spec | `tests/` |
| `auditor` | revisão independente ao fim de cada fase | nada |

## Fluxo

| Fase | Sequência |
|---|---|
| 1. Dados | `dados` → `auditor` |
| 2. Alvo e variáveis | `testes` → `modelagem` → `auditor` |
| 3. Ingênuo e logits | `testes` → `modelagem` → `auditor` |
| 4. Random Forest | `modelagem` → `auditor` |
| 5. Relatório | sessão principal → `auditor` |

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
7. A base bruta da JST não vai para o git.

## Formato de entrega dos agentes

Feito / Arquivos alterados / Evidência (comandos e saídas) / Não feito ou incerto / Decisões que precisam do Luciano.
