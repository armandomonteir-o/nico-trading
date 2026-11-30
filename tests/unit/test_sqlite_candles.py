"""Testes do adaptador SQLite de candles: precisão Decimal, idempotência e janelas."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from nico_trading.adapters.sqlite_candles import SqliteCandleRepository
from nico_trading.domain.models import Candle


def _candle(
    hour: int,
    *,
    symbol: str = "BTC/USDT",
    timeframe: str = "4h",
    close: str = "98765.43210987",
) -> Candle:
    return Candle(
        symbol=symbol,
        timeframe=timeframe,
        timestamp=datetime(2026, 11, 30, hour, 0, tzinfo=UTC),
        open=Decimal("98000.00000001"),
        high=Decimal("99000.99999999"),
        low=Decimal("97500.12345678"),
        close=Decimal(close),
        volume=Decimal("123.45678901"),
    )


def test_sqlite_repository_persists_decimal_as_exact_text_and_is_idempotent(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "candles.db"
    repo = SqliteCandleRepository(db_path)

    c1 = _candle(0, close="98765.43210987")
    c2 = _candle(4, close="98900.11111111")

    assert repo.save_candles([c2, c1]) == 2
    assert repo.save_candles([c1, c2]) == 0  # Idempotente: zero duplicatas
    assert repo.count_candles("BTC/USDT", "4h") == 2

    loaded = repo.load_candles("BTC/USDT", "4h")
    assert len(loaded) == 2
    # Deve voltar ordenado cronologicamente mesmo tendo sido inserido fora de ordem
    assert loaded[0].timestamp < loaded[1].timestamp
    assert loaded[0].close == Decimal("98765.43210987")
    assert loaded[0].open == Decimal("98000.00000001")

    # Garante que no SQLite foi salvo como TEXT (nunca REAL/float)
    with sqlite3.connect(db_path) as conn:
        col_type = conn.execute("SELECT typeof(close) FROM candles LIMIT 1").fetchone()
    assert col_type == ("text",)


def test_sqlite_repository_filters_window_and_tracks_latest_timestamp(tmp_path: Path) -> None:
    repo = SqliteCandleRepository(tmp_path / "candles.db")
    assert repo.latest_timestamp("ETH/USDT", "1d") is None

    candles = [_candle(0), _candle(4), _candle(8), _candle(12)]
    repo.save_candles(candles)
    repo.save_candles([_candle(0, symbol="ETH/USDT", timeframe="4h")])

    window = repo.load_candles(
        "BTC/USDT",
        "4h",
        start=datetime(2026, 11, 30, 4, 0, tzinfo=UTC),
        end=datetime(2026, 11, 30, 8, 0, tzinfo=UTC),
    )
    assert [c.timestamp.hour for c in window] == [4, 8]
    assert repo.latest_timestamp("BTC/USDT", "4h") == datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
    assert repo.count_candles("ETH/USDT", "4h") == 1
