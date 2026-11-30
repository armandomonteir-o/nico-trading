"""Testes dos modelos imutáveis de domínio e adaptadores de relógio."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from nico_trading.adapters.clock import FakeClock, SystemClock
from nico_trading.domain.models import Candle


def test_candle_validates_ohlc_bounds() -> None:
    ts = datetime(2026, 11, 30, 0, 0, tzinfo=UTC)
    candle = Candle(
        symbol="BTC/USDT",
        timeframe="4h",
        timestamp=ts,
        open=Decimal("100.00"),
        high=Decimal("110.00"),
        low=Decimal("95.00"),
        close=Decimal("105.00"),
        volume=Decimal("1234.56"),
    )
    assert candle.close == Decimal("105.00")

    with pytest.raises(ValidationError):
        Candle(
            symbol="BTC/USDT",
            timeframe="4h",
            timestamp=ts,
            open=Decimal("100.00"),
            high=Decimal("99.00"),  # high menor que open
            low=Decimal("95.00"),
            close=Decimal("98.00"),
            volume=Decimal("10"),
        )


def test_clocks_return_utc_and_advance_deterministically() -> None:
    start = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
    fake = FakeClock(start)
    assert fake.now() == start
    assert fake.advance(timedelta(hours=4)) == datetime(2026, 11, 30, 16, 0, tzinfo=UTC)
    assert SystemClock().now().tzinfo == UTC
