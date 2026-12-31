"""Unit tests for UrbanFlow peak-hour analysis."""

import sys
import unittest
from pathlib import Path

import pandas as pd

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from peak_hour_analysis import find_peak_hours, hourly_summary, prepare_hourly_trips


class TestPeakHourAnalysis(unittest.TestCase):
    def setUp(self) -> None:
        self.sample = pd.DataFrame(
            [
                # Weekday (Monday) 08:00 - two valid trips (10 min, 20 min)
                {
                    "started_at": "2026-06-01T08:00:00",
                    "ended_at": "2026-06-01T08:10:00",
                    "start_lat": "40.71",
                    "start_lng": "-74.00",
                },
                {
                    "started_at": "2026-06-01T08:30:00",
                    "ended_at": "2026-06-01T08:50:00",
                    "start_lat": "40.71",
                    "start_lng": "-74.00",
                },
                # Weekday (Monday) 17:00 - one valid trip (15 min)
                {
                    "started_at": "2026-06-01T17:15:00",
                    "ended_at": "2026-06-01T17:30:00",
                    "start_lat": "40.72",
                    "start_lng": "-73.99",
                },
                # Weekend (Saturday) 14:00 - one valid trip (30 min)
                {
                    "started_at": "2026-06-06T14:00:00",
                    "ended_at": "2026-06-06T14:30:00",
                    "start_lat": "40.73",
                    "start_lng": "-73.98",
                },
                # Negative duration - should be excluded
                {
                    "started_at": "2026-06-01T09:10:00",
                    "ended_at": "2026-06-01T09:00:00",
                    "start_lat": "40.71",
                    "start_lng": "-74.00",
                },
                # Invalid timestamp - should be excluded
                {
                    "started_at": "not-a-date",
                    "ended_at": "2026-06-01T10:00:00",
                    "start_lat": "40.71",
                    "start_lng": "-74.00",
                },
            ]
        )

    def test_prepare_filters_invalid_and_negative_trips(self) -> None:
        prepared = prepare_hourly_trips(self.sample)
        self.assertEqual(len(prepared), 4)
        self.assertSetEqual(set(prepared["day_type"]), {"Weekday", "Weekend"})

    def test_prepare_handles_empty_dataframe(self) -> None:
        empty = pd.DataFrame(columns=["started_at", "ended_at", "start_lat", "start_lng"])
        prepared = prepare_hourly_trips(empty)
        self.assertTrue(prepared.empty)

    def test_hourly_summary_counts_and_median_duration(self) -> None:
        summary = hourly_summary(self.sample)
        mon_8 = summary[(summary["day_type"] == "Weekday") & (summary["hour"] == 8)]
        self.assertEqual(int(mon_8["trip_count"].iloc[0]), 2)
        self.assertEqual(float(mon_8["median_minutes"].iloc[0]), 15.0)

    def test_hourly_summary_weekend_group(self) -> None:
        summary = hourly_summary(self.sample)
        sat_14 = summary[(summary["day_type"] == "Weekend") & (summary["hour"] == 14)]
        self.assertEqual(int(sat_14["trip_count"].iloc[0]), 1)
        self.assertEqual(float(sat_14["median_minutes"].iloc[0]), 30.0)

    def test_find_peak_hours_returns_busiest_hour(self) -> None:
        summary = hourly_summary(self.sample)
        peaks = find_peak_hours(summary)
        self.assertEqual(peaks["Weekday"]["peak_hour"], 8)
        self.assertEqual(peaks["Weekday"]["trip_count"], 2)
        self.assertEqual(peaks["Weekend"]["peak_hour"], 14)

    def test_find_peak_hours_empty_summary(self) -> None:
        empty_summary = pd.DataFrame(
            columns=["day_type", "hour", "trip_count", "median_minutes"]
        )
        self.assertEqual(find_peak_hours(empty_summary), {})


if __name__ == "__main__":
    unittest.main()
