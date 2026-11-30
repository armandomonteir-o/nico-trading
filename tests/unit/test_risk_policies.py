"""Testes das políticas de risco (ATR e FixedStreak), HardLimitsGuard e KillSwitch."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

from nico_trading.domain.models import DailyRiskState, Signal, SignalAction
from nico_trading.domain.risk import (
    AtrRiskConfig,
    AtrVolatilityRiskPolicy,
    FixedStreakRiskPolicy,
    HardLimitsConfig,
    HardLimitsGuard,
    KillSwitch,
)


def _signal(price: str = "100", atr: str | None = "2") -> Signal:
    return Signal(
        symbol="ETH/USDT",
        action=SignalAction.ENTER_LONG,
        timestamp=datetime(2026, 11, 30, 12, 0, tzinfo=UTC),
        reference_price=Decimal(price),
        atr=Decimal(atr) if atr is not None else None,
        reason="breakout",
    )


def _state(
    *,
    day_start: str = "10000",
    current: str = "10000",
    peak: str = "10000",
    orders_today: int = 0,
    consecutive_losses: int = 0,
    last_win: bool | None = None,
    benchmark_ret: str = "0",
) -> DailyRiskState:
    return DailyRiskState(
        trading_day=date(2026, 11, 30),
        day_start_equity=Decimal(day_start),
        current_equity=Decimal(current),
        day_peak_equity=Decimal(peak),
        orders_count_today=orders_today,
        consecutive_losses=consecutive_losses,
        last_trade_was_win=last_win,
        had_loss_today=consecutive_losses > 0,
        benchmark_daily_return_pct=Decimal(benchmark_ret),
    )


def test_atr_policy_shrinks_position_when_volatility_doubles() -> None:
    policy = AtrVolatilityRiskPolicy(
        AtrRiskConfig(
            risk_per_trade_pct=Decimal("0.01"),
            atr_stop_multiplier=Decimal("2.0"),
            max_position_pct=Decimal("0.50"),
        )
    )
    state = _state(current="10000")

    # ATR = 2 => stop_distance = 4 => qty = 100 / 4 = 25
    low_vol = policy.evaluate_entry(_signal(price="100", atr="2"), state)
    # ATR = 4 => stop_distance = 8 => qty = 100 / 8 = 12.5
    high_vol = policy.evaluate_entry(_signal(price="100", atr="4"), state)

    assert low_vol.approved and high_vol.approved
    assert low_vol.quantity == Decimal("25.00000000")
    assert high_vol.quantity == Decimal("12.50000000")
    assert low_vol.stop_loss_price == Decimal("96.00")
    assert high_vol.stop_loss_price == Decimal("92.00")


def test_atr_policy_respects_max_position_cap_and_rejects_missing_atr() -> None:
    policy = AtrVolatilityRiskPolicy(AtrRiskConfig(max_position_pct=Decimal("0.20")))
    # ATR minúsculo tentaria alocar mais de 20%; deve limitar em 2000 / 100 = 20
    capped = policy.evaluate_entry(_signal(price="100", atr="0.1"), _state())
    assert capped.approved
    assert capped.quantity == Decimal("20.00000000")

    no_atr = policy.evaluate_entry(_signal(price="100", atr=None), _state())
    assert not no_atr.approved
    assert no_atr.triggered_rule == "atr_missing"


def test_fixed_streak_policy_half_size_cushion_two_losses_and_trailing_stop() -> None:
    policy = FixedStreakRiskPolicy()

    # 1) Normal: 10% de 10.000 = 1.000 => 10 unidades a 100, stop a 98
    normal = policy.evaluate_entry(_signal(price="100"), _state())
    assert normal.approved
    assert normal.quantity == Decimal("10.00000000")
    assert normal.stop_loss_price == Decimal("98.00")

    # 2) Perdeu 1 sem colchão de 1,5% => metade do tamanho (5 unidades)
    half = policy.evaluate_entry(
        _signal(price="100"),
        _state(current="10050", peak="10100", consecutive_losses=1, last_win=False),
    )
    assert half.approved
    assert half.triggered_rule == "half_size_after_loss"
    assert half.quantity == Decimal("5.02500000")

    # 3) Perdeu 1 mas já tem colchão >= 1,5% => mantém tamanho normal
    cushioned = policy.evaluate_entry(
        _signal(price="100"),
        _state(current="10160", peak="10190", consecutive_losses=1, last_win=False),
    )
    assert cushioned.approved
    assert cushioned.triggered_rule is None
    assert cushioned.quantity == Decimal("10.16000000")

    # 4) Duas perdas seguidas => bloqueia o dia
    stopped_streak = policy.evaluate_entry(
        _signal(price="100"),
        _state(consecutive_losses=2, last_win=False),
    )
    assert not stopped_streak.approved
    assert stopped_streak.triggered_rule == "max_consecutive_losses"

    # 5) Bateu meta +2% no pico (+2,4%) e devolveu pra <= +1,2% => trailing stop acionado
    trailing = policy.evaluate_entry(
        _signal(price="100"),
        _state(current="10110", peak="10240"),
    )
    assert not trailing.approved
    assert trailing.triggered_rule == "daily_profit_trailing_stop"


def test_hard_limits_guard_blocks_circuit_breakers_and_kill_switch(tmp_path: Path) -> None:
    stop_file = tmp_path / "STOP"
    ks = KillSwitch(sentinel_path=stop_file)
    guard = HardLimitsGuard(
        config=HardLimitsConfig(
            max_daily_loss_pct=Decimal("0.03"),
            max_benchmark_drop_pct=Decimal("0.02"),
            max_order_notional=Decimal("1500"),
            max_orders_per_day=3,
        ),
        kill_switch=ks,
    )
    policy = FixedStreakRiskPolicy()
    sig = _signal(price="100")
    approved = policy.evaluate_entry(sig, _state())

    # Queda de 3% da carteira
    daily_cb = guard.check(approved, sig, _state(current="9690"))
    assert not daily_cb.approved and daily_cb.triggered_rule == "daily_circuit_breaker"

    # Queda > 2% no índice de referência
    bench_cb = guard.check(approved, sig, _state(benchmark_ret="-0.021"))
    assert not bench_cb.approved and bench_cb.triggered_rule == "benchmark_circuit_breaker"

    # Limite de ordens diárias
    max_ord = guard.check(approved, sig, _state(orders_today=3))
    assert not max_ord.approved and max_ord.triggered_rule == "max_orders_per_day"

    # Arquivo sentinela STOP bloqueia imediatamente
    stop_file.write_text("emergencia\n", encoding="utf-8")
    blocked_ks = guard.check(approved, sig, _state())
    assert not blocked_ks.approved and blocked_ks.triggered_rule == "kill_switch_active"
