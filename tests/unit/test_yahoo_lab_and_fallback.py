"""Testes do YahooLabMarketDataAdapter e do FallbackMarketDataAdapter (issue #4)."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from nico_trading.adapters.fallback_market_data import (
    FallbackBlockedInLiveModeError,
    FallbackMarketDataAdapter,
)
from nico_trading.adapters.yahoo_lab import MarketDataError, YahooLabMarketDataAdapter
from nico_trading.domain.models import Candle, TradingMode


class _FakeHttpFetcher:
    def __init__(self, payload: dict[str, object]) -> None:
        self._payload = payload
        self.called_urls: list[str] = []

    def get_json(self, url: str, *, timeout_seconds: float) -> dict[str, object]:
        self.called_urls.append(url)
        return self._payload


class _StubMarketData:
    def __init__(
        self,
        candles: Sequence[Candle] = (),
        *,
        error: Exception | None = None,
    ) -> None:
        self._candles = candles
        self._error = error
        self.calls = 0

    def fetch_candles(
        self,
        symbol: str,
        timeframe: str,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        self.calls += 1
        if self._error is not None:
            raise self._error
        return self._candles


def _window() -> tuple[datetime, datetime]:
    return (
        datetime(2026, 11, 1, 0, 0, tzinfo=UTC),
        datetime(2026, 11, 10, 0, 0, tzinfo=UTC),
    )


def test_yahoo_adapter_parses_decimal_candles_and_skips_null_bars() -> None:
    payload: dict[str, object] = {
        "chart": {
            "result": [
                {
                    "timestamp": [1730678400, 1730592000, 1730764800],
                    "indicators": {
                        "quote": [
                            {
                                "open": [225.5, 220.0, None],
                                "high": [228.75, 224.25, None],
                                "low": [224.1, 219.5, None],
                                "close": [227.3, 223.8, None],
                                "volume": [45000000, 39000000, None],
                            }
                        ]
                    },
                }
            ],
            "error": None,
        }
    }
    fetcher = _FakeHttpFetcher(payload)
    adapter = YahooLabMarketDataAdapter(fetcher=fetcher)
    start, end = _window()

    candles = adapter.fetch_candles("AAPL", "1d", start, end)

    assert len(candles) == 2
    # Ordenado cronologicamente mesmo vindo fora de ordem no payload
    assert candles[0].timestamp < candles[1].timestamp
    assert candles[0].close == Decimal("223.8")
    assert candles[1].high == Decimal("228.75")
    assert candles[1].volume == Decimal("45000000")
    assert "AAPL" in fetcher.called_urls[0]


def test_yahoo_adapter_rejects_invalid_timeframe_window_and_api_error() -> None:
    adapter = YahooLabMarketDataAdapter(fetcher=_FakeHttpFetcher({"chart": {"error": "Not Found"}}))
    start, end = _window()

    with pytest.raises(MarketDataError, match="não suportado"):
        adapter.fetch_candles("AAPL", "15m", start, end)

    with pytest.raises(MarketDataError, match="Intervalo inválido"):
        adapter.fetch_candles("AAPL", "1d", end, start)

    with pytest.raises(MarketDataError, match="Yahoo retornou erro"):
        adapter.fetch_candles("INVALID", "1d", start, end)


def test_fallback_uses_primary_when_healthy() -> None:
    sample = Candle(
        symbol="AAPL",
        timeframe="1d",
        timestamp=datetime(2026, 11, 5, 0, 0, tzinfo=UTC),
        open=Decimal("220"),
        high=Decimal("225"),
        low=Decimal("219"),
        close=Decimal("224"),
        volume=Decimal("1000"),
    )
    primary = _StubMarketData(candles=[sample])
    fallback = _StubMarketData(candles=[])
    adapter = FallbackMarketDataAdapter(
        primary=primary, fallback=fallback, mode=TradingMode.BACKTEST
    )
    start, end = _window()

    result = adapter.fetch_candles("AAPL", "1d", start, end)

    assert len(result) == 1
    assert primary.calls == 1
    assert fallback.calls == 0


def test_fallback_switches_in_backtest_and_logs_warning(
    caplog: pytest.LogCaptureFixture,
) -> None:
    sample = Candle(
        symbol="MSFT",
        timeframe="1d",
        timestamp=datetime(2026, 11, 5, 0, 0, tzinfo=UTC),
        open=Decimal("410"),
        high=Decimal("415"),
        low=Decimal("408"),
        close=Decimal("412"),
        volume=Decimal("2000"),
    )
    primary = _StubMarketData(error=MarketDataError("sem API key"))
    fallback = _StubMarketData(candles=[sample])
    adapter = FallbackMarketDataAdapter(
        primary=primary, fallback=fallback, mode=TradingMode.BACKTEST
    )
    start, end = _window()

    with caplog.at_level(logging.WARNING):
        result = adapter.fetch_candles("MSFT", "1d", start, end)

    assert len(result) == 1
    assert result[0].symbol == "MSFT"
    assert fallback.calls == 1
    assert "fallback de laboratório" in caplog.text


def test_fallback_is_blocked_in_live_mode() -> None:
    primary = _StubMarketData(error=MarketDataError("timeout na corretora"))
    fallback = _StubMarketData(candles=[])
    adapter = FallbackMarketDataAdapter(primary=primary, fallback=fallback, mode=TradingMode.LIVE)
    start, end = _window()

    with pytest.raises(FallbackBlockedInLiveModeError, match="bloqueado por segurança"):
        adapter.fetch_candles("AAPL", "1d", start, end)

    assert fallback.calls == 0
