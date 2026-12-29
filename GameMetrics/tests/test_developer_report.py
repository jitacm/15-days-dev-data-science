"""Check the studio comparison on small tables and the bundled data."""

import unittest

import pandas as pd

from src.developer_report import build_report
from src.load_data import load_dataset


def make_frame(rows):
    """Build a table from (developer, platform, critic, user, sales) rows."""
    frame = pd.DataFrame(rows, columns=["developer", "platform", "critic_score",
                                        "user_score", "global_sales"])
    frame["genre"] = "RPG"
    frame.insert(0, "game_id", [f"G{number:05}" for number in range(len(frame))])
    return frame


class DeveloperReportTests(unittest.TestCase):
    def setUp(self):
        self.frame = make_frame([
            ("Beta", "PC", 80, 8.0, 1.0),
            ("Beta", "PC", None, 6.0, 3.0),
            ("Alpha", "PC", 70, None, 2.0),
            ("Alpha", "VR", 90, None, 2.0),
            ("Small", "VR", 99, 9.9, 9.0),
        ])

    def test_small_studios_are_left_out_and_counted(self):
        table, counts = build_report(self.frame, min_titles=2)
        self.assertEqual(counts["studios_left_out"], 1)
        self.assertNotIn("Small", table["developer"].tolist())

    def test_ties_are_ordered_by_name(self):
        for frame in (self.frame, self.frame[::-1]):
            table, _ = build_report(frame, min_titles=2)
            self.assertEqual(table["median_sales"].tolist(), [2.0, 2.0])
            self.assertEqual(table["developer"].tolist(), ["Alpha", "Beta"])

    def test_missing_scores_are_not_zero(self):
        beta = build_report(self.frame, min_titles=1)[0].set_index("developer").loc["Beta"]
        self.assertEqual((beta["titles"], beta["critic_scored"]), (2, 1))
        self.assertEqual(beta["critic_median"], 80)

    def test_median_needs_enough_scored_titles(self):
        table = build_report(self.frame, min_titles=2)[0].set_index("developer")
        self.assertTrue(pd.isna(table.loc["Beta", "critic_median"]))
        self.assertEqual(table.loc["Beta", "user_median"], 7)

    def test_exact_duplicates_count_once(self):
        doubled = pd.concat([self.frame, self.frame.iloc[[0]]])
        table, counts = build_report(doubled, min_titles=1)
        self.assertEqual(counts["duplicates_removed"], 1)
        pd.testing.assert_frame_equal(table, build_report(self.frame, min_titles=1)[0])

    def test_filter_ignores_case_and_lists_choices(self):
        table, _ = build_report(self.frame, min_titles=1, platform=" vr ")
        self.assertEqual(table["developer"].tolist(), ["Small", "Alpha"])
        with self.assertRaisesRegex(ValueError, "Choose from: PC, VR"):
            build_report(self.frame, platform="Arcade")

    def test_invalid_requests_are_refused(self):
        with self.assertRaisesRegex(ValueError, "at least 1"):
            build_report(self.frame, min_titles=0)
        with self.assertRaisesRegex(ValueError, "Missing columns: user_score"):
            build_report(self.frame.drop(columns="user_score"))

    def test_bundled_data_reconciles(self):
        raw = load_dataset()
        before = raw.copy()
        table, counts = build_report(raw, min_titles=1)
        self.assertEqual(table["titles"].sum(), counts["titles"])
        self.assertEqual(counts["titles"] + counts["duplicates_removed"], len(raw))
        self.assertAlmostEqual(table["total_sales"].sum(),
                               raw.drop_duplicates()["global_sales"].sum(), places=6)
        pd.testing.assert_frame_equal(raw, before)


if __name__ == "__main__":
    unittest.main()
