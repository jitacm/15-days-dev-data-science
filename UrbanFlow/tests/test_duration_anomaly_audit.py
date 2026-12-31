import pandas as pd

from src.duration_anomaly_audit import audit_trip_data


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "ride_id": "R1",
                "started_at": "2025-05-01 10:00:00",
                "ended_at": "2025-05-01 10:15:00",
                "start_station_name": "Station A",
                "end_station_name": "Station B",
                "start_lat": "40.72",
                "start_lng": "-74.00",
                "end_lat": "40.73",
                "end_lng": "-74.00",
            },
            {
                "ride_id": "R1",
                "started_at": "2025-05-01 10:00:00",
                "ended_at": "2025-05-01 09:50:00",
                "start_station_name": None,
                "end_station_name": "Station B",
                "start_lat": "0",
                "start_lng": "-74.00",
                "end_lat": "40.73",
                "end_lng": "-74.00",
            },
            {
                "ride_id": "R3",
                "started_at": "2025-05-01 10:00:00",
                "ended_at": "2025-05-03 10:00:00",
                "start_station_name": "Station C",
                "end_station_name": " ",
                "start_lat": None,
                "start_lng": "-74.00",
                "end_lat": "40.73",
                "end_lng": "-74.00",
            },
        ]
    )


def test_audit_trip_data_counts() -> None:
    result = audit_trip_data(_sample_df()).set_index("metric")
    assert result.loc["total_rows", "count"] == 3
    assert result.loc["duplicate_ride_ids", "count"] == 1
    assert result.loc["non_positive_duration_trips", "count"] == 1
    assert result.loc["extreme_trips_over_24_hours", "count"] == 1
    assert result.loc["missing_start_station_name", "count"] == 1
    assert result.loc["missing_end_station_name", "count"] == 1
    assert result.loc["rows_with_missing_coords", "count"] == 1
    assert result.loc["rows_with_zero_coords", "count"] == 1
