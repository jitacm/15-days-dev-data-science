import pandas as pd
import pytest

from src.spatial_grid import (
    analyze_hemispheres,
    classify_depth_zones,
    compute_spatial_grid,
)


@pytest.fixture
def sample_spatial_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id": ["s1", "s2", "s3", "s4"],
            "latitude": [35.5, 36.2, -20.1, -15.4],
            "longitude": [140.1, 141.5, -175.0, 178.0],
            "depth": [25.0, 120.0, 450.0, 10.0],
            "mag": [5.2, 5.8, 6.4, 4.9],
        }
    )


def test_compute_spatial_grid(sample_spatial_df: pd.DataFrame) -> None:
    grid = compute_spatial_grid(sample_spatial_df, cell_size=10.0, top_n=5)
    assert grid.iloc[0]["event_count"] == 2
    assert grid.iloc[0]["lat_bin"] == 30.0
    assert grid.iloc[0]["lon_bin"] == 140.0


def test_analyze_hemispheres(sample_spatial_df: pd.DataFrame) -> None:
    hemi = analyze_hemispheres(sample_spatial_df)
    counts = dict(zip(hemi["hemisphere"], hemi["event_count"]))
    assert counts["Northern"] == 2
    assert counts["Southern"] == 2
    assert counts["Eastern"] == 3
    assert counts["Western"] == 1


def test_classify_depth_zones(sample_spatial_df: pd.DataFrame) -> None:
    zones = classify_depth_zones(sample_spatial_df)
    counts = dict(zip(zones["depth_zone"], zones["event_count"]))
    assert counts["Shallow (<70 km)"] == 2
    assert counts["Intermediate (70-300 km)"] == 1
    assert counts["Deep (>300 km)"] == 1
