"""
AquaSense - Water Quality Data Quality & Outlier Check
JIT ACM 15 Days Dev Challenge 2026 (Project 03)
"""

from pathlib import Path
import pandas as pd


def find_dataset(data_dir: Path) -> Path:
    """Locate the first CSV or Excel file inside data/raw or data/processed."""
    for sub in ("raw", "processed"):
        folder = data_dir / sub
        if folder.exists():
            for pattern in ("*.csv", "*.xlsx", "*.xls"):
                files = sorted(folder.glob(pattern))
                if files:
                    return files[0]
    raise FileNotFoundError(f"No CSV/Excel dataset found inside {data_dir}")


def load_dataset(file_path: Path) -> pd.DataFrame:
    """Load dataset from CSV or Excel format."""
    if file_path.suffix.lower() == ".csv":
        return pd.read_csv(file_path)
    return pd.read_excel(file_path)


def check_missing_and_duplicates(df: pd.DataFrame) -> None:
    """Print dataset shape, duplicate count, and missing value percentages."""
    print("=== Data Quality Overview ===")
    print(f"Rows: {df.shape[0]:,} | Columns: {df.shape[1]}")
    print(f"Duplicate Rows: {df.duplicated().sum():,}")

    missing = df.isnull().sum()
    missing = missing[missing > 0].sort_values(ascending=False)
    print("\nMissing Values per Column:")
    if missing.empty:
        print("None")
    else:
        for col, count in missing.items():
            pct = (count / len(df)) * 100
            print(f"  - {col}: {count:,} ({pct:.2f}%)")


def check_outliers_iqr(df: pd.DataFrame) -> None:
    """Detect numeric outliers using the 1.5 * IQR rule."""
    numeric_cols = df.select_dtypes(include="number").columns
    print("\n=== Outlier Check (IQR Method) ===")
    if len(numeric_cols) == 0:
        print("No numeric columns found.")
        return

    for col in numeric_cols:
        series = df[col].dropna()
        if series.empty:
            continue
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = ((series < lower) | (series > upper)).sum()
        pct = (outliers / len(series)) * 100
        print(f"  - {col}: {outliers:,} outliers ({pct:.2f}%) | range [{lower:.2f}, {upper:.2f}]")


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = find_dataset(project_root / "data")
    print(f"Loaded dataset: {dataset_path.name}")
    df = load_dataset(dataset_path)
    check_missing_and_duplicates(df)
    check_outliers_iqr(df)


if __name__ == "__main__":
    main()
