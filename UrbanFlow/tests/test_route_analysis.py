import pandas as pd
import pytest

from src.route_analysis import (
    get_top_routes,
    get_trip_type_summary,
    haversine_km,
    prepare_route_data,
)


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "ride_id": "R1",
                "started_at": "2025-05-01 10:00:00",
                "ended_at": "2025-05-01 10:15:00",
                "start_station_name": "Station A",
                "end_station_name": "Station B",
                "start_lat": "40.7200",
                "start_lng": "-74.0000",
                "end_lat": "40.7300",
                "end_lng": "-74.0000",
            },
            {
                "ride_id": "R2",
                "started_at": "2025-05-01 11:00:00",
                "ended_at": "2025-05-01 11:10:00",
                "start_station_name": "Station A",
                "end_station_name": "Station B",
                "start_lat": "40.7200",
                "start_lng": "-74.0000",
                "end_lat": "40.7300",
                "end_lng": "-74.0000",
            },
            {
                "ride_id": "R3",
                "started_at": "2025-05-01 12:00:00",
                "ended_at": "2025-05-01 12:20:00",
                "start_station_name": "Station A",
                "end_station_name": "Station A",
                "start_lat": "40.7200",
                "start_lng": "-74.0000",
                "end_lat": "40.7200",
                "end_lng": "-74.0000",
            },
        ]
    )


def test_haversine_zero_for_same_point() -> None:
    dist = haversine_km(40.72, -74.00, 40.72, -74.00)
    assert dist == pytest.approx(0.0, abs=1e-6)


def test_prepare_route_data_distance_and_speed() -> None:
    result = prepare_route_data(_sample_df())
    assert result.loc[0, "distance_km"] == pytest.approx(1.11, abs=0.05)
    assert result.loc[0, "duration_min"] == pytest.approx(15.0)
    assert result.loc[0, "speed_kmh"] > 0
    assert result.loc[2, "trip_type"] == "round_trip"


def test_get_top_routes() -> None:
    top = get_top_routes(_sample_df(), top_n=2)
    assert len(top) == 2
    assert top.loc[0, "route_label"] == "Station A -> Station B"
    assert top.loc[0, "trip_count"] == 2


def test_get_trip_type_summary() -> None:
    summary = get_trip_type_summary(_sample_df()).set_index("trip_type")
    assert summary.loc["one_way", "trip_count"] == 2
    assert summary.loc["round_trip", "trip_count"] == 1
