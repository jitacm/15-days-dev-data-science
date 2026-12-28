"""
AgriVision - Reusable Dataset Schema & Range Validator
JIT ACM 15 Days Dev Challenge 2026 (Day 4 - Data Science Track)
"""

from pathlib import Path
import pandas as pd


def validate_not_empty(df: pd.DataFrame) -> None:
    """Raise an error if the loaded dataset has no rows or columns."""
    if df.empty:
        raise ValueError("Dataset is empty (0 rows or 0 columns).")


def validate_numeric_columns(df: pd.DataFrame) -> dict[str, dict[str, float]]:
    """Return min, max, and null counts for all numeric columns."""
    numeric_df = df.select_dtypes(include="number")
    summary: dict[str, dict[str, float]] = {}
    for col in numeric_df.columns:
        series = numeric_df[col]
        summary[col] = {
            "min": float(series.min()) if series.notna().any() else float("nan"),
            "max": float(series.max()) if series.notna().any() else float("nan"),
            "nulls": int(series.isnull().sum()),
        }
    return summary


def validate_required_columns(df: pd.DataFrame, required: list[str]) -> list[str]:
    """Return a list of any expected columns missing from the DataFrame."""
    return [col for col in required if col not in df.columns]


def check_duplicate_rows(df: pd.DataFrame) -> int:
    """Return the total number of exact duplicate rows."""
    return int(df.duplicated().sum())


def run_validation(file_path: Path) -> None:
    """Run all basic validation checks on a CSV or Excel dataset."""
    if file_path.suffix.lower() == ".csv":
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    validate_not_empty(df)
    print(f"Validated: {file_path.name} ({df.shape[0]:,} rows x {df.shape[1]} cols)")
    print(f"Exact duplicate rows: {check_duplicate_rows(df):,}")

    stats = validate_numeric_columns(df)
    print(f"Numeric columns checked: {len(stats)}")
    for col, info in stats.items():
        print(f"  - {col}: min={info['min']:.2f}, max={info['max']:.2f}, nulls={info['nulls']}")


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    data_dir = project_root / "data"
    for sub in ("raw", "processed"):
        folder = data_dir / sub
        if folder.exists():
            files = sorted(list(folder.glob("*.csv")) + list(folder.glob("*.xlsx")))
            if files:
                run_validation(files[0])
                break
