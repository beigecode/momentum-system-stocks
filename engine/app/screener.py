from __future__ import annotations

from app.indicators import average, sma
from app.models import Candle, ScreenResult


def run_screener(
    symbol: str,
    candles: list[Candle],
    min_price: float = 3.0,
    min_avg_volume: int = 300_000,
) -> ScreenResult:
    if len(candles) < 50:
        raise ValueError(f"{symbol}: at least 50 candles are required")

    closes = [c.close for c in candles]
    volumes = [float(c.volume) for c in candles]

    close = closes[-1]
    sma50 = sma(closes, 50)
    avg_volume50 = average(volumes[-50:])

    liquidity_ok = close >= min_price and avg_volume50 >= min_avg_volume
    trend_ok = close > sma50

    return ScreenResult(
        symbol=symbol,
        close=close,
        sma50=sma50,
        avg_volume50=avg_volume50,
        liquidity_ok=liquidity_ok,
        trend_ok=trend_ok,
        passed=liquidity_ok and trend_ok,
    )
