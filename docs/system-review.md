# System Review

## 1) What Is Good?

### Three strongest aspects

1. **Modular Python core**  
   `screener.py`, `signaller.py`, and `executor.py` are isolated modules with typed dataclasses, so each stage is testable independently.

2. **Deterministic strategy rules mapped directly to spec**  
   All key thresholds are explicit in code: price/volume liquidity gates, SMA(50) trend filter, 63-day riser threshold, 4-40 day tread window, <25% retracement, 2% risk sizing, ATR-capped stop, and SMA(10) trailing exit.

3. **Practical integration surface**  
   The same engine runs via CLI and FastAPI, while the Next.js UI only renders API results. This keeps strategy logic server-side and minimizes coupling.

### Trade-offs made for a 1-week build

- Chose daily bars only (no intraday execution model) to keep implementation stable and aligned with public free data limits.
- Used simple function-level tests instead of a full portfolio backtester framework.
- Prioritized deterministic, readable logic over micro-optimizing indicator loops.

## 2) What Can Be Improved?

### Missing for live trading

- No broker order routing, order state reconciliation, or fill/slippage model.
- No persistent position ledger or audit trail database.
- No scheduling/orchestration layer for production scans, retries, and alerting.

### Latency bottleneck and optimization

- **Potential bottleneck:** serial per-symbol data pulls from third-party APIs in `run_pipeline`.  
- **Optimization path:** batch requests where provider supports it, cache aggressively by symbol/date, parallelize I/O with bounded concurrency, and move indicator calculations to vectorized arrays if universe size grows.

## 3) What Is Lacking?

### Most critical professional component not implemented

- **Execution reliability stack**: robust order management (OMS), broker connectivity failover, and reconciliation against broker truth.

### Major failure scenario if deployed live

- **Data-provider outage or stale feed** could generate false signals and stale stop levels.  
  Without real-time data quality checks, heartbeat alarms, and broker-side protective orders, the system could enter or hold positions based on invalid inputs.
