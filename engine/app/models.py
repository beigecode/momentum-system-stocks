from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from typing import Any


@dataclass(frozen=True)
class Candle:
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: int


@dataclass(frozen=True)
class ScreenResult:
    symbol: str
    close: float
    sma50: float
    avg_volume50: float
    liquidity_ok: bool
    trend_ok: bool
    passed: bool


@dataclass(frozen=True)
class SignalResult:
    symbol: str
    has_riser: bool
    has_tread: bool
    setup_ready: bool
    rise_percent: float | None
    peak_price: float | None
    breakout_level: float | None
    breakout_triggered: bool
    consolidation_days: int | None
    retracement: float | None
    entry_index: int | None
    entry_date: date | None


@dataclass(frozen=True)
class TradeResult:
    symbol: str
    status: str
    equity: float
    risk_amount: float
    entry_date: date | None
    entry_price: float
    stop_price: float
    shares: int
    risk_per_share: float
    atr14: float
    trailing_sma10: float | None
    exit_price: float | None
    exit_date: date | None
    exit_reason: str | None
    pnl_dollars: float | None
    pnl_percent: float | None


@dataclass(frozen=True)
class PipelineResult:
    as_of: date
    source: str
    symbols: list[str]
    screened: list[ScreenResult]
    signals: list[SignalResult]
    trades: list[TradeResult]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
