# Roadmap — nico-trading

Cada fase tem um **critério objetivo de pronto**. Uma fase só avança depois de validada por testes e revisão.

## Fase 0 — Fundação de Engenharia (concluída)
- Estrutura Hexagonal (`domain`, `application`, `adapters`, `cli`).
- ADRs 0001–0006 documentando linguagem, mercado, horizonte, precisão, risco e visualização.
- Núcleo de domínio puro: modelos em `Decimal`, `Ledger` imutável com idempotência, `AtrVolatilityRiskPolicy`, `FixedStreakRiskPolicy`, `HardLimitsGuard` e `KillSwitch`.
- CI no GitHub Actions rodando `ruff`, `mypy --strict` e `pytest` com cobertura mínima de 85%.

## Fase 1 — Coleta de Dados e Seleção de Universo (CCXT + SQLite)
- **Fazer:** adaptador `CcxtMarketDataAdapter` (Binance pública), cache local em SQLite e script de seleção de 5 ativos líquidos sem *look-ahead bias* (critérios objetivos: volume, liquidez, histórico mínimo, regime de volatilidade).
- **Pronto quando:** 2+ anos de candles `4h` e `1d` salvos localmente de forma idempotente + relatório objetivo dos 5 ativos + testes com adaptador fake.

## Fase 2 — Motor de Backtest Event-Driven e Benchmarks
- **Fazer:** `TradingEngine` + `PaperBrokerAdapter` com modelagem de taxa maker/taker e slippage + execução no `open` do candle seguinte + primeira estratégia simples (ex.: rompimento/tendência + filtro de regime) + comparação obrigatória `ATR` vs. `FixedStreak` vs. `Buy & Hold`.
- **Pronto quando:** backtest reproduzível em 2+ anos gerando relatório HTML interativo (`Plotly`) com Sharpe, Sortino, Max Drawdown, Win Rate, Profit Factor e validação *walk-forward* (*out-of-sample*).

## Fase 3 — Paper Trading Contínuo (Forward-Testing)
- **Fazer:** execução agendada (Linux `systemd`/cron e passo a passo Windows) com lock de instância, reconciliação de ledger, logs estruturados JSON e relatório diário automático.
- **Pronto quando:** 4+ semanas de paper trading rodando sem duplicação de ordens, com `KillSwitch` testado na prática e métricas comparadas ao backtest.

## Fase 4 — Testnet / Integração de Corretora (Opcional)
- **Fazer:** adaptador `BinanceTestnetAdapter` via `CCXT`, ordens OCO/stop no lado da corretora e reconciliação de saldo/posição na inicialização.
- **Regra:** modo `live` só entra após validação longa em testnet e confirmação manual explícita.

## Fase 5 — Camada Fullstack para Portfólio
- **Fazer:** API `FastAPI` expondo ledger, métricas e comparações de backtest + Dashboard em `Next.js` + `TypeScript` (curva de capital, comparativo de políticas de risco e log de eventos do ledger).
- **Pronto quando:** demo publicada ou GIF/vídeo real no README + testes end-to-end básicos.
