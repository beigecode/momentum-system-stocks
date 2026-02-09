# System Review

## 1) What Is Good?

### Three strongest aspects

1. **The code is organized and easy to follow**  
   I separated the strategy into three clear modules: `screener.py`, `signaller.py`, and `executor.py`.  
   Each module does one job, so debugging and testing are simpler.

2. **The implementation matches the test rules exactly**  
   The same rules from the PDF are implemented directly in code: liquidity and trend filters, Riser/Tread setup, 2% risk sizing, low-of-day stop with ATR cap, and 10-day SMA trailing exit.

3. **One Python engine powers both API and UI**  
   I kept all strategy logic in Python and exposed it through FastAPI.  
   The web app is only a presentation layer, so there is a single source of truth.

### Trade-offs made for a 1-week build

- I used daily candles only (not intraday) to keep scope realistic for a one-week test.
- I focused on testing core functions instead of building a full portfolio backtester.
- I prioritized clarity and correctness over deep performance tuning.

## 2) What Can Be Improved?

### Missing for live trading

- There is no broker integration yet, so orders are simulated.
- There is no persistent database for positions and trade history.
- There is no production scheduler or alerting pipeline yet.

### Latency bottleneck and optimization

- **Likely bottleneck:** market data is pulled one symbol at a time in `run_pipeline`.  
- **How I would improve it:** use controlled parallel requests, stronger caching by symbol/date, and faster indicator calculations if the universe grows.

## 3) What Is Lacking?

### Most critical professional component not implemented

- **Most important missing piece:** a real execution layer connected to a broker, with full order state tracking.

### Major failure scenario if deployed live

- **Main failure risk:** stale or incorrect data from the provider.  
  If the feed is delayed, the system can produce wrong signals and wrong stop levels.
