# Runbook Operacional — nico-trading

Guia prático de operação, emergência e diagnóstico de incidentes para ambientes de paper trading, testnet e (eventualmente) produção.

---

## 1. Botão de Emergência (Kill Switch)

O sistema bloqueia **imediatamente** qualquer nova ordem se o arquivo sentinela `STOP` existir na raiz do projeto (ou no caminho definido em `NICO_KILL_SWITCH_PATH`).

### Acionar parada imediata

```bash
# Linux / macOS
touch STOP

# Windows (PowerShell)
New-Item -Path .\STOP -ItemType File
```

### Retomar operação após auditoria

1. Verifique logs e concilie saldo/posições entre o ledger local e a exchange.
2. Confirme a causa do incidente e registre o ocorrido.
3. Remova o arquivo sentinela:

```bash
rm STOP
```

---

## 2. Circuit Breakers Automáticos

Mesmo sem intervenção humana, o `HardLimitsGuard` bloqueia novas entradas quando qualquer limite rígido é atingido:

- **`daily_circuit_breaker`:** queda da carteira no dia `<= -3%` (configurável).
- **`benchmark_circuit_breaker`:** queda do ativo de referência (ex.: BTC) no dia `<= -2%`.
- **`max_orders_per_day`:** número máximo de ordens executadas no dia atingido.
- **`max_order_notional`:** valor financeiro de uma única ordem acima do teto rígido.

---

## 3. Checklist de Diagnóstico de Incidentes

### Suspeita de ordem duplicada
1. Verifique o `client_order_id` no ledger local.
2. O ledger é idempotente por construção: dois `Fill`s com o mesmo `client_order_id` nunca alteram o saldo duas vezes.
3. Se houver divergência na exchange (testnet/live), acione `touch STOP` e reconcilie manualmente antes de religar.

### Divergência entre saldo local e exchange
1. Acione `touch STOP`.
2. Compare a soma de `fills` no ledger SQLite com o histórico de trades da exchange.
3. Verifique se houve movimentação manual fora do robô (depósito, saque ou ordem manual) ou taxa cobrada em outro ativo (ex.: BNB).

---

## 4. Verificação de Saúde Local

```bash
make check
```

Deve retornar `0` em lint (`ruff`), tipagem (`mypy --strict`) e testes (`pytest` com cobertura `>= 85%`).
