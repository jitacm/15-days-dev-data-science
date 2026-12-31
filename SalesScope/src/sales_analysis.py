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
    plt.plot(monthly["YearMonth"], monthly["Revenue"] / 1e6, marker="o", linewidth=2, color="#2563eb")
    plt.title("SalesScope: Monthly Valid Revenue Trend (Dec 2009 - Dec 2011)", fontsize=13, fontweight="bold")
    plt.xlabel("Month")
    plt.ylabel("Revenue (Million GBP)")
    plt.xticks(rotation=45, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    trend_path = FIGURES_DIR / "monthly_revenue_trend.png"
    plt.savefig(trend_path, dpi=150)
    plt.close()
    print(f"Saved chart to: {trend_path}")

    # 3. Top 10 countries (excluding UK for clearer international view)
    top_intl = country_summary[country_summary["Country"] != "United Kingdom"].head(10).sort_values("total_revenue_gbp")
    plt.figure(figsize=(10, 5))
    plt.barh(top_intl["Country"], top_intl["total_revenue_gbp"] / 1e3, color="#0d9488")
    plt.title("SalesScope: Top 10 International Markets by Revenue (Excl. UK)", fontsize=13, fontweight="bold")
    plt.xlabel("Revenue (Thousand GBP)")
    plt.ylabel("Country")
    plt.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    country_chart_path = FIGURES_DIR / "top_10_intl_countries.png"
    plt.savefig(country_chart_path, dpi=150)
    plt.close()
    print(f"Saved chart to: {country_chart_path}")

    print("\nAnalysis complete!")


if __name__ == "__main__":
    main()
