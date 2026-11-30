# Arquitetura — nico-trading

Este documento descreve a arquitetura, os limites de camada, o fluxo de execução e as invariantes que o `nico-trading` impõe por construção. As motivações e trade-offs de cada escolha vivem em [`docs/ADR/`](ADR/README.md).

---

## 1. Estilo Arquitetural: Microkernel (Plug-ins) + Command Pattern

Inspirado em *Fundamentos da Arquitetura de Software* (Mark Richards & Neal Ford), o sistema separa um **Core System mínimo e puro** de **Plug-ins de Mercado** independentes, orquestrados por comandos explícitos (*Command Pattern*) na camada de aplicação:

```mermaid
flowchart TB
    subgraph In["Adaptadores de Entrada"]
        CLI["CLI (Typer/Rich)"]
        CRON["Agendador (systemd / cron / Windows)"]
        API["FastAPI (Etapa 2)"]
    end

    subgraph App["Aplicação (Command Pattern)"]
        CMD["Commands (Collect / Select / Backtest)"]
        ENG["TradingEngine (Event-Driven)"]
    end

    subgraph Dom["Microkernel Core — Domínio Puro (Zero I/O)"]
        MOD["Models (Pydantic + Decimal)"]
        PRT["Ports (Protocols)"]
        STR["StrategyPort"]
        RSK["RiskPolicy (ATR | FixedStreak)"]
        GRD["HardLimitsGuard + KillSwitch"]
        LDG["InMemoryLedger (Append-Only)"]
    end

    subgraph Out["Plug-ins e Adaptadores de Saída"]
        FBK["FallbackMarketDataAdapter (trava em LIVE)"]
        ALP["Plug-in 1: Alpaca (Ações EUA 1d)"]
        YAH["Plug-in Lab: YahooLab (sem API key)"]
        CCXT["Plug-in 2: CCXT (Cripto 4h/1d)"]
        BRK["PaperBroker / TestnetBroker"]
        SQL["SQLite Cache & Ledger (TEXT)"]
        CLK["SystemClock / FakeClock"]
        PLT["Relatório HTML (Plotly)"]
    end

    CLI --> CMD
    CRON --> CMD
    API --> CMD
    CMD --> ENG

    ENG --> STR
    ENG --> RSK
    ENG --> GRD
    ENG --> LDG

    CMD --> FBK
    FBK --> ALP
    FBK --> YAH
    CMD --> CCXT
    ENG --> BRK
    CMD --> SQL
    ENG --> CLK
    SQL --> PLT
```

### Regra de dependência
- `domain/` **não importa nada** de `application/`, `adapters/`, `cli/`, rede, banco de dados ou relógio do sistema.
- `application/` depende apenas das interfaces (`Protocol`) definidas em `domain/ports.py`.
- `adapters/` implementa os protocolos do domínio e isola bibliotecas externas (`ccxt`, `sqlite3`, `plotly`).

---

## 2. Fluxo de decisão de uma operação (Pipeline de Risco)

Toda decisão de entrada atravessa uma cadeia auditável onde **cada recusa gera motivo e regra acionada**:

```mermaid
sequenceDiagram
    participant Data as MarketDataPort
    participant Strat as StrategyPort
    participant Risk as RiskPolicy
    participant Guard as HardLimitsGuard
    participant Broker as BrokerPort
    participant Ledger as LedgerPort

    Data->>Strat: Candles fechados até t
    Strat-->>Risk: Signal (ação, preço ref., ATR)
    Risk-->>Guard: RiskDecision (qty, stop_loss_price)
    Guard->>Guard: KillSwitch + Circuit Breakers + Tetos rígidos
    alt Aprovado
        Guard->>Broker: OrderRequest (com client_order_id)
        Broker-->>Ledger: Fill confirmado (candle t+1 open + taxa + slippage)
        Ledger->>Ledger: Append idempotente (Decimal)
    else Bloqueado
        Guard-->>Ledger: Log estruturado da regra acionada
    end
```

---

## 3. Invariantes de Engenharia (o que o sistema nunca viola)

1. **Zero `float` na contabilidade:** todo valor monetário, quantidade, taxa e percentual no domínio usa `decimal.Decimal` com arredondamento explícito (`ROUND_DOWN` em quantidades e stops).
2. **Idempotência de execução:** toda ordem carrega `client_order_id`. Aplicar o mesmo `Fill` duas vezes no ledger retorna `False` e não altera caixa nem posição.
3. **Sem *look-ahead bias*:** estratégias só enxergam candles fechados até `t`; execuções simuladas ocorrem no `open` de `t+1` já descontando taxa e slippage.
4. **Hard Limits acima da estratégia:** `HardLimitsGuard` e `KillSwitch` rodam **depois** da `RiskPolicy`. Nenhuma estratégia consegue contornar perda máxima diária, queda do benchmark, limite de ordens/dia, valor máximo por ordem ou arquivo sentinela `STOP`.
5. **Tempo injetável:** todo acesso ao relógio passa por `Clock` (`SystemClock` em UTC na produção, `FakeClock` nos testes).

---

## 4. Comparativo de Políticas de Risco

O domínio expõe o protocolo `RiskPolicy` com duas implementações oficiais comparáveis no mesmo backtest:

- **`AtrVolatilityRiskPolicy` (padrão quant):** calcula o stop como múltiplo do ATR (`k × ATR`) e dimensiona a quantidade para arriscar uma fração constante do equity (`(equity × risk%) / stop_distance`), respeitando um teto de alocação por ativo (`max_position_pct`).
- **`FixedStreakRiskPolicy` (baseline comparativo):** stop percentual fixo (2%), alocação base fixa (10%), trailing stop de meta diária (+2% protegendo 50% do pico), meia-mão após perda sem colchão ≥ 1,5% e parada após 2 perdas seguidas.

---

## 5. Qualidade e Verificação Contínua

O pipeline de CI ([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)) valida em todo push e pull request:
- **Lint e estilo:** `ruff check`
- **Tipagem estrita:** `mypy --strict` com plugin `pydantic.mypy`
- **Testes determinísticos:** `pytest` com cobertura mínima obrigatória de **85%**
