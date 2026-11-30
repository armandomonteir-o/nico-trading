# Changelog

Todas as mudanças relevantes deste projeto são documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e este projeto adota [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Added
- Fundação com Arquitetura Microkernel (Plug-ins) + Command Pattern, núcleo puro em `Decimal`, ledger *append-only* idempotente e políticas de risco plugáveis (`AtrVolatilityRiskPolicy` e `FixedStreakRiskPolicy`) com `HardLimitsGuard` e `KillSwitch`.
- ADRs `0001` a `0006` documentando linguagem, arquitetura, estratégia multi-mercado (Ações EUA/Alpaca → Cripto/CCXT), precisão financeira, gestão de risco e visualização em duas etapas.
- Documentação de portfólio e governança GitHub: `README.md`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`, `docs/RUNBOOK.md`, `docs/specs/`, `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE`, CI (`ruff`, `mypy --strict`, `pytest >= 85%`) e Dependabot.
- Cache SQLite idempotente de candles OHLCV gravando `Decimal` como `TEXT` exato (`SqliteCandleRepository`, `#3` / `#13`).
- Plug-in de laboratório sem API key (`YahooLabMarketDataAdapter`) e orquestrador `FallbackMarketDataAdapter` com trava de segurança bloqueando fallback em modo `LIVE` (`#4` / `#15`).
