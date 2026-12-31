import os
import pandas as pd
import numpy as np

# Paths (update RAW_FILE name if your EduInsight dataset has a different filename)
RAW_FILE = "data/raw/student_registration.csv"
OUTPUT_FILE = "data/processed/student_registration_cleaned.csv"

def handle_missing_values(raw_path: str, output_path: str):
    # 1. Load dataset and replace '?' (including spaces around it) with NaN
    df = pd.read_csv(raw_path, na_values=["?", " ?", "? ", "NA", "N/A", ""])
    print(f"Original Shape: {df.shape}")

    # 2. Identify missing values before cleaning
    print("\n--- Missing Values Before Handling ---")
    missing_before = df.isnull().sum()
    missing_pct = (missing_before / len(df) * 100).round(2)
    report = pd.DataFrame({"Missing Count": missing_before, "Missing %": missing_pct})
    print(report[report["Missing Count"] > 0] if (missing_before > 0).any() else "No missing values found.")

    # 3. Handle missing values safely
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(exclude=[np.number]).columns

    for col in numeric_cols:
        if df[col].isnull().sum() > 0:
            df[col] = df[col].fillna(df[col].median())

    for col in categorical_cols:
        if df[col].isnull().sum() > 0:
            mode_vals = df[col].mode()
            fill_val = mode_vals.iloc[0] if not mode_vals.empty else "Unknown"
            df[col] = df[col].fillna(fill_val)

    # 4. Verify after cleaning
    print("\n--- Missing Values After Handling ---")
    print("Total remaining missing values:", int(df.isnull().sum().sum()))

    # 5. Save cleaned dataset
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"\nCleaned dataset saved to: {output_path}")

if __name__ == "__main__":
    handle_missing_values(RAW_FILE, OUTPUT_FILE)
