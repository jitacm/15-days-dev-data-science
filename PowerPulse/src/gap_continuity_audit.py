from pathlib import Path
import pandas as pd


RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "household_power_consumption.txt"
MISSING_MARKERS = ["?", "None", "null", ""]


def load_power_flags(file_path=RAW_FILE):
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
    df["is_missing"] = df["Global_active_power"].isna()
    df["date"] = df["timestamp"].dt.date
    return df


def find_missing_gaps(df):
    if df.empty or not df["is_missing"].any():
        return pd.DataFrame(columns=["start_time", "end_time", "gap_minutes", "bucket"])

    ordered = df.sort_values("timestamp").reset_index(drop=True)
    streak_id = (ordered["is_missing"] != ordered["is_missing"].shift()).cumsum()
    missing_rows = ordered[ordered["is_missing"]].copy()
    missing_rows["streak_id"] = streak_id[ordered["is_missing"]]

    gaps = (
        missing_rows.groupby("streak_id", as_index=False)
        .agg(
            start_time=("timestamp", "min"),
            end_time=("timestamp", "max"),
            gap_minutes=("timestamp", "count"),
        )
        .drop(columns=["streak_id"])
    )

    def bucket_label(mins):
        if mins <= 5:
            return "short (1-5m)"
        if mins <= 60:
            return "medium (6-60m)"
        return "long (>60m)"

    gaps["bucket"] = gaps["gap_minutes"].apply(bucket_label)
    return gaps.sort_values("gap_minutes", ascending=False).reset_index(drop=True)


def incomplete_days_summary(df, top_n=5):
    if df.empty:
        return pd.DataFrame(columns=["date", "total_rows", "missing_minutes", "missing_pct"])

    daily = (
        df.groupby("date", as_index=False)
        .agg(
            total_rows=("timestamp", "count"),
            missing_minutes=("is_missing", "sum"),
        )
    )
    daily["missing_minutes"] = daily["missing_minutes"].astype(int)
    daily["missing_pct"] = (daily["missing_minutes"] / daily["total_rows"]) * 100.0
    return daily.sort_values("missing_minutes", ascending=False).head(top_n).reset_index(drop=True)


def main():
    df = load_power_flags()
    gaps = find_missing_gaps(df)
    top_days = incomplete_days_summary(df, top_n=5)

    print("PowerPulse - Missing-Minute Gap & Continuity Audit")
    print("-" * 50)
    print(f"Total rows scanned     : {len(df)}")
    print(f"Total missing minutes  : {int(df['is_missing'].sum())}")
    print(f"Consecutive gap count  : {len(gaps)}")
    if not gaps.empty:
        print(f"Longest gap (minutes)  : {int(gaps['gap_minutes'].max())}")
        print("\nGap duration buckets:")
        print(gaps["bucket"].value_counts().to_string())

    print("\nTop 5 most incomplete days:")
    print(top_days.to_string(index=False))


if __name__ == "__main__":
    main()
