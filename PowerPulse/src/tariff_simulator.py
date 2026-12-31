import argparse
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = ROOT_DIR / "data" / "raw" / "household_power_consumption.txt"
DEFAULT_CHART = ROOT_DIR / "reports" / "figures" / "tou_savings.png"
MISSING_MARKERS = ["?", "None", "null", ""]


def load_hourly_energy(file_path=RAW_FILE):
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

    df["kwh"] = df["Global_active_power"] / 60.0
    df["hour"] = df["timestamp"].dt.hour
    return df


def classify_tou_window(hour):
    if 0 <= hour < 6 or hour >= 22:
        return "off_peak"
    if 18 <= hour < 22:
        return "peak"
    return "standard"


def validate_inputs(off_peak_rate, standard_rate, peak_rate, shift_percentages):
    for name, rate in [
        ("off_peak_rate", off_peak_rate),
        ("standard_rate", standard_rate),
        ("peak_rate", peak_rate),
    ]:
        if rate <= 0:
            raise ValueError(f"{name} must be positive, got {rate}")

    for pct in shift_percentages:
        if pct < 0 or pct > 100:
            raise ValueError(f"Shift percentage must be between 0 and 100, got {pct}")


def simulate_tou_bill(df, off_peak_rate=4.5, standard_rate=7.0, peak_rate=10.5, shift_pct=0.0):
    validate_inputs(off_peak_rate, standard_rate, peak_rate, [shift_pct])

    if df.empty:
        return {
            "off_peak_kwh": 0.0,
            "standard_kwh": 0.0,
            "peak_kwh": 0.0,
            "shifted_kwh": 0.0,
            "baseline_bill": 0.0,
            "simulated_bill": 0.0,
            "savings": 0.0,
            "savings_pct": 0.0,
        }

    work = df.copy()
    work["window"] = work["hour"].apply(classify_tou_window)
    totals = work.groupby("window")["kwh"].sum().to_dict()

    off_peak_kwh = float(totals.get("off_peak", 0.0))
    standard_kwh = float(totals.get("standard", 0.0))
    peak_kwh = float(totals.get("peak", 0.0))

    baseline_bill = (
        off_peak_kwh * off_peak_rate
        + standard_kwh * standard_rate
        + peak_kwh * peak_rate
    )

    shifted_kwh = peak_kwh * (shift_pct / 100.0)
    new_peak_kwh = peak_kwh - shifted_kwh
    new_off_peak_kwh = off_peak_kwh + shifted_kwh

    simulated_bill = (
        new_off_peak_kwh * off_peak_rate
        + standard_kwh * standard_rate
        + new_peak_kwh * peak_rate
    )

    savings = baseline_bill - simulated_bill
    savings_pct = (savings / baseline_bill) * 100.0 if baseline_bill > 0 else 0.0

    return {
        "off_peak_kwh": off_peak_kwh,
        "standard_kwh": standard_kwh,
        "peak_kwh": peak_kwh,
        "shifted_kwh": shifted_kwh,
        "baseline_bill": baseline_bill,
        "simulated_bill": simulated_bill,
        "savings": savings,
        "savings_pct": savings_pct,
    }


def run_scenarios(df, off_peak_rate, standard_rate, peak_rate, shift_percentages):
    validate_inputs(off_peak_rate, standard_rate, peak_rate, shift_percentages)
    rows = []
    for pct in shift_percentages:
        res = simulate_tou_bill(df, off_peak_rate, standard_rate, peak_rate, shift_pct=pct)
        rows.append({
            "shift_pct": pct,
            "shifted_kwh": round(res["shifted_kwh"], 2),
            "baseline_bill": round(res["baseline_bill"], 2),
            "simulated_bill": round(res["simulated_bill"], 2),
            "savings": round(res["savings"], 2),
            "savings_pct": round(res["savings_pct"], 2),
        })
    return pd.DataFrame(rows)


def save_savings_chart(scenario_df, output_path=DEFAULT_CHART):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    labels = [f"{int(p)}% shift" for p in scenario_df["shift_pct"]]
    bills = scenario_df["simulated_bill"].tolist()
    savings = scenario_df["savings"].tolist()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(labels, bills, color=["#64748b", "#3b82f6", "#2563eb", "#1d4ed8"][: len(labels)])
    ax.set_title("PowerPulse: Simulated ToU Electricity Bill by Peak Load Shift")
    ax.set_ylabel("Estimated Bill (INR)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, bill, sav in zip(bars, bills, savings):
        note = f"₹{bill:,.0f}\n(-₹{sav:,.0f})" if sav > 0 else f"₹{bill:,.0f}\n(base)"
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            note,
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    plt.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def parse_args():
    parser = argparse.ArgumentParser(description="PowerPulse Time-of-Use (ToU) Tariff Simulator")
    parser.add_argument("--off-peak-rate", type=float, default=4.5, help="Off-peak tariff in INR/kWh")
    parser.add_argument("--standard-rate", type=float, default=7.0, help="Standard tariff in INR/kWh")
    parser.add_argument("--peak-rate", type=float, default=10.5, help="Peak tariff in INR/kWh")
    parser.add_argument(
        "--shift-pct",
        type=float,
        nargs="+",
        default=[0, 10, 20, 30],
        help="Peak load shift percentages to simulate",
    )
    parser.add_argument("--chart-path", type=str, default=str(DEFAULT_CHART), help="Output PNG path")
    return parser.parse_args()


def main():
    args = parse_args()
    df = load_hourly_energy()
    scenario_df = run_scenarios(
        df,
        off_peak_rate=args.off_peak_rate,
        standard_rate=args.standard_rate,
        peak_rate=args.peak_rate,
        shift_percentages=args.shift_pct,
    )
    chart_path = save_savings_chart(scenario_df, args.chart_path)

    print("PowerPulse - Time-of-Use (ToU) Tariff Simulation")
    print("-" * 50)
    print(f"Rates (INR/kWh): Off-Peak={args.off_peak_rate}, Standard={args.standard_rate}, Peak={args.peak_rate}\n")
    print(scenario_df.to_string(index=False))
    print(f"\nChart saved: {chart_path}")


if __name__ == "__main__":
    main()
