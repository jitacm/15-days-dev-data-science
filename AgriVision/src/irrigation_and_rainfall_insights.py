from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
CROP_CSV = BASE_DIR / "data" / "raw" / "crop_production.csv"
CLIMATE_CSV = BASE_DIR / "data" / "raw" / "climate_data.csv"
REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# 1. Load datasets
crop_df = pd.read_csv(CROP_CSV)
climate_df = pd.read_csv(CLIMATE_CSV)

# 2. Compute yield and irrigation category
crop_df = crop_df.dropna(subset=["cultivated_area_hectares", "production_tonnes"]).copy()
crop_df = crop_df[crop_df["cultivated_area_hectares"] > 0]
crop_df["yield_t_per_ha"] = crop_df["production_tonnes"] / crop_df["cultivated_area_hectares"]

crop_df["irrigated_area_hectares"] = crop_df["irrigated_area_hectares"].fillna(0)
crop_df["irrigation_ratio"] = crop_df["irrigated_area_hectares"] / crop_df["cultivated_area_hectares"]

def categorize_irrigation(ratio):
    if ratio <= 0:
        return "Rainfed (0%)"
    if ratio < 0.5:
        return "Partially Irrigated (<50%)"
    return "Mostly Irrigated (>=50%)"

crop_df["irrigation_category"] = crop_df["irrigation_ratio"].apply(categorize_irrigation)

# Export average yield by crop and irrigation category
irrigation_summary = (
    crop_df.groupby(["crop_name", "irrigation_category"])["yield_t_per_ha"]
    .agg(record_count="count", avg_yield_t_per_ha="mean")
    .reset_index()
    .sort_values(["crop_name", "avg_yield_t_per_ha"], ascending=[True, False])
)
csv_out_1 = REPORTS_DIR / "irrigation_yield_comparison.csv"
irrigation_summary.to_csv(csv_out_1, index=False)
print(f"Saved: {csv_out_1}")

# 3. Plot top 8 crops by record count
top_8_crops = crop_df["crop_name"].value_counts().head(8).index.tolist()
plot_data = (
    irrigation_summary[irrigation_summary["crop_name"].isin(top_8_crops)]
    .pivot(index="crop_name", columns="irrigation_category", values="avg_yield_t_per_ha")
)
plot_data.plot(kind="bar", figsize=(10, 5))
plt.title("Average Crop Yield by Irrigation Category (Top 8 Crops)")
plt.xlabel("Crop")
plt.ylabel("Average Yield (tonnes / hectare)")
plt.xticks(rotation=30, ha="right")
plt.legend(title="Irrigation Category")
plt.tight_layout()
fig_out = FIGURES_DIR / "irrigation_yield_comparison.png"
plt.savefig(fig_out, dpi=150)
plt.close()
print(f"Saved: {fig_out}")

# 4. Rainfall drought-risk analysis (< 75% of state-season normal rainfall)
rain_df = climate_df.dropna(subset=["state", "season", "rainfall_mm"]).copy()
baseline = (
    rain_df.groupby(["state", "season"])["rainfall_mm"]
    .mean()
    .rename("normal_rainfall_mm")
    .reset_index()
)
rain_merged = rain_df.merge(baseline, on=["state", "season"], how="left")
rain_merged["rainfall_pct_of_normal"] = (rain_merged["rainfall_mm"] / rain_merged["normal_rainfall_mm"]) * 100
rain_merged["drought_risk"] = rain_merged["rainfall_pct_of_normal"] < 75

drought_summary = (
    rain_merged.groupby(["state", "season"])
    .agg(
        total_records=("rainfall_mm", "count"),
        normal_rainfall_mm=("normal_rainfall_mm", "mean"),
        drought_risk_count=("drought_risk", "sum"),
    )
    .reset_index()
)
drought_summary["drought_risk_pct"] = (
    drought_summary["drought_risk_count"] / drought_summary["total_records"]
) * 100
drought_summary = drought_summary.sort_values("drought_risk_pct", ascending=False)

csv_out_2 = REPORTS_DIR / "rainfall_drought_risk_summary.csv"
drought_summary.to_csv(csv_out_2, index=False)
print(f"Saved: {csv_out_2}")

print("\n--- Summary ---")
print("Overall avg yield by irrigation category:")
print(crop_df.groupby("irrigation_category")["yield_t_per_ha"].mean().round(2))
print(f"\nTotal drought-risk records (<75% normal): {int(rain_merged['drought_risk'].sum())} / {len(rain_merged)}")
print("\nTop 5 state-season pairs by drought-risk %:")
print(drought_summary.head(5).to_string(index=False))
