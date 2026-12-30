from pathlib import Path
import pandas as pd

from src.generate_insights_report import (
    build_markdown_report,
    plot_anomaly_overview,
    plot_speed_by_bucket,
    plot_trip_share_by_bucket,
)


def _sample_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    anomaly_df = pd.DataFrame(
        [
            {"metric": "total_rows", "count": 100, "percentage": 100.0},
            {"metric": "extreme_trips_over_24_hours", "count": 2, "percentage": 2.0},
            {"metric": "missing_end_station_name", "count": 5, "percentage": 5.0},
        ]
    )
    speed_df = pd.DataFrame(
        [
            {
                "distance_bucket": "micro (<1 km)",
                "rideable_type": "classic_bike",
                "trip_count": 30,
                "avg_duration_min": 7.0,
                "avg_distance_km": 0.5,
                "avg_speed_kmh": 8.0,
                "trip_share_pct": 30.0,
            },
            {
                "distance_bucket": "commute (1-3 km)",
                "rideable_type": "electric_bike",
                "trip_count": 70,
                "avg_duration_min": 10.0,
                "avg_distance_km": 1.8,
                "avg_speed_kmh": 12.5,
                "trip_share_pct": 70.0,
            },
        ]
    )
    return anomaly_df, speed_df


def test_build_markdown_report_contains_key_sections() -> None:
    anomaly_df, speed_df = _sample_tables()
    md = build_markdown_report(anomaly_df, speed_df)
    assert "# UrbanFlow Insights Report" in md
    assert "total_rows" in md
    assert "electric_bike" in md
    assert "12.50 km/h" in md


def test_plot_functions_create_images(tmp_path: Path) -> None:
    anomaly_df, speed_df = _sample_tables()
    p1 = tmp_path / "anomaly.png"
    p2 = tmp_path / "speed.png"
    p3 = tmp_path / "share.png"

    plot_anomaly_overview(anomaly_df, p1)
    plot_speed_by_bucket(speed_df, p2)
    plot_trip_share_by_bucket(speed_df, p3)

    assert p1.exists() and p1.stat().st_size > 0
    assert p2.exists() and p2.stat().st_size > 0
    assert p3.exists() and p3.stat().st_size > 0

