import unittest

from app.indicators import atr, sma
from tests.helpers import build_candles


class IndicatorsTest(unittest.TestCase):
    def test_sma(self) -> None:
        values = [1, 2, 3, 4, 5]
        self.assertAlmostEqual(sma(values, 3), 4.0)

    def test_atr_positive(self) -> None:
        candles = build_candles(30, start_price=50.0, drift=0.004)
        value = atr(candles, 14)
        self.assertGreater(value, 0)


if __name__ == "__main__":
    unittest.main()
