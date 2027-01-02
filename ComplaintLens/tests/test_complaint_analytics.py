import sys
from pathlib import Path

import pandas as pd

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

from complaint_analytics import (
    compute_dispatch_delay,
    compute_narrative_channel,
    compute_timeliness_summary,
    normalize_timely_flag,
)


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Product": ["Credit card", "Mortgage", "Credit card", "Student loan"],
            "State": ["TX", " FL ", "TX", "CA"],
            "Timely response?": ["Yes", " yes ", "No", "  no"],
            "Date received": ["2026-01-01", "2026-01-01", "2026-01-02", "2026-01-01"],
            "Date sent to company": ["2026-01-01", "2026-01-05", "2026-01-02", "2026-01-03"],
            "Submitted via": ["Web", "Postal mail", "Web", "Phone"],
            "Consumer complaint narrative": ["Issue details", "", None, "   "],
        }
    )


def test_normalize_timely_flag_handles_whitespace() -> None:
    raw = pd.Series([" Yes ", "no", "YES", "  No  "])
    result = list(normalize_timely_flag(raw))
    assert result == [True, False, True, False]


def test_compute_timeliness_summary() -> None:
    summary = compute_timeliness_summary(_sample_df())
    assert summary["total"] == 4
    assert summary["timely"] == 2
    assert summary["untimely"] == 2
    assert summary["timely_pct"] == 50.0


def test_compute_dispatch_delay() -> None:
    delay = compute_dispatch_delay(_sample_df())
    assert delay["valid_rows"] == 4
    assert delay["same_day"] == 2
    assert delay["delayed"] == 2
    assert delay["max_days"] == 4


def test_compute_narrative_channel() -> None:
    narrative = compute_narrative_channel(_sample_df())
    assert narrative["with_narrative"] == 1
    assert narrative["without_narrative"] == 3
    assert narrative["summary"].loc["Web", "with_narrative"] == 1
