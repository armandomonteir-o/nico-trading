# Roadmap — nico-trading

Cada fase possui um **critério objetivo de pronto** (*Definition of Done*). Nenhuma fase avança sem testes verdes e revisão.

## Fase 0 — Fundação de Engenharia (concluída)
- Arquitetura Hexagonal (`domain`, `application`, `adapters`, `cli`).
- ADRs 0001–0006 documentando linguagem, mercado, horizonte, precisão, risco e visualização.
- Núcleo de domínio puro: `models.py` (`Decimal`), `InMemoryLedger` (append-only e idempotente), `AtrVolatilityRiskPolicy`, `FixedStreakRiskPolicy`, `HardLimitsGuard` e `KillSwitch`.
- CI no GitHub Actions (`ruff`, `mypy --strict`, `pytest` com cobertura `>= 85%`), Runbook, Security Policy e templates de PR/Issue.

## Fase 1 — Coleta de Dados e Seleção de Universo (CCXT + SQLite)
- **Entregáveis:** adaptador `CcxtMarketDataAdapter` (Binance pública), cache local em SQLite e seleção objetiva de 5 ativos líquidos **sem *look-ahead bias***.
- **Pronto quando:** 2+ anos de candles `4h` e `1d` salvos localmente de forma idempotente + relatório dos 5 ativos + testes com adaptador fake.

## Fase 2 — Motor de Backtest Event-Driven e Benchmarks
- **Entregáveis:** `TradingEngine` + `PaperBrokerAdapter` (taxas maker/taker + slippage + execução no `open` de `t+1`) + primeira estratégia simples + comparativo `ATR` vs. `FixedStreak` vs. `Buy & Hold`.
- **Pronto quando:** backtest reproduzível em 2+ anos gerando relatório HTML interativo (`Plotly`) com Sharpe, Sortino, Max Drawdown, Win Rate, Profit Factor e validação *walk-forward* (*out-of-sample*).

## Fase 3 — Paper Trading Contínuo (Forward-Testing)
- **Entregáveis:** execução agendada (Linux `systemd`/cron e passo a passo Windows) com lock de instância, reconciliação, logs estruturados JSON e relatório diário automático.
- **Pronto quando:** 4+ semanas rodando sem duplicação de ordens, com `KillSwitch` validado e desvio medido em relação ao backtest.

## Fase 4 — Testnet / Integração de Corretora (Opcional)
- **Entregáveis:** `BinanceTestnetAdapter` via `CCXT`, ordens stop/OCO na corretora e reconciliação na inicialização.
- **Regra:** modo `live` só entra após validação longa em testnet e confirmação manual explícita.

## Fase 5 — Camada Fullstack para Portfólio
- **Entregáveis:** API `FastAPI` expondo ledger, backtests e métricas + Dashboard em `Next.js` + `TypeScript` (curva de capital, comparativo `ATR vs FixedStreak vs Buy & Hold`, eventos do ledger e status do kill switch).
- **Pronto quando:** demo publicada ou GIF/vídeo real no README + testes end-to-end.
