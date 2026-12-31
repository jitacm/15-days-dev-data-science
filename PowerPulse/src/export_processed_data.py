from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT_DIR / "data" / "raw" / "household_power_consumption.txt"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
MISSING_MARKERS = ["?", "None", "null", ""]
REQUIRED_COLUMNS = [
    "Date",
    "Time",
    "Global_active_power",
    "Global_reactive_power",
    "Voltage",
    "Global_intensity",
    "Sub_metering_1",
    "Sub_metering_2",
    "Sub_metering_3",
]


def load_and_clean_raw(file_path=RAW_FILE):
    df = pd.read_csv(
        file_path,
        sep=";",
        na_values=MISSING_MARKERS,
        low_memory=False,
    )
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")

    df["timestamp"] = pd.to_datetime(
        df["Date"].astype(str) + " " + df["Time"].astype(str),
        format="%d/%m/%Y %H:%M:%S",
        errors="coerce",
    )
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
    df = df.drop_duplicates(subset=["timestamp"], keep="first").copy()

    numeric_cols = REQUIRED_COLUMNS[2:]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["total_kwh"] = df["Global_active_power"] / 60.0
    df["sub_metering_1_kwh"] = df["Sub_metering_1"] / 1000.0
    df["sub_metering_2_kwh"] = df["Sub_metering_2"] / 1000.0
    df["sub_metering_3_kwh"] = df["Sub_metering_3"] / 1000.0
    df["sub_total_kwh"] = (
        df["sub_metering_1_kwh"] + df["sub_metering_2_kwh"] + df["sub_metering_3_kwh"]
    )
    df["unmetered_kwh"] = (df["total_kwh"] - df["sub_total_kwh"]).clip(lower=0)
    return df


def build_hourly_summary(df):
    if df.empty:
        return pd.DataFrame()
    hourly = df.copy()
    hourly["hour_start"] = hourly["timestamp"].dt.floor("h")
    summary = (
        hourly.groupby("hour_start", as_index=False)
        .agg(
            valid_minutes=("Global_active_power", "count"),
            mean_active_kw=("Global_active_power", "mean"),
            peak_active_kw=("Global_active_power", "max"),
            mean_voltage=("Voltage", "mean"),
            total_kwh=("total_kwh", "sum"),
            sub_total_kwh=("sub_total_kwh", "sum"),
            unmetered_kwh=("unmetered_kwh", "sum"),
        )
        .sort_values("hour_start")
        .reset_index(drop=True)
    )
    return summary


def build_daily_summary(df):
    if df.empty:
        return pd.DataFrame()
    daily = df.copy()
    daily["date"] = daily["timestamp"].dt.date
    summary = (
        daily.groupby("date", as_index=False)
        .agg(
            valid_minutes=("Global_active_power", "count"),
            mean_active_kw=("Global_active_power", "mean"),
            peak_active_kw=("Global_active_power", "max"),
            mean_voltage=("Voltage", "mean"),
            total_kwh=("total_kwh", "sum"),
            sub_total_kwh=("sub_total_kwh", "sum"),
            unmetered_kwh=("unmetered_kwh", "sum"),
        )
        .sort_values("date")
        .reset_index(drop=True)
    )
    return summary


def export_processed_csvs(file_path=RAW_FILE, out_dir=PROCESSED_DIR):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_and_clean_raw(file_path)
    hourly_df = build_hourly_summary(df)
    daily_df = build_daily_summary(df)

    hourly_path = out_dir / "hourly_power.csv"
    daily_path = out_dir / "daily_power.csv"
    hourly_df.to_csv(hourly_path, index=False)
    daily_df.to_csv(daily_path, index=False)

    return hourly_df, daily_df, hourly_path, daily_path


def main():
    hourly_df, daily_df, hourly_path, daily_path = export_processed_csvs()
    print("PowerPulse - Processed CSV Export Complete")
    print("-" * 44)
    print(f"Hourly rows exported : {len(hourly_df)} -> {hourly_path}")
    print(f"Daily rows exported  : {len(daily_df)} -> {daily_path}")


if __name__ == "__main__":
    main()
