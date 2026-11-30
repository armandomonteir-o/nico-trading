"""Portas (Protocols) da Arquitetura Hexagonal (ADR-0002)."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from decimal import Decimal
from typing import Protocol

from nico_trading.domain.models import (
    Candle,
    DailyRiskState,
    Fill,
    OrderRequest,
    RiskDecision,
    Signal,
)


class Clock(Protocol):
    """Relógio injetável para testes determinísticos sem depender de datetime.now()."""

    def now(self) -> datetime: ...


class MarketDataPort(Protocol):
    """Fonte de dados OHLCV (CCXT, SQLite local ou fixture de teste)."""

    def fetch_candles(
        self,
        symbol: str,
        timeframe: str,
        start: datetime,
        end: datetime,
    ) -> Sequence[Candle]: ...


class BrokerPort(Protocol):
    """Camada intercambiável de execução (Paper, Testnet ou Live)."""

    def submit_order(self, order: OrderRequest, execution_price: Decimal) -> Fill: ...


class LedgerPort(Protocol):
    """Persistência append-only de execuções confirmadas."""

    def record_fill(self, fill: Fill) -> bool: ...

    def list_fills(self) -> Sequence[Fill]: ...


class StrategyPort(Protocol):
    """Contrato puro de estratégia: recebe histórico até t e emite sinal no fechamento de t."""

    @property
    def name(self) -> str: ...

    def generate_signal(self, candles: Sequence[Candle]) -> Signal: ...


class RiskPolicy(Protocol):
    """Contrato plugável de política de risco (ADR-0005)."""

    @property
    def name(self) -> str: ...

    def evaluate_entry(
        self,
        signal: Signal,
        state: DailyRiskState,
    ) -> RiskDecision: ...
