from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


RAW_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "earthquakes.csv"


def load_spatial_catalog(csv_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load earthquakes CSV with numeric coordinate, depth, and magnitude fields."""
    df = pd.read_csv(csv_path)
    for col in ["latitude", "longitude", "depth", "mag"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def compute_spatial_grid(df: pd.DataFrame, cell_size: float = 10.0, top_n: int = 10) -> pd.DataFrame:
    """Bin earthquakes into cell_size x cell_size lat/lon grids and return top active cells."""
    work = df.dropna(subset=["latitude", "longitude", "mag"]).copy()
    work["lat_bin"] = np.floor(work["latitude"] / cell_size) * cell_size
    work["lon_bin"] = np.floor(work["longitude"] / cell_size) * cell_size

    grouped = (
        work.groupby(["lat_bin", "lon_bin"])
        .agg(
            event_count=("id", "count"),
            mean_mag=("mag", "mean"),
            max_mag=("mag", "max"),
            mean_depth_km=("depth", "mean"),
        )
        .reset_index()
        .sort_values(["event_count", "max_mag"], ascending=[False, False])
        .head(top_n)
        .reset_index(drop=True)
    )
    grouped["mean_mag"] = grouped["mean_mag"].round(3)
    grouped["mean_depth_km"] = grouped["mean_depth_km"].round(2)
    return grouped


def analyze_hemispheres(df: pd.DataFrame) -> pd.DataFrame:
    """Compare event counts and magnitude/depth stats across global hemispheres."""
    work = df.dropna(subset=["latitude", "longitude", "mag"]).copy()
    work["ns_hemi"] = np.where(work["latitude"] >= 0, "Northern", "Southern")
    work["ew_hemi"] = np.where(work["longitude"] >= 0, "Eastern", "Western")

    ns_summary = (
        work.groupby("ns_hemi")
        .agg(event_count=("id", "count"), mean_mag=("mag", "mean"), max_mag=("mag", "max"))
        .reset_index()
        .rename(columns={"ns_hemi": "hemisphere"})
    )
    ew_summary = (
        work.groupby("ew_hemi")
        .agg(event_count=("id", "count"), mean_mag=("mag", "mean"), max_mag=("mag", "max"))
        .reset_index()
        .rename(columns={"ew_hemi": "hemisphere"})
    )
    combined = pd.concat([ns_summary, ew_summary], ignore_index=True)
    combined["mean_mag"] = combined["mean_mag"].round(3)
    return combined


def classify_depth_zones(df: pd.DataFrame) -> pd.DataFrame:
    """Classify earthquakes into Shallow (<70 km), Intermediate (70-300 km), and Deep (>300 km)."""
    work = df.dropna(subset=["depth", "mag"]).copy()
    conditions = [
        work["depth"] < 70.0,
        (work["depth"] >= 70.0) & (work["depth"] <= 300.0),
        work["depth"] > 300.0,
    ]
    labels = ["Shallow (<70 km)", "Intermediate (70-300 km)", "Deep (>300 km)"]
    work["depth_zone"] = np.select(conditions, labels, default="Unknown")

    summary = (
        work.groupby("depth_zone")
        .agg(
            event_count=("id", "count"),
            mean_mag=("mag", "mean"),
            max_mag=("mag", "max"),
            mean_depth_km=("depth", "mean"),
        )
        .reset_index()
        .sort_values("event_count", ascending=False)
        .reset_index(drop=True)
    )
    summary["mean_mag"] = summary["mean_mag"].round(3)
    summary["mean_depth_km"] = summary["mean_depth_km"].round(2)
    return summary


def main() -> None:
    df = load_spatial_catalog()
    grid_df = compute_spatial_grid(df, cell_size=10.0, top_n=8)
    hemi_df = analyze_hemispheres(df)
    depth_df = classify_depth_zones(df)

    print(f"Loaded {len(df):,} records")
    print("\n--- Top 10°x10° Spatial Grid Cells ---")
    print(grid_df.to_string(index=False))
    print("\n--- Hemisphere Breakdown ---")
    print(hemi_df.to_string(index=False))
    print("\n--- Depth Zone Classification ---")
    print(depth_df.to_string(index=False))


if __name__ == "__main__":
    main()
