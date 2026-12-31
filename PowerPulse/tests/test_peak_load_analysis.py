"""Unit tests for PowerPulse peak-load analysis."""

import sys
import unittest
from pathlib import Path

import pandas as pd

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from peak_load_analysis import (
    find_peak_load_hours,
    hourly_load_summary,
    prepare_hourly_load,
)


class TestPeakLoadAnalysis(unittest.TestCase):
    def setUp(self) -> None:
        self.sample = pd.DataFrame(
            [
                {
                    "Date": "01/06/2026",
                    "Time": "19:00:00",
                    "Global_active_power": "2.0",
                    "Global_reactive_power": "0.1",
                    "Voltage": "235.0",
                    "Global_intensity": "8.0",
                    "Sub_metering_1": "0",
                    "Sub_metering_2": "1",
                    "Sub_metering_3": "17",
                },
                {
                    "Date": "01/06/2026",
                    "Time": "19:30:00",
                    "Global_active_power": "4.0",
                    "Global_reactive_power": "0.2",
                    "Voltage": "236.0",
                    "Global_intensity": "16.0",
                    "Sub_metering_1": "0",
                    "Sub_metering_2": "2",
                    "Sub_metering_3": "18",
                },
                {
                    "Date": "01/06/2026",
                    "Time": "08:00:00",
                    "Global_active_power": "1.5",
                    "Global_reactive_power": "0.1",
                    "Voltage": "240.0",
                    "Global_intensity": "6.0",
                    "Sub_metering_1": "0",
                    "Sub_metering_2": "0",
                    "Sub_metering_3": "10",
                },
                {
                    "Date": "06/06/2026",
                    "Time": "11:00:00",
                    "Global_active_power": "2.5",
                    "Global_reactive_power": "0.1",
                    "Voltage": "238.0",
                    "Global_intensity": "10.0",
                    "Sub_metering_1": "1",
                    "Sub_metering_2": "0",
                    "Sub_metering_3": "12",
                },
                {
                    "Date": "01/06/2026",
                    "Time": "20:00:00",
                    "Global_active_power": "?",
                    "Global_reactive_power": "?",
                    "Voltage": "235.0",
                    "Global_intensity": "?",
                    "Sub_metering_1": "0",
                    "Sub_metering_2": "0",
                    "Sub_metering_3": "0",
                },
                {
                    "Date": "bad-date",
                    "Time": "21:00:00",
                    "Global_active_power": "3.0",
                    "Global_reactive_power": "0.1",
                    "Voltage": "235.0",
                    "Global_intensity": "12.0",
                    "Sub_metering_1": "0",
                    "Sub_metering_2": "0",
                    "Sub_metering_3": "0",
                },
            ]
        )

    def test_prepare_filters_missing_and_invalid_rows(self) -> None:
        prepared = prepare_hourly_load(self.sample)
        self.assertEqual(len(prepared), 4)
        self.assertSetEqual(set(prepared["day_type"]), {"Weekday", "Weekend"})

    def test_prepare_handles_empty_dataframe(self) -> None:
        empty = pd.DataFrame(columns=self.sample.columns)
        self.assertTrue(prepare_hourly_load(empty).empty)

    def test_hourly_load_summary_weekday_stats(self) -> None:
        summary = hourly_load_summary(self.sample)
        mon_19 = summary[(summary["day_type"] == "Weekday") & (summary["hour"] == 19)]
        self.assertEqual(int(mon_19["sample_count"].iloc[0]), 2)
        self.assertEqual(float(mon_19["mean_active_power_kw"].iloc[0]), 3.0)
        self.assertEqual(float(mon_19["median_active_power_kw"].iloc[0]), 3.0)

    def test_hourly_load_summary_weekend_group(self) -> None:
        summary = hourly_load_summary(self.sample)
        sat_11 = summary[(summary["day_type"] == "Weekend") & (summary["hour"] == 11)]
        self.assertEqual(int(sat_11["sample_count"].iloc[0]), 1)
        self.assertEqual(float(sat_11["mean_active_power_kw"].iloc[0]), 2.5)

    def test_find_peak_load_hours_returns_busiest_hour(self) -> None:
        summary = hourly_load_summary(self.sample)
        peaks = find_peak_load_hours(summary)
        self.assertEqual(peaks["Weekday"]["peak_hour"], 19)
        self.assertEqual(peaks["Weekday"]["mean_active_power_kw"], 3.0)
        self.assertEqual(peaks["Weekend"]["peak_hour"], 11)

    def test_find_peak_load_hours_empty_summary(self) -> None:
        empty = pd.DataFrame(
            columns=[
                "day_type",
                "hour",
                "sample_count",
                "mean_active_power_kw",
                "median_active_power_kw",
            ]
        )
        self.assertEqual(find_peak_load_hours(empty), {})


if __name__ == "__main__":
    unittest.main()
