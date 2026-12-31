from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

MERGED_FILE = PROCESSED_DIR / "agrivision_merged.csv"
sns.set_theme(style="whitegrid")


def analyze_irrigation_impact(df: pd.DataFrame) -> pd.DataFrame:
    """Compare crop yields between Irrigated and Rainfed records."""
    irr_col = next((c for c in df.columns if "irrigat" in c.lower()), None)
    if not irr_col:
        print("No irrigation column found; skipping irrigation comparison.")
        return pd.DataFrame()

    temp = df.copy()
    if pd.api.types.is_numeric_dtype(temp[irr_col]):
        temp["irrigation_status"] = temp[irr_col].apply(
            lambda x: "Irrigated" if pd.notna(x) and x > 0 else "Rainfed"
        )
        group_col = "irrigation_status"
    else:
        group_col = irr_col

    agg_dict = {
        "records": ("yield_t_per_ha", "count"),
        "avg_yield_t_ha": ("yield_t_per_ha", "mean"),
    }
    if "rainfall_mm" in temp.columns:
        agg_dict["avg_rainfall_mm"] = ("rainfall_mm", "mean")

    summary = (
        temp.groupby(["crop_name", group_col], as_index=False)
        .agg(**agg_dict)
        .sort_values(["crop_name", "avg_yield_t_ha"], ascending=[True, False])
    )

    out_csv = PROCESSED_DIR / "irrigation_yield_comparison.csv"
    summary.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"Saved: {out_csv.relative_to(BASE_DIR)} ({len(summary)} rows)")
    print(summary.head(10).to_string(index=False))

    # Plot top 8 crops cleanly
    top_crops = temp.groupby("crop_name")["yield_t_per_ha"].mean().nlargest(8).index
    plot_df = summary[summary["crop_name"].isin(top_crops)]

    plt.figure(figsize=(10, 5))
    sns.barplot(data=plot_df, x="crop_name", y="avg_yield_t_ha", hue=group_col, palette="Set2")
    plt.title("Average Crop Yield: Irrigated vs Rainfed (Top 8 Crops)")
    plt.xlabel("Crop")
    plt.ylabel("Average Yield (t/ha)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    out_fig = FIGURES_DIR / "irrigation_yield_comparison.png"
    plt.savefig(out_fig, dpi=150)
    plt.close()
    print(f"Saved: {out_fig.relative_to(BASE_DIR)}")
    return summary


def detect_rainfall_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Flag low-rainfall (drought-risk) records relative to state-season average."""
    rain_col = next((c for c in df.columns if "rain" in c.lower()), None)
    if not rain_col or "state" not in df.columns or "season" not in df.columns:
        print("Required columns (state, season, rainfall) not found; skipping anomaly check.")
        return pd.DataFrame()

    temp = df.copy()
    temp["baseline_rainfall"] = temp.groupby(["state", "season"])[rain_col].transform("mean")
    temp["rainfall_pct_of_normal"] = (temp[rain_col] / temp["baseline_rainfall"]) * 100
    temp["drought_risk"] = temp["rainfall_pct_of_normal"] < 75.0

    risk_summary = (
        temp.groupby(["state", "season"], as_index=False)
        .agg(
            total_records=(rain_col, "count"),
            drought_risk_records=("drought_risk", "sum"),
            avg_rainfall=("baseline_rainfall", "mean"),
        )
    )
    risk_summary["drought_risk_pct"] = (
        risk_summary["drought_risk_records"] / risk_summary["total_records"] * 100
    ).round(2)
    risk_summary = risk_summary.sort_values("drought_risk_pct", ascending=False)

    out_csv = PROCESSED_DIR / "rainfall_drought_risk_summary.csv"
    risk_summary.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"\nSaved: {out_csv.relative_to(BASE_DIR)} ({len(risk_summary)} state-season pairs)")
    print(risk_summary.head(8).to_string(index=False))
    return risk_summary


def main() -> None:
    if not MERGED_FILE.exists():
        raise FileNotFoundError(f"Merged dataset not found: {MERGED_FILE}")

    df = pd.read_csv(MERGED_FILE)
    print(f"Loaded {MERGED_FILE.name}: {df.shape[0]} rows x {df.shape[1]} cols")

    print("\n--- 1. IRRIGATION VS YIELD ANALYSIS ---")
    analyze_irrigation_impact(df)

    print("\n--- 2. RAINFALL ANOMALY & DROUGHT RISK ---")
    detect_rainfall_anomalies(df)


if __name__ == "__main__":
    main()
