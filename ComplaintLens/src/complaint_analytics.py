from pathlib import Path
import pandas as pd


def load_complaints(data_path: Path) -> pd.DataFrame:
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found at: {data_path}")
    return pd.read_csv(data_path, low_memory=False)


def normalize_timely_flag(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().map({"yes": True, "no": False})


def compute_timeliness_summary(df: pd.DataFrame) -> dict:
    timely = normalize_timely_flag(df["Timely response?"])
    work = df.assign(is_timely=timely).dropna(subset=["is_timely"])

    overall_total = len(work)
    overall_timely = int(work["is_timely"].sum())
    overall_pct = (overall_timely / overall_total * 100) if overall_total else 0.0

    by_product = (
        work.groupby("Product")["is_timely"]
        .agg(total="count", timely="sum")
        .assign(timely_pct=lambda x: (x["timely"] / x["total"]) * 100)
        .sort_values("total", ascending=False)
    )

    by_state = (
        work.assign(State=work["State"].fillna("Unknown").astype(str).str.strip())
        .groupby("State")["is_timely"]
        .agg(total="count", timely="sum")
        .assign(timely_pct=lambda x: (x["timely"] / x["total"]) * 100)
        .sort_values("total", ascending=False)
        .head(15)
    )

    return {
        "total": overall_total,
        "timely": overall_timely,
        "untimely": overall_total - overall_timely,
        "timely_pct": round(overall_pct, 2),
        "by_product": by_product,
        "by_state": by_state,
    }


def compute_dispatch_delay(df: pd.DataFrame) -> dict:
    received = pd.to_datetime(df["Date received"], errors="coerce")
    sent = pd.to_datetime(df["Date sent to company"], errors="coerce")
    delay = (sent - received).dt.days
    work = df.assign(delay_days=delay).dropna(subset=["delay_days"])

    by_product = (
        work.groupby("Product")["delay_days"]
        .agg(count="count", mean_days="mean", median_days="median", max_days="max")
        .sort_values("mean_days", ascending=False)
    )
    by_channel = (
        work.groupby("Submitted via")["delay_days"]
        .agg(count="count", mean_days="mean", median_days="median", max_days="max")
        .sort_values("mean_days", ascending=False)
    )

    return {
        "valid_rows": len(work),
        "same_day": int((work["delay_days"] == 0).sum()),
        "delayed": int((work["delay_days"] > 0).sum()),
        "mean_days": round(float(work["delay_days"].mean()), 2),
        "max_days": int(work["delay_days"].max()),
        "by_product": by_product,
        "by_channel": by_channel,
    }


def compute_narrative_channel(df: pd.DataFrame) -> dict:
    has_narrative = (
        df["Consumer complaint narrative"].notna()
        & df["Consumer complaint narrative"].astype(str).str.strip().ne("")
    )
    work = df.assign(
        has_narrative=has_narrative,
        channel=df["Submitted via"].fillna("Missing").astype(str).str.strip(),
    )

    summary = (
        work.groupby("channel")["has_narrative"]
        .agg(total="count", with_narrative="sum")
        .assign(
            without_narrative=lambda x: x["total"] - x["with_narrative"],
            narrative_pct=lambda x: (x["with_narrative"] / x["total"]) * 100,
        )
        .sort_values("total", ascending=False)
    )

    return {
        "with_narrative": int(has_narrative.sum()),
        "without_narrative": int((~has_narrative).sum()),
        "summary": summary,
    }


def main() -> None:
    data_path = Path(__file__).resolve().parents[1] / "data" / "consumer_complaints.csv"
    df = load_complaints(data_path)
    print(f"Total rows analysed: {len(df)}\n")

    timely = compute_timeliness_summary(df)
    print("=== 1. Timeliness Summary ===")
    print(f"Timely: {timely['timely']} ({timely['timely_pct']}%) | Untimely: {timely['untimely']}\n")
    print(timely["by_product"].head(10).to_string())
    print("\nTop 10 States by Volume:")
    print(timely["by_state"].head(10).to_string())

    delay = compute_dispatch_delay(df)
    print("\n=== 2. Dispatch Delay Summary ===")
    print(f"Same-day: {delay['same_day']} | Delayed: {delay['delayed']} | Mean: {delay['mean_days']}d | Max: {delay['max_days']}d")
    print(delay["by_channel"].to_string())

    narrative = compute_narrative_channel(df)
    print("\n=== 3. Narrative & Channel Summary ===")
    print(f"With narrative: {narrative['with_narrative']} | Without narrative: {narrative['without_narrative']}")
    print(narrative["summary"].to_string())


if __name__ == "__main__":
    main()
