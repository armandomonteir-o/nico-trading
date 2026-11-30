"""Ledger append-only em memória com idempotência e derivação pura de estado (ADR-0004)."""

from __future__ import annotations

from decimal import Decimal

from nico_trading.domain.models import Fill, OrderSide, Position


class LedgerError(ValueError):
    """Erro de integridade contábil no ledger."""


class InMemoryLedger:
    """Livro-razão imutável que deriva caixa, posições, PnL realizado e drawdown."""

    def __init__(self, initial_cash: Decimal) -> None:
        if initial_cash <= Decimal("0"):
            raise LedgerError("Capital inicial deve ser positivo")
        self._initial_cash = initial_cash
        self._fills: list[Fill] = []
        self._seen_order_ids: set[str] = set()
        self._cash = initial_cash
        self._positions: dict[str, Position] = {}
        self._realized_pnl = Decimal("0")
        self._peak_equity = initial_cash

    @property
    def initial_cash(self) -> Decimal:
        return self._initial_cash

    @property
    def cash(self) -> Decimal:
        return self._cash

    @property
    def realized_pnl(self) -> Decimal:
        return self._realized_pnl

    def list_fills(self) -> tuple[Fill, ...]:
        return tuple(self._fills)

    def get_position(self, symbol: str) -> Position | None:
        return self._positions.get(symbol)

    def record_fill(self, fill: Fill) -> bool:
        """Registra um Fill de forma idempotente. Retorna False se já foi processado."""
        if fill.client_order_id in self._seen_order_ids:
            return False

        if fill.side == OrderSide.BUY:
            total_cost = (fill.quantity * fill.price) + fill.fee
            if total_cost > self._cash:
                raise LedgerError(
                    f"Caixa insuficiente para {fill.symbol}: precisa {total_cost}, "
                    f"disponível {self._cash}"
                )
            self._cash -= total_cost
            existing = self._positions.get(fill.symbol)
            if existing is None:
                self._positions[fill.symbol] = Position(
                    symbol=fill.symbol,
                    quantity=fill.quantity,
                    average_entry_price=fill.price,
                )
            else:
                new_qty = existing.quantity + fill.quantity
                weighted_cost = (existing.quantity * existing.average_entry_price) + (
                    fill.quantity * fill.price
                )
                self._positions[fill.symbol] = Position(
                    symbol=fill.symbol,
                    quantity=new_qty,
                    average_entry_price=weighted_cost / new_qty,
                )
        else:
            existing = self._positions.get(fill.symbol)
            if existing is None or fill.quantity > existing.quantity:
                raise LedgerError(
                    f"Venda maior que posição aberta para {fill.symbol}: "
                    f"tentou vender {fill.quantity}"
                )
            gross_proceeds = fill.quantity * fill.price
            net_proceeds = gross_proceeds - fill.fee
            cost_basis = fill.quantity * existing.average_entry_price
            self._cash += net_proceeds
            self._realized_pnl += net_proceeds - cost_basis

            remaining_qty = existing.quantity - fill.quantity
            if remaining_qty == Decimal("0"):
                del self._positions[fill.symbol]
            else:
                self._positions[fill.symbol] = Position(
                    symbol=fill.symbol,
                    quantity=remaining_qty,
                    average_entry_price=existing.average_entry_price,
                )

        self._fills.append(fill)
        self._seen_order_ids.add(fill.client_order_id)
        return True

    def mark_to_market_equity(self, prices: dict[str, Decimal]) -> Decimal:
        """Calcula o patrimônio total (caixa + posições a mercado) e atualiza o pico."""
        positions_value = Decimal("0")
        for symbol, position in self._positions.items():
            price = prices.get(symbol, position.average_entry_price)
            positions_value += position.quantity * price
        equity = self._cash + positions_value
        if equity > self._peak_equity:
            self._peak_equity = equity
        return equity

    def current_drawdown_pct(self, prices: dict[str, Decimal]) -> Decimal:
        """Retorna o drawdown atual como fração não-positiva (ex.: -0.05 = -5%)."""
        equity = self.mark_to_market_equity(prices)
        if self._peak_equity == Decimal("0"):
            return Decimal("0")
        return (equity - self._peak_equity) / self._peak_equity
