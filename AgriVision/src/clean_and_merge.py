from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

CROP_RAW = RAW_DIR / "crop_production.csv"
CLIMATE_RAW = RAW_DIR / "climate_data.csv"

JOIN_KEYS = ["state", "district", "agricultural_year", "season"]


def normalize_text(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    cleaned = cleaned.replace({"nan": np.nan, "None": np.nan, "": np.nan})
    return cleaned.str.title()


def clean_crop_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    audit = {"raw_rows": len(df)}
    df = df.copy()

    for col in ["state", "district", "season", "crop_name", "soil_type", "farming_method"]:
        if col in df.columns:
            df[col] = normalize_text(df[col])

    if "record_id" in df.columns:
        df["record_id"] = df["record_id"].astype(str).str.strip()

    exact_dups = df.duplicated().sum()
    df = df.drop_duplicates().reset_index(drop=True)
    audit["exact_duplicates_removed"] = int(exact_dups)
    audit["duplicate_record_ids"] = int(df["record_id"].duplicated().sum()) if "record_id" in df.columns else 0

    num_cols = [
        "agricultural_year",
        "cultivated_area_hectares",
        "production_tonnes",
        "irrigated_area_hectares",
        "fertilizer_usage_kg",
    ]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    missing = df.isna().sum()
    audit["missing_before"] = missing[missing > 0].to_dict()
    audit["out_of_range_years"] = int((~df["agricultural_year"].between(1990, 2024)).sum())

    invalid_irrigation = (
        df["irrigated_area_hectares"].notna()
        & df["cultivated_area_hectares"].notna()
        & (df["irrigated_area_hectares"] > df["cultivated_area_hectares"])
    )
    audit["irrigated_gt_cultivated"] = int(invalid_irrigation.sum())
    df["flag_invalid_irrigation"] = invalid_irrigation

    df["yield_t_per_ha"] = np.where(
        df["cultivated_area_hectares"] > 0,
        df["production_tonnes"] / df["cultivated_area_hectares"],
        np.nan,
    )

    audit["clean_rows"] = len(df)
    return df, audit


def clean_climate_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    audit = {"raw_rows": len(df)}
    df = df.copy()

    for col in ["state", "district", "season"]:
        if col in df.columns:
            df[col] = normalize_text(df[col])

    if "climate_id" in df.columns:
        df["climate_id"] = df["climate_id"].astype(str).str.strip()

    exact_dups = df.duplicated().sum()
    df = df.drop_duplicates().reset_index(drop=True)
    audit["exact_duplicates_removed"] = int(exact_dups)

    num_cols = [
        "agricultural_year",
        "average_temperature_celsius",
        "maximum_temperature_celsius",
        "minimum_temperature_celsius",
        "rainfall_mm",
        "average_humidity",
        "rainy_days",
        "sunshine_hours",
        "wind_speed_kmh",
    ]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    missing = df.isna().sum()
    audit["missing_before"] = missing[missing > 0].to_dict()
    audit["duplicate_climate_keys"] = int(df.duplicated(subset=JOIN_KEYS).sum())
    audit["out_of_range_years"] = int((~df["agricultural_year"].between(1990, 2024)).sum())

    temp_valid = (
        df["minimum_temperature_celsius"].notna()
        & df["average_temperature_celsius"].notna()
        & df["maximum_temperature_celsius"].notna()
    )
    bad_temp = temp_valid & ~(
        (df["minimum_temperature_celsius"] <= df["average_temperature_celsius"])
        & (df["average_temperature_celsius"] <= df["maximum_temperature_celsius"])
    )
    audit["temp_order_violations"] = int(bad_temp.sum())
    df["flag_bad_temp_order"] = bad_temp

    audit["clean_rows"] = len(df)
    return df, audit


def print_section(title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def main() -> None:
    crop_raw = pd.read_csv(CROP_RAW, encoding="utf-8")
    climate_raw = pd.read_csv(CLIMATE_RAW, encoding="utf-8")

    crop_clean, crop_audit = clean_crop_data(crop_raw)
    climate_clean, climate_audit = clean_climate_data(climate_raw)

    print_section("1. CROP PRODUCTION CLEANING AUDIT")
    for k, v in crop_audit.items():
        print(f"  {k}: {v}")

    print_section("2. CLIMATE DATA CLEANING AUDIT")
    for k, v in climate_audit.items():
        print(f"  {k}: {v}")

    merged = pd.merge(
        crop_clean,
        climate_clean,
        on=JOIN_KEYS,
        how="left",
        indicator=True,
        validate="m:1" if climate_audit["duplicate_climate_keys"] == 0 else None,
    )

    print_section("3. 4-KEY JOIN MATCH COVERAGE AUDIT")
    counts = merged["_merge"].value_counts().to_dict()
    total_crop = len(merged)
    matched = counts.get("both", 0)
    unmatched = counts.get("left_only", 0)
    match_pct = (matched / total_crop * 100) if total_crop else 0.0

    print(f"  Join keys         : {JOIN_KEYS}")
    print(f"  Total crop rows   : {total_crop:,}")
    print(f"  Matched (both)    : {matched:,} ({match_pct:.2f}%)")
    print(f"  Unmatched (left)  : {unmatched:,} ({100 - match_pct:.2f}%)")

    if unmatched > 0:
        unmatched_combos = (
            merged.loc[merged["_merge"] == "left_only", ["state", "district"]]
            .value_counts()
            .head(10)
        )
        print("\n  Top unmatched (state, district) pairs:")
        print(unmatched_combos.to_string())

    raw_prod = crop_clean["production_tonnes"].sum()
    merged_prod = merged["production_tonnes"].sum()
    print(f"\n  Production total check:")
    print(f"    Before join : {raw_prod:,.2f} tonnes")
    print(f"    After join  : {merged_prod:,.2f} tonnes")
    print(f"    Difference  : {merged_prod - raw_prod:,.2f} tonnes")

    merged = merged.rename(columns={"_merge": "join_status"})

    crop_out = PROCESSED_DIR / "crop_production_clean.csv"
    climate_out = PROCESSED_DIR / "climate_data_clean.csv"
    merged_out = PROCESSED_DIR / "agrivision_merged.csv"

    crop_clean.to_csv(crop_out, index=False, encoding="utf-8")
    climate_clean.to_csv(climate_out, index=False, encoding="utf-8")
    merged.to_csv(merged_out, index=False, encoding="utf-8")

    print_section("4. EXPORTED FILES")
    print(f"  - {crop_out.relative_to(BASE_DIR)} ({len(crop_clean):,} rows)")
    print(f"  - {climate_out.relative_to(BASE_DIR)} ({len(climate_clean):,} rows)")
    print(f"  - {merged_out.relative_to(BASE_DIR)} ({len(merged):,} rows)")


if __name__ == "__main__":
    main()
