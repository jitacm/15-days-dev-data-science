"""Unit tests for ComplaintLens routing delay analysis."""

import sys
import unittest
from pathlib import Path

import pandas as pd

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from delay_analysis import (
    delay_by_channel,
    delay_by_product,
    prepare_delay_records,
)


class TestDelayAnalysis(unittest.TestCase):
    def setUp(self) -> None:
        self.sample = pd.DataFrame(
            [
                # Valid 2-day delay, timely
                {
                    "Date received": "2026-06-01",
                    "Date sent to company": "2026-06-03",
                    "Product": "Credit card",
                    "Company": "Alpha Bank",
                    "Submitted via": "Web",
                    "Timely response?": "Yes",
                },
                # Valid 4-day delay, not timely
                {
                    "Date received": "2026-06-02",
                    "Date sent to company": "2026-06-06",
                    "Product": "Credit card",
                    "Company": "Alpha Bank",
                    "Submitted via": "Web",
                    "Timely response?": "No",
                },
                # Valid 0-day delay, timely
                {
                    "Date received": "2026-06-05",
                    "Date sent to company": "2026-06-05",
                    "Product": "Mortgage",
                    "Company": "Beta Home",
                    "Submitted via": "Phone",
                    "Timely response?": "yes",
                },
                # Negative delay (sent before received) - must be excluded
                {
                    "Date received": "2026-06-10",
                    "Date sent to company": "2026-06-08",
                    "Product": "Mortgage",
                    "Company": "Beta Home",
                    "Submitted via": "Phone",
                    "Timely response?": "Yes",
                },
                # Missing date marker "?" - must be excluded
                {
                    "Date received": "?",
                    "Date sent to company": "2026-06-08",
                    "Product": "Loan",
                    "Company": "Gamma Fin",
                    "Submitted via": "Postal mail",
                    "Timely response?": "Yes",
                },
            ]
        )

    def test_prepare_filters_negative_and_invalid_dates(self) -> None:
        prepared = prepare_delay_records(self.sample)
        self.assertEqual(len(prepared), 3)
        self.assertTrue((prepared["delay_days"] >= 0).all())

    def test_prepare_handles_empty_dataframe(self) -> None:
        empty = pd.DataFrame(columns=self.sample.columns)
        self.assertTrue(prepare_delay_records(empty).empty)

    def test_delay_by_product_stats_and_timely_rate(self) -> None:
        summary = delay_by_product(self.sample)
        cc = summary[summary["Product"] == "Credit card"].iloc[0]
        self.assertEqual(int(cc["complaint_count"]), 2)
        self.assertEqual(float(cc["mean_delay_days"]), 3.0)
        self.assertEqual(float(cc["median_delay_days"]), 3.0)
        self.assertEqual(int(cc["max_delay_days"]), 4)
        self.assertEqual(float(cc["timely_rate_pct"]), 50.0)

    def test_delay_by_product_case_insensitive_yes(self) -> None:
        summary = delay_by_product(self.sample)
        mortgage = summary[summary["Product"] == "Mortgage"].iloc[0]
        self.assertEqual(int(mortgage["complaint_count"]), 1)
        self.assertEqual(float(mortgage["timely_rate_pct"]), 100.0)

    def test_delay_by_channel_groups_correctly(self) -> None:
        summary = delay_by_channel(self.sample)
        web = summary[summary["Submitted via"] == "Web"].iloc[0]
        self.assertEqual(int(web["complaint_count"]), 2)
        self.assertEqual(float(web["mean_delay_days"]), 3.0)

    def test_empty_input_returns_empty_summaries(self) -> None:
        empty = pd.DataFrame(columns=self.sample.columns)
        self.assertTrue(delay_by_product(empty).empty)
        self.assertTrue(delay_by_channel(empty).empty)


if __name__ == "__main__":
    unittest.main()
