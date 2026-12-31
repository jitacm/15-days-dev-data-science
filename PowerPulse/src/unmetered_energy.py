from pathlib import Path
import pandas as pd


RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "household_power_consumption.txt"
MISSING_MARKERS = ["?", "None", "null", ""]


def load_power_data(file_path=RAW_FILE):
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

    num_cols = [
        "Global_active_power",
        "Sub_metering_1",
        "Sub_metering_2",
        "Sub_metering_3",
    ]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def calculate_unmetered_energy(df):
    data = df.copy()

    # Global active power is in kW per minute, convert to kWh
    data["total_kwh"] = data["Global_active_power"] / 60.0

    # Sub-meters are already in Wh per minute, divide by 1000 for kWh
    data["sub_total_kwh"] = (
        data["Sub_metering_1"] + data["Sub_metering_2"] + data["Sub_metering_3"]
    ) / 1000.0

    # Remaining household energy
    data["unmetered_kwh"] = (data["total_kwh"] - data["sub_total_kwh"]).clip(lower=0)
    data["date"] = data["timestamp"].dt.date

    return data


def daily_unmetered_summary(df):
    valid = df.dropna(subset=["total_kwh", "sub_total_kwh", "unmetered_kwh"])
    daily = (
        valid.groupby("date", as_index=False)
        .agg(
            valid_minutes=("timestamp", "count"),
            total_kwh=("total_kwh", "sum"),
            sub_total_kwh=("sub_total_kwh", "sum"),
            unmetered_kwh=("unmetered_kwh", "sum"),
        )
    )
    daily["unmetered_pct"] = (daily["unmetered_kwh"] / daily["total_kwh"]) * 100.0
    daily["is_partial_day"] = daily["valid_minutes"] < 1440
    return daily


def main():
    raw_df = load_power_data()
    energy_df = calculate_unmetered_energy(raw_df)
    daily_df = daily_unmetered_summary(energy_df)

    total_kwh = daily_df["total_kwh"].sum()
    sub_kwh = daily_df["sub_total_kwh"].sum()
    other_kwh = daily_df["unmetered_kwh"].sum()
    other_pct = (other_kwh / total_kwh) * 100.0 if total_kwh > 0 else 0.0

    print("PowerPulse - Unmetered Energy Summary")
    print("-" * 40)
    print(f"Days analyzed      : {len(daily_df)}")
    print(f"Partial days       : {int(daily_df['is_partial_day'].sum())}")
    print(f"Total energy (kWh) : {total_kwh:.2f}")
    print(f"Sub-metered (kWh)  : {sub_kwh:.2f}")
    print(f"Unmetered (kWh)    : {other_kwh:.2f}")
    print(f"Unmetered share    : {other_pct:.2f}%")
    print("\nTop 5 days by unmetered energy:")
    top5 = daily_df.sort_values("unmetered_kwh", ascending=False).head(5)
    print(top5[["date", "valid_minutes", "total_kwh", "unmetered_kwh", "unmetered_pct"]].to_string(index=False))


if __name__ == "__main__":
    main()
