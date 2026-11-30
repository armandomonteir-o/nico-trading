# ADR-0004: Precisão com Decimal, Ledger imutável (append-only) e Idempotência

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

Sistemas financeiros que guardam saldo e preço em `float` acumulam erros binários de ponto flutuante (`0.1 + 0.2 != 0.3`), o que faz a reconciliação com a corretora falhar.

Além disso, scripts disparados por agendador (`cron` / `systemd` / Agendador do Windows) podem rodar duas vezes por atraso de rede, reiniciar no meio de uma ordem ou perder estado em memória — gerando **ordens duplicadas** ou **perda do histórico de perdas seguidas**.

## Decisão

1. **`Decimal` obrigatório no domínio financeiro:** todo preço, quantidade, taxa, saldo, PnL e percentual de risco usa `decimal.Decimal` (nunca `float`). `float` só é permitido na fronteira de gráficos/bibliotecas estatísticas externas, depois que a contabilidade já está fechada.
2. **Ledger imutável (*append-only*):** cada execução confirmada (`Fill`) é gravada como evento imutável. Posições abertas, caixa disponível, PnL realizado e drawdown são **derivados** do ledger — nunca mutados "por fora".
3. **Idempotência por ordem (`client_order_id`):** toda ordem nasce com uma chave determinística de idempotência. Registrar ou enviar a mesma `client_order_id` duas vezes é um *no-op* seguro (nunca duplica posição nem distorce saldo).
4. **Reconciliação e lock de execução:** adaptadores de execução verificam divergência entre o ledger local e a corretora antes de operar; se divergir, o sistema entra em modo bloqueado.

## Trade-offs assumidos

- **`Decimal` é mais lento que `float`:** irrelevante para contabilidade de ordens e gestão de risco em swing trade (centenas de operações, não milhões de ticks por segundo).
- **Mais rigor na serialização (JSON/SQLite):** valores `Decimal` são armazenados como `TEXT` exato (string decimal), nunca como `REAL` no SQLite.
