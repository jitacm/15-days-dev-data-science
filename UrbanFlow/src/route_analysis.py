"""Origin-destination route pair and Haversine distance analysis for UrbanFlow."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


EARTH_RADIUS_KM = 6371.0


def haversine_km(
    lat1: pd.Series | np.ndarray,
    lng1: pd.Series | np.ndarray,
    lat2: pd.Series | np.ndarray,
    lng2: pd.Series | np.ndarray,
) -> np.ndarray:
    """Return straight-line distance in kilometers between coordinate pairs."""
    lat1_r = np.radians(lat1)
    lng1_r = np.radians(lng1)
    lat2_r = np.radians(lat2)
    lng2_r = np.radians(lng2)

    dlat = lat2_r - lat1_r
    dlng = lng2_r - lng1_r

    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_r) * np.cos(lat2_r) * np.sin(dlng / 2.0) ** 2
    c = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    return EARTH_RADIUS_KM * c


def prepare_route_data(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with parsed duration, route labels, trip type, and distance."""
    data = df.copy()

    # Parse timestamps and calculate duration in minutes
    start_dt = pd.to_datetime(data["started_at"], errors="coerce")
    end_dt = pd.to_datetime(data["ended_at"], errors="coerce")
    data["duration_min"] = (end_dt - start_dt).dt.total_seconds() / 60.0

    # Keep only rows with non-negative valid durations
    data["is_valid_duration"] = data["duration_min"].notna() & (data["duration_min"] >= 0)

    # Clean station names
    start_name = data["start_station_name"].replace(["", "?", "None", "null"], np.nan)
    end_name = data["end_station_name"].replace(["", "?", "None", "null"], np.nan)
    data["start_station_clean"] = start_name
    data["end_station_clean"] = end_name

    # Trip type: round-trip vs one-way
    has_both_names = start_name.notna() & end_name.notna()
    data["trip_type"] = np.where(
        ~has_both_names,
        "unknown",
        np.where(start_name == end_name, "round_trip", "one_way"),
    )

    # Route label
    data["route_label"] = np.where(
        has_both_names,
        start_name.astype(str) + " -> " + end_name.astype(str),
        np.nan,
    )

    # Numeric coordinates and Haversine distance
    for col in ("start_lat", "start_lng", "end_lat", "end_lng"):
        data[col] = pd.to_numeric(data[col], errors="coerce")

    has_coords = (
        data["start_lat"].notna()
        & data["start_lng"].notna()
        & data["end_lat"].notna()
        & data["end_lng"].notna()
    )
    data["distance_km"] = np.nan
    data.loc[has_coords, "distance_km"] = haversine_km(
        data.loc[has_coords, "start_lat"],
        data.loc[has_coords, "start_lng"],
        data.loc[has_coords, "end_lat"],
        data.loc[has_coords, "end_lng"],
    )

    # Average speed (km/h) for strictly positive duration & valid distance
    valid_speed = data["distance_km"].notna() & data["duration_min"].notna() & (data["duration_min"] > 0)
    data["speed_kmh"] = np.nan
    data.loc[valid_speed, "speed_kmh"] = (
        data.loc[valid_speed, "distance_km"] / (data.loc[valid_speed, "duration_min"] / 60.0)
    )

    return data


def get_top_routes(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Return top N origin-destination routes with trip count, avg duration, and distance."""
    prepared = prepare_route_data(df)
    valid = prepared[prepared["is_valid_duration"] & prepared["route_label"].notna()]

    grouped = (
        valid.groupby("route_label", as_index=False)
        .agg(
            trip_count=("ride_id", "count"),
            avg_duration_min=("duration_min", "mean"),
            avg_distance_km=("distance_km", "mean"),
        )
        .sort_values("trip_count", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    grouped["avg_duration_min"] = grouped["avg_duration_min"].round(2)
    grouped["avg_distance_km"] = grouped["avg_distance_km"].round(2)
    return grouped


def get_trip_type_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return counts and percentages for one-way, round-trip, and unknown trips."""
    prepared = prepare_route_data(df)
    counts = prepared["trip_type"].value_counts().rename_axis("trip_type").reset_index(name="trip_count")
    total = counts["trip_count"].sum()
    counts["percentage"] = ((counts["trip_count"] / total) * 100.0).round(2) if total > 0 else 0.0
    return counts


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    raw_path = project_root / "data" / "raw" / "citibike_trips.csv"
    out_dir = project_root / "data" / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_path, dtype=str)
    top_routes = get_top_routes(df, top_n=10)
    trip_summary = get_trip_type_summary(df)

    top_routes_path = out_dir / "top_routes.csv"
    trip_summary_path = out_dir / "trip_type_summary.csv"
    top_routes.to_csv(top_routes_path, index=False)
    trip_summary.to_csv(trip_summary_path, index=False)

    print("=== UrbanFlow Route & Distance Summary ===")
    print(f"Total rows analyzed: {len(df):,}")
    print("\nTrip Type Breakdown:")
    print(trip_summary.to_string(index=False))
    print("\nTop 10 Most Popular Routes:")
    print(top_routes.to_string(index=False))
    print(f"\nSaved: {top_routes_path}")
    print(f"Saved: {trip_summary_path}")


if __name__ == "__main__":
    main()
