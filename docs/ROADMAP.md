# Roadmap — nico-trading

Cada fase possui um **critério objetivo de pronto** (*Definition of Done*). Nenhuma fase avança sem testes verdes e revisão guiada.

## Fase 0 — Fundação de Engenharia (concluída)
- Arquitetura **Microkernel (Plug-ins) + Command Pattern** (`domain`, `application`, `adapters`, `cli`).
- ADRs `0001`–`0006` documentando linguagem, arquitetura, estratégia multi-mercado (Ações EUA/Alpaca → Cripto/CCXT), precisão, risco e visualização.
- Núcleo de domínio puro: `models.py` (`Decimal`), `InMemoryLedger` (*append-only* e idempotente), `AtrVolatilityRiskPolicy`, `FixedStreakRiskPolicy`, `HardLimitsGuard` e `KillSwitch`.
- CI no GitHub Actions (`ruff`, `mypy --strict`, `pytest >= 85%`), `CHANGELOG.md`, `docs/RUNBOOK.md`, `docs/specs/`, `SECURITY.md`, Dependabot e templates de PR/Issue.

## Fase 1 — Coleta de Dados e Universo: Ações EUA + Fallback + SQLite (em andamento — 2/5)
- [x] **#3** — Cache SQLite idempotente gravando `Decimal` como `TEXT` exato (`SqliteCandleRepository`).
- [x] **#4** — Plug-in de laboratório sem API key (`YahooLabMarketDataAdapter`) + `FallbackMarketDataAdapter` bloqueado em modo `LIVE`.
- [ ] **#14** — Plug-in oficial de Ações dos EUA (`AlpacaMarketDataAdapter`, candles `1d`).
- [ ] **#5** — Seletor objetivo de 5 ativos líquidos **sem *look-ahead bias*** + relatório auditável.
- [ ] **#6** — CLI (`Typer`/`Rich`) + **Command Pattern** (`CollectCandlesCommand`, `SelectUniverseCommand`).
- **Pronto quando:** 2+ anos de candles `1d` salvos localmente de forma idempotente, relatório dos 5 ativos gerado, testes determinísticos sem rede e Release **`v0.1.0`** publicada.

## Fase 2 — Motor de Backtest Event-Driven e Benchmarks (`#7`, `#8`, `#9`)
- **Entregáveis:** `TradingEngine` + `PaperBrokerAdapter` (taxas + slippage + execução no `open` de `t+1`) + primeira estratégia swing + comparativo `ATR` vs. `FixedStreak` vs. `Buy & Hold` (`SPY`) + relatório HTML interativo (`Plotly`).
- **Pronto quando:** backtest reproduzível em 2+ anos com Sharpe, Sortino, Max Drawdown, Win Rate, Profit Factor, validação *walk-forward* (*out-of-sample*) e vídeo/GIF no `README.md`.

## Fase 3 — Paper Trading Contínuo (`#10`)
- **Entregáveis:** execução agendada (Linux `systemd`/cron e passo a passo Windows) com lock de instância, reconciliação, logs estruturados JSON e relatório diário automático.
- **Pronto quando:** 4+ semanas rodando sem duplicação de ordens, `KillSwitch` validado e desvio medido frente ao backtest.

## Fase 4 — Extensão Microkernel: Plug-in Cripto (`CCXT`) e Testnet (`#11`)
- **Entregáveis:** adicionar o **Plug-in 2 (Cripto via CCXT `4h`/`1d` + Binance Testnet)** sem alterar uma única linha de `domain/`, com ordens stop/OCO na corretora e reconciliação na inicialização.
- **Regra:** modo `live` só entra após validação longa em paper/testnet e confirmação manual explícita.

## Fase 5 — Camada Fullstack para Portfólio (`#12`)
- **Entregáveis:** API `FastAPI` expondo ledger, backtests e métricas + Dashboard em `Next.js` + `TypeScript` (curva de capital, comparativo `ATR vs FixedStreak vs Buy & Hold`, eventos do ledger e status do kill switch) + `docs/INTERVIEW.md`.
- **Pronto quando:** demo publicada ou vídeo/GIF real no `README.md` + testes end-to-end.
