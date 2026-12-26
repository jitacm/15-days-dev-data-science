from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Paths inside SalesScope
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "reports" / "figures"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def load_and_clean_sheet(sheet_name: str) -> tuple[pd.DataFrame, dict]:
    """Load one Excel worksheet and separate valid sales from cancellations/invalid rows."""
    df = pd.read_excel(DATA_PATH, sheet_name=sheet_name, engine="openpyxl")
    raw_rows = len(df)

    # Identify cancellations (Invoice starting with 'C')
    df["Invoice"] = df["Invoice"].astype(str)
    cancellations = df["Invoice"].str.startswith("C")
    cancelled_rows = int(cancellations.sum())

    # Count missing Customer IDs for data quality reporting
    missing_customer_id = int(df["Customer ID"].isna().sum())

    # Keep only valid positive sales for revenue analysis
    clean_df = df[(~cancellations) & (df["Quantity"] > 0) & (df["Price"] > 0)].copy()
    clean_df["InvoiceDate"] = pd.to_datetime(clean_df["InvoiceDate"])
    clean_df["Revenue"] = clean_df["Quantity"] * clean_df["Price"]
    clean_df["YearMonth"] = clean_df["InvoiceDate"].dt.to_period("M").astype(str)
    clean_df["Sheet"] = sheet_name

    summary = {
        "sheet": sheet_name,
        "raw_rows": raw_rows,
        "cancelled_rows": cancelled_rows,
        "missing_customer_id": missing_customer_id,
        "valid_sales_rows": len(clean_df),
    }
    return clean_df, summary


def main():
    if not DATA_PATH.exists():
        print(f"[ERROR] Dataset not found at: {DATA_PATH}")
        return

    print("=== SalesScope Retail Revenue & Data Quality Analysis ===\n")

    frames = []
    for sheet in ["Year 2009-2010", "Year 2010-2011"]:
        print(f"Loading sheet: {sheet} ...")
        clean_df, stats = load_and_clean_sheet(sheet)
        print(
            f"  Raw rows: {stats['raw_rows']:,} | "
            f"Cancelled: {stats['cancelled_rows']:,} | "
            f"Missing Customer ID: {stats['missing_customer_id']:,} | "
            f"Valid Sales Rows: {stats['valid_sales_rows']:,}"
        )
        frames.append(clean_df)

    sales_df = pd.concat(frames, ignore_index=True)

    # 1. Country-level revenue summary (saved to data/processed/)
    country_summary = (
        sales_df.groupby("Country", as_index=False)
        .agg(
            total_revenue_gbp=("Revenue", "sum"),
            total_orders=("Invoice", "nunique"),
            total_units=("Quantity", "sum"),
        )
        .sort_values("total_revenue_gbp", ascending=False)
    )
    country_csv = PROCESSED_DIR / "sales_summary_by_country.csv"
    country_summary.to_csv(country_csv, index=False)
    print(f"\nSaved country summary table to: {country_csv}")

    # 2. Monthly revenue trend chart (saved to reports/figures/)
    monthly = (
        sales_df.groupby("YearMonth", as_index=False)["Revenue"]
        .sum()
        .sort_values("YearMonth")
    )
    plt.figure(figsize=(12, 5))
    plt.plot(monthly["YearMonth"], monthly["Revenue"] / 1e6, marker="o", linewidth=2, color
