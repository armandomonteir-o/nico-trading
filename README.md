<div align="center">

# nico-trading

**Motor quantitativo de trading algorítmico e backtesting em Python com Arquitetura Microkernel (Plug-ins) + Command Pattern, contabilidade em `Decimal`, ledger imutável e políticas de risco plugáveis.**

[![CI](https://github.com/armandomonteir-o/nico-trading/actions/workflows/ci.yml/badge.svg)](https://github.com/armandomonteir-o/nico-trading/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white)
![Type Checking: mypy strict](https://img.shields.io/badge/mypy-strict-blue?style=flat-square)
![Linter: Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?style=flat-square)
![Tests: Pytest](https://img.shields.io/badge/tests-pytest%2090%25%20cov-0A9EDC?style=flat-square)
![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)

[Arquitetura](docs/ARCHITECTURE.md) · [ADRs](docs/ADR/README.md) · [Specs](docs/specs/README.md) · [Roadmap](docs/ROADMAP.md) · [Runbook](docs/RUNBOOK.md) · [Segurança](SECURITY.md)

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
    CLI["CLI / Agendador"] --> CMD["Application (Command Pattern)"]
    CMD --> CORE["Microkernel Core (Domínio Puro · Decimal)"]
    CORE --> RISK["RiskPolicy (ATR | FixedStreak)"]
    CORE --> GUARD["HardLimitsGuard + KillSwitch"]
    CORE --> LEDGER["Ledger (Append-Only)"]
    CMD --> P1["Plug-in 1: Ações EUA (Alpaca 1d)"]
    CMD --> P2["Plug-in 2: Cripto (CCXT 4h/1d)"]
    LEDGER --> REPORT["Relatório HTML (Plotly)"]
```

- **Arquitetura Microkernel (Richards & Ford):** o núcleo (`domain/`) é mínimo, puro e estável; mercados entram como **plug-ins independentes** (começando por Ações EUA via Alpaca e estendendo para Cripto via CCXT sem alterar uma linha do Core).
- **Command Pattern (`application/`):** casos de uso explícitos (`CollectCandlesCommand`, `SelectUniverseCommand`, `RunBacktestCommand`) orquestram Core e plug-ins com a mesma engine no backtest e no paper trading.
- **Políticas de risco comparáveis:** `AtrVolatilityRiskPolicy` (volatilidade) e `FixedStreakRiskPolicy` (baseline fixo) rodam no mesmo histórico para comparação direta contra **Buy & Hold** (`SPY` / `BTC`).

Detalhes completos em [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Stack

| Camada | Escolha |
|---|---|
| Linguagem | Python 3.12+ |
| Contratos & Config | Pydantic v2 |
| Precisão financeira | `decimal.Decimal` |
| Arquitetura | Microkernel (Plug-ins) + Command Pattern |
| Plug-in 1 (Ações EUA) | Alpaca API (`alpaca-py`, Swing `1d`) |
| Plug-in 2 (Cripto) | CCXT (Binance + Testnet, `4h`/`1d`) |
| Persistência | SQLite (ledger append-only) |
| Visualização (Etapa 1) | Typer + Rich + Plotly HTML |
| Visualização (Etapa 2) | FastAPI + Next.js + TypeScript |
| Qualidade | Ruff, Mypy (`strict`), Pytest (`>=85%` cov) |

## Decisões de Arquitetura (ADRs)

Cada escolha técnica registra contexto, alternativas descartadas e trade-offs em [`docs/ADR/`](docs/ADR/README.md):

- [ADR-0001](docs/ADR/0001-python-como-linguagem-do-motor.md) — Python 3.12 como linguagem do motor *(familiaridade real + ecossistema quant; Rust descartado por curva cognitiva)*
- [ADR-0002](docs/ADR/0002-arquitetura-microkernel-command-pattern-e-engine-unica.md) — Arquitetura Microkernel (Plug-ins) + Command Pattern e engine única
- [ADR-0003](docs/ADR/0003-multi-mercado-plugins-acoes-eua-alpaca-e-cripto-ccxt.md) — Multi-mercado via Plug-ins *(Ações EUA/Alpaca `1d` primeiro → Cripto/CCXT depois)*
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
