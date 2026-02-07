from __future__ import annotations

from app.models import Candle, SignalResult


def run_signaller(
    symbol: str,
    candles: list[Candle],
    rise_lookback: int = 63,
    min_rise: float = 0.30,
    min_consolidation_days: int = 4,
    max_consolidation_days: int = 40,
    max_retracement: float = 0.25,
) -> SignalResult:
    if len(candles) < rise_lookback + min_consolidation_days + 1:
        return _empty_signal(symbol)

    end_index = len(candles) - 1
    window_size = rise_lookback + max_consolidation_days + 2
    window_start = max(0, len(candles) - window_size)

    # Peak is chosen from history before the latest bar so a current-bar breakout can be tested.
    peak_range = candles[window_start:end_index]
    if not peak_range:
        return _empty_signal(symbol)

    peak_local_idx = max(range(len(peak_range)), key=lambda idx: peak_range[idx].high)
    peak_idx = window_start + peak_local_idx
    peak_price = candles[peak_idx].high

    rise_percent: float | None = None
    has_riser = False
    anchor_idx = peak_idx - rise_lookback
    if anchor_idx >= 0 and candles[anchor_idx].close > 0:
        rise_percent = (peak_price / candles[anchor_idx].close) - 1
        has_riser = rise_percent >= min_rise

    if peak_idx >= end_index:
        return SignalResult(
            symbol=symbol,
            has_riser=has_riser,
            has_tread=False,
            setup_ready=False,
            rise_percent=rise_percent,
            peak_price=peak_price,
            breakout_level=None,
            breakout_triggered=False,
            consolidation_days=None,
            retracement=None,
            entry_index=None,
            entry_date=None,
        )

    breakout_idx: int | None = None
    breakout_level: float | None = None
    max_entry_idx = min(end_index, peak_idx + max_consolidation_days + 1)
    min_entry_idx = peak_idx + min_consolidation_days + 1

    for entry_idx in range(min_entry_idx, max_entry_idx + 1):
        consolidation = candles[peak_idx + 1 : entry_idx]
        if not consolidation:
            continue
        candidate_level = max(peak_price, max(c.high for c in consolidation))
        if candles[entry_idx].close > candidate_level:
            breakout_idx = entry_idx
            breakout_level = candidate_level
            break

    if breakout_idx is None:
        consolidation = candles[peak_idx + 1 : end_index + 1]
        if not consolidation:
            return _empty_signal(symbol)

        consolidation_days = len(consolidation)
        retracement = _retracement(peak_price, consolidation)
        has_tread = (
            min_consolidation_days <= consolidation_days <= max_consolidation_days
            and retracement is not None
            and retracement < max_retracement
        )
        setup_ready = has_riser and has_tread
        breakout_level = max(peak_price, max(c.high for c in consolidation))

        return SignalResult(
            symbol=symbol,
            has_riser=has_riser,
            has_tread=has_tread,
            setup_ready=setup_ready,
            rise_percent=rise_percent,
            peak_price=peak_price,
            breakout_level=breakout_level if setup_ready else None,
            breakout_triggered=False,
            consolidation_days=consolidation_days,
            retracement=retracement,
            entry_index=None,
            entry_date=None,
        )

    consolidation = candles[peak_idx + 1 : breakout_idx]
    if not consolidation:
        return _empty_signal(symbol)

    consolidation_days = len(consolidation)
    retracement = _retracement(peak_price, consolidation)
    has_tread = (
        min_consolidation_days <= consolidation_days <= max_consolidation_days
        and retracement is not None
        and retracement < max_retracement
    )
    setup_ready = has_riser and has_tread

    return SignalResult(
        symbol=symbol,
        has_riser=has_riser,
        has_tread=has_tread,
        setup_ready=setup_ready,
        rise_percent=rise_percent,
        peak_price=peak_price,
        breakout_level=breakout_level if setup_ready else None,
        breakout_triggered=setup_ready,
        consolidation_days=consolidation_days,
        retracement=retracement,
        entry_index=breakout_idx if setup_ready else None,
        entry_date=candles[breakout_idx].date if setup_ready else None,
    )


def _retracement(peak_price: float, consolidation: list[Candle]) -> float | None:
    if peak_price <= 0:
        return None
    consolidation_low = min(c.low for c in consolidation)
    return (peak_price - consolidation_low) / peak_price


def _empty_signal(symbol: str) -> SignalResult:
    return SignalResult(
        symbol=symbol,
        has_riser=False,
        has_tread=False,
        setup_ready=False,
        rise_percent=None,
        peak_price=None,
        breakout_level=None,
        breakout_triggered=False,
        consolidation_days=None,
        retracement=None,
        entry_index=None,
        entry_date=None,
    )
