from pathlib import Path
import pandas as pd


RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "household_power_consumption.txt"
MISSING_MARKERS = ["?", "None", "null", ""]
LOW_VOLTAGE_LIMIT = 230.0
HIGH_VOLTAGE_LIMIT = 245.0


def load_voltage_data(file_path=RAW_FILE):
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

    for col in ["Global_active_power", "Voltage", "Global_intensity"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def analyze_voltage_and_current(df, low_v=LOW_VOLTAGE_LIMIT, high_v=HIGH_VOLTAGE_LIMIT):
    data = df.copy()
    data["apparent_power_va"] = data["Voltage"] * data["Global_intensity"]
    data["apparent_power_kw"] = data["apparent_power_va"] / 1000.0
    data["is_low_voltage"] = data["Voltage"] < low_v
    data["is_high_voltage"] = data["Voltage"] > high_v
    data["date"] = data["timestamp"].dt.date
    return data


def daily_voltage_summary(df):
    valid = df.dropna(subset=["Voltage", "Global_intensity", "Global_active_power"])
    daily = (
        valid.groupby("date", as_index=False)
        .agg(
            valid_minutes=("timestamp", "count"),
            min_voltage=("Voltage", "min"),
            mean_voltage=("Voltage", "mean"),
            max_voltage=("Voltage", "max"),
            low_voltage_mins=("is_low_voltage", "sum"),
            high_voltage_mins=("is_high_voltage", "sum"),
            max_current_a=("Global_intensity", "max"),
        )
    )
    daily["voltage_spread"] = daily["max_voltage"] - daily["min_voltage"]
    daily["is_unstable_day"] = (daily["low_voltage_mins"] > 0) | (daily["high_voltage_mins"] > 0)
    return daily


def compute_vi_power_correlation(df):
    valid = df.dropna(subset=["apparent_power_kw", "Global_active_power"])
    if len(valid) < 2:
        return None
    return valid["apparent_power_kw"].corr(valid["Global_active_power"])


def main():
    raw_df = load_voltage_data()
    data_df = analyze_voltage_and_current(raw_df)
    daily_df = daily_voltage_summary(data_df)
    corr = compute_vi_power_correlation(data_df)

    valid_v = data_df["Voltage"].dropna()
    low_count = int((valid_v < LOW_VOLTAGE_LIMIT).sum())
    high_count = int((valid_v > HIGH_VOLTAGE_LIMIT).sum())

    print("PowerPulse - Voltage Stability & Current Load Audit")
    print("-" * 52)
    print(f"Days analyzed           : {len(daily_df)}")
    print(f"Valid voltage minutes   : {len(valid_v)}")
    print(f"Voltage min/mean/max (V): {valid_v.min():.2f} / {valid_v.mean():.2f} / {valid_v.max():.2f}")
    print(f"Low voltage (<230 V)    : {low_count} mins")
    print(f"High voltage (>245 V)   : {high_count} mins")
    print(f"Unstable days           : {int(daily_df['is_unstable_day'].sum())}")
    print(f"V*I vs Active Power r   : {corr:.4f}" if corr is not None else "V*I vs Active Power r   : N/A")

    print("\nTop 5 days by voltage spread (max - min):")
    top5 = daily_df.sort_values("voltage_spread", ascending=False).head(5)
    print(
        top5[["date", "min_voltage", "max_voltage", "voltage_spread", "low_voltage_mins", "high_voltage_mins"]]
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
Voltage stability and current load audit
