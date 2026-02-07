from __future__ import annotations

from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.service import DEFAULT_UNIVERSE, resolve_data_source, run_pipeline

app = FastAPI(title="Momentum Engine API", version="0.1.0")


class ScanRequest(BaseModel):
    symbols: list[str] | None = Field(default=None, description="Universe override")
    data_source: Literal["auto", "mock", "alpha_vantage", "stooq"] = "auto"
    api_key: str | None = None
    equity: float = 100_000
    limit: int = 260


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/symbols")
def symbols() -> dict[str, list[str]]:
    return {"symbols": DEFAULT_UNIVERSE}


@app.post("/scan")
def scan(request: ScanRequest) -> dict:
    try:
        source_name, data_source = resolve_data_source(request.data_source, api_key=request.api_key)
        result = run_pipeline(
            data_source=data_source,
            source_name=source_name,
            symbols=request.symbols,
            equity=request.equity,
            limit=request.limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"unexpected error: {exc}") from exc

    return result.to_dict()
