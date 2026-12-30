import pandas as pd

from src.speed_distance_analysis import analyze_speed_efficiency, bucket_distance


def test_bucket_distance() -> None:
    assert bucket_distance(0.5) == "micro (<1 km)"
    assert bucket_distance(2.0) == "commute (1-3 km)"
    assert bucket_distance(4.5) == "long (>3 km)"


def test_analyze_speed_efficiency_filters_and_aggregates() -> None:
    df = pd.DataFrame(
        [
            {
                "started_at": "2025-05-01 10:00:00",
                "ended_at": "2025-05-01 10:10:00",
                "start_lat": "40.7200",
                "start_lng": "-74.0000",
                "end_lat": "40.7250",
                "end_lng": "-74.0000",
                "rideable_type": "classic_bike",
            },
            {
                "started_at": "2025-05-01 10:00:00",
                "ended_at": "2025-05-01 10:10:00",
                "start_lat": "40.7200",
                "start_lng": "-74.0000",
                "end_lat": "40.7400",
                "end_lng": "-74.0000",
                "rideable_type": "electric_bike",
            },
            {
                # Invalid zero-duration row (should be filtered out)
                "started_at": "2025-05-01 10:00:00",
                "ended_at": "2025-05-01 10:00:00",
                "start_lat": "40.7200",
                "start_lng": "-74.0000",
                "end_lat": "40.7400",
                "end_lng": "-74.0000",
                "rideable_type": "classic_bike",
            },
        ]
    )

    result = analyze_speed_efficiency(df)
    assert result["trip_count"].sum() == 2
    assert set(result["distance_bucket"]) == {"micro (<1 km)", "commute (1-3 km)"}
    assert result["avg_speed_kmh"].gt(0).all()
