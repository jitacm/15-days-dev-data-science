import pandas as pd
import pytest

from src.quality_and_visuals import analyze_revision_latency, analyze_station_quality


@pytest.fixture
def sample_catalog() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id": ["a1", "a2", "a3", "a4"],
            "time": pd.to_datetime(
                [
                    "2023-01-01T00:00:00Z",
                    "2023-01-05T00:00:00Z",
                    "2023-01-10T00:00:00Z",
                    "2023-01-15T00:00:00Z",
                ],
                utc=True,
            ),
            "updated": pd.to_datetime(
                [
                    "2023-01-01T12:00:00Z",  # 0.5 days -> <1 day
                    "2023-01-08T00:00:00Z",  # 3 days -> 1-7 days
                    "2023-01-25T00:00:00Z",  # 15 days -> 7-30 days
                    "2023-05-15T00:00:00Z",  # 120 days -> 90+ days
                ],
                utc=True,
            ),
            "nst": [15, 25, 40, 10],
            "gap": [120.0, 60.0, 45.0, 100.0],
            "dmin": [1.5, 0.8, 0.5, 2.2],
            "rms": [1.1, 0.9, 0.7, 1.3],
        }
    )


def test_analyze_station_quality(sample_catalog: pd.DataFrame) -> None:
    res = analyze_station_quality(sample_catalog, max_good_gap=90.0, min_good_nst=20)
    assert res["total_records"] == 4
    assert res["wide_gap_count"] == 2
    assert res["wide_gap_pct"] == 50.0
    assert res["sparse_nst_count"] == 2
    assert res["sparse_nst_pct"] == 50.0


def test_analyze_revision_latency(sample_catalog: pd.DataFrame) -> None:
    summary = analyze_revision_latency(sample_catalog)
    assert summary["event_count"].sum() == 4
    counts = dict(zip(summary["latency_bucket"].astype(str), summary["event_count"]))
    assert counts["<1 day"] == 1
    assert counts["1-7 days"] == 1
    assert counts["7-30 days"] == 1
    assert counts["90+ days"] == 1
