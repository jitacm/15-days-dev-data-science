from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

MERGED_FILE = PROCESSED_DIR / "agrivision_merged.csv"
CLIMATE_FILE = PROCESSED_DIR / "climate_data_clean.csv"

sns.set_theme(style="whitegrid")


def impute_humidity_audit() -> pd.DataFrame:
    """Impute missing average_humidity using district+season median and save audit."""
    climate = pd.read_csv(CLIMATE_FILE)
    before_missing = int(climate["average_humidity"].isna().sum())
    before_mean = float(climate["average_humidity"].mean())
    before_median = float(climate["average_humidity"].median())

    # Impute using district + season median, fallback to overall season median
    climate["average_humidity_imputed"] = climate.groupby(
        ["district", "season"]
    )["average_humidity"].transform(lambda s: s.fillna(s.median()))
    climate["average_humidity_imputed"] = climate.groupby(
        "season"
    )["average_humidity_imputed"].transform(lambda s: s.fillna(s.median()))

    after_missing = int(climate["average_humidity_imputed"].isna().sum())
    after_mean = float(climate["average_humidity_imputed"].mean())
    after_median = float(climate["average_humidity_imputed"].median())

    audit = pd.DataFrame(
        [
            {"metric": "missing_count", "before_imputation": before_missing, "after_imputation": after_missing},
            {"metric": "mean_humidity", "before_imputation": round(before_mean, 4), "after_imputation": round(after_mean, 4)},
            {"metric": "median_humidity", "before_imputation": round(before_median, 4), "after_imputation": round(after_median, 4)},
        ]
    )

    out_csv = PROCESSED_DIR / "humidity_imputation_report.csv"
    audit.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"Saved: {out_csv.relative_to(BASE_DIR)}")
    print(audit.to_string(index=False))
    return climate


def analyze_fertilizer_efficiency(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate yield per 100 kg fertilizer usage by crop."""
    eff = (
        df.groupby("crop_name", as_index=False)
        .agg(
            records=("yield_t_per_ha", "count"),
            avg_yield_t_ha=("yield_t_per_ha", "mean"),
            avg_fertilizer_kg=("fertilizer_usage_kg", "mean"),
            total_production_t=("production_tonnes", "sum"),
        )
    )
    eff["yield_per_100kg_fert"] = (eff["avg_yield_t_ha"] / eff["avg_fertilizer_kg"]) * 100
    eff = eff.sort_values("yield_per_100kg_fert", ascending=False)

    out_csv = PROCESSED_DIR / "crop_fertilizer_efficiency.csv"
    eff.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"\nSaved: {out_csv.relative_to(BASE_DIR)} ({len(eff)} crops)")

    # Plot
    plt.figure(figsize=(9, 5))
    top_eff = eff.head(10).sort_values("yield_per_100kg_fert", ascending=True)
    plt.barh(top_eff["crop_name"], top_eff["yield_per_100kg_fert"], color="#e76f51")
    plt.title("Top 10 Crops by Fertilizer Efficiency (Yield t/ha per 100 kg Fertilizer)")
    plt.xlabel("Yield (t/ha) per 100 kg Fertilizer")
    plt.ylabel("Crop")
    plt.tight_layout()

    out_fig = FIGURES_DIR / "fertilizer_vs_yield_efficiency.png"
    plt.savefig(out_fig, dpi=150)
    plt.close()
    print(f"Saved: {out_fig.relative_to(BASE_DIR)}")
    return eff


def main() -> None:
    print("--- 1. HUMIDITY IMPUTATION AUDIT ---")
    impute_humidity_audit()

    print("\n--- 2. CROP FERTILIZER EFFICIENCY ---")
    df = pd.read_csv(MERGED_FILE)
    eff = analyze_fertilizer_efficiency(df)
    print(eff[["crop_name", "avg_yield_t_ha", "avg_fertilizer_kg", "yield_per_100kg_fert"]].head(5).to_string(index=False))


if __name__ == "__main__":
    main()
