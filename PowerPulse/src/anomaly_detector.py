from pathlib import Path
import pandas as pd


RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "household_power_consumption.txt"
MISSING_MARKERS = ["?", "None", "null", ""]


def load_active_power(file_path=RAW_FILE):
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
    df = df.dropna(subset=["Global_active_power"]).copy()
    df["hour"] = df["timestamp"].dt.hour
    return df


def flag_anomalies(df, iqr_multiplier=1.5, z_threshold=3.0):
    if iqr_multiplier <= 0:
        raise ValueError(f"iqr_multiplier must be positive, got {iqr_multiplier}")
    if z_threshold <= 0:
        raise ValueError(f"z_threshold must be positive, got {z_threshold}")

    if df.empty:
        out = df.copy()
        out["z_score"] = pd.Series(dtype=float)
        out["iqr_flag"] = pd.Series(dtype=bool)
        out["z_flag"] = pd.Series(dtype=bool)
        out["is_anomaly"] = pd.Series(dtype=bool)
        out["anomaly_type"] = pd.Series(dtype=str)
        return out

    work = df.copy()
    values = work["Global_active_power"]

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    lower_iqr = q1 - iqr_multiplier * iqr
    upper_iqr = q3 + iqr_multiplier * iqr

    mean_val = values.mean()
    std_val = values.std(ddof=0)
    if std_val == 0:
        work["z_score"] = 0.0
    else:
        work["z_score"] = (values - mean_val) / std_val

    work["iqr_flag"] = (values < lower_iqr) | (values > upper_iqr)
    work["z_flag"] = work["z_score"].abs() > z_threshold
    work["is_anomaly"] = work["iqr_flag"] | work["z_flag"]

    def label_row(row):
        if not row["is_anomaly"]:
            return "normal"
        return "spike" if row["Global_active_power"] >= mean_val else "drop"

    work["anomaly_type"] = work.apply(label_row, axis=1)
    return work


def summarize_anomalies(flagged_df):
    if flagged_df.empty:
        return {
            "total_rows": 0,
            "anomaly_count": 0,
            "spike_count": 0,
            "drop_count": 0,
            "anomaly_pct": 0.0,
            "hourly_counts": pd.DataFrame(columns=["hour", "count"]),
            "top_spikes": pd.DataFrame(columns=["timestamp", "Global_active_power", "z_score"]),
        }

    anomalies = flagged_df[flagged_df["is_anomaly"]].copy()
    total_rows = len(flagged_df)
    anomaly_count = len(anomalies)
    spike_count = int((anomalies["anomaly_type"] == "spike").sum())
    drop_count = int((anomalies["anomaly_type"] == "drop").sum())
    anomaly_pct = round((anomaly_count / total_rows) * 100.0, 2)

    hourly_counts = (
        anomalies.groupby("hour", as_index=False)
        .size()
        .rename(columns={"size": "count"})
        .sort_values("count", ascending=False)
        .reset_index(drop=True)
    )

    top_spikes = (
        anomalies.sort_values("Global_active_power", ascending=False)
        .head(10)[["timestamp", "Global_active_power", "z_score"]]
        .copy()
    )
    top_spikes["z_score"] = top_spikes["z_score"].round(2)

    return {
        "total_rows": total_rows,
        "anomaly_count": anomaly_count,
        "spike_count": spike_count,
        "drop_count": drop_count,
        "anomaly_pct": anomaly_pct,
        "hourly_counts": hourly_counts,
        "top_spikes": top_spikes,
    }


def main():
    df = load_active_power()
    flagged = flag_anomalies(df)
    summary = summarize_anomalies(flagged)

    print("PowerPulse - Active Power Spike & Anomaly Check")
    print("-" * 48)
    print(f"Total rows: {summary['total_rows']}")
    print(
        f"Anomalies: {summary['anomaly_count']} ({summary['anomaly_pct']}%) | "
        f"Spikes: {summary['spike_count']} | Drops: {summary['drop_count']}\n"
    )

    print("Top 5 Hours with Most Anomalies:")
    print(summary["hourly_counts"].head(5).to_string(index=False))

    print("\nTop 10 Highest Spike Timestamps:")
    print(summary["top_spikes"].to_string(index=False))


if __name__ == "__main__":
    main()
