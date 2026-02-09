import unittest

from app.executor import execute_trade
from app.models import Candle, SignalResult
from app.signaller import run_signaller
from tests.helpers import build_candles, inject_base_and_breakout


class ExecutorTest(unittest.TestCase):
    def test_sizes_trade(self) -> None:
        candles = build_candles(120, start_price=40.0, drift=0.009, volume=900_000)
        candles = inject_base_and_breakout(candles)
        signal = run_signaller("NVDA", candles)

        trade = execute_trade("NVDA", candles, signal, equity=100_000)
        self.assertIsNotNone(trade)
        assert trade is not None
        self.assertGreater(trade.shares, 0)
        self.assertIn(trade.status, {"OPEN", "CLOSED"})
        self.assertIsNotNone(trade.entry_date)
        self.assertGreater(trade.atr14, 0)

    def test_trailing_sma10_can_close_trade(self) -> None:
        candles = build_candles(140, start_price=45.0, drift=0.006, volume=950_000)
        entry_index = 110
        breakout_level = candles[entry_index].close * 1.01

        entry_candle = candles[entry_index]
        candles[entry_index] = Candle(
            date=entry_candle.date,
            open=breakout_level * 0.998,
            high=breakout_level * 1.01,
            low=breakout_level * 0.995,
            close=breakout_level,
            volume=1_300_000,
        )

        for idx in range(entry_index + 1, len(candles)):
            prior = candles[idx - 1]
            close = prior.close * 0.97
            candles[idx] = Candle(
                date=candles[idx].date,
                open=close * 0.998,
                high=close * 1.002,
                low=close * 0.992,
                close=close,
                volume=1_000_000,
            )

        signal = SignalResult(
            symbol="AMD",
            has_riser=True,
            has_tread=True,
            setup_ready=True,
            rise_percent=0.35,
            peak_price=candles[entry_index - 10].high,
            breakout_level=breakout_level,
            breakout_triggered=True,
            consolidation_days=10,
            retracement=0.12,
            entry_index=entry_index,
            entry_date=candles[entry_index].date,
        )

        trade = execute_trade("AMD", candles, signal, equity=100_000)
        self.assertIsNotNone(trade)
        assert trade is not None
        self.assertEqual(trade.status, "CLOSED")
        self.assertIsNotNone(trade.exit_date)
        self.assertIsNotNone(trade.exit_price)
        self.assertEqual(trade.exit_reason, "close_below_sma10")

    def test_pending_trade_is_simulated_for_setup(self) -> None:
        candles = build_candles(140, start_price=55.0, drift=0.007, volume=900_000)
        signal = SignalResult(
            symbol="AAPL",
            has_riser=True,
            has_tread=True,
            setup_ready=True,
            rise_percent=0.34,
            peak_price=candles[-20].high,
            breakout_level=candles[-1].high * 1.01,
            breakout_triggered=False,
            consolidation_days=12,
            retracement=0.11,
            entry_index=None,
            entry_date=None,
        )

        trade = execute_trade("AAPL", candles, signal, equity=100_000)
        self.assertIsNotNone(trade)
        assert trade is not None
        self.assertEqual(trade.status, "PENDING")
        self.assertIsNone(trade.entry_date)


if __name__ == "__main__":
    unittest.main()
