from __future__ import annotations

from datetime import date, timedelta

from app.models import Candle


class MockDataSource:
    def get_daily_ohlcv(self, symbol: str, limit: int = 260) -> list[Candle]:
        base = _symbol_seed(symbol)
        start = date.today() - timedelta(days=limit * 2)

        candles: list[Candle] = []
        price = 30 + (base % 60)

        for i in range(limit):
            d = start + timedelta(days=i)
            drift = 0.002 + ((base % 7) / 10_000)
            cycle = ((i % 17) - 8) * 0.001
            price = max(3.5, price * (1 + drift + cycle))

            high = price * (1.008 + ((i + base) % 5) / 1000)
            low = price * (0.992 - ((i + base) % 3) / 1000)
            close = price * (0.997 + ((i + base) % 4) / 1000)
            open_price = price * (1.0 - ((i + base) % 2) / 1000)
            volume = int(450_000 + (base % 500_000) + ((i % 13) * 8_000))

            candles.append(
                Candle(
                    date=d,
                    open=round(open_price, 4),
                    high=round(high, 4),
                    low=round(low, 4),
                    close=round(close, 4),
                    volume=volume,
                )
            )

        if symbol.upper() == "TSLA":
            _inject_breakout_pattern(candles)

        return candles


def _inject_breakout_pattern(candles: list[Candle]) -> None:
    if len(candles) < 90:
        return

    start = len(candles) - 55
    price = candles[start].close

    for idx in range(start, start + 20):
        price *= 1.015
        candles[idx] = _reprice(candles[idx], price, volume=1_200_000)

    peak = candles[start + 19].high
    for idx in range(start + 20, len(candles) - 1):
        price *= 0.999
        bounded = min(peak * 0.98, price)
        candles[idx] = _reprice(candles[idx], bounded, volume=950_000)

    last = candles[-1]
    consolidation_high = max(c.high for c in candles[start + 20 : -1])
    breakout = max(peak, consolidation_high) * 1.01
    candles[-1] = Candle(
        date=last.date,
        open=round(last.open, 4),
        high=round(breakout * 1.01, 4),
        low=round(last.low, 4),
        close=round(breakout, 4),
        volume=1_500_000,
    )


def _reprice(candle: Candle, close: float, volume: int) -> Candle:
    high = close * 1.01
    low = close * 0.99
    return Candle(
        date=candle.date,
        open=round(close * 0.998, 4),
        high=round(high, 4),
        low=round(low, 4),
        close=round(close, 4),
        volume=volume,
    )


def _symbol_seed(symbol: str) -> int:
    return sum(ord(c) for c in symbol.upper())
