from __future__ import annotations

from typing import Iterable

from app.models import Candle


def average(values: Iterable[float]) -> float:
    vals = list(values)
    if not vals:
        raise ValueError("average requires at least one value")
    return sum(vals) / len(vals)


def sma(values: list[float], period: int) -> float:
    if period <= 0:
        raise ValueError("period must be positive")
    if len(values) < period:
        raise ValueError("not enough values for requested period")
    return average(values[-period:])


def true_range(current: Candle, previous_close: float) -> float:
    return max(current.high, previous_close) - min(current.low, previous_close)


def atr(candles: list[Candle], period: int = 14) -> float:
    if period <= 0:
        raise ValueError("period must be positive")
    if len(candles) < period + 1:
        raise ValueError("not enough candles for ATR")

    ranges: list[float] = []
    for idx in range(1, len(candles)):
        tr = true_range(candles[idx], candles[idx - 1].close)
        ranges.append(tr)

    if len(ranges) < period:
        raise ValueError("not enough true ranges for ATR")
    return average(ranges[-period:])
