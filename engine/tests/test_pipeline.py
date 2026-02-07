import unittest

from app.data_sources.mock import MockDataSource
from app.service import run_pipeline


class PipelineTest(unittest.TestCase):
    def test_pipeline_outputs(self) -> None:
        result = run_pipeline(
            data_source=MockDataSource(),
            source_name="mock",
            symbols=["AAPL", "TSLA", "MSFT"],
            limit=200,
        )

        self.assertEqual(result.source, "mock")
        self.assertGreaterEqual(len(result.screened), 1)


if __name__ == "__main__":
    unittest.main()
