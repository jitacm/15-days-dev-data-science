from pathlib import Path
import pandas as pd


RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "household_power_consumption.txt"
MISSING_MARKERS = ["?", "None", "null", ""]


def load_power_series(file_path=RAW_FILE):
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
    df["kwh"] = df["Global_active_power"] / 60.0
    df["date"] = df["timestamp"].dt.date
    return df


def estimate_baseload(df, percentile=0.10):
    valid = df.dropna(subset=["Global_active_power", "kwh"])
    if valid.empty:
        return {
            "baseload_kw": 0.0,
            "total_kwh": 0.0,
            "baseload_kwh": 0.0,
            "variable_kwh": 0.0,
            "baseload_pct": 0.0,
        }

    baseload_kw = float(valid["Global_active_power"].quantile(percentile))
    total_kwh = float(valid["kwh"].sum())

    # Energy at or below the baseload threshold counts as baseload energy
    baseload_kwh = float(valid["Global_active_power"].clip(upper=baseload_kw).sum() / 60.0)
    variable_kwh = max(total_kwh - baseload_kwh, 0.0)
    baseload_pct = (baseload_kwh / total_kwh) * 100.0 if total_kwh > 0 else 0.0

    return {
        "baseload_kw": baseload_kw,
        "total_kwh": total_kwh,
        "baseload_kwh": baseload_kwh,
        "variable_kwh": variable_kwh,
        "baseload_pct": baseload_pct,
    }


def daily_rolling_energy(df, window=7):
    valid = df.dropna(subset=["kwh"])
    daily = (
        valid.groupby("date", as_index=False)
        .agg(
            valid_minutes=("timestamp", "count"),
            daily_kwh=("kwh", "sum"),
        )
        .sort_values("date")
        .reset_index(drop=True)
    )
    daily["rolling_7d_kwh"] = daily["daily_kwh"].rolling(window=window, min_periods=1).mean()
    return daily


def main():
    df = load_power_series()
    stats = estimate_baseload(df, percentile=0.10)
    daily_df = daily_rolling_energy(df, window=7)

    print("PowerPulse - Baseload & Rolling Average Summary")
    print("-" * 48)
    print(f"Baseload power (p10 kW) : {stats['baseload_kw']:.3f} kW")
    print(f"Total energy (kWh)      : {stats['total_kwh']:.2f}")
    print(f"Baseload energy (kWh)   : {stats['baseload_kwh']:.2f} ({stats['baseload_pct']:.2f}%)")
    print(f"Variable energy (kWh)   : {stats['variable_kwh']:.2f}")

    print("\nLast 5 days with 7-day rolling average:")
    print(daily_df.tail(5).to_string(index=False))


if __name__ == "__main__":
    main()
