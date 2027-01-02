from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


RAW_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "earthquakes.csv"
FIGURES_DIR = Path(__file__).resolve().parents[1] / "reports" / "figures"


def load_catalog(csv_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the USGS earthquakes CSV with parsed UTC timestamps and numeric fields."""
    df = pd.read_csv(csv_path)
    df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
    df["updated"] = pd.to_datetime(df["updated"], utc=True, errors="coerce")
    for col in ["mag", "depth", "nst", "gap", "dmin", "rms"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def analyze_station_quality(
    df: pd.DataFrame, max_good_gap: float = 90.0, min_good_nst: int = 20
) -> dict[str, float | int]:
    """Summarize station geometry metrics (nst, gap, dmin, rms) and quality flags."""
    total = len(df)
    valid_gap = df["gap"].dropna()
    valid_nst = df["nst"].dropna()
    valid_rms = df["rms"].dropna()
    valid_dmin = df["dmin"].dropna()

    wide_gap_count = int((valid_gap > max_good_gap).sum())
    sparse_nst_count = int((valid_nst < min_good_nst).sum())

    return {
        "total_records": total,
        "median_nst": round(float(valid_nst.median()), 2) if not valid_nst.empty else 0.0,
        "median_gap_deg": round(float(valid_gap.median()), 2) if not valid_gap.empty else 0.0,
        "median_dmin_deg": round(float(valid_dmin.median()), 3) if not valid_dmin.empty else 0.0,
        "median_rms_s": round(float(valid_rms.median()), 3) if not valid_rms.empty else 0.0,
        "wide_gap_count": wide_gap_count,
        "wide_gap_pct": round(wide_gap_count / len(valid_gap) * 100.0, 2)
        if len(valid_gap) > 0
        else 0.0,
        "sparse_nst_count": sparse_nst_count,
        "sparse_nst_pct": round(sparse_nst_count / len(valid_nst) * 100.0, 2)
        if len(valid_nst) > 0
        else 0.0,
    }


def analyze_revision_latency(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate revision latency in days between origin 'time' and 'updated'."""
    work = df.dropna(subset=["time", "updated"]).copy()
    work["revision_days"] = (work["updated"] - work["time"]).dt.total_seconds() / 86400.0
    work = work[work["revision_days"] >= 0].copy()

    bins = [-0.01, 1, 7, 30, 90, float("inf")]
    labels = ["<1 day", "1-7 days", "7-30 days", "30-90 days", "90+ days"]
    work["latency_bucket"] = pd.cut(work["revision_days"], bins=bins, labels=labels)

    summary = (
        work.groupby("latency_bucket", observed=False)
        .agg(
            event_count=("id", "count"),
            mean_days=("revision_days", "mean"),
        )
        .reset_index()
    )
    summary["mean_days"] = summary["mean_days"].round(2)
    return summary


def generate_figures(csv_path: Path = RAW_DATA_PATH, out_dir: Path = FIGURES_DIR) -> list[Path]:
    """Generate and save 3 analytical PNG figures to reports/figures/."""
    out_dir.mkdir(parents=True, exist_ok=True)
    df = load_catalog(csv_path)
    saved: list[Path] = []

    # 1. Monthly Earthquake Count Trend
    monthly = (
        df.dropna(subset=["time"])
        .assign(month=lambda d: d["time"].dt.strftime("%Y-%m"))
        .groupby("month")["id"]
        .count()
        .reset_index(name="event_count")
    )
    fig1_path = out_dir / "monthly_event_counts.png"
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(monthly["month"], monthly["event_count"], marker="o", color="#22D3EE", linewidth=2)
    ax.set_title("Monthly Earthquake Counts (2023, Mag >= 4.5)")
    ax.set_xlabel("UTC Month")
    ax.set_ylabel("Event Count")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(fig1_path, dpi=150)
    plt.close(fig)
    saved.append(fig1_path)

    # 2. Azimuthal Gap vs RMS Scatter
    scatter_df = df.dropna(subset=["gap", "rms"])
    fig2_path = out_dir / "gap_vs_rms_quality.png"
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(scatter_df["gap"], scatter_df["rms"], alpha=0.35, s=12, color="#F97316")
    ax.axvline(90, color="#64748B", linestyle="--", linewidth=1, label="90° Gap Threshold")
    ax.set_title("Station Azimuthal Gap vs. Travel-Time Residual RMS")
    ax.set_xlabel("Azimuthal Gap (degrees)")
    ax.set_ylabel("Residual RMS (seconds)")
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(fig2_path, dpi=150)
    plt.close(fig)
    saved.append(fig2_path)

    # 3. Revision Latency Buckets
    latency_df = analyze_revision_latency(df)
    fig3_path = out_dir / "revision_latency_buckets.png"
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(latency_df["latency_bucket"].astype(str), latency_df["event_count"], color="#38BDF8")
    ax.set_title("Catalog Revision Latency (Origin to Last Updated)")
    ax.set_xlabel("Revision Latency Bucket")
    ax.set_ylabel("Event Count")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(fig3_path, dpi=150)
    plt.close(fig)
    saved.append(fig3_path)

    return saved


def main() -> None:
    df = load_catalog()
    quality = analyze_station_quality(df)
    latency = analyze_revision_latency(df)
    figures = generate_figures()

    print("--- Station Geometry Quality Summary ---")
    for k, v in quality.items():
        print(f"  {k}: {v}")
    print("\n--- Revision Latency Buckets ---")
    print(latency.to_string(index=False))
    print("\n--- Generated Figures ---")
    for path in figures:
        print(f"  Saved: {path.name}")


if __name__ == "__main__":
    main()
