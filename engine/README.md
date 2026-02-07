# Engine (Python Core)

This package contains the required modules:

- `app/screener.py`
- `app/signaller.py`
- `app/executor.py`

It also includes:

- `api.py`: FastAPI wrapper.
- `cli.py`: command-line runner.
- `tests/`: unit tests.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Run API

```bash
export ALPHAVANTAGE_API_KEY=YOUR_KEY   # optional for auto mode
uvicorn api:app --reload --port 8000
```

## Run CLI

```bash
python3 cli.py scan --source auto --symbols AAPL MSFT NVDA
python3 cli.py scan --source stooq --symbols AAPL MSFT NVDA
python3 cli.py scan --source alpha_vantage --symbols AAPL --api-key YOUR_KEY
python3 cli.py scan --source stooq   # uses fixed 20-stock US tech universe
```

## Real-data settings

- `DATA_CACHE_TTL_SECONDS` (default `21600`) controls local OHLCV cache age.
- `ALPHAVANTAGE_MIN_INTERVAL_SECONDS` (default `12.5`) protects free-tier request rate.
- `ALPHAVANTAGE_OUTPUTSIZE` (default `compact`) can be set to `full` if your plan supports it.

## Run tests

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```
