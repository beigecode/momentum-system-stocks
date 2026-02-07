from __future__ import annotations

from datetime import date, timedelta

from app.models import Candle


def build_candles(count: int, start_price: float = 10.0, drift: float = 0.01, volume: int = 500_000) -> list[Candle]:
    out: list[Candle] = []
    d = date(2025, 1, 1)
    price = start_price

    for i in range(count):
        price = price * (1 + drift)
        out.append(
            Candle(
                date=d + timedelta(days=i),
                open=price * 0.995,
                high=price * 1.01,
                low=price * 0.99,
                close=price,
                volume=volume,
            )
        )

    return out


def inject_base_and_breakout(candles: list[Candle]) -> list[Candle]:
    if len(candles) < 90:
        raise ValueError("need at least 90 candles")

    peak = candles[-35].close * 1.03
    for i in range(-34, -1):
        close = peak * (0.96 + (i % 5) * 0.005)
        c = candles[i]
        candles[i] = Candle(
            date=c.date,
            open=close * 0.997,
            high=close * 1.005,
            low=close * 0.995,
            close=close,
            volume=700_000,
        )

    last = candles[-1]
    consolidation_high = max(c.high for c in candles[-20:-1])
    breakout = max(peak, consolidation_high) * 1.01
    candles[-1] = Candle(
        date=last.date,
        open=breakout * 0.998,
        high=breakout * 1.01,
        low=breakout * 0.995,
        close=breakout,
        volume=1_300_000,
    )

    return candles


def inject_breakout_then_pullback(candles: list[Candle]) -> list[Candle]:
    if len(candles) < 130:
        raise ValueError("need at least 130 candles")

    candles = inject_base_and_breakout(candles)

    # Force breakout to occur before the final bar so the trailing SMA10 exit can trigger.
    entry_idx = len(candles) - 8
    pre_entry = candles[entry_idx - 1]
    breakout_level = pre_entry.high * 1.01
    candles[entry_idx] = Candle(
        date=candles[entry_idx].date,
        open=breakout_level * 0.998,
        high=breakout_level * 1.01,
        low=breakout_level * 0.995,
        close=breakout_level,
        volume=1_300_000,
    )

    # Sharp pullback after entry to force a close below SMA10.
    for idx in range(entry_idx + 1, len(candles)):
        c = candles[idx]
        close = candles[idx - 1].close * 0.96
        candles[idx] = Candle(
            date=c.date,
            open=close * 0.997,
            high=close * 1.002,
            low=close * 0.99,
            close=close,
            volume=1_100_000,
        )

    return candles
