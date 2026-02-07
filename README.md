# python-task

Python-first momentum breakout trading deliverable with a lightweight Next.js UI.

## Structure

- `engine/`: Core Python trading system (Screener, Signaller, Executor) + FastAPI + CLI + tests.
- `web/`: Next.js 14 + Tailwind + shadcn-style UI components for dashboarding scan results.
- `docs/`: Supporting notes.
- `docker-compose.yml`: Optional local orchestration.

## Quick start

### 1) Run Python engine API

```bash
cd engine
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
export ALPHAVANTAGE_API_KEY=YOUR_KEY   # set this in the SAME terminal where uvicorn runs
uvicorn api:app --reload --port 8000
```

### 2) Run UI

```bash
cd web
npm install
npm run dev
```

Set API URL for web if needed:

```bash
export PYTHON_API_URL=http://localhost:8000
export PYTHON_DATA_SOURCE=stooq   # default web source; no key required
# export PYTHON_SYMBOLS=AAPL,MSFT,NVDA   # optional override; omit to use the fixed 20-stock universe
```

## CLI usage

```bash
cd engine
python3 cli.py scan --source auto --symbols AAPL MSFT NVDA
python3 cli.py scan --source stooq --symbols AAPL MSFT NVDA
python3 cli.py scan --source alpha_vantage --symbols AAPL --api-key YOUR_KEY
```

## Real data defaults

- API/CLI default source is `auto`.
- `auto` chooses `alpha_vantage` when `ALPHAVANTAGE_API_KEY` exists, otherwise it uses `stooq`.
- Engine default universe is a fixed list of 20 liquid US tech stocks (used when `symbols` is omitted).
- Disk cache is enabled in `engine/.cache` (`DATA_CACHE_TTL_SECONDS`, default 6 hours).
- Alpha Vantage throttle is enabled (`ALPHAVANTAGE_MIN_INTERVAL_SECONDS`, default 12.5s/request).
