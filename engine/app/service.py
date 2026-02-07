from __future__ import annotations

import os
from datetime import date

from app.data_sources.alpha_vantage import AlphaVantageDataSource
from app.data_sources.base import DataSource
from app.data_sources.mock import MockDataSource
from app.data_sources.stooq import StooqDataSource
from app.executor import execute_trade
from app.models import PipelineResult, ScreenResult, SignalResult, TradeResult
from app.screener import run_screener
from app.signaller import run_signaller

DEFAULT_UNIVERSE = [
    "AAPL",
    "MSFT",
    "NVDA",
    "AMZN",
    "GOOGL",
    "META",
    "ORCL",
    "AMD",
    "TSLA",
    "NFLX",
    "AVGO",
    "ADBE",
    "CRM",
    "CSCO",
    "INTC",
    "QCOM",
    "TXN",
    "MU",
    "NOW",
    "PLTR",
]


def resolve_data_source(source: str, api_key: str | None = None) -> tuple[str, DataSource]:
    if source == "mock":
        return ("mock", MockDataSource())
    if source == "alpha_vantage":
        return ("alpha_vantage", AlphaVantageDataSource(api_key=api_key))
    if source == "stooq":
        return ("stooq", StooqDataSource())
    if source == "auto":
        effective_key = api_key or os.getenv("ALPHAVANTAGE_API_KEY")
        if effective_key:
            return ("alpha_vantage", AlphaVantageDataSource(api_key=effective_key))
        return ("stooq", StooqDataSource())
    raise ValueError(f"unsupported data source: {source}")


def run_pipeline(
    data_source: DataSource,
    source_name: str,
    symbols: list[str] | None = None,
    equity: float = 100_000,
    limit: int = 260,
) -> PipelineResult:
    universe = symbols or DEFAULT_UNIVERSE

    screened: list[ScreenResult] = []
    signals: list[SignalResult] = []
    trades: list[TradeResult] = []
    fetched_any = False
    fetch_errors: list[str] = []

    as_of = date.today()

    for symbol in universe:
        try:
            candles = data_source.get_daily_ohlcv(symbol=symbol, limit=limit)
        except Exception as exc:
            fetch_errors.append(f"{symbol}: {exc}")
            continue
        if not candles:
            continue
        fetched_any = True

        as_of = max(as_of, candles[-1].date)

        try:
            screen = run_screener(symbol, candles)
        except ValueError:
            continue

        screened.append(screen)

        if not screen.passed:
            continue

        signal = run_signaller(symbol, candles)
        signals.append(signal)

        trade = execute_trade(symbol=symbol, candles=candles, signal=signal, equity=equity)
        if trade:
            trades.append(trade)

    if not fetched_any:
        suffix = ""
        if fetch_errors:
            suffix = f" (provider errors: {' | '.join(fetch_errors[:3])})"
        raise ValueError(f"no market data retrieved for source={source_name}{suffix}")

    return PipelineResult(
        as_of=as_of,
        source=source_name,
        symbols=universe,
        screened=screened,
        signals=signals,
        trades=trades,
    )
