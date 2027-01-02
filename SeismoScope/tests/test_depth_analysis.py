"""Unit tests for SeismoScope depth-band analysis."""

import sys
import unittest
from pathlib import Path

import pandas as pd

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from depth_analysis import (
    classify_depth_band,
    depth_band_summary,
    event_type_summary,
    prepare_depth_records,
)


class TestDepthAnalysis(unittest.TestCase):
    def setUp(self) -> None:
        self.sample = pd.DataFrame(
            [
                # Shallow, major (mag >= 5.0)
                {
                    "time": "2026-06-01T10:00:00Z",
                    "latitude": "35.0",
                    "longitude": "139.0",
                    "depth": "10.0",
                    "mag": "5.5",
                    "type": "earthquake",
                },
                # Shallow, non-major
                {
                    "time": "2026-06-01T11:00:00Z",
                    "latitude": "36.0",
                    "longitude": "140.0",
                    "depth": "30.0",
                    "mag": "4.5",
                    "type": "earthquake",
                },
                # Intermediate
                {
                    "time": "2026-06-02T12:00:00Z",
                    "latitude": "-20.0",
                    "longitude": "-70.0",
                    "depth": "120.0",
                    "mag": "5.0",
                    "type": "earthquake",
                },
                # Deep
                {
                    "time": "2026-06-03T13:00:00Z",
                    "latitude": "-15.0",
                    "longitude": "-175.0",
                    "depth": "350.0",
                    "mag": "4.8",
                    "type": "quarry blast",
                },
                # Invalid marker "?" in mag - must be excluded
                {
                    "time": "2026-06-04T14:00:00Z",
                    "latitude": "35.0",
                    "longitude": "139.0",
                    "depth": "25.0",
                    "mag": "?",
                    "type": "earthquake",
                },
                # Negative depth - must be excluded
                {
                    "time": "2026-06-05T15:00:00Z",
                    "latitude": "35.0",
                    "longitude": "139.0",
                    "depth": "-5.0",
                    "mag": "3.2",
                    "type": "earthquake",
                },
            ]
        )

    def test_classify_depth_band_boundaries(self) -> None:
        self.assertEqual(classify_depth_band(0.0), "Shallow (<70 km)")
        self.assertEqual(classify_depth_band(69.9), "Shallow (<70 km)")
        self.assertEqual(classify_depth_band(70.0), "Intermediate (70-300 km)")
        self.assertEqual(classify_depth_band(299.9), "Intermediate (70-300 km)")
        self.assertEqual(classify_depth_band(300.0), "Deep (>=300 km)")

    def test_prepare_filters_missing_and_negative_depths(self) -> None:
        prepared = prepare_depth_records(self.sample)
        self.assertEqual(len(prepared), 4)
        self.assertTrue((prepared["depth"] >= 0).all())

    def test_prepare_handles_empty_dataframe(self) -> None:
        empty = pd.DataFrame(columns=self.sample.columns)
        self.assertTrue(prepare_depth_records(empty).empty)

    def test_depth_band_summary_stats_and_major_share(self) -> None:
        summary = depth_band_summary(self.sample)
        self.assertEqual(len(summary), 3)
        shallow = summary[summary["depth_band"] == "Shallow (<70 km)"].iloc[0]
        self.assertEqual(int(shallow["event_count"]), 2)
        self.assertEqual(float(shallow["mean_mag"]), 5.0)
        self.assertEqual(float(shallow["max_mag"]), 5.5)
        self.assertEqual(float(shallow["major_event_pct"]), 50.0)

    def test_event_type_summary_groups_correctly(self) -> None:
        summary = event_type_summary(self.sample)
        eq = summary[summary["type"] == "earthquake"].iloc[0]
        self.assertEqual(int(eq["event_count"]), 3)
        self.assertEqual(float(eq["mean_mag"]), 5.0)

    def test_empty_input_returns_empty_summaries(self) -> None:
        empty = pd.DataFrame(columns=self.sample.columns)
        self.assertTrue(depth_band_summary(empty).empty)
        self.assertTrue(event_type_summary(empty).empty)


if __name__ == "__main__":
    unittest.main()
