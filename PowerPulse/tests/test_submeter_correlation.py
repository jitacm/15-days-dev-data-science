import pandas as pd
from src.submeter_correlation import (
    compute_correlation_matrix,
    analyze_simultaneous_usage,
    find_cooccurring_pairs,
)


def _sample_df():
    return pd.DataFrame({
        "Global_active_power": [0.5, 1.5, 2.5, 4.0],
        "Sub_metering_1": [0.0, 10.0, 0.0, 15.0],
        "Sub_metering_2": [0.0, 0.0, 12.0, 10.0],
        "Sub_metering_3": [0.0, 0.0, 18.0, 20.0],
    })


def test_compute_correlation_matrix():
    df = _sample_df()
    corr = compute_correlation_matrix(df)

    assert corr.shape == (4, 4)
    assert corr.loc["Global_active_power", "Global_active_power"] == 1.0
    assert corr.loc["Global_active_power", "Sub_metering_3"] > 0


def test_analyze_simultaneous_usage():
    df = _sample_df()
    summary = analyze_simultaneous_usage(df)

    assert list(summary["active_submeters"]) == [0, 1, 2, 3]
    assert int(summary["minutes"].sum()) == 4
    assert summary.loc[summary["active_submeters"] == 3, "avg_active_kw"].iloc[0] == 4.0


def test_find_cooccurring_pairs():
    df = _sample_df()
    pairs = find_cooccurring_pairs(df)

    assert len(pairs) == 3
    top_pair = pairs.iloc[0]
    assert top_pair["pair"] == "Laundry + Water Heater/AC"
    assert int(top_pair["minutes"]) == 2


def test_empty_data_edge_case():
    empty = pd.DataFrame(columns=["Global_active_power", "Sub_metering_1", "Sub_metering_2", "Sub_metering_3"])

    assert compute_correlation_matrix(empty).empty
    assert analyze_simultaneous_usage(empty).empty
    assert find_cooccurring_pairs(empty).empty
