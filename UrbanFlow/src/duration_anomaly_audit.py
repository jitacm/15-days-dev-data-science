from __future__ import annotations

from pathlib import Path
import pandas as pd


def audit_trip_data(df: pd.DataFrame) -> pd.DataFrame:
    """Run data quality and trip-duration anomaly checks on UrbanFlow trip data."""
    data = df.copy()
    total_rows = len(data)

    started = pd.to_datetime(data["started_at"], errors="coerce")
    ended = pd.to_datetime(data["ended_at"], errors="coerce")
    duration_min = (ended - started).dt.total_seconds() / 60.0

    invalid_timestamps = int(started.isna().sum() + ended.isna().sum())
    negative_or_zero = int((duration_min <= 0).sum())
    over_24_hours = int((duration_min > 1440).sum())
    short_under_1min = int(((duration_min > 0) & (duration_min < 1)).sum())

    missing_start_station = int(data["start_station_name"].isna().sum() | (data["start_station_name"].astype(str).str.strip() == "").sum())
    missing_end_station = int(data["end_station_name"].isna().sum() | (data["end_station_name"].astype(str).str.strip() == "").sum())

    # Better explicit check for missing station names
    start_missing = int(
        data["start_station_name"].isna().sum()
        + data["start_station_name"].dropna().astype(str).str.strip().eq("").sum()
    )
    end_missing = int(
        data["end_station_name"].isna().sum()
        + data["end_station_name"].dropna().astype(str).str.strip().eq("").sum()
    )

    duplicate_ride_ids = int(data["ride_id"].duplicated().sum()) if "ride_id" in data.columns else 0

    for col in ("start_lat", "start_lng", "end_lat", "end_lng"):
        data[col] = pd.to_numeric(data[col], errors="coerce")

    missing_coords = int(data[["start_lat", "start_lng", "end_lat", "end_lng"]].isna().any(axis=1).sum())
    zero_coords = int(
        (
            (data["start_lat"] == 0)
            | (data["start_lng"] == 0)
            | (data["end_lat"] == 0)
            | (data["end_lng"] == 0)
        ).sum()
    )

    checks = [
        ("total_rows", total_rows),
        ("duplicate_ride_ids", duplicate_ride_ids),
        ("invalid_timestamp_values", invalid_timestamps),
        ("non_positive_duration_trips", negative_or_zero),
        ("short_trips_under_1_min", short_under_1min),
        ("extreme_trips_over_24_hours", over_24_hours),
        ("missing_start_station_name", start_missing),
        ("missing_end_station_name", end_missing),
        ("rows_with_missing_coords", missing_coords),
        ("rows_with_zero_coords", zero_coords),
    ]

    summary = pd.DataFrame(checks, columns=["metric", "count"])
    summary["percentage"] = summary["count"].apply(
        lambda c: round((c / total_rows) * 100, 2) if total_rows > 0 else 0.0
    )
    return summary


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    raw_path = project_root / "data" / "raw" / "citibike_trips.csv"
    out_dir = project_root / "data" / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_path, dtype=str)
    summary = audit_trip_data(df)

    out_path = out_dir / "anomaly_summary.csv"
    summary.to_csv(out_path, index=False)

    print("=== UrbanFlow Duration & Data Quality Audit ===")
    print(summary.to_string(index=False))
    print(f"\nSaved: {out_path}")


if __name__ == "__main__":
    main()
