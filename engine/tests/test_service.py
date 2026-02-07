import os
import unittest
from unittest.mock import patch

from app.data_sources.alpha_vantage import AlphaVantageDataSource
from app.data_sources.stooq import StooqDataSource
from app.service import resolve_data_source


class ServiceTest(unittest.TestCase):
    def test_auto_resolves_alpha_with_key(self) -> None:
        source_name, source = resolve_data_source("auto", api_key="demo-key")
        self.assertEqual(source_name, "alpha_vantage")
        self.assertIsInstance(source, AlphaVantageDataSource)

    def test_auto_resolves_stooq_without_key(self) -> None:
        with patch.dict(os.environ, {"ALPHAVANTAGE_API_KEY": ""}, clear=False):
            source_name, source = resolve_data_source("auto")
        self.assertEqual(source_name, "stooq")
        self.assertIsInstance(source, StooqDataSource)


if __name__ == "__main__":
    unittest.main()
