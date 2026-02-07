from __future__ import annotations

import json
import os
import time
from datetime import date
from pathlib import Path

from app.models import Candle

ENGINE_ROOT = Path(__file__).resolve().parents[2]
CACHE_ROOT = Path(os.getenv("MOMENTUM_CACHE_DIR", ENGINE_ROOT / ".cache"))


def load_cached_candles(namespace: str, key: str, max_age_seconds: int) -> list[Candle] | None:
    path = _cache_path(namespace, key)
    if not path.exists():
        return None

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None

    cached_at = int(payload.get("cached_at", 0))
    if cached_at <= 0:
        return None

    age = time.time() - cached_at
    if age > max_age_seconds:
        return None

    raw = payload.get("candles")
    if not isinstance(raw, list):
        return None

    candles: list[Candle] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        try:
            candles.append(
                Candle(
                    date=date.fromisoformat(str(item["date"])),
                    open=float(item["open"]),
                    high=float(item["high"]),
                    low=float(item["low"]),
                    close=float(item["close"]),
                    volume=int(item["volume"]),
                )
            )
        except (KeyError, ValueError, TypeError):
            continue

    return candles if candles else None


def save_cached_candles(namespace: str, key: str, candles: list[Candle]) -> None:
    payload = {
        "cached_at": int(time.time()),
        "candles": [
            {
                "date": c.date.isoformat(),
                "open": c.open,
                "high": c.high,
                "low": c.low,
                "close": c.close,
                "volume": c.volume,
            }
            for c in candles
        ],
    }
    path = _cache_path(namespace, key)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")


def _cache_path(namespace: str, key: str) -> Path:
    safe_key = "".join(ch.lower() if ch.isalnum() else "_" for ch in key).strip("_")
    if not safe_key:
        safe_key = "default"
    return CACHE_ROOT / namespace / f"{safe_key}.json"
