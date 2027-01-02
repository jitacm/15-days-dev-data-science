from pathlib import Path
import pandas as pd


def main() -> None:
    data_path = Path(__file__).resolve().parents[1] / "data" / "consumer_complaints.csv"
    if not data_path.exists():
        print(f"Dataset not found at: {data_path}")
        return

    df = pd.read_csv(data_path, low_memory=False)
    total_rows = len(df)
    print(f"Total rows analysed: {total_rows}\n")

    timely_col = "Timely response?"
    if timely_col in df.columns:
        print("=== Overall Timely Response Breakdown ===")
        counts = df[timely_col].fillna("Missing").value_counts()
        for label, count in counts.items():
            pct = (count / total_rows) * 100
            print(f"{label:<10}: {count:>6} ({pct:.2f}%)")
        print()

    if timely_col in df.columns and "Product" in df.columns:
        print("=== Timely Response Rate by Product ===")
        product_summary = (
            df.assign(is_timely=df[timely_col].astype(str).str.strip().str.lower().eq("yes"))
            .groupby("Product")["is_timely"]
            .agg(total="count", timely="sum")
        )
        product_summary["timely_pct"] = (product_summary["timely"] / product_summary["total"]) * 100
        product_summary = product_summary.sort_values("total", ascending=False)
        print(product_summary.to_string())
        print()

    if timely_col in df.columns and "Company response to consumer" in df.columns:
        print("=== Timely Response by Company Response Type ===")
        resp_summary = (
            df.groupby(["Company response to consumer", timely_col], dropna=False)
            .size()
            .unstack(fill_value=0)
        )
        print(resp_summary.to_string())


if __name__ == "__main__":
    main()
