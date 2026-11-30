# Architecture Decision Records (ADRs)

Registro cronológico das decisões arquiteturais do `nico-trading`, incluindo **contexto**, **alternativas descartadas** e **trade-offs assumidos**.

| ADR | Decisão | Status | Data |
|---|---|---|---|
| [ADR-0001](0001-python-como-linguagem-do-motor.md) | Python 3.12 como linguagem do motor quantitativo | Aceito | 2026-11-30 |
| [ADR-0002](0002-arquitetura-hexagonal-e-engine-unica.md) | Arquitetura Hexagonal e engine única (backtest = paper = live) | Aceito | 2026-11-30 |
| [ADR-0003](0003-cripto-ccxt-e-swing-trade-4h-1d.md) | Cripto via CCXT e horizonte Swing Trade (4h / 1d) | Aceito | 2026-11-30 |
| [ADR-0004](0004-decimal-ledger-imutavel-e-idempotencia.md) | Precisão com Decimal, Ledger imutável e Idempotência | Aceito | 2026-11-30 |
| [ADR-0005](0005-politica-de-risco-plugavel-atr-vs-fixa.md) | Política de risco plugável (Quant ATR vs. Fixa com Streak) | Aceito | 2026-11-30 |
| [ADR-0006](0006-visualizacao-em-duas-etapas-cli-plotly-depois-nextjs.md) | Visualização em duas etapas (CLI+Plotly → FastAPI+Next.js) | Aceito | 2026-11-30 |

## Quando escrever um novo ADR

Sempre que uma mudança introduzir ou alterar:
- fonte de dados, exchange ou modelo de persistência;
- regra contábil, modelo de custos/slippage ou invariante de risco;
- fronteira entre camadas ou novo adaptador de entrada/saída.
