import pandas as pd
import pytest

from src.seismoscope_suite import (
    audit_missingness,
    compute_energy_release,
    extract_region,
    summarize_by_network,
    summarize_monthly_activity,
    summarize_regional_hotspots,
    summarize_uncertainty_by_magtype,
)


@pytest.fixture
def sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id": ["ev1", "ev2", "ev3", "ev4"],
            "time": pd.to_datetime(
                [
                    "2023-01-10T10:00:00Z",
                    "2023-01-15T12:00:00Z",
                    "2023-02-05T08:30:00Z",
                    "2023-02-20T22:15:00Z",
                ],
                utc=True,
            ),
            "mag": [4.6, 5.4, 6.2, 4.8],
            "magType": ["mb", "mww", "mww", "mb"],
            "net": ["us", "us", "us", "nc"],
            "status": ["reviewed", "reviewed", "automatic", "reviewed"],
            "place": [
                "100 km S of Tonga",
                "50 km E of Fiji",
                "120 km SW of Merizo Village, Guam",
                "20 km N of Tonga",
            ],
            "magError": [0.12, 0.05, None, 0.15],
            "depthError": [4.5, 2.1, 3.0, 5.2],
            "horizontalError": [7.0, 6.5, 8.0, 9.0],
            "rms": [0.9, 1.1, 0.8, 1.0],
            "gap": [45.0, 30.0, 25.0, 60.0],
        }
    )


def test_compute_energy_release_shares_sum_to_100(sample_df: pd.DataFrame) -> None:
    res = compute_energy_release(sample_df)
    assert res["event_count"].sum() == 4
    assert pytest.approx(res["energy_share_pct"].sum(), abs=0.1) == 100.0
    high_share = res.loc[res["mag_band"] == "6.0+", "energy_share_pct"].iloc[0]
    low_share = res.loc[res["mag_band"] == "4.5-4.9", "energy_share_pct"].iloc[0]
    assert high_share > low_share


def test_audit_missingness(sample_df: pd.DataFrame) -> None:
    audit = audit_missingness(sample_df)
    row = audit.loc[audit["column"] == "magError"].iloc[0]
    assert row["missing_count"] == 1
    assert row["missing_pct"] == 25.0


def test_summarize_uncertainty_by_magtype(sample_df: pd.DataFrame) -> None:
    summary = summarize_uncertainty_by_magtype(sample_df)
    assert set(summary["magType"]) == {"mb", "mww"}
    assert summary["event_count"].sum() == 4


def test_summarize_by_network(sample_df: pd.DataFrame) -> None:
    summary = summarize_by_network(sample_df)
    us_row = summary.loc[summary["net"] == "us"].iloc[0]
    assert us_row["event_count"] == 3
    assert us_row["reviewed_count"] == 2


def test_extract_region() -> None:
    assert extract_region("180 km SW of Merizo Village, Guam") == "Guam"
    assert extract_region("100 km S of Tonga") == "Tonga"
    assert extract_region(float("nan")) == "Unknown"


def test_summarize_regional_hotspots(sample_df: pd.DataFrame) -> None:
    hotspots = summarize_regional_hotspots(sample_df, top_n=2)
    assert len(hotspots) == 2
    assert hotspots.iloc[0]["region"] == "Tonga"
    assert hotspots.iloc[0]["event_count"] == 2


def test_summarize_monthly_activity(sample_df: pd.DataFrame) -> None:
    monthly = summarize_monthly_activity(sample_df)
    assert list(monthly["month"]) == ["2023-01", "2023-02"]
    assert list(monthly["event_count"]) == [2, 2]
