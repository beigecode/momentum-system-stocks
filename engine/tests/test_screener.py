import unittest

from app.screener import run_screener
from tests.helpers import build_candles


class ScreenerTest(unittest.TestCase):
    def test_passes_liquidity_and_trend(self) -> None:
        candles = build_candles(80, start_price=20.0, drift=0.01, volume=700_000)
        result = run_screener("AAPL", candles)
        self.assertTrue(result.passed)

    def test_fails_volume(self) -> None:
        candles = build_candles(80, start_price=20.0, drift=0.01, volume=120_000)
        result = run_screener("AAPL", candles)
        self.assertFalse(result.passed)
        self.assertFalse(result.liquidity_ok)


if __name__ == "__main__":
    unittest.main()
