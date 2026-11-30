"""Adaptadores de relógio: real (UTC) e determinístico para testes (ADR-0002)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta


class SystemClock:
    """Relógio real sempre em UTC."""

    def now(self) -> datetime:
        return datetime.now(tz=UTC)


class FakeClock:
    """Relógio controlável para testes 100% determinísticos."""

    def __init__(self, initial_time: datetime) -> None:
        self._current = initial_time

    def now(self) -> datetime:
        return self._current

    def advance(self, delta: timedelta) -> datetime:
        self._current = self._current + delta
        return self._current
