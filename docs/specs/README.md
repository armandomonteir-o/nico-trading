# Especificações de Engenharia por Issue (Spec-Driven Development)

Este diretório documenta o **briefing técnico estruturado** (contratos, invariantes, restrições de segurança e critérios de aceite) definido **antes** da implementação de cada issue.

O objetivo é tornar explícito o processo de engenharia: primeiro o desenho e os trade-offs, depois o código, depois a revisão com `ruff`, `mypy --strict` e `pytest`.

| Issue | Especificação | Status |
|---|---|---|
| `#3` | [Cache SQLite idempotente de candles OHLCV](issue-003-sqlite-candle-cache.md) | Concluída |
| `#4` | [Plug-in de laboratório (Yahoo) + FallbackMarketDataAdapter](issue-004-yahoo-lab-fallback.md) | Concluída |
