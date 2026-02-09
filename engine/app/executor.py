from __future__ import annotations

from math import floor

from app.indicators import atr, sma
from app.models import Candle, SignalResult, TradeResult


def execute_trade(
    symbol: str,
    candles: list[Candle],
    signal: SignalResult,
    equity: float = 100_000,
    risk_fraction: float = 0.02,
    include_pending: bool = True,
) -> TradeResult | None:
    if not signal.setup_ready:
        return None
    if not signal.breakout_triggered and not include_pending:
        return None
    if signal.breakout_triggered and signal.entry_index is None:
        return None

    if not candles:
        return None

    is_pending = not signal.breakout_triggered
    if is_pending:
        if signal.breakout_level is None:
            return None
        entry_index = len(candles) - 1
        entry_candle = candles[entry_index]
        # Pending setups are sized using the breakout trigger level as planned entry.
        entry_price = signal.breakout_level
    else:
        entry_index = signal.entry_index
        if entry_index is None or entry_index >= len(candles):
            return None
        entry_candle = candles[entry_index]
        # Triggered entries are modeled at breakout bar close.
        entry_price = entry_candle.close

    if entry_index < 14:
        return None

    try:
        atr14 = atr(candles[: entry_index + 1], 14)
    except ValueError:
        atr14 = entry_price * 0.05

    # Stop uses low of the entry day, but width may not exceed 1x ATR(14).
    capped_stop = entry_price - atr14
    stop_price = max(entry_candle.low, capped_stop)
    risk_per_share = entry_price - stop_price
    if risk_per_share <= 0:
        return None

    risk_amount = equity * risk_fraction
    shares = floor(risk_amount / risk_per_share)
    cash_cap = floor(equity / entry_price)
    shares = min(shares, cash_cap)
    if shares < 1:
        return None

    if is_pending:
        trailing_sma10 = sma([c.close for c in candles], 10) if len(candles) >= 10 else None
        return TradeResult(
            symbol=symbol,
            status="PENDING",
            equity=equity,
            risk_amount=risk_amount,
            entry_date=None,
            entry_price=entry_price,
            stop_price=stop_price,
            shares=shares,
            risk_per_share=risk_per_share,
            atr14=atr14,
            trailing_sma10=trailing_sma10,
            exit_price=None,
            exit_date=None,
            exit_reason=None,
            pnl_dollars=None,
            pnl_percent=None,
        )

    closes = [c.close for c in candles]
    exit_index: int | None = None
    trailing_sma10: float | None = None

    for idx in range(entry_index + 1, len(candles)):
        if idx + 1 < 10:
            continue
        trailing_sma10 = sma(closes[: idx + 1], 10)
        if closes[idx] < trailing_sma10:
            exit_index = idx
            break

    if trailing_sma10 is None and len(closes) >= 10:
        trailing_sma10 = sma(closes, 10)

    if exit_index is not None:
        exit_candle = candles[exit_index]
        exit_price = exit_candle.close
        pnl_dollars = (exit_price - entry_price) * shares
        pnl_percent = ((exit_price / entry_price) - 1) * 100 if entry_price > 0 else None
        status = "CLOSED"
        exit_date = exit_candle.date
        exit_reason = "close_below_sma10"
    else:
        mark_price = candles[-1].close
        pnl_dollars = (mark_price - entry_price) * shares
        pnl_percent = ((mark_price / entry_price) - 1) * 100 if entry_price > 0 else None
        status = "OPEN"
        exit_price = None
        exit_date = None
        exit_reason = None

    return TradeResult(
        symbol=symbol,
        status=status,
        equity=equity,
        risk_amount=risk_amount,
        entry_date=entry_candle.date,
        entry_price=entry_price,
        stop_price=stop_price,
        shares=shares,
        risk_per_share=risk_per_share,
        atr14=atr14,
        trailing_sma10=trailing_sma10,
        exit_price=exit_price,
        exit_date=exit_date,
        exit_reason=exit_reason,
        pnl_dollars=pnl_dollars,
        pnl_percent=pnl_percent,
    )
