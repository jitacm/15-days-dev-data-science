"""
SalesScope - Retail Sales Data Quality & Summary Analysis
JIT ACM 15 Days Dev Challenge 2026 (Project 02)
"""

from pathlib import Path
import pandas as pd


def load_sales_data(file_path: Path) -> pd.DataFrame:
    """Load all sheets from the Online Retail II Excel dataset."""
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found at: {file_path}")
    excel_file = pd.ExcelFile(file_path)
    frames = [pd.read_excel(excel_file, sheet_name=sheet) for sheet in excel_file.sheet_names]
    df = pd.concat(frames, ignore_index=True)
    return df


def run_data_quality_check(df: pd.DataFrame) -> None:
    """Print basic shape, missing values, duplicates, and negative quantity/price checks."""
    print("=== Data Quality Report ===")
    print(f"Total Rows: {df.shape[0]:,}")
    print(f"Total Columns: {df.shape[1]}")
    print(f"Duplicate Rows: {df.duplicated().sum():,}")
    print("\nMissing Values per Column:")
    print(df.isnull().sum()[df.isnull().sum() > 0])

    if "Quantity" in df.columns:
        neg_qty = (df["Quantity"] < 0).sum()
        print(f"\nRows with Negative Quantity (Returns/Cancellations): {neg_qty:,}")
    if "Price" in df.columns:
        non_pos_price = (df["Price"] <= 0).sum()
        print(f"Rows with Zero or Negative Price: {non_pos_price:,}")


def run_sales_summary(df: pd.DataFrame) -> None:
    """Compute and display key retail sales metrics."""
    clean_df = df.copy()
    if "Quantity" in clean_df.columns and "Price" in clean_df.columns:
        clean_df = clean_df[(clean_df["Quantity"] > 0) & (clean_df["Price"] > 0)]
        clean_df["Revenue"] = clean_df["Quantity"] * clean_df["Price"]

        print("\n=== Sales Summary ===")
        print(f"Valid Sales Records: {clean_df.shape[0]:,}")
        print(f"Total Revenue: {clean_df['Revenue'].sum():,.2f}")

        if "Country" in clean_df.columns:
            print("\nTop 10 Countries by Revenue:")
            top_countries = (
                clean_df.groupby("Country")["Revenue"]
                .sum()
                .sort_values(ascending=False)
                .head(10)
            )
            print(top_countries.round(2))

        if "Description" in clean_df.columns:
            print("\nTop 10 Products by Revenue:")
            top_products = (
                clean_df.groupby("Description")["Revenue"]
                .sum()
                .sort_values(ascending=False)
                .head(10)
            )
            print(top_products.round(2))


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = project_root / "data" / "raw" / "online_retail_II.xlsx"
    df = load_sales_data(dataset_path)
    run_data_quality_check(df)
    run_sales_summary(df)


if __name__ == "__main__":
    main()
