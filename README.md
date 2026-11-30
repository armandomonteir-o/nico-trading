# nico-trading

Motor quantitativo de trading algorítmico e backtesting em Python construído com **Arquitetura Hexagonal**, contabilidade em `Decimal`, **ledger imutável (append-only)** e **políticas de risco plugáveis**.

> **Aviso importante:** este é um projeto de **engenharia de software e pesquisa quantitativa** voltado para aprendizado, validação estatística e portfólio. Trading algorítmico não garante lucro — nenhuma estratégia deve operar capital real sem meses de validação *out-of-sample* e *forward-testing*.

## Por que este projeto existe

A maioria dos scripts de trading de varejo falha não apenas pela estratégia, mas por bugs silenciosos de engenharia:
- **Strategy drift:** código de backtest diferente do código que opera ao vivo.
- **Look-ahead bias:** selecionar ativos olhando o retorno passado e testar neles mesmos.
- **Dinheiro em `float`:** erros de arredondamento que quebram reconciliação de saldo.
- **Cron sem idempotência:** ordens duplicadas quando um job atrasa ou reinicia.
- **Risco sem volatilidade:** stop percentual fixo que ignora o regime do ativo.

O `nico-trading` foi desenhado desde o primeiro commit para resolver esses problemas de forma explícita, testável e documentada.

## Decisões de Arquitetura (ADRs)

Todas as escolhas técnicas e seus trade-offs estão registrados em [`docs/adr/`](docs/adr/):

- [ADR-0001 — Python 3.12 como linguagem do motor](docs/adr/0001-python-como-linguagem-do-motor.md) *(Python vs. Rust/C++/TypeScript/Go)*
- [ADR-0002 — Arquitetura Hexagonal e engine única](docs/adr/0002-arquitetura-hexagonal-e-engine-unica.md)
- [ADR-0003 — Cripto via CCXT e Swing Trade (4h / 1d)](docs/adr/0003-cripto-ccxt-e-swing-trade-4h-1d.md)
- [ADR-0004 — Precisão com Decimal, Ledger imutável e Idempotência](docs/adr/0004-decimal-ledger-imutavel-e-idempotencia.md)
- [ADR-0005 — Política de risco plugável (Quant ATR vs. Fixa com Streak)](docs/adr/0005-politica-de-risco-plugavel-atr-vs-fixa.md)
- [ADR-0006 — Visualização em duas etapas (CLI + Plotly → FastAPI + Next.js)](docs/adr/0006-visualizacao-em-duas-etapas-cli-plotly-depois-nextjs.md)

Veja também [Arquitetura detalhada](docs/architecture.md) e [Roadmap por fases](docs/roadmap.md).

## Estrutura do repositório

```text
src/nico_trading/
├── domain/        # 100% puro: modelos Decimal, Ledger, RiskPolicy, HardLimitsGuard, KillSwitch
├── application/   # Motor event-driven e casos de uso
├── adapters/      # CCXT, SQLite, PaperBroker, Clock, Plotly
└── cli/           # Interface de linha de comando (Typer/Rich)
tests/
└── unit/          # Testes determinísticos das regras financeiras e de risco
```

## Como rodar localmente

```bash
# Cria virtualenv e instala dependências de desenvolvimento
make install

# Roda lint (ruff), tipagem estrita (mypy --strict) e testes com cobertura (pytest)
make check
```

## Qualidade e CI

Todo push e pull request passa automaticamente por [`.github/workflows/ci.yml`](.github/workflows/ci.yml):
- **Lint:** `ruff check`
- **Tipagem estrita:** `mypy --strict` (com plugin `pydantic.mypy`)
- **Testes:** `pytest` com cobertura mínima de **85%**
