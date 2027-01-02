import pandas as pd
import pytest

from src.magtype_bvalue import compare_magtypes, estimate_b_value, estimate_mc_maxc


@pytest.fixture
def sample_mag_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id": [f"e{i}" for i in range(10)],
            "mag": [4.5, 4.5, 4.6, 4.6, 4.6, 4.8, 5.0, 5.2, 5.5, 6.1],
            "magType": ["mb", "mb", "mb", "mb", "mww", "mww", "mww", "mww", "mww", "mww"],
            "magError": [0.1, 0.12, 0.09, 0.11, 0.05, 0.04, 0.06, 0.05, 0.04, 0.03],
        }
    )


def test_compare_magtypes(sample_mag_df: pd.DataFrame) -> None:
    res = compare_magtypes(sample_mag_df)
    assert res["event_count"].sum() == 10
    assert set(res["magType"]) == {"mb", "mww"}


def test_estimate_mc_maxc(sample_mag_df: pd.DataFrame) -> None:
    mc = estimate_mc_maxc(sample_mag_df, bin_width=0.1)
    assert mc == 4.6


def test_estimate_b_value(sample_mag_df: pd.DataFrame) -> None:
    stats = estimate_b_value(sample_mag_df, mc=4.6, bin_width=0.1)
    assert stats["n_events"] == 8
    assert stats["b_value"] > 0
    assert stats["b_std_error"] > 0
