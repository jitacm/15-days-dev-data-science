import pandas as pd
import pytest
from src.anomaly_detector import flag_anomalies, summarize_anomalies


def _sample_df():
    return pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01 00:00:00", periods=10, freq="min"),
        "Global_active_power": [1.0, 1.1, 1.0, 1.2, 1.1, 1.0, 1.1, 1.2, 1.0, 8.5],
        "hour": [0] * 10,
    })


def test_flag_anomalies_detects_spike():
    df = _sample_df()
    flagged = flag_anomalies(df, iqr_multiplier=1.5, z_threshold=2.0)

    assert flagged.loc[9, "is_anomaly"] is True or bool(flagged.loc[9, "is_anomaly"]) is True
    assert flagged.loc[9, "anomaly_type"] == "spike"
    assert flagged.loc[0, "anomaly_type"] == "normal"


def test_summarize_anomalies():
    df = _sample_df()
    flagged = flag_anomalies(df, iqr_multiplier=1.5, z_threshold=2.0)
    summary = summarize_anomalies(flagged)

    assert summary["total_rows"] == 10
    assert summary["anomaly_count"] >= 1
    assert summary["spike_count"] >= 1
    assert not summary["top_spikes"].empty


def test_empty_dataframe():
    empty = pd.DataFrame(columns=["timestamp", "Global_active_power", "hour"])
    flagged = flag_anomalies(empty)
    summary = summarize_anomalies(flagged)

    assert flagged.empty
    assert summary["total_rows"] == 0
    assert summary["anomaly_count"] == 0


def test_invalid_thresholds():
    df = _sample_df()
    with pytest.raises(ValueError, match="iqr_multiplier"):
        flag_anomalies(df, iqr_multiplier=0)
    with pytest.raises(ValueError, match="z_threshold"):
        flag_anomalies(df, z_threshold=-1.0)
