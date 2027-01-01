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

    received = pd.to_datetime(df["Date received"], errors="coerce")
    sent = pd.to_datetime(df["Date sent to company"], errors="coerce")
    df["dispatch_delay_days"] = (sent - received).dt.days

    valid = df.dropna(subset=["dispatch_delay_days"])
    print("=== Overall Dispatch Delay Summary (Days) ===")
    print(f"Valid date pairs : {len(valid)}")
    print(f"Same-day (0 days): {(valid['dispatch_delay_days'] == 0).sum()} ({(valid['dispatch_delay_days'] == 0).mean() * 100:.2f}%)")
    print(f"Delayed (>0 days): {(valid['dispatch_delay_days'] > 0).sum()} ({(valid['dispatch_delay_days'] > 0).mean() * 100:.2f}%)")
    print(f"Negative (<0)    : {(valid['dispatch_delay_days'] < 0).sum()}")
    print(f"Mean delay (days): {valid['dispatch_delay_days'].mean():.2f}")
    print(f"Median delay     : {valid['dispatch_delay_days'].median():.2f}")
    print(f"Max delay (days) : {int(valid['dispatch_delay_days'].max())}\n")

    print("=== Dispatch Delay by Product ===")
    by_product = (
        valid.groupby("Product")["dispatch_delay_days"]
        .agg(count="count", mean_days="mean", median_days="median", max_days="max")
        .sort_values("mean_days", ascending=False)
    )
    print(by_product.to_string())
    print()

    print("=== Dispatch Delay by Submitted Via ===")
    by_channel = (
        valid.groupby("Submitted via")["dispatch_delay_days"]
        .agg(count="count", mean_days="mean", median_days="median", max_days="max")
        .sort_values("mean_days", ascending=False)
    )
    print(by_channel.to_string())


if __name__ == "__main__":
    main()
