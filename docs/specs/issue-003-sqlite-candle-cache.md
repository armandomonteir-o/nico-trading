# Spec — Issue #3: Cache SQLite idempotente de candles OHLCV

## Contexto e objetivo
Persistir séries históricas OHLCV localmente em SQLite para permitir backtests reproduzíveis e coleta incremental sem depender da rede a cada execução.

## Especificação técnica (Prompt de Engenharia)
- **Contrato:** definir `CandleRepositoryPort` em `domain/ports.py` (`save_candles`, `load_candles`, `latest_timestamp`) e implementar `SqliteCandleRepository` em `adapters/sqlite_candles.py`.
- **Restrições invioláveis:**
  - Zero dependência externa (usar apenas `sqlite3` da stdlib).
  - Todos os valores `Decimal` (`open`, `high`, `low`, `close`, `volume`) gravados como **`TEXT`** exato — nunca `REAL`.
  - Timestamps normalizados para UTC ISO-8601.
  - Idempotência via chave primária composta `(symbol, timeframe, timestamp_utc)` com `INSERT OR IGNORE`, retornando a contagem exata de linhas novas.
- **Testes obrigatórios (`tests/unit/test_sqlite_candles.py`):**
  - Verificar no próprio SQLite (`SELECT typeof(close)`) que o tipo armazenado é `text`.
  - Garantir que regravar candles repetidos retorna `0` e não cria duplicatas.
  - Garantir ordenação cronológica mesmo inserindo fora de ordem e filtragem por janela `start`/`end`.
