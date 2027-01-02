import pandas as pd
import pytest

from src.sequence_detector import (
    analyze_interevent_times,
    detect_aftershock_sequences,
    top_burst_days,
)


@pytest.fixture
def sample_seq_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id": ["m1", "a1", "a2", "far"],
            "time": pd.to_datetime(
                [
                    "2023-05-01T00:00:00Z",
                    "2023-05-01T02:00:00Z",
                    "2023-05-03T00:00:00Z",
                    "2023-05-02T00:00:00Z",
                ],
                utc=True,
            ),
            "latitude": [10.0, 10.2, 10.5, 45.0],
            "longitude": [120.0, 120.1, 120.2, -100.0],
            "mag": [6.5, 4.9, 5.1, 4.8],
            "place": ["Mainshock", "Aftershock 1", "Aftershock 2", "Far Event"],
        }
    )


def test_detect_aftershock_sequences(sample_seq_df: pd.DataFrame) -> None:
    res = detect_aftershock_sequences(sample_seq_df, min_mainshock_mag=6.0, window_days=7.0, radius_km=200.0)
    assert len(res) == 1
    assert res.iloc[0]["mainshock_id"] == "m1"
    assert res.iloc[0]["aftershock_count"] == 2
    assert res.iloc[0]["max_aftershock_mag"] == 5.1


def test_analyze_interevent_times(sample_seq_df: pd.DataFrame) -> None:
    stats = analyze_interevent_times(sample_seq_df)
    assert stats["pairs"] == 3
    assert stats["min_min"] == 120.0


def test_top_burst_days(sample_seq_df: pd.DataFrame) -> None:
    burst = top_burst_days(sample_seq_df, top_n=2)
    assert burst.iloc[0]["utc_date"] == "2023-05-01"
    assert burst.iloc[0]["event_count"] == 2
