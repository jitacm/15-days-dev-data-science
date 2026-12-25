import pandas as pd
from pathlib import Path

# Path to raw data folder inside EduInsight
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

FILES = [
    "studentInfo.csv",
    "studentAssessment.csv",
    "assessments.csv",
    "courses.csv",
    "studentRegistration.csv",
]

def check_data_quality():
    print("=== EduInsight Data Quality Report ===\n")
    for filename in FILES:
        file_path = DATA_DIR / filename
        if not file_path.exists():
            print(f"[MISSING FILE] {filename} not found at {file_path}")
            continue

        df = pd.read_csv(file_path)
        print(f"File: {filename}")
        print(f"  Rows: {df.shape[0]} | Columns: {df.shape[1]}")
        print(f"  Duplicate Rows: {df.duplicated().sum()}")

        missing = df.isnull().sum()
        missing = missing[missing > 0]
        if missing.empty:
            print("  Missing Values: None")
        else:
            print("  Missing Values:")
            for col, count in missing.items():
                print(f"    - {col}: {count}")
        print("-" * 40)

if __name__ == "__main__":
    check_data_quality()
