"""Políticas de risco plugáveis, HardLimitsGuard e KillSwitch (ADR-0005)."""

from __future__ import annotations

from decimal import ROUND_DOWN, Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from nico_trading.domain.models import DailyRiskState, RiskDecision, Signal

_QTY_QUANT = Decimal("0.00000001")
_PRICE_QUANT = Decimal("0.01")


class AtrRiskConfig(BaseModel):
    """Parâmetros da política quantitativa baseada em volatilidade (ATR)."""

    model_config = ConfigDict(frozen=True)

    risk_per_trade_pct: Decimal = Field(
        default=Decimal("0.01"), gt=Decimal("0"), le=Decimal("0.05")
    )
    atr_stop_multiplier: Decimal = Field(default=Decimal("2.0"), gt=Decimal("0"))
    max_position_pct: Decimal = Field(default=Decimal("0.20"), gt=Decimal("0"), le=Decimal("1"))


class AtrVolatilityRiskPolicy:
    """Stop dinâmico por ATR e position sizing de risco constante por trade (ADR-0005)."""

    def __init__(self, config: AtrRiskConfig | None = None) -> None:
        self._config = config or AtrRiskConfig()

    @property
    def name(self) -> str:
        return "atr_volatility"

    def evaluate_entry(self, signal: Signal, state: DailyRiskState) -> RiskDecision:
        if signal.atr is None or signal.atr <= Decimal("0"):
            return RiskDecision(
                approved=False,
                triggered_rule="atr_missing",
                reason="Sinal sem ATR positivo; entrada recusada pela política de volatilidade.",
            )

        stop_distance = signal.atr * self._config.atr_stop_multiplier
        stop_loss_price = (signal.reference_price - stop_distance).quantize(
            _PRICE_QUANT, rounding=ROUND_DOWN
        )
        if stop_loss_price <= Decimal("0"):
            return RiskDecision(
                approved=False,
                triggered_rule="invalid_stop_price",
                reason="Distância de stop por ATR excede o preço do ativo.",
            )

        risk_budget = state.current_equity * self._config.risk_per_trade_pct
        qty_by_risk = risk_budget / stop_distance
        max_notional = state.current_equity * self._config.max_position_pct
        qty_by_cap = max_notional / signal.reference_price

        quantity = min(qty_by_risk, qty_by_cap).quantize(_QTY_QUANT, rounding=ROUND_DOWN)
        if quantity <= Decimal("0"):
            return RiskDecision(
                approved=False,
                triggered_rule="zero_quantity",
                reason="Quantidade calculada resultou em zero após arredondamento.",
            )

        return RiskDecision(
            approved=True,
            quantity=quantity,
            stop_loss_price=stop_loss_price,
            reason="Aprovado por ATR volatility sizing.",
        )


class FixedStreakRiskConfig(BaseModel):
    """Parâmetros da política fixa com regras de sequência (comparativo da ideia original)."""

    model_config = ConfigDict(frozen=True)

    base_position_pct: Decimal = Field(default=Decimal("0.10"), gt=Decimal("0"), le=Decimal("1"))
    stop_loss_pct: Decimal = Field(default=Decimal("0.02"), gt=Decimal("0"), lt=Decimal("1"))
    daily_profit_target_pct: Decimal = Field(default=Decimal("0.02"), gt=Decimal("0"))
    daily_trailing_protect_ratio: Decimal = Field(
        default=Decimal("0.50"), gt=Decimal("0"), le=Decimal("1")
    )
    profit_cushion_pct: Decimal = Field(default=Decimal("0.015"), ge=Decimal("0"))
    max_consecutive_losses: int = Field(default=2, ge=1)


class FixedStreakRiskPolicy:
    """Implementação determinística e testável das regras de risco do briefing original."""

    def __init__(self, config: FixedStreakRiskConfig | None = None) -> None:
        self._config = config or FixedStreakRiskConfig()

    @property
    def name(self) -> str:
        return "fixed_streak"

    def evaluate_entry(self, signal: Signal, state: DailyRiskState) -> RiskDecision:
        if state.consecutive_losses >= self._config.max_consecutive_losses:
            return RiskDecision(
                approved=False,
                triggered_rule="max_consecutive_losses",
                reason=(
                    f"Parada diária: {state.consecutive_losses} perdas seguidas "
                    f"(limite {self._config.max_consecutive_losses})."
                ),
            )

        # Meta diária atingida no pico do dia: ativa piso de trailing stop protegendo 50% do pico
        if state.day_peak_pnl_pct >= self._config.daily_profit_target_pct:
            protected_floor = state.day_peak_pnl_pct * self._config.daily_trailing_protect_ratio
            if state.daily_pnl_pct <= protected_floor:
                return RiskDecision(
                    approved=False,
                    triggered_rule="daily_profit_trailing_stop",
                    reason=(
                        f"Trailing stop de meta diária acionado: retorno atual "
                        f"{state.daily_pnl_pct:.4f} <= piso protegido {protected_floor:.4f}."
                    ),
                )

        size_multiplier = Decimal("1")
        rule_note: str | None = None

        # Ganhou e perdeu logo em seguida sem colchão de lucro considerável: metade do tamanho
        if (
            state.last_trade_was_win is False
            and state.consecutive_losses == 1
            and state.daily_pnl_pct < self._config.profit_cushion_pct
        ):
            size_multiplier = Decimal("0.5")
            rule_note = "half_size_after_loss"

        notional = state.current_equity * self._config.base_position_pct * size_multiplier
        quantity = (notional / signal.reference_price).quantize(_QTY_QUANT, rounding=ROUND_DOWN)
        stop_loss_price = (
            signal.reference_price * (Decimal("1") - self._config.stop_loss_pct)
        ).quantize(_PRICE_QUANT, rounding=ROUND_DOWN)

        if quantity <= Decimal("0"):
            return RiskDecision(
                approved=False,
                triggered_rule="zero_quantity",
                reason="Quantidade calculada resultou em zero.",
            )

        return RiskDecision(
            approved=True,
            quantity=quantity,
            stop_loss_price=stop_loss_price,
            triggered_rule=rule_note,
            reason="Aprovado por FixedStreakRiskPolicy.",
        )


class HardLimitsConfig(BaseModel):
    """Limites rígidos invioláveis, independentes da estratégia e da RiskPolicy."""

    model_config = ConfigDict(frozen=True)

    max_daily_loss_pct: Decimal = Field(default=Decimal("0.03"), gt=Decimal("0"), lt=Decimal("1"))
    max_benchmark_drop_pct: Decimal = Field(
        default=Decimal("0.02"), gt=Decimal("0"), lt=Decimal("1")
    )
    max_order_notional: Decimal = Field(default=Decimal("2500"), gt=Decimal("0"))
    max_orders_per_day: int = Field(default=10, ge=1)


class KillSwitch:
    """Botão de emergência baseado em flag em memória ou arquivo sentinela STOP."""

    def __init__(self, sentinel_path: Path | None = None) -> None:
        self._sentinel_path = sentinel_path
        self._tripped = False

    def trip(self) -> None:
        self._tripped = True

    def is_active(self) -> bool:
        if self._tripped:
            return True
        if self._sentinel_path is not None and self._sentinel_path.exists():
            return True
        return False


class HardLimitsGuard:
    """Barreira final aplicada depois da RiskPolicy: nada passa se violar um limite rígido."""

    def __init__(
        self,
        config: HardLimitsConfig | None = None,
        kill_switch: KillSwitch | None = None,
    ) -> None:
        self._config = config or HardLimitsConfig()
        self._kill_switch = kill_switch or KillSwitch()

    def check(
        self,
        decision: RiskDecision,
        signal: Signal,
        state: DailyRiskState,
    ) -> RiskDecision:
        if self._kill_switch.is_active():
            return RiskDecision(
                approved=False,
                triggered_rule="kill_switch_active",
                reason="Kill switch ativo: novas ordens bloqueadas.",
            )

        if not decision.approved:
            return decision

        if state.daily_pnl_pct <= -self._config.max_daily_loss_pct:
            return RiskDecision(
                approved=False,
                triggered_rule="daily_circuit_breaker",
                reason=(
                    f"Circuit breaker diário: perda de {state.daily_pnl_pct:.4f} "
                    f"atingiu o limite de -{self._config.max_daily_loss_pct:.4f}."
                ),
            )

        if state.benchmark_daily_return_pct <= -self._config.max_benchmark_drop_pct:
            return RiskDecision(
                approved=False,
                triggered_rule="benchmark_circuit_breaker",
                reason=(
                    f"Índice de referência caiu {state.benchmark_daily_return_pct:.4f} "
                    f"(limite -{self._config.max_benchmark_drop_pct:.4f})."
                ),
            )

        if state.orders_count_today >= self._config.max_orders_per_day:
            return RiskDecision(
                approved=False,
                triggered_rule="max_orders_per_day",
                reason=f"Limite diário de {self._config.max_orders_per_day} ordens atingido.",
            )

        order_notional = decision.quantity * signal.reference_price
        if order_notional > self._config.max_order_notional:
            return RiskDecision(
                approved=False,
                triggered_rule="max_order_notional",
                reason=(
                    f"Valor da ordem ({order_notional:.2f}) excede o teto rígido "
                    f"({self._config.max_order_notional:.2f})."
                ),
            )

        return decision
