import unittest

from app.signaller import run_signaller
from tests.helpers import build_candles, inject_base_and_breakout


class SignallerTest(unittest.TestCase):
    def test_detects_setup_and_breakout(self) -> None:
        candles = build_candles(120, start_price=30.0, drift=0.01, volume=900_000)
        candles = inject_base_and_breakout(candles)

        result = run_signaller("TSLA", candles)
        self.assertTrue(result.setup_ready)
        self.assertTrue(result.breakout_triggered)
        self.assertIsNotNone(result.rise_percent)
        self.assertIsNotNone(result.breakout_level)
        self.assertIsNotNone(result.entry_index)
        self.assertIsNotNone(result.entry_date)


if __name__ == "__main__":
    unittest.main()
