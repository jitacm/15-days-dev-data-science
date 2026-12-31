from pathlib import Path
import pandas as pd

from src.station_clustering import (
    aggregate_stations,
    cluster_stations,
    plot_station_clusters,
)


def _sample_trips() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"start_station_name": "A", "start_lat": "40.710", "start_lng": "-74.000"},
            {"start_station_name": "A", "start_lat": "40.712", "start_lng": "-74.002"},
            {"start_station_name": "B", "start_lat": "40.750", "start_lng": "-73.980"},
            {"start_station_name": "C", "start_lat": "40.790", "start_lng": "-73.950"},
            # Invalid rows (should be filtered out)
            {"start_station_name": None, "start_lat": "40.720", "start_lng": "-74.000"},
            {"start_station_name": "D", "start_lat": "0", "start_lng": "-74.000"},
        ]
    )


def test_aggregate_and_cluster_stations() -> None:
    stations = aggregate_stations(_sample_trips())
    assert len(stations) == 3
    assert stations.loc[0, "start_station_name"] == "A"
    assert stations.loc[0, "trip_count"] == 2

    clustered, summary = cluster_stations(stations, n_clusters=2)
    assert "cluster_id" in clustered.columns
    assert summary["total_trips"].sum() == 4
    assert round(summary["trip_share_pct"].sum(), 1) == 100.0


def test_plot_station_clusters_creates_image(tmp_path: Path) -> None:
    stations = aggregate_stations(_sample_trips())
    clustered, summary = cluster_stations(stations, n_clusters=2)
    out_path = tmp_path / "clusters.png"
    plot_station_clusters(clustered, summary, out_path)
    assert out_path.exists() and out_path.stat().st_size > 0
