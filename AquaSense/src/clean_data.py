"""Clean AquaSense water quality data, generate EDA charts, and compute quality scores."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from load_data import load_dataset


BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "reports" / "figures"

SOURCE_MAP = {
    "river": "River",
    "lake": "Lake",
    "reservoir": "Reservoir",
    "groundwater": "Groundwater",
    "ground water": "Groundwater",
    "well": "Well",
    "municipal supply": "Municipal supply",
    "municipal": "Municipal supply",
}


def clean_dataset(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean raw records without modifying the source DataFrame."""
    df = raw_df.copy()
    audit = {
        "raw_rows": len(df),
        "exact_duplicates": int(df.duplicated().sum()),
        "duplicate_sample_ids_before": int(df.duplicated(subset=["sample_id"]).sum()),
    }

    # 1. Remove exact duplicate rows
    df = df.drop_duplicates().copy()
    audit["rows_after_dedup"] = len(df)

    # 2. Parse mixed collection dates (YYYY-MM-DD and DD/MM/YYYY)
    df["collection_date"] = pd.to_datetime(
        df["collection_date"], format="mixed", dayfirst=True, errors="coerce"
    )
    audit["invalid_dates"] = int(df["collection_date"].isna().sum())

    # 3. Standardize text labels
    for col in ["state", "district", "sampling_location"]:
        df[col] = df[col].astype("string").str.strip().str.title()

    df["water_source"] = (
        df["water_source"]
        .astype("string")
        .str.strip()
        .str.lower()
        .map(lambda val: SOURCE_MAP.get(val, val.title() if pd.notna(val) else pd.NA))
    )

    # 4. Audit missing values
    audit["missing_values"] = df.isna().sum().to_dict()

    # 5. Flag within-source IQR outliers for turbidity and hardness (do not delete)
    for col in ["turbidity_ntu", "hardness_mg_l"]:
        q1 = df.groupby("water_source")[col].transform(lambda s: s.quantile(0.25))
        q3 = df.groupby("water_source")[col].transform(lambda s: s.quantile(0.75))
        iqr = q3 - q1
        df[f"{col}_iqr_outlier"] = (df[col] < (q1 - 1.5 * iqr)) | (
            df[col] > (q3 + 1.5 * iqr)
        )

    return df, audit


def compute_quality_score(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate a Data Quality Score (0-100) per district and water source."""
    key_cols = ["ph", "sulphate_mg_l", "temperature_celsius", "collection_date"]
    completeness = (
        df.groupby(["district", "water_source"])[key_cols]
        .apply(lambda g: g.notna().mean().mean() * 100)
        .rename("completeness_pct")
    )
    record_count = (
        df.groupby(["district", "water_source"])["sample_id"]
        .count()
        .rename("record_count")
    )
    score_df = pd.concat([record_count, completeness], axis=1).reset_index()
    score_df["data_quality_score"] = score_df["completeness_pct"].round(2)
    return score_df.sort_values("data_quality_score", ascending=False)


def save_figures(df: pd.DataFrame) -> None:
    """Generate and save core EDA figures to reports/figures/."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. pH distribution histogram
    ph_valid = df["ph"].dropna()
    plt.figure(figsize=(8, 5))
    plt.hist(ph_valid, bins=30, color="#1f77b4", edgecolor="white")
    plt.title(f"Distribution of Water pH (n = {len(ph_valid)})")
    plt.xlabel("pH")
    plt.ylabel("Number of Samples")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "ph_distribution.png", dpi=150)
    plt.close()

    # 2. Turbidity by water source boxplot
    turb_df = df.dropna(subset=["turbidity_ntu", "water_source"])
    groups = sorted(turb_df["water_source"].unique())
    data = [turb_df.loc[turb_df["water_source"] == g, "turbidity_ntu"] for g in groups]

    plt.figure(figsize=(10, 5))
    plt.boxplot(data, tick_labels=groups, showfliers=True)
    plt.title("Turbidity (NTU) Spread Across Water Sources")
    plt.xlabel("Water Source")
    plt.ylabel("Turbidity (NTU)")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "turbidity_by_source.png", dpi=150)
    plt.close()


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = load_dataset()
    clean_df, audit = clean_dataset(raw_df)
    quality_df = compute_quality_score(clean_df)

    clean_df.to_csv(PROCESSED_DIR / "water_quality_clean.csv", index=False)
    quality_df.to_csv(PROCESSED_DIR / "data_quality_scores.csv", index=False)
    save_figures(clean_df)

    print("=== AquaSense Cleaning Audit ===")
    print(f"Raw rows: {audit['raw_rows']}")
    print(f"Exact duplicates removed: {audit['exact_duplicates']}")
    print(f"Rows after deduplication: {audit['rows_after_dedup']}")
    print(f"Duplicate sample_ids before dedup: {audit['duplicate_sample_ids_before']}")
    print(f"Invalid dates after parsing: {audit['invalid_dates']}")
    print("\nTop 5 Missing Columns:")
    missing_series = pd.Series(audit["missing_values"])
    print(missing_series[missing_series > 0].sort_values(ascending=False).head(5))
    print("\nSaved clean data & quality scores to:", PROCESSED_DIR)
    print("Saved charts to:", FIGURES_DIR)


if __name__ == "__main__":
    main()
