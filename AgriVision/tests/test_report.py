"""Annual report tests with small fictional tables."""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from load_data import load_crop_data  # noqa: E402
from report import build_report, clean_crops, summarize_year  # noqa: E402


def crops(*rows):
    return pd.DataFrame(rows, columns=[
        "record_id", "district", "agricultural_year", "crop_name",
        "cultivated_area_hectares", "production_tonnes",
    ])


class ReportTests(unittest.TestCase):
    def test_labels_copies_and_weighted_yield(self):
        frame = crops(
            ("F1", "Pune", 2020, " Rice ", 100.0, 100.0),
            ("F2", " PUNE ", 2020, "RICE", 300.0, 900.0),
            ("F2", " PUNE ", 2020, "RICE", 300.0, 900.0),
            ("F3", "Pune", 2021, "rice", 50.0, 50.0),
        )
        original = frame.copy()
        rice = summarize_year(clean_crops(frame), 2020).loc["Rice"]
        self.assertEqual(rice["records"], 2)
        self.assertEqual(rice["districts"], 1)
        self.assertEqual(rice["yield_t_per_ha"], 2.5)
        self.assertIn("duplicate records removed: 1", build_report(frame, 2020))
        pd.testing.assert_frame_equal(frame, original)

    def test_zero_area_has_no_yield(self):
        frame = crops(("F1", "Pune", 2020, "Rice", 0.0, 10.0))
        self.assertIn("| 0.00 | 10.00 | n/a |", build_report(frame, 2020))

    def test_unknown_year_lists_the_available_range(self):
        frame = crops(("F1", "Pune", 2020, "Rice", 1.0, 1.0))
        with self.assertRaisesRegex(ValueError, "Choose 2020 to 2020"):
            build_report(frame, 1989)

    def test_bundled_totals_reconcile(self):
        cleaned = clean_crops(load_crop_data())
        rows = cleaned[cleaned["agricultural_year"] == 2020]
        summary = summarize_year(cleaned, 2020)
        self.assertEqual(summary["records"].sum(), len(rows))
        self.assertAlmostEqual(
            summary["production_t"].sum(), rows["production_tonnes"].sum(), places=2
        )


if __name__ == "__main__":
    unittest.main()
