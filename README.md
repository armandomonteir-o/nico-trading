<div align="center">

# nico-trading

**Motor quantitativo de trading algorítmico e backtesting em Python com Arquitetura Hexagonal, contabilidade em `Decimal`, ledger imutável e políticas de risco plugáveis.**

[![CI](https://github.com/armandomonteir-o/nico-trading/actions/workflows/ci.yml/badge.svg)](https://github.com/armandomonteir-o/nico-trading/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white)
![Type Checking: mypy strict](https://img.shields.io/badge/mypy-strict-blue?style=flat-square)
![Linter: Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?style=flat-square)
![Tests: Pytest](https://img.shields.io/badge/tests-pytest%2090%25%20cov-0A9EDC?style=flat-square)
![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)

[Arquitetura](docs/ARCHITECTURE.md) · [ADRs](docs/ADR/README.md) · [Roadmap](docs/ROADMAP.md) · [Runbook](docs/RUNBOOK.md) · [Segurança](SECURITY.md)

</div>

---

> **Aviso de escopo:** este é um projeto de **engenharia de software e pesquisa quantitativa** voltado para estudo, validação estatística e portfólio. Trading algorítmico não garante retorno financeiro; nenhuma estratégia deve operar capital real sem validação longa *out-of-sample* e *forward-testing*.

## O problema que este projeto resolve

A maioria dos bots de trading de varejo falha antes mesmo da estratégia, por defeitos clássicos de engenharia:

- **Strategy drift:** backtest em um notebook separado do código que opera ao vivo.
- **Look-ahead bias:** escolher os "melhores ativos" olhando o passado e testar a estratégia neles mesmos.
- **Dinheiro em `float`:** acúmulo de erro binário (`0.1 + 0.2 != 0.3`) quebrando reconciliação de saldo.
- **Jobs sem idempotência:** ordens duplicadas quando um agendamento atrasa ou o processo reinicia.
- **Stop fixo sem volatilidade:** stop de 2% ignorando o regime do ativo e gerando *whipsaws* constantes.

O `nico-trading` foi desenhado desde o primeiro commit para eliminar cada uma dessas classes de falha no núcleo de domínio.

## Visão arquitetural

```mermaid
flowchart LR
    CLI["CLI / Agendador"] --> ENGINE["TradingEngine (Event-Driven)"]
    ENGINE --> STRAT["StrategyPort"]
    ENGINE --> RISK["RiskPolicy (ATR | FixedStreak)"]
    ENGINE --> GUARD["HardLimitsGuard + KillSwitch"]
    ENGINE --> LEDGER["Ledger (Append-Only · Decimal)"]
    ENGINE --> DATA["CCXT MarketData"]
    ENGINE --> BROKER["Paper / Testnet Broker"]
    LEDGER --> REPORT["Relatório HTML (Plotly)"]
```

- **Núcleo 100% puro (`domain/`):** zero I/O, zero rede, zero `datetime.now()` — testes determinísticos em milissegundos.
- **Engine única:** exatamente o mesmo código de estratégia, risco e ledger roda no backtest, no paper trading e na testnet.
- **Políticas de risco comparáveis:** `AtrVolatilityRiskPolicy` (padrão quant) e `FixedStreakRiskPolicy` rodam sob o mesmo backtest para comparação direta contra **Buy & Hold**.

Detalhes completos em [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Stack

| Camada | Escolha |
|---|---|
| Linguagem | Python 3.12+ |
| Contratos & Config | Pydantic v2 |
| Precisão financeira | `decimal.Decimal` |
| Dados & Exchange | CCXT (Binance + Testnet) |
| Persistência | SQLite (ledger append-only) |
| Visualização (Etapa 1) | Typer + Rich + Plotly HTML |
| Visualização (Etapa 2) | FastAPI + Next.js + TypeScript |
| Qualidade | Ruff, Mypy (`strict`), Pytest (`>=85%` cov) |

## Decisões de Arquitetura (ADRs)

Cada escolha técnica registra contexto, alternativas descartadas e trade-offs em [`docs/ADR/`](docs/ADR/README.md):

- [ADR-0001](docs/ADR/0001-python-como-linguagem-do-motor.md) — Python 3.12 como linguagem do motor *(vs. Rust, C++, Go e TypeScript)*
- [ADR-0002](docs/ADR/0002-arquitetura-hexagonal-e-engine-unica.md) — Arquitetura Hexagonal e engine única *(zero strategy drift)*
- [ADR-0003](docs/ADR/0003-cripto-ccxt-e-swing-trade-4h-1d.md) — Cripto via CCXT e Swing Trade `4h`/`1d` *(vs. yfinance, B3 e intraday)*
- [ADR-0004](docs/ADR/0004-decimal-ledger-imutavel-e-idempotencia.md) — `Decimal`, ledger imutável e idempotência por `client_order_id`
- [ADR-0005](docs/ADR/0005-politica-de-risco-plugavel-atr-vs-fixa.md) — `RiskPolicy` plugável (`ATR` vs. `FixedStreak`) + `HardLimitsGuard` + `KillSwitch`
- [ADR-0006](docs/ADR/0006-visualizacao-em-duas-etapas-cli-plotly-depois-nextjs.md) — Visualização em duas etapas *(CLI/Plotly → FastAPI + Next.js)*

## Quickstart

```bash
git clone https://github.com/armandomonteir-o/nico-trading.git
cd nico-trading

# Cria o ambiente virtual (.venv) e instala dependências de desenvolvimento
make install

# Roda lint (ruff), tipagem estrita (mypy --strict) e testes com cobertura (pytest)
make check
```

Saída esperada:

```text
All checks passed!
Success: no issues found in 13 source files
9 passed in 0.33s (90% coverage)
```

## Estrutura do repositório

```text
nico-trading/
├── .github/                  # CI (GitHub Actions), Dependabot, templates de Issue e PR
├── docs/
│   ├── ADR/                  # Architecture Decision Records (0001–0006)
│   ├── ARCHITECTURE.md       # Camadas, invariantes, fluxo de eventos e modelo de dados
│   ├── ROADMAP.md            # Fases com critérios objetivos de pronto
│   └── RUNBOOK.md            # Operação, Kill Switch (STOP) e resposta a incidentes
├── src/nico_trading/
│   ├── domain/               # Núcleo puro: models, ports, ledger, risk, hard limits
│   ├── application/          # Motor event-driven e casos de uso
│   ├── adapters/             # CCXT, SQLite, PaperBroker, Clock, Plotly
│   └── cli/                  # Interface de linha de comando
└── tests/unit/               # Testes determinísticos (sem rede nem relógio real)
```

## Contribuição e Segurança

- Guia de contribuição e convenções de commit: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- Política de segurança, credenciais e botão de emergência: [`SECURITY.md`](SECURITY.md)
- Licença: [MIT](LICENSE)
