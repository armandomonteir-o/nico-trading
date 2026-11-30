"""Plug-in de laboratório para coleta histórica via Yahoo Finance sem API key (issue #4)."""

from __future__ import annotations

import json
from collections.abc import Sequence
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from nico_trading.domain.models import Candle

_YAHOO_CHART_BASE_URL = "https://query1.finance.yahoo.com/v8/finance/chart"
_DEFAULT_USER_AGENT = (
    "nico-trading/0.1 (educational-research; +https://github.com/armandomonteir-o/nico-trading)"
)
_SUPPORTED_INTERVALS: dict[str, str] = {
    "1d": "1d",
    "1h": "60m",
}


class MarketDataError(RuntimeError):
    """Falha controlada ao obter ou interpretar dados de mercado."""


class HttpFetcher(Protocol):
    """Contrato mínimo de transporte HTTP para permitir testes determinísticos sem rede."""

    def get_json(self, url: str, *, timeout_seconds: float) -> dict[str, object]: ...


class UrllibHttpFetcher:
    """Implementação padrão usando apenas a biblioteca padrão do Python."""

    def __init__(self, user_agent: str = _DEFAULT_USER_AGENT) -> None:
        self._user_agent = user_agent

    def get_json(self, url: str, *, timeout_seconds: float) -> dict[str, object]:
        request = Request(url, headers={"User-Agent": self._user_agent})
        try:
            with urlopen(request, timeout=timeout_seconds) as response:
                raw_body = response.read().decode("utf-8")
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            raise MarketDataError(f"Erro HTTP ao consultar dados de mercado: {exc}") from exc

        try:
            parsed = json.loads(raw_body)
        except json.JSONDecodeError as exc:
            raise MarketDataError(f"Resposta JSON inválida da fonte de dados: {exc}") from exc

        if not isinstance(parsed, dict):
            raise MarketDataError("Payload inesperado: raiz JSON deve ser um objeto.")
        return parsed


def _to_utc_epoch(dt: datetime) -> int:
    normalized = dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)
    return int(normalized.timestamp())


def _to_decimal(value: object) -> Decimal | None:
    """Converte número escalar JSON em Decimal via str para evitar ruído binário de float."""
    if value is None or isinstance(value, bool):
        return None
    if not isinstance(value, (int, float, str)):
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


class YahooLabMarketDataAdapter:
    """Coletor de laboratório/fallback sem API key implementando MarketDataPort.

    Uso restrito a pesquisa, backtest e demonstração local. Nunca deve ser usado como
    fonte de execução em modo LIVE (garantido pelo FallbackMarketDataAdapter).
    """

    def __init__(
        self,
        fetcher: HttpFetcher | None = None,
        *,
        timeout_seconds: float = 15.0,
    ) -> None:
        self._fetcher: HttpFetcher = fetcher or UrllibHttpFetcher()
        self._timeout_seconds = timeout_seconds

    def fetch_candles(
        self,
        symbol: str,
        timeframe: str,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]:
        interval = _SUPPORTED_INTERVALS.get(timeframe)
        if interval is None:
            supported = ", ".join(sorted(_SUPPORTED_INTERVALS))
            raise MarketDataError(
                f"Timeframe '{timeframe}' não suportado pelo YahooLab (suportados: {supported})."
            )
        if end <= start:
            raise MarketDataError("Intervalo inválido: 'end' deve ser posterior a 'start'.")

        url = self._build_url(symbol, interval, start, end)
        payload = self._fetcher.get_json(url, timeout_seconds=self._timeout_seconds)
        return self._parse_payload(payload, symbol=symbol, timeframe=timeframe)

    def _build_url(
        self,
        symbol: str,
        interval: str,
        start: datetime,
        end: datetime,
    ) -> str:
        params = urlencode(
            {
                "period1": _to_utc_epoch(start),
                "period2": _to_utc_epoch(end),
                "interval": interval,
                "includePrePost": "false",
                "events": "div,splits",
            }
        )
        return f"{_YAHOO_CHART_BASE_URL}/{quote(symbol, safe='')}?{params}"

    def _parse_payload(
        self,
        payload: dict[str, object],
        *,
        symbol: str,
        timeframe: str,
    ) -> tuple[Candle, ...]:
        chart = payload.get("chart")
        if not isinstance(chart, dict):
            raise MarketDataError("Payload Yahoo inválido: campo 'chart' ausente.")

        error = chart.get("error")
        if error is not None:
            raise MarketDataError(f"Yahoo retornou erro para {symbol}: {error}")

        results = chart.get("result")
        if not isinstance(results, list) or not results or not isinstance(results[0], dict):
            raise MarketDataError(f"Nenhum resultado retornado para {symbol}.")

        series = results[0]
        timestamps = series.get("timestamp")
        indicators = series.get("indicators")
        if not isinstance(timestamps, list) or not isinstance(indicators, dict):
            return ()

        quotes = indicators.get("quote")
        if not isinstance(quotes, list) or not quotes or not isinstance(quotes[0], dict):
            return ()

        quote_data = quotes[0]
        opens = quote_data.get("open")
        highs = quote_data.get("high")
        lows = quote_data.get("low")
        closes = quote_data.get("close")
        volumes = quote_data.get("volume")
        if not all(isinstance(col, list) for col in (opens, highs, lows, closes, volumes)):
            raise MarketDataError(f"Colunas OHLCV incompletas para {symbol}.")

        assert isinstance(opens, list)
        assert isinstance(highs, list)
        assert isinstance(lows, list)
        assert isinstance(closes, list)
        assert isinstance(volumes, list)

        candles: list[Candle] = []
        for ts, o, h, low, c, v in zip(
            timestamps, opens, highs, lows, closes, volumes, strict=False
        ):
            candle = self._build_candle(
                symbol=symbol,
                timeframe=timeframe,
                raw_timestamp=ts,
                raw_open=o,
                raw_high=h,
                raw_low=low,
                raw_close=c,
                raw_volume=v,
            )
            if candle is not None:
                candles.append(candle)

        candles.sort(key=lambda item: item.timestamp)
        return tuple(candles)

    @staticmethod
    def _build_candle(
        *,
        symbol: str,
        timeframe: str,
        raw_timestamp: object,
        raw_open: object,
        raw_high: object,
        raw_low: object,
        raw_close: object,
        raw_volume: object,
    ) -> Candle | None:
        if not isinstance(raw_timestamp, (int, float)) or isinstance(raw_timestamp, bool):
            return None

        open_d = _to_decimal(raw_open)
        high_d = _to_decimal(raw_high)
        low_d = _to_decimal(raw_low)
        close_d = _to_decimal(raw_close)
        volume_d = _to_decimal(raw_volume) if raw_volume is not None else Decimal("0")

        # Feriados e pregões parciais frequentemente chegam com OHLC nulo no Yahoo
        if any(val is None for val in (open_d, high_d, low_d, close_d, volume_d)):
            return None

        assert open_d is not None
        assert high_d is not None
        assert low_d is not None
        assert close_d is not None
        assert volume_d is not None

        if min(open_d, high_d, low_d, close_d) <= Decimal("0") or volume_d < Decimal("0"):
            return None

        return Candle(
            symbol=symbol,
            timeframe=timeframe,
            timestamp=datetime.fromtimestamp(int(raw_timestamp), tz=UTC),
            open=open_d,
            high=high_d,
            low=low_d,
            close=close_d,
            volume=volume_d,
        )
