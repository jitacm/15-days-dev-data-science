"""
AquaSense - Water Quality Statistical Summary & Correlation Analysis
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


def generate_summary_stats(df: pd.DataFrame, output_dir: Path) -> Path:
    """Compute descriptive statistics for numeric columns and save as CSV."""
    numeric_df = df.select_dtypes(include="number")
    if numeric_df.empty:
        raise ValueError("No numeric columns available for statistical analysis.")

    stats = numeric_df.describe().T
    stats["median"] = numeric_df.median()
    stats["missing_count"] = numeric_df.isnull().sum()

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "water_quality_summary_stats.csv"
    stats.to_csv(output_path, index=True)
    return output_path


def find_strong_correlations(df: pd.DataFrame, threshold: float = 0.5) -> list[tuple[str, str, float]]:
    """Return pairs of numeric columns with absolute correlation >= threshold."""
    numeric_df = df.select_dtypes(include="number")
    if numeric_df.shape[1] < 2:
        return []

    corr_matrix = numeric_df.corr().abs()
    strong_pairs = []
    cols = corr_matrix.columns
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            val = corr_matrix.iloc[i, j]
            if pd.notna(val) and val >= threshold:
                strong_pairs.append((cols[i], cols[j], round(float(val), 3)))
    return sorted(strong_pairs, key=lambda x: x[2], reverse=True)


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = find_dataset(project_root / "data")
    print(f"Analyzing dataset: {dataset_path.name}")

    df = load_dataset(dataset_path)
    output_csv = generate_summary_stats(df, project_root / "data" / "processed")
    print(f"Saved summary statistics to: {output_csv}")

    strong_corrs = find_strong_correlations(df, threshold=0.5)
    print("\n=== Strong Correlations (|r| >= 0.5) ===")
    if not strong_corrs:
        print("No strong correlations found above the 0.5 threshold.")
    else:
        for col_a, col_b, r_val in strong_corrs:
            print(f"  - {col_a} vs {col_b}: |r| = {r_val}")


if __name__ == "__main__":
    main()
