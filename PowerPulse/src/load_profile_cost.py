from pathlib import Path
import pandas as pd


RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "household_power_consumption.txt"
MISSING_MARKERS = ["?", "None", "null", ""]

# Default sample slab rates (currency units per kWh)
DEFAULT_SLABS = [
    (100.0, 4.0),   # first 100 kWh
    (200.0, 6.0),   # next 200 kWh (101 - 300)
    (float("inf"), 8.5),  # above 300 kWh
]


def load_consumption_data(file_path=RAW_FILE):
    df = pd.read_csv(
        file_path,
        sep=";",
        na_values=MISSING_MARKERS,
        low_memory=False,
    )
    df["timestamp"] = pd.to_datetime(
        df["Date"].astype(str) + " " + df["Time"].astype(str),
        format="%d/%m/%Y %H:%M:%S",
        errors="coerce",
    )
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
    df = df.drop_duplicates(subset=["timestamp"], keep="first").copy()
    df["Global_active_power"] = pd.to_numeric(df["Global_active_power"], errors="coerce")
    return df


def get_time_of_day(hour):
    if 6 <= hour < 12:
        return "morning"
    if 12 <= hour < 17:
        return "afternoon"
    if 17 <= hour < 22:
        return "evening"
    return "night"


def add_time_features(df):
    data = df.copy()
    data["kwh"] = data["Global_active_power"] / 60.0
    data["hour"] = data["timestamp"].dt.hour
    data["is_weekend"] = data["timestamp"].dt.dayofweek >= 5
    data["day_type"] = data["is_weekend"].map({True: "weekend", False: "weekday"})
    data["time_block"] = data["hour"].apply(get_time_of_day)
    return data


def compare_weekday_weekend(df):
    valid = df.dropna(subset=["Global_active_power", "kwh"])
    summary = (
        valid.groupby("day_type", as_index=False)
        .agg(
            valid_minutes=("timestamp", "count"),
            mean_kw=("Global_active_power", "mean"),
            peak_kw=("Global_active_power", "max"),
            total_kwh=("kwh", "sum"),
        )
    )
    return summary


def time_block_summary(df):
    valid = df.dropna(subset=["Global_active_power", "kwh"])
    order = ["morning", "afternoon", "evening", "night"]
    summary = (
        valid.groupby("time_block", as_index=False)
        .agg(
            valid_minutes=("timestamp", "count"),
            mean_kw=("Global_active_power", "mean"),
            total_kwh=("kwh", "sum"),
        )
    )
    summary["time_block"] = pd.Categorical(summary["time_block"], categories=order, ordered=True)
    return summary.sort_values("time_block").reset_index(drop=True)


def estimate_slab_cost(total_kwh, slabs=DEFAULT_SLABS):
    if total_kwh <= 0:
        return 0.0
    remaining = total_kwh
    cost = 0.0
    for limit, rate in slabs:
        units = min(remaining, limit)
        cost += units * rate
        remaining -= units
        if remaining <= 0:
            break
    return cost


def main():
    raw_df = load_consumption_data()
    data_df = add_time_features(raw_df)

    day_summary = compare_weekday_weekend(data_df)
    block_summary = time_block_summary(data_df)

    total_kwh = data_df["kwh"].dropna().sum()
    estimated_cost = estimate_slab_cost(total_kwh)

    print("PowerPulse - Weekday vs Weekend Load Profile & Cost Estimate")
    print("-" * 60)
    print(day_summary.to_string(index=False))

    print("\nTime-of-day usage blocks:")
    print(block_summary.to_string(index=False))

    print(f"\nTotal measured energy (kWh): {total_kwh:.2f}")
    print(f"Estimated slab cost (units): {estimated_cost:.2f}")


if __name__ == "__main__":
    main()
