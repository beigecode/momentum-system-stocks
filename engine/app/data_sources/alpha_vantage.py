from __future__ import annotations

import json
import os
import time
from datetime import date
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app.data_sources.cache import load_cached_candles, save_cached_candles
from app.models import Candle

ALPHAVANTAGE_URL = "https://www.alphavantage.co/query"


class AlphaVantageDataSource:
    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.getenv("ALPHAVANTAGE_API_KEY")
        if not self.api_key:
            raise ValueError("ALPHAVANTAGE_API_KEY is required for alpha_vantage source")
        self.cache_ttl_seconds = int(os.getenv("DATA_CACHE_TTL_SECONDS", "21600"))
        self.min_interval_seconds = float(os.getenv("ALPHAVANTAGE_MIN_INTERVAL_SECONDS", "12.5"))
        # Free keys reliably support compact daily history (latest ~100 points).
        self.outputsize = os.getenv("ALPHAVANTAGE_OUTPUTSIZE", "compact")
        self._last_request_ts = 0.0

    def get_daily_ohlcv(self, symbol: str, limit: int = 260) -> list[Candle]:
        cache_key = f"{symbol.upper()}_{limit}"
        cached = load_cached_candles("alpha_vantage_daily", cache_key, self.cache_ttl_seconds)
        if cached:
            return cached

        self._throttle()

        params = {
            "function": "TIME_SERIES_DAILY",
            "symbol": symbol,
            "outputsize": self.outputsize,
            "apikey": self.api_key,
        }
        url = f"{ALPHAVANTAGE_URL}?{urlencode(params)}"
        request = Request(url, headers={"User-Agent": "momentum-engine/0.1"})

        try:
            with urlopen(request, timeout=20) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except URLError as exc:
            stale = load_cached_candles("alpha_vantage_daily", cache_key, 365 * 24 * 3600)
            if stale:
                return stale
            raise ValueError(f"failed to fetch {symbol} from Alpha Vantage: {exc}") from exc

        series = payload.get("Time Series (Daily)")
        if not isinstance(series, dict):
            note = payload.get("Note") or payload.get("Error Message") or payload.get("Information")
            if note:
                raise ValueError(f"alpha_vantage error for {symbol}: {note}")
            return []

        candles: list[Candle] = []
        for day, values in series.items():
            candles.append(
                Candle(
                    date=date.fromisoformat(day),
                    open=float(values["1. open"]),
                    high=float(values["2. high"]),
                    low=float(values["3. low"]),
                    close=float(values["4. close"]),
                    volume=int(float(values["5. volume"])),
                )
            )

        candles.sort(key=lambda c: c.date)
        trimmed = candles[-limit:]
        if trimmed:
            save_cached_candles("alpha_vantage_daily", cache_key, trimmed)
        return trimmed

    def _throttle(self) -> None:
        now = time.monotonic()
        wait_seconds = self.min_interval_seconds - (now - self._last_request_ts)
        if wait_seconds > 0:
            time.sleep(wait_seconds)
        self._last_request_ts = time.monotonic()
