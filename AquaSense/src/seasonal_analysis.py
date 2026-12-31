import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DATA_PATH = BASE_DIR / "data" / "processed" / "water_quality_clean.csv"
OUTPUT_CSV_PATH = BASE_DIR / "data" / "processed" / "seasonal_summary.csv"


def assign_season(month: int) -> str:
    """Map calendar month (1-12) to Indian weather seasons."""
    if month in (3, 4, 5):
        return "Summer"
    elif month in (6, 7, 8, 9):
        return "Monsoon"
    elif month in (10, 11):
        return "Post-Monsoon"
    return "Winter"


def main():
    if not CLEAN_DATA_PATH.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at {CLEAN_DATA_PATH}")

    df = pd.read_csv(CLEAN_DATA_PATH)

    # Identify date column flexibly
    date_col = next(
        (c for c in df.columns if "date" in c.lower()),
        None,
    )
    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df["month"] = df[date_col].dt.month
        df["season"] = df["month"].apply(
            lambda m: assign_season(int(m)) if pd.notna(m) else "Unknown"
        )
    else:
        df["season"] = "All"

    # Compute seasonal averages for available numeric quality parameters
    target_cols = [
        c
        for c in ["ph", "turbidity_ntu", "turbidity", "temperature_celsius", "hardness", "solids", "conductivity"]
        if c in df.columns
    ]

    seasonal_summary = (
        df.groupby("season")[target_cols]
        .agg(["count", "mean", "median"])
        .round(2)
    )
    # Flatten multi-index columns for clean CSV export
    seasonal_summary.columns = [f"{col}_{stat}" for col, stat in seasonal_summary.columns]
    seasonal_summary = seasonal_summary.reset_index()

    OUTPUT_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    seasonal_summary.to_csv(OUTPUT_CSV_PATH, index=False)

    print("=== Seasonal Water Quality Summary ===")
    print(seasonal_summary.to_string(index=False))
    print(f"\nSaved seasonal summary to: {OUTPUT_CSV_PATH}")

    # Correlation check for hardness, solids, and conductivity (if present)
    corr_cols = [c for c in ["hardness", "solids", "conductivity", "ph", "turbidity_ntu", "turbidity"] if c in df.columns]
    if len(corr_cols) >= 2:
        print("\n=== Correlation Matrix ===")
        print(df[corr_cols].corr().round(3).to_string())


if __name__ == "__main__":
    main()
