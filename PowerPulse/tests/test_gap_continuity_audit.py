import pandas as pd
from src.gap_continuity_audit import find_missing_gaps, incomplete_days_summary


def test_find_missing_gaps_and_buckets():
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime([
            "2006-12-16 10:00:00",
            "2006-12-16 10:01:00",
            "2006-12-16 10:02:00",
            "2006-12-16 10:03:00",
            "2006-12-16 10:04:00",
        ]),
        "is_missing": [False, True, True, False, True],
        "date": pd.to_datetime(["2006-12-16"] * 5).date,
    })

    gaps = find_missing_gaps(sample)
    assert len(gaps) == 2
    assert int(gaps.loc[0, "gap_minutes"]) == 2
    assert gaps.loc[0, "bucket"] == "short (1-5m)"

    top_days = incomplete_days_summary(sample, top_n=1)
    assert int(top_days.loc[0, "missing_minutes"]) == 3
    assert round(top_days.loc[0, "missing_pct"], 2) == 60.0


def test_no_missing_gaps():
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime(["2006-12-16 10:00:00"]),
        "is_missing": [False],
        "date": pd.to_datetime(["2006-12-16"]).date,
    })

    gaps = find_missing_gaps(sample)
    assert gaps.empty
