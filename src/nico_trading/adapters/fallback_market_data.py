"""Orquestrador de fallback de dados com trava de segurança em modo LIVE (issue #4)."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from datetime import datetime

from nico_trading.adapters.yahoo_lab import MarketDataError
from nico_trading.domain.models import Candle, TradingMode
from nico_trading.domain.ports import MarketDataPort

logger = logging.getLogger(__name__)


class FallbackBlockedInLiveModeError(MarketDataError):
    """Impede que fontes não-oficiais (scraping) alimentem decisões em modo LIVE."""


class FallbackMarketDataAdapter:
    """Tenta o adaptador primário e, fora do modo LIVE, recorre ao adaptador de laboratório."""

    def __init__(
        self,
        *,
        primary: MarketDataPort,
        fallback: MarketDataPort,
        mode: TradingMode,
    ) -> None:
        self._primary = primary
        self._fallback = fallback
        self._mode = mode

    def fetch_candles(
        self,
        symbol: str,
        timeframe: str,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        try:
            return self._primary.fetch_candles(symbol, timeframe, start, end)
        except MarketDataError as primary_error:
            if self._mode == TradingMode.LIVE:
                raise FallbackBlockedInLiveModeError(
                    f"Fonte primária falhou para {symbol} em modo LIVE; "
                    f"fallback não-oficial bloqueado por segurança ({primary_error})."
                ) from primary_error

            logger.warning(
                "Fonte primária indisponível para %s (%s) em modo %s; usando fallback de "
                "laboratório. Motivo: %s",
                symbol,
                timeframe,
                self._mode.value,
                primary_error,
            )
            return self._fallback.fetch_candles(symbol, timeframe, start, end)
