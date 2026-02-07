from __future__ import annotations

import csv
import os
from datetime import date
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app.data_sources.cache import load_cached_candles, save_cached_candles
from app.models import Candle

STOOQ_URL = "https://stooq.com/q/d/l/"


class StooqDataSource:
    def __init__(self, cache_ttl_seconds: int | None = None) -> None:
        self.cache_ttl_seconds = cache_ttl_seconds or int(os.getenv("DATA_CACHE_TTL_SECONDS", "21600"))

    def get_daily_ohlcv(self, symbol: str, limit: int = 260) -> list[Candle]:
        cache_key = f"{symbol.upper()}_{limit}"
        cached = load_cached_candles("stooq_daily", cache_key, self.cache_ttl_seconds)
        if cached:
            return cached

        params = {"s": f"{symbol.lower()}.us", "i": "d"}
        url = f"{STOOQ_URL}?{urlencode(params)}"
        request = Request(url, headers={"User-Agent": "momentum-engine/0.1"})

        with urlopen(request, timeout=20) as response:
            text = response.read().decode("utf-8")

        reader = csv.DictReader(text.splitlines())
        candles: list[Candle] = []
        for row in reader:
            try:
                candles.append(
                    Candle(
                        date=date.fromisoformat(row["Date"]),
                        open=float(row["Open"]),
                        high=float(row["High"]),
                        low=float(row["Low"]),
                        close=float(row["Close"]),
                        volume=int(float(row["Volume"])),
                    )
                )
            except (ValueError, KeyError, TypeError):
                continue

        candles.sort(key=lambda c: c.date)
        trimmed = candles[-limit:]
        if trimmed:
            save_cached_candles("stooq_daily", cache_key, trimmed)
        return trimmed
