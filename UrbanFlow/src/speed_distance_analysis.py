from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def haversine_km(
    lat1: pd.Series, lon1: pd.Series, lat2: pd.Series, lon2: pd.Series
) -> pd.Series:
    """Calculate straight-line Haversine distance in kilometers."""
    r = 6371.0
    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = (
        np.sin(dlat / 2.0) ** 2
        + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2.0) ** 2
    )
    c = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    return r * c


def bucket_distance(dist_km: float) -> str:
    """Classify trip distance into micro, commute, or long buckets."""
    if dist_km < 1.0:
        return "micro (<1 km)"
    if dist_km <= 3.0:
        return "commute (1-3 km)"
    return "long (>3 km)"


def analyze_speed_efficiency(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize trip counts, duration, distance, and speed by bucket and rideable_type."""
    data = df.copy()

    started = pd.to_datetime(data["started_at"], errors="coerce")
    ended = pd.to_datetime(data["ended_at"], errors="coerce")
    data["duration_min"] = (ended - started).dt.total_seconds() / 60.0

    for col in ("start_lat", "start_lng", "end_lat", "end_lng"):
        data[col] = pd.to_numeric(data[col], errors="coerce")

    valid = data.dropna(
        subset=["duration_min", "start_lat", "start_lng", "end_lat", "end_lng", "rideable_type"]
    ).copy()
    valid = valid[valid["duration_min"] > 0]

    valid["distance_km"] = haversine_km(
        valid["start_lat"], valid["start_lng"], valid["end_lat"], valid["end_lng"]
    )
    valid["speed_kmh"] = valid["distance_km"] / (valid["duration_min"] / 60.0)
    valid["distance_bucket"] = valid["distance_km"].apply(bucket_distance)

    total_valid = len(valid)
    summary = (
        valid.groupby(["distance_bucket", "rideable_type"], as_index=False)
        .agg(
            trip_count=("distance_km", "count"),
            avg_duration_min=("duration_min", "mean"),
            avg_distance_km=("distance_km", "mean"),
            avg_speed_kmh=("speed_kmh", "mean"),
        )
    )
    summary["trip_share_pct"] = summary["trip_count"].apply(
        lambda c: round((c / total_valid) * 100, 2) if total_valid > 0 else 0.0
    )

    for col in ("avg_duration_min", "avg_distance_km", "avg_speed_kmh"):
        summary[col] = summary[col].round(2)

    bucket_order = {"micro (<1 km)": 0, "commute (1-3 km)": 1, "long (>3 km)": 2}
    summary["_order"] = summary["distance_bucket"].map(bucket_order)
    summary = summary.sort_values(["_order", "rideable_type"]).drop(columns=["_order"])
    return summary.reset_index(drop=True)


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    raw_path = project_root / "data" / "raw" / "citibike_trips.csv"
    out_dir = project_root / "data" / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_path, dtype=str)
    summary = analyze_speed_efficiency(df)

    out_path = out_dir / "speed_efficiency_summary.csv"
    summary.to_csv(out_path, index=False)

    print("=== UrbanFlow Speed & Distance Efficiency Summary ===")
    print(summary.to_string(index=False))
    print(f"\nSaved: {out_path}")


if __name__ == "__main__":
    main()
