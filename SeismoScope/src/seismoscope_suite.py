from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


RAW_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "earthquakes.csv"
PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"


def load_earthquakes(csv_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load earthquakes CSV and standardize numeric and UTC datetime columns."""
    df = pd.read_csv(csv_path)
    df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
    numeric_cols = [
        "latitude",
        "longitude",
        "depth",
        "mag",
        "nst",
        "gap",
        "dmin",
        "rms",
        "horizontalError",
        "depthError",
        "magError",
        "magNst",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


# 1. Seismic Energy Release Analysis
def compute_energy_release(df: pd.DataFrame) -> pd.DataFrame:
    """
    Estimate radiated seismic energy in Joules using Gutenberg-Richter:
    log10(E) = 4.8 + 1.5 * M  ->  E = 10 ** (4.8 + 1.5 * M)
    """
    work = df.dropna(subset=["mag"]).copy()
    work["energy_joules"] = np.power(10.0, 4.8 + 1.5 * work["mag"])
    bins = [-np.inf, 5.0, 6.0, np.inf]
    labels = ["4.5-4.9", "5.0-5.9", "6.0+"]
    work["mag_band"] = pd.cut(work["mag"], bins=bins, labels=labels, right=False)

    summary = (
        work.groupby("mag_band", observed=False)
        .agg(
            event_count=("id", "count"),
            mean_mag=("mag", "mean"),
            total_energy_joules=("energy_joules", "sum"),
        )
        .reset_index()
    )
    total_energy = summary["total_energy_joules"].sum()
    summary["energy_share_pct"] = (
        (summary["total_energy_joules"] / total_energy * 100.0).round(2)
        if total_energy > 0
        else 0.0
    )
    summary["mean_mag"] = summary["mean_mag"].round(3)
    return summary


# 2. Reporting Network & Uncertainty Audit
def audit_missingness(df: pd.DataFrame) -> pd.DataFrame:
    """Compute missing value count and percentage for every column."""
    total_rows = len(df)
    missing_counts = df.isna().sum()
    missing_pct = (
        (missing_counts / total_rows * 100.0).round(2)
        if total_rows > 0
        else pd.Series(0.0, index=missing_counts.index)
    )
    audit = pd.DataFrame(
        {
            "column": missing_counts.index,
            "missing_count": missing_counts.to_numpy(),
            "missing_pct": missing_pct.to_numpy(),
        }
    )
    return audit.sort_values("missing_pct", ascending=False).reset_index(drop=True)

def summarize_uncertainty_by_magtype(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize measurement errors and residual RMS grouped by magType."""
    cols = ["magError", "depthError", "horizontalError", "rms", "gap"]
    available = [c for c in cols if c in df.columns]
    grouped = (
        df.groupby("magType", dropna=False)[available]
        .mean()
        .round(3)
        .reset_index()
    )
    counts = df.groupby("magType", dropna=False)["id"].count().reset_index(name="event_count")
    return counts.merge(grouped, on="magType", how="left").sort_values(
        "event_count", ascending=False
    ).reset_index(drop=True)


def summarize_by_network(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize event counts and review status share by reporting network."""
    work = df.copy()
    work["is_reviewed"] = work["status"].astype(str).str.lower() == "reviewed"
    summary = (
        work.groupby("net", dropna=False)
        .agg(
            event_count=("id", "count"),
            reviewed_count=("is_reviewed", "sum"),
            mean_mag=("mag", "mean"),
        )
        .reset_index()
    )
    summary["reviewed_pct"] = (
        summary["reviewed_count"] / summary["event_count"] * 100.0
    ).round(2)
    summary["mean_mag"] = summary["mean_mag"].round(3)
    return summary.sort_values("event_count", ascending=False).reset_index(drop=True)


# 3. Spatiotemporal Hotspot & Regional Trends
def extract_region(place: str | float) -> str:
    """Extract the broader region label from USGS 'place' strings."""
    if pd.isna(place):
        return "Unknown"
    text = str(place).strip()
    if "," in text:
        return text.split(",")[-1].strip()
    if " of " in text:
        return text.split(" of ")[-1].strip()
    return text


def summarize_regional_hotspots(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    """Return top N most active regions by earthquake count and mean magnitude."""
    work = df.copy()
    work["region"] = work["place"].apply(extract_region)
    summary = (
        work.groupby("region", dropna=False)
        .agg(
            event_count=("id", "count"),
            max_mag=("mag", "max"),
            mean_mag=("mag", "mean"),
        )
        .reset_index()
        .sort_values(["event_count", "max_mag"], ascending=[False, False])
        .head(top_n)
        .reset_index(drop=True)
    )
    summary["mean_mag"] = summary["mean_mag"].round(3)
    return summary


def summarize_monthly_activity(df: pd.DataFrame) -> pd.DataFrame:
    """Group events by UTC calendar month (YYYY-MM)."""
    work = df.dropna(subset=["time"]).copy()
    work["month"] = work["time"].dt.strftime("%Y-%m")
    summary = (
        work.groupby("month")
        .agg(
            event_count=("id", "count"),
            mean_mag=("mag", "mean"),
            max_mag=("mag", "max"),
        )
        .reset_index()
        .sort_values("month")
        .reset_index(drop=True)
    )
    summary["mean_mag"] = summary["mean_mag"].round(3)
    return summary


def export_summaries(csv_path: Path = RAW_DATA_PATH, out_dir: Path = PROCESSED_DIR) -> None:
    """Run all suite analyses and save CSV outputs to data/processed/."""
    out_dir.mkdir(parents=True, exist_ok=True)
    df = load_earthquakes(csv_path)

    energy = compute_energy_release(df)
    missing = audit_missingness(df)
    magtype_unc = summarize_uncertainty_by_magtype(df)
    network_sum = summarize_by_network(df)
    hotspots = summarize_regional_hotspots(df)
    monthly = summarize_monthly_activity(df)

    energy.to_csv(out_dir / "energy_release_summary.csv", index=False)
    missing.to_csv(out_dir / "missingness_audit.csv", index=False)
    magtype_unc.to_csv(out_dir / "uncertainty_by_magtype.csv", index=False)
    network_sum.to_csv(out_dir / "network_summary.csv", index=False)
    hotspots.to_csv(out_dir / "regional_hotspots.csv", index=False)
    monthly.to_csv(out_dir / "monthly_activity.csv", index=False)

    print(f"Loaded {len(df):,} records from {csv_path.name}")
    print("\n--- Energy Release by Magnitude Band ---")
    print(energy.to_string(index=False))
    print("\n--- Top 5 Reporting Networks ---")
    print(network_sum.head(5).to_string(index=False))
    print("\n--- Top 5 Regional Hotspots ---")
    print(hotspots.head(5).to_string(index=False))
    print(f"\nSaved 6 summary CSVs to {out_dir}")


if __name__ == "__main__":
    export_summaries()
