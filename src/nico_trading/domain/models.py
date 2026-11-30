"""Modelos imutáveis do domínio financeiro usando Decimal (ADR-0004)."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class OrderSide(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


class SignalAction(StrEnum):
    ENTER_LONG = "ENTER_LONG"
    EXIT_LONG = "EXIT_LONG"
    HOLD = "HOLD"


class TradingMode(StrEnum):
    BACKTEST = "backtest"
    PAPER = "paper"
    TESTNET = "testnet"
    LIVE = "live"


class Candle(BaseModel):
    """Barra OHLCV imutável. Todos os preços usam Decimal para evitar erro de ponto flutuante."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    timeframe: str
    timestamp: datetime
    open: Decimal = Field(gt=Decimal("0"))
    high: Decimal = Field(gt=Decimal("0"))
    low: Decimal = Field(gt=Decimal("0"))
    close: Decimal = Field(gt=Decimal("0"))
    volume: Decimal = Field(ge=Decimal("0"))

    @model_validator(mode="after")
    def validate_ohlc_bounds(self) -> Candle:
        if self.high < max(self.open, self.close, self.low):
            raise ValueError("high deve ser maior ou igual a open, close e low")
        if self.low > min(self.open, self.close, self.high):
            raise ValueError("low deve ser menor ou igual a open, close e high")
        return self


class Signal(BaseModel):
    """Sinal emitido por uma estratégia no fechamento de um candle."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    action: SignalAction
    timestamp: datetime
    reference_price: Decimal = Field(gt=Decimal("0"))
    atr: Decimal | None = Field(default=None, gt=Decimal("0"))
    reason: str = ""


class OrderRequest(BaseModel):
    """Intenção de ordem com chave determinística de idempotência (ADR-0004)."""

    model_config = ConfigDict(frozen=True)

    client_order_id: str = Field(min_length=1)
    symbol: str
    side: OrderSide
    quantity: Decimal = Field(gt=Decimal("0"))
    reference_price: Decimal = Field(gt=Decimal("0"))
    stop_loss_price: Decimal | None = Field(default=None, gt=Decimal("0"))
    reason: str = ""


class Fill(BaseModel):
    """Evento imutável de execução confirmada gravado no ledger append-only."""

    model_config = ConfigDict(frozen=True)

    client_order_id: str = Field(min_length=1)
    symbol: str
    side: OrderSide
    quantity: Decimal = Field(gt=Decimal("0"))
    price: Decimal = Field(gt=Decimal("0"))
    fee: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    timestamp: datetime
    mode: TradingMode = TradingMode.BACKTEST
    reason: str = ""


class Position(BaseModel):
    """Posição aberta derivada do ledger."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    quantity: Decimal = Field(ge=Decimal("0"))
    average_entry_price: Decimal = Field(ge=Decimal("0"))


class DailyRiskState(BaseModel):
    """Snapshot do dia operacional usado pelas políticas de risco e circuit breakers."""

    model_config = ConfigDict(frozen=True)

    trading_day: date
    day_start_equity: Decimal = Field(gt=Decimal("0"))
    current_equity: Decimal = Field(ge=Decimal("0"))
    day_peak_equity: Decimal = Field(gt=Decimal("0"))
    orders_count_today: int = Field(default=0, ge=0)
    consecutive_losses: int = Field(default=0, ge=0)
    last_trade_was_win: bool | None = None
    had_loss_today: bool = False
    benchmark_daily_return_pct: Decimal = Field(default=Decimal("0"))

    @property
    def daily_pnl_pct(self) -> Decimal:
        """Retorno percentual acumulado no dia em relação ao equity inicial do dia."""
        return (self.current_equity - self.day_start_equity) / self.day_start_equity

    @property
    def day_peak_pnl_pct(self) -> Decimal:
        """Maior retorno percentual atingido no dia (usado no trailing stop de meta diária)."""
        return (self.day_peak_equity - self.day_start_equity) / self.day_start_equity


class RiskDecision(BaseModel):
    """Resultado explícito de uma avaliação de risco, sempre com motivo auditável."""

    model_config = ConfigDict(frozen=True)

    approved: bool
    quantity: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    stop_loss_price: Decimal | None = None
    triggered_rule: str | None = None
    reason: str = ""
