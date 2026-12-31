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


def plot_seasonal_rainfall(climate_df: pd.DataFrame) -> None:
    """Use unique climate_data to avoid triple-counting rainfall per crop."""
    plt.figure(figsize=(8, 5))
    order = ["Kharif", "Rabi", "Summer"]
    sns.boxplot(data=climate_df, x="season", y="rainfall_mm", order=order, palette="Set2")
    plt.title("Seasonal Rainfall Distribution (Unique Climate Records, n=5,250)")
    plt.xlabel("Season")
    plt.ylabel("Rainfall (mm)")
    plt.tight_layout()
    out = FIGURES_DIR / "seasonal_rainfall_boxplot.png"
    plt.savefig(out, dpi=150)
    plt.close()
    print(f"Saved: {out.relative_to(BASE_DIR)}")


def plot_yield_vs_rainfall(merged_df: pd.DataFrame) -> None:
    """Top 6 crops: Yield (tonnes/ha) vs Rainfall (mm)."""
    top_crops = merged_df["crop_name"].value_counts().head(6).index
    sub = merged_df[merged_df["crop_name"].isin(top_crops)].copy()

    g = sns.FacetGrid(sub, col="crop_name", col_wrap=3, height=3.5, sharey=False)
    g.map_dataframe(sns.scatterplot, x="rainfall_mm", y="yield_t_per_ha", alpha=0.4, s=18, color="#2a9d8f")
    g.set_axis_labels("Rainfall (mm)", "Yield (tonnes/ha)")
    g.set_titles("{col_name}")
    g.fig.suptitle("Crop Yield vs. Rainfall (Top 6 Crops)", y=1.02)
    plt.tight_layout()
    out = FIGURES_DIR / "yield_vs_rainfall_top6.png"
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Saved: {out.relative_to(BASE_DIR)}")


def plot_correlation_heatmap(merged_df: pd.DataFrame) -> None:
    """Correlation matrix of key agricultural and climate variables."""
    cols = [
        "cultivated_area_hectares",
        "production_tonnes",
        "irrigated_area_hectares",
        "fertilizer_usage_kg",
        "yield_t_per_ha",
        "average_temperature_celsius",
        "rainfall_mm",
        "average_humidity",
    ]
    corr = merged_df[cols].corr()
    plt.figure(figsize=(9, 7))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, square=True)
    plt.title("AgriVision: Production & Climate Correlation Matrix")
    plt.tight_layout()
    out = FIGURES_DIR / "correlation_heatmap.png"
    plt.savefig(out, dpi=150)
    plt.close()
    print(f"Saved: {out.relative_to(BASE_DIR)}")


def main() -> None:
    climate_df = pd.read_csv(CLIMATE_FILE)
    merged_df = pd.read_csv(MERGED_FILE)

    plot_seasonal_rainfall(climate_df)
    plot_yield_vs_rainfall(merged_df)
    plot_correlation_heatmap(merged_df)
    print("\nAll 3 charts generated in reports/figures/!")


if __name__ == "__main__":
    main()
