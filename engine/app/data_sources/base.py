from __future__ import annotations

from typing import Protocol

from app.models import Candle


class DataSource(Protocol):
    def get_daily_ohlcv(self, symbol: str, limit: int = 260) -> list[Candle]:
        ...
