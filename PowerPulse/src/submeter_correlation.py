from pathlib import Path
import pandas as pd


RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "household_power_consumption.txt"
MISSING_MARKERS = ["?", "None", "null", ""]
SUBMETER_COLS = ["Sub_metering_1", "Sub_metering_2", "Sub_metering_3"]
SUBMETER_LABELS = {
    "Sub_metering_1": "Kitchen",
    "Sub_metering_2": "Laundry",
    "Sub_metering_3": "Water Heater/AC",
}


def load_submeter_data(file_path=RAW_FILE):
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

    cols = ["Global_active_power"] + SUBMETER_COLS
    for col in cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=cols).copy()
    return df


def compute_correlation_matrix(df):
    cols = ["Global_active_power"] + SUBMETER_COLS
    if df.empty:
        return pd.DataFrame(columns=cols, dtype=float)

    return df[cols].corr(method="pearson").round(4)


def analyze_simultaneous_usage(df):
    if df.empty:
        return pd.DataFrame(
            columns=["active_submeters", "minutes", "share_pct", "avg_active_kw", "peak_active_kw"]
        )

    work = df.copy()
    work["active_submeters"] = (work[SUBMETER_COLS] > 0).sum(axis=1)
    total_rows = len(work)

    summary = (
        work.groupby("active_submeters", as_index=False)
        .agg(
            minutes=("Global_active_power", "count"),
            avg_active_kw=("Global_active_power", "mean"),
            peak_active_kw=("Global_active_power", "max"),
        )
        .sort_values("active_submeters")
        .reset_index(drop=True)
    )
    summary["share_pct"] = ((summary["minutes"] / total_rows) * 100.0).round(2)
    summary["avg_active_kw"] = summary["avg_active_kw"].round(3)
    summary["peak_active_kw"] = summary["peak_active_kw"].round(3)
    return summary[["active_submeters", "minutes", "share_pct", "avg_active_kw", "peak_active_kw"]]


def find_cooccurring_pairs(df):
    if df.empty:
        return pd.DataFrame(columns=["pair", "minutes", "avg_active_kw", "peak_active_kw"])

    pairs = [
        ("Sub_metering_1", "Sub_metering_2"),
        ("Sub_metering_1", "Sub_metering_3"),
        ("Sub_metering_2", "Sub_metering_3"),
    ]

    rows = []
    for col_a, col_b in pairs:
        mask = (df[col_a] > 0) & (df[col_b] > 0)
        subset = df.loc[mask, "Global_active_power"]
        pair_name = f"{SUBMETER_LABELS[col_a]} + {SUBMETER_LABELS[col_b]}"
        if subset.empty:
            rows.append({
                "pair": pair_name,
                "minutes": 0,
                "avg_active_kw": 0.0,
                "peak_active_kw": 0.0,
            })
        else:
            rows.append({
                "pair": pair_name,
                "minutes": int(len(subset)),
                "avg_active_kw": round(float(subset.mean()), 3),
                "peak_active_kw": round(float(subset.max()), 3),
            })

    return pd.DataFrame(rows).sort_values("minutes", ascending=False).reset_index(drop=True)


def main():
    df = load_submeter_data()
    corr = compute_correlation_matrix(df)
    simultaneous = analyze_simultaneous_usage(df)
    pairs = find_cooccurring_pairs(df)

    print("PowerPulse - Sub-Metering Correlation & Co-occurrence Analysis")
    print("-" * 62)
    print(f"Valid rows analyzed: {len(df)}\n")

    print("Pearson Correlation Matrix:")
    print(corr.to_string())

    print("\nSimultaneous Active Sub-Meters vs Power Draw:")
    print(simultaneous.to_string(index=False))

    print("\nCo-occurring Appliance Pairs:")
    print(pairs.to_string(index=False))


if __name__ == "__main__":
    main()
