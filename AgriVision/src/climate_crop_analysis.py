"""
AgriVision - Agricultural Production & Climate Data Analysis
JIT ACM 15 Days Dev Challenge 2026 (Day 4 - Data Science Track)
"""

from pathlib import Path
import pandas as pd


def find_dataset(data_dir: Path) -> Path:
    """Locate the first CSV or Excel dataset inside data/raw or data/processed."""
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


def audit_data_quality(df: pd.DataFrame) -> dict:
    """Summarize dataset dimensions, duplicates, and missing values."""
    missing = df.isnull().sum()
    missing_cols = missing[missing > 0].sort_values(ascending=False)
    print("=== Data Quality Overview ===")
    print(f"Rows: {df.shape[0]:,} | Columns: {df.shape[1]}")
    print(f"Duplicate Rows: {df.duplicated().sum():,}")
    if missing_cols.empty:
        print("Missing Values: None")
    else:
        print("Missing Values per Column:")
        for col, cnt in missing_cols.items():
            pct = (cnt / len(df)) * 100
            print(f"  - {col}: {cnt:,} ({pct:.2f}%)")
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "duplicates": int(df.duplicated().sum()),
        "missing_total": int(missing.sum()),
    }


def detect_outliers_iqr(df: pd.DataFrame) -> None:
    """Detect numeric outliers using the 1.5 * IQR rule."""
    numeric_cols = df.select_dtypes(include="number").columns
    print("\n=== IQR Outlier Check ===")
    for col in numeric_cols:
        series = df[col].dropna()
        if series.empty:
            continue
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers = int(((series < lower) | (series > upper)).sum())
        pct = (outliers / len(series)) * 100
        print(f"  - {col}: {outliers:,} outliers ({pct:.2f}%) | bounds [{lower:.2f}, {upper:.2f}]")


def export_summary_stats(df: pd.DataFrame, output_dir: Path) -> Path:
    """Save descriptive statistics for numeric columns to processed CSV."""
    numeric_df = df.select_dtypes(include="number")
    if numeric_df.empty:
        raise ValueError("No numeric columns available for statistical summary.")

    stats = numeric_df.describe().T
    stats["median"] = numeric_df.median()
    stats["missing_count"] = numeric_df.isnull().sum()
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "agrivision_summary_stats.csv"
    stats.to_csv(output_path, index=True)
    print(f"\nSaved summary statistics to: {output_path}")
    return output_path


def print_strong_correlations(df: pd.DataFrame, threshold: float = 0.5) -> None:
    """Print numeric feature pairs with absolute correlation >= threshold."""
    numeric_df = df.select_dtypes(include="number")
    if numeric_df.shape[1] < 2:
        return

    corr = numeric_df.corr().abs()
    pairs = []
    cols = corr.columns
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            val = corr.iloc[i, j]
            if pd.notna(val) and val >= threshold:
                pairs.append((cols[i], cols[j], round(float(val), 3)))
    pairs.sort(key=lambda x: x[2], reverse=True)

    print(f"\n=== Strong Correlations (|r| >= {threshold}) ===")
    if not pairs:
        print("No strong correlations found.")
    else:
        for col_a, col_b, r_val in pairs:
            print(f"  - {col_a} vs {col_b}: |r| = {r_val}")


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = find_dataset(project_root / "data")
    print(f"Loaded dataset: {dataset_path.name}")
    df = load_dataset(dataset_path)
    audit_data_quality(df)
    detect_outliers_iqr(df)
    export_summary_stats(df, project_root / "data" / "processed")
    print_strong_correlations(df, threshold=0.5)


if __name__ == "__main__":
    main()
