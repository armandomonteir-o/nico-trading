# Architecture Decision Records (ADRs)

Registro cronológico das decisões arquiteturais do `nico-trading`, incluindo **contexto**, **alternativas descartadas** e **trade-offs assumidos**.

| ADR | Decisão | Status | Data |
|---|---|---|---|
| [ADR-0001](0001-python-como-linguagem-do-motor.md) | Python 3.12 como linguagem do motor (familiaridade + ecossistema quant) | Aceito | 2026-11-30 |
| [ADR-0002](0002-arquitetura-microkernel-command-pattern-e-engine-unica.md) | Arquitetura Microkernel (Plug-ins) + Command Pattern e engine única | Aceito | 2026-11-30 |
| [ADR-0003](0003-multi-mercado-plugins-acoes-eua-alpaca-e-cripto-ccxt.md) | Multi-mercado via Plug-ins (Ações EUA/Alpaca `1d` → Cripto/CCXT) | Aceito | 2026-11-30 |
| [ADR-0004](0004-decimal-ledger-imutavel-e-idempotencia.md) | Precisão com Decimal, Ledger imutável e Idempotência | Aceito | 2026-11-30 |
| [ADR-0005](0005-politica-de-risco-plugavel-atr-vs-fixa.md) | Política de risco plugável (Quant ATR vs. Fixa com Streak) | Aceito | 2026-11-30 |
| [ADR-0006](0006-visualizacao-em-duas-etapas-cli-plotly-depois-nextjs.md) | Visualização em duas etapas (CLI+Plotly → FastAPI+Next.js) | Aceito | 2026-11-30 |

## Quando escrever um novo ADR

Sempre que uma mudança introduzir ou alterar:
- fonte de dados, mercado/plug-in ou modelo de persistência;
- regra contábil, modelo de custos/slippage ou invariante de risco;
- fronteira entre camadas ou novo adaptador de entrada/saída.
