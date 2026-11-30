# Arquitetura — nico-trading

O `nico-trading` segue **Arquitetura Hexagonal (Ports & Adapters)** com núcleo 100% puro e orientado a eventos. A regra central é que **o mesmo motor de estratégia, risco e contabilidade** executa tanto no backtest histórico quanto no paper trading e na testnet/exchange.

## Diagrama de camadas

```mermaid
flowchart LR
    subgraph AdaptersIn["Adaptadores de Entrada"]
        CLI["CLI (Typer/Rich)"]
        SCHED["Agendador (cron/systemd/Task Scheduler)"]
        API["FastAPI (Etapa 2)"]
    end

    subgraph App["Camada de Aplicação"]
        ENGINE["TradingEngine (Event-Driven)"]
    end

    subgraph Domain["Núcleo de Domínio (100% Puro)"]
        MODELS["Models (Decimal + Pydantic)"]
        STRAT["StrategyPort"]
        RISK["RiskPolicy (ATR / FixedStreak)"]
        GUARD["HardLimitsGuard + KillSwitch"]
        LEDGER["Ledger (Append-Only)"]
    end

    subgraph AdaptersOut["Adaptadores de Saída"]
        DATA["CCXT MarketData"]
        BROKER["PaperBroker / TestnetBroker"]
        DB["SQLite Ledger"]
        REPORT["Relatório HTML (Plotly)"]
        CLOCK["SystemClock / FakeClock"]
    end

    CLI --> ENGINE
    SCHED --> ENGINE
    API --> ENGINE

    ENGINE --> STRAT
    ENGINE --> RISK
    ENGINE --> GUARD
    ENGINE --> LEDGER

    ENGINE --> DATA
    ENGINE --> BROKER
    ENGINE --> DB
    ENGINE --> CLOCK
    DB --> REPORT
```

## Invariantes arquiteturais

1. **Domínio sem I/O:** nada dentro de `src/nico_trading/domain/` importa rede, SQLite, variáveis de ambiente ou `datetime.now()`.
2. **Dinheiro sempre em `Decimal`:** preços, quantidades, taxas e saldos nunca usam `float` no domínio ou na persistência.
3. **Execução sem *look-ahead bias*:** sinais gerados no fechamento do candle `t` só podem ser executados a partir da abertura do candle `t+1`, já descontando taxa e slippage.
4. **Hard Limits acima da estratégia:** nenhuma estratégia ou política de risco pode burlar `HardLimitsGuard` nem `KillSwitch`.
5. **Idempotência:** toda ordem tem `client_order_id` único; aplicar o mesmo `Fill` duas vezes no ledger não altera o estado.
