"""Adaptador SQLite para cache idempotente de candles OHLCV (ADR-0004, issue #3)."""

from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from nico_trading.domain.models import Candle

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS candles (
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    timestamp_utc TEXT NOT NULL,
    open TEXT NOT NULL,
    high TEXT NOT NULL,
    low TEXT NOT NULL,
    close TEXT NOT NULL,
    volume TEXT NOT NULL,
    PRIMARY KEY (symbol, timeframe, timestamp_utc)
);
CREATE INDEX IF NOT EXISTS idx_candles_lookup
    ON candles (symbol, timeframe, timestamp_utc);
"""


def _to_utc_iso(value: datetime) -> str:
    """Normaliza timestamps para UTC ISO-8601 com ordenação lexicográfica consistente."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC).isoformat()
    return value.astimezone(UTC).isoformat()


class SqliteCandleRepository:
    """Repositório SQLite append-only/idempotente armazenando Decimal como TEXT exato."""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(_SCHEMA_SQL)

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    def save_candles(self, candles: Sequence[Candle]) -> int:
        """Persiste candles ignorando duplicatas pela chave primária. Retorna total inserido."""
        if not candles:
            return 0

        rows = [
            (
                c.symbol,
                c.timeframe,
                _to_utc_iso(c.timestamp),
                str(c.open),
                str(c.high),
                str(c.low),
                str(c.close),
                str(c.volume),
            )
            for c in candles
        ]

        with self._connect() as conn:
            before = conn.total_changes
            conn.executemany(
                """
                INSERT OR IGNORE INTO candles (
                    symbol, timeframe, timestamp_utc, open, high, low, close, volume
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
            return conn.total_changes - before

    def load_candles(
        self,
        symbol: str,
        timeframe: str,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> tuple[Candle, ...]:
        """Carrega candles em ordem cronológica crescente, opcionalmente filtrados por janela."""
        clauses = ["symbol = ?", "timeframe = ?"]
        params: list[str] = [symbol, timeframe]

        if start is not None:
            clauses.append("timestamp_utc >= ?")
            params.append(_to_utc_iso(start))
        if end is not None:
            clauses.append("timestamp_utc <= ?")
            params.append(_to_utc_iso(end))

        query = (
            "SELECT symbol, timeframe, timestamp_utc, open, high, low, close, volume "
            f"FROM candles WHERE {' AND '.join(clauses)} "
            "ORDER BY timestamp_utc ASC"
        )

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        return tuple(
            Candle(
                symbol=row[0],
                timeframe=row[1],
                timestamp=datetime.fromisoformat(row[2]),
                open=Decimal(row[3]),
                high=Decimal(row[4]),
                low=Decimal(row[5]),
                close=Decimal(row[6]),
                volume=Decimal(row[7]),
            )
            for row in rows
        )

    def latest_timestamp(self, symbol: str, timeframe: str) -> datetime | None:
        """Retorna o timestamp UTC mais recente já armazenado para coleta incremental."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT MAX(timestamp_utc)
                FROM candles
                WHERE symbol = ? AND timeframe = ?
                """,
                (symbol, timeframe),
            ).fetchone()

        if row is None or row[0] is None:
            return None
        return datetime.fromisoformat(str(row[0]))

    def count_candles(self, symbol: str, timeframe: str) -> int:
        """Conta quantos candles existem para um par e timeframe."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM candles WHERE symbol = ? AND timeframe = ?",
                (symbol, timeframe),
            ).fetchone()
        return int(row[0]) if row is not None else 0
