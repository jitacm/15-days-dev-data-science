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


def analyze_state_yield(df: pd.DataFrame) -> pd.DataFrame:
    """State-wise yield, production, and fertilizer efficiency summary."""
    summary = (
        df.groupby("state", as_index=False)
        .agg(
            records=("crop_name", "count"),
            total_production_t=("production_tonnes", "sum"),
            total_area_ha=("cultivated_area_hectares", "sum"),
            avg_yield_t_ha=("yield_t_per_ha", "mean"),
            avg_fertilizer_kg=("fertilizer_usage_kg", "mean"),
            avg_rainfall_mm=("rainfall_mm", "mean"),
        )
        .sort_values("avg_yield_t_ha", ascending=False)
    )
    summary["overall_yield_t_ha"] = summary["total_production_t"] / summary["total_area_ha"]
    out_csv = PROCESSED_DIR / "state_yield_summary.csv"
    summary.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"Saved: {out_csv.relative_to(BASE_DIR)} ({len(summary)} states)")
    return summary


def analyze_seasonal_crop_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Season + Crop level performance breakdown."""
    seasonal = (
        df.groupby(["season", "crop_name"], as_index=False)
        .agg(
            records=("production_tonnes", "count"),
            total_production_t=("production_tonnes", "sum"),
            avg_yield_t_ha=("yield_t_per_ha", "mean"),
            avg_rainfall_mm=("rainfall_mm", "mean"),
        )
        .sort_values(["season", "avg_yield_t_ha"], ascending=[True, False])
    )
    out_csv = PROCESSED_DIR / "seasonal_crop_performance.csv"
    seasonal.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"Saved: {out_csv.relative_to(BASE_DIR)} ({len(seasonal)} rows)")
    return seasonal


def plot_top_bottom_states(state_df: pd.DataFrame) -> None:
    """Bar chart comparing top 10 states by average yield."""
    top10 = state_df.head(10).sort_values("avg_yield_t_ha", ascending=True)
    plt.figure(figsize=(9, 5))
    plt.barh(top10["state"], top10["avg_yield_t_ha"], color="#2a9d8f")
    plt.title("Top 10 States by Average Crop Yield (tonnes/ha)")
    plt.xlabel("Average Yield (tonnes/ha)")
    plt.ylabel("State")
    plt.tight_layout()
    out = FIGURES_DIR / "top10_states_yield.png"
    plt.savefig(out, dpi=150)
    plt.close()
    print(f"Saved: {out.relative_to(BASE_DIR)}")


def plot_seasonal_production(df: pd.DataFrame) -> None:
    """Total production comparison across Kharif, Rabi, and Summer."""
    season_prod = (
        df.groupby("season", as_index=False)["production_tonnes"].sum()
    )
    plt.figure(figsize=(7, 5))
    sns.barplot(data=season_prod, x="season", y="production_tonnes", hue="season", legend=False, palette="Set2")
    plt.title("Total Crop Production by Season")
    plt.xlabel("Season")
    plt.ylabel("Total Production (tonnes)")
    plt.tight_layout()
    out = FIGURES_DIR / "seasonal_total_production.png"
    plt.savefig(out, dpi=150)
    plt.close()
    print(f"Saved: {out.relative_to(BASE_DIR)}")


def main() -> None:
    df = pd.read_csv(MERGED_FILE)
    state_df = analyze_state_yield(df)
    analyze_seasonal_crop_performance(df)
    plot_top_bottom_states(state_df)
    plot_seasonal_production(df)

    print("\n--- TOP 5 STATES BY AVG YIELD ---")
    print(state_df[["state", "avg_yield_t_ha", "total_production_t"]].head(5).to_string(index=False))
    print("\n--- BOTTOM 5 STATES BY AVG YIELD ---")
    print(state_df[["state", "avg_yield_t_ha", "total_production_t"]].tail(5).to_string(index=False))


if __name__ == "__main__":
    main()
