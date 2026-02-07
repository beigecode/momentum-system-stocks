# API / Data Log

## Objective

Document which free/public data sources were used, why they were selected, and what constraints were encountered while implementing the momentum system.

## Sources Implemented

### 1) Alpha Vantage (`alpha_vantage`)
- Endpoint: `TIME_SERIES_DAILY`
- URL: [https://www.alphavantage.co/documentation/](https://www.alphavantage.co/documentation/)
- Why chosen:
  - Widely used market-data API with clear documentation.
  - Straightforward symbol-based daily OHLCV retrieval.
  - Good fit for a Python-first backend demo.
- Limitations encountered:
  - Free-tier request limits are restrictive for frequent multi-symbol scans.
  - Requires API key provisioning and key activation.
  - Initial cold scans can be slow without cache.

### 2) Stooq (`stooq`)
- Endpoint pattern: CSV daily history (`q/d/l`)
- URL: [https://stooq.com/db/h/](https://stooq.com/db/h/)
- Why chosen:
  - No API key required.
  - Fast and convenient fallback for scanning a fixed 20-symbol US tech universe.
  - Useful for demos when Alpha Vantage quota is exhausted.
- Limitations encountered:
  - Less formal API contract than Alpha Vantage.
  - Data schema is CSV-based and requires defensive parsing.

## Data-source Resolution Strategy

- `data_source=auto`:
  - Uses `alpha_vantage` when `ALPHAVANTAGE_API_KEY` is present.
  - Falls back to `stooq` when no key is configured.
- Explicit options: `alpha_vantage`, `stooq`, `mock`.

## Reliability Controls Added

- Disk cache per symbol/timeframe (`engine/.cache`) to reduce repeated network calls.
- TTL-based cache freshness (`DATA_CACHE_TTL_SECONDS`, default 6h).
- Alpha Vantage minimum-request interval throttle (`ALPHAVANTAGE_MIN_INTERVAL_SECONDS`, default 12.5s).
- Provider errors are surfaced in API responses to make setup/debugging explicit.

## Example API Payload

```json
{
  "data_source": "stooq",
  "equity": 100000,
  "limit": 260
}
```

`symbols` is optional; if omitted, the engine uses the fixed 20-stock US tech universe.
