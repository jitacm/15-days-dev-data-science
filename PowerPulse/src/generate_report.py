from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT_DIR / "data" / "raw" / "household_power_consumption.txt"
REPORTS_DIR = ROOT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
SUMMARY_FILE = REPORTS_DIR / "powerpulse_summary.md"
MISSING_MARKERS = ["?", "None", "null", ""]


def load_data(file_path=RAW_FILE):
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
        "Voltage",
        "Global_intensity",
        "Sub_metering_1",
        "Sub_metering_2",
        "Sub_metering_3",
    ]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["date"] = df["timestamp"].dt.date
    df["hour"] = df["timestamp"].dt.hour
    df["day_type"] = (df["timestamp"].dt.day_of_week >= 5).map({True: "weekend", False: "weekday"})
    df["total_kwh"] = df["Global_active_power"] / 60.0
    df["sub_total_kwh"] = (
        df["Sub_metering_1"] + df["Sub_metering_2"] + df["Sub_metering_3"]
    ) / 1000.0
    df["unmetered_kwh"] = (df["total_kwh"] - df["sub_total_kwh"]).clip(lower=0)
    return df


def save_unmetered_chart(df, out_path):
    valid = df.dropna(subset=["total_kwh", "sub_total_kwh", "unmetered_kwh"])
    daily = valid.groupby("date", as_index=False)[["sub_total_kwh", "unmetered_kwh"]].sum()

    plt.figure(figsize=(10, 4))
    plt.plot(daily["date"], daily["sub_total_kwh"], label="Sub-metered (kWh)", color="#059669")
    plt.plot(daily["date"], daily["unmetered_kwh"], label="Unmetered (kWh)", color="#84CC16")
    plt.title("Daily Sub-metered vs Unmetered Energy")
    plt.xlabel("Date")
    plt.ylabel("Energy (kWh)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def save_voltage_chart(df, out_path):
    voltage = df["Voltage"].dropna()

    plt.figure(figsize=(8, 4))
    plt.hist(voltage, bins=30, color="#059669", edgecolor="white")
    plt.axvline(230.0, color="red", linestyle="--", linewidth=1, label="230 V")
    plt.axvline(245.0, color="orange", linestyle="--", linewidth=1, label="245 V")
    plt.title("Voltage Distribution")
    plt.xlabel("Voltage (V)")
    plt.ylabel("Minutes")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def save_hourly_load_chart(df, out_path):
    valid = df.dropna(subset=["Global_active_power"])
    hourly = valid.groupby(["hour", "day_type"])["Global_active_power"].mean().unstack()

    plt.figure(figsize=(9, 4))
    if "weekday" in hourly.columns:
        plt.plot(hourly.index, hourly["weekday"], marker="o", label="Weekday", color="#082F2A")
    if "weekend" in hourly.columns:
        plt.plot(hourly.index, hourly["weekend"], marker="o", label="Weekend", color="#059669")
    plt.title("Average Hourly Active Power: Weekday vs Weekend")
    plt.xlabel("Hour of Day")
    plt.ylabel("Mean Power (kW)")
    plt.xticks(range(0, 24, 2))
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def write_summary_markdown(df, out_path):
    valid_energy = df.dropna(subset=["total_kwh", "sub_total_kwh", "unmetered_kwh"])
    total_kwh = valid_energy["total_kwh"].sum()
    sub_kwh = valid_energy["sub_total_kwh"].sum()
    unmetered_kwh = valid_energy["unmetered_kwh"].sum()
    unmetered_pct = (unmetered_kwh / total_kwh) * 100.0 if total_kwh > 0 else 0.0

    voltage = df["Voltage"].dropna()
    valid_power = df.dropna(subset=["Global_active_power"])
    by_day_type = valid_power.groupby("day_type")["Global_active_power"].mean()
    weekday_kw = by_day_type.get("weekday", 0.0)
    weekend_kw = by_day_type.get("weekend", 0.0)

    lines = [
        "# PowerPulse Summary Report",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Days covered | {df['date'].nunique()} |",
        f"| Valid energy rows | {len(valid_energy)} |",
        f"| Total energy (kWh) | {total_kwh:.2f} |",
        f"| Sub-metered (kWh) | {sub_kwh:.2f} |",
        f"| Unmetered (kWh) | {unmetered_kwh:.2f} ({unmetered_pct:.2f}%) |",
        f"| Voltage min / mean / max (V) | {voltage.min():.2f} / {voltage.mean():.2f} / {voltage.max():.2f} |",
        f"| Weekday mean power (kW) | {weekday_kw:.2f} |",
        f"| Weekend mean power (kW) | {weekend_kw:.2f} |",
        "",
        "## Generated Charts",
        "",
        "- `figures/unmetered_daily_energy.png`",
        "- `figures/voltage_distribution.png`",
        "- `figures/weekday_weekend_hourly.png`",
        "",
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")


def generate_report(file_path=RAW_FILE, figures_dir=FIGURES_DIR, summary_file=SUMMARY_FILE):
    figures_dir = Path(figures_dir)
    summary_file = Path(summary_file)
    figures_dir.mkdir(parents=True, exist_ok=True)
    summary_file.parent.mkdir(parents=True, exist_ok=True)

    df = load_data(file_path)
    save_unmetered_chart(df, figures_dir / "unmetered_daily_energy.png")
    save_voltage_chart(df, figures_dir / "voltage_distribution.png")
    save_hourly_load_chart(df, figures_dir / "weekday_weekend_hourly.png")
    write_summary_markdown(df, summary_file)

    return df


def main():
    df = generate_report()
    print("PowerPulse - Report Generated")
    print("-" * 35)
    print(f"Rows processed : {len(df)}")
    print(f"Figures saved  : {FIGURES_DIR}")
    print(f"Summary saved  : {SUMMARY_FILE}")


if __name__ == "__main__":
    main()
