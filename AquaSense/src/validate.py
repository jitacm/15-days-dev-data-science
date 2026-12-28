
"""Validate AquaSense water quality measurements."""

import pandas as pd

REQUIRED_COLUMNS = {
    "sample_id",
    "collection_date",
    "state",
    "district",
    "sampling_location",
    "water_source",
    "ph",
    "hardness_mg_l",
    "solids_mg_l",
    "chloramines_mg_l",
    "sulphate_mg_l",
    "conductivity_us_cm",
    "organic_carbon_mg_l",
    "turbidity_ntu",
    "temperature_celsius",
}

NUMERIC_COLUMNS = [
    "ph",
    "hardness_mg_l",
    "solids_mg_l",
    "chloramines_mg_l",
    "sulphate_mg_l",
    "conductivity_us_cm",
    "organic_carbon_mg_l",
    "turbidity_ntu",
    "temperature_celsius",
]


def validate_dataset(frame: pd.DataFrame) -> dict:
    """Return validation results without modifying the input DataFrame."""

    missing_columns = sorted(REQUIRED_COLUMNS - set(frame.columns))

    if missing_columns:
        return {
            "valid": False,
            "missing_columns": missing_columns,
            "issues": {},
        }

    issues = {}

    for column in NUMERIC_COLUMNS:
        values = pd.to_numeric(frame[column], errors="coerce")

        invalid = frame[column].notna() & values.isna()
        if invalid.any():
            issues[f"{column}_non_numeric"] = int(invalid.sum())

    ph = pd.to_numeric(frame["ph"], errors="coerce")
    issues["ph_out_of_range"] = int(
        ((ph < 0) | (ph > 14)).sum()
    )

    non_negative_columns = [
        column for column in NUMERIC_COLUMNS if column != "ph"
    ]

    for column in non_negative_columns:
        values = pd.to_numeric(frame[column], errors="coerce")
        issues[f"{column}_negative"] = int((values < 0).sum())

    return {
        "valid": not any(issues.values()),
        "missing_columns": [],
        "issues": issues,
    }

if __name__ == "__main__":
    from load_data import load_dataset

    df = load_dataset()
    report = validate_dataset(df)

    print("AquaSense Dataset Validation")
    print("-" * 35)
    print("Valid:", report["valid"])
    print("Missing columns:", report["missing_columns"])
    print("Issues:")

    for issue, count in report["issues"].items():
        if count > 0:
            print(f"{issue}: {count}")

    if not any(report["issues"].values()):
        print("No validation issues found.")
