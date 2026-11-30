"""Testes do ledger append-only: precisão Decimal, idempotência, PnL e drawdown."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

import pytest

from nico_trading.domain.ledger import InMemoryLedger, LedgerError
from nico_trading.domain.models import Fill, OrderSide


def _ts() -> datetime:
    return datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


def test_ledger_is_idempotent_by_client_order_id() -> None:
    ledger = InMemoryLedger(initial_cash=Decimal("10000"))
    fill = Fill(
        client_order_id="ord-001",
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        quantity=Decimal("0.01"),
        price=Decimal("50000"),
        fee=Decimal("0.50"),
        timestamp=_ts(),
    )

    assert ledger.record_fill(fill) is True
    assert ledger.record_fill(fill) is False  # Reenvio idempotente não altera nada
    assert len(ledger.list_fills()) == 1
    assert ledger.cash == Decimal("9499.50")


def test_ledger_tracks_average_price_realized_pnl_and_drawdown() -> None:
    ledger = InMemoryLedger(initial_cash=Decimal("1000"))

    # Compra 1: 2 unidades a 100 + taxa 1 => gasta 201
    ledger.record_fill(
        Fill(
            client_order_id="b1",
            symbol="SOL/USDT",
            side=OrderSide.BUY,
            quantity=Decimal("2"),
            price=Decimal("100"),
            fee=Decimal("1"),
            timestamp=_ts(),
        )
    )
    # Compra 2: 2 unidades a 120 + taxa 1 => gasta 241, preço médio = 110
    ledger.record_fill(
        Fill(
            client_order_id="b2",
            symbol="SOL/USDT",
            side=OrderSide.BUY,
            quantity=Decimal("2"),
            price=Decimal("120"),
            fee=Decimal("1"),
            timestamp=_ts(),
        )
    )

    pos = ledger.get_position("SOL/USDT")
    assert pos is not None
    assert pos.quantity == Decimal("4")
    assert pos.average_entry_price == Decimal("110")

    # Marca pico em 130 (equity = 558 + 520 = 1078)
    assert ledger.mark_to_market_equity({"SOL/USDT": Decimal("130")}) == Decimal("1078")
    assert ledger.current_drawdown_pct({"SOL/USDT": Decimal("130")}) == Decimal("0")

    # Cai para 105 (equity = 558 + 420 = 978) => drawdown negativo
    dd = ledger.current_drawdown_pct({"SOL/USDT": Decimal("105")})
    assert dd < Decimal("0")

    # Vende tudo a 125 com taxa 2 => bruto 500, líquido 498, custo base 440 => PnL +58
    ledger.record_fill(
        Fill(
            client_order_id="s1",
            symbol="SOL/USDT",
            side=OrderSide.SELL,
            quantity=Decimal("4"),
            price=Decimal("125"),
            fee=Decimal("2"),
            timestamp=_ts(),
        )
    )
    assert ledger.get_position("SOL/USDT") is None
    assert ledger.realized_pnl == Decimal("58")
    assert ledger.cash == Decimal("1056")


def test_ledger_rejects_insufficient_cash_and_overselling() -> None:
    ledger = InMemoryLedger(initial_cash=Decimal("100"))

    with pytest.raises(LedgerError, match="Caixa insuficiente"):
        ledger.record_fill(
            Fill(
                client_order_id="too-big",
                symbol="BTC/USDT",
                side=OrderSide.BUY,
                quantity=Decimal("1"),
                price=Decimal("200"),
                timestamp=_ts(),
            )
        )

    with pytest.raises(LedgerError, match="Venda maior"):
        ledger.record_fill(
            Fill(
                client_order_id="short-sell",
                symbol="BTC/USDT",
                side=OrderSide.SELL,
                quantity=Decimal("1"),
                price=Decimal("100"),
                timestamp=_ts(),
            )
        )
