from pathlib import Path
import pandas as pd


def main() -> None:
    data_path = Path(__file__).resolve().parents[1] / "data" / "consumer_complaints.csv"
    if not data_path.exists():
        print(f"Dataset not found at: {data_path}")
        return

    df = pd.read_csv(data_path, low_memory=False)
    total_rows = len(df)
    print(f"Total rows analysed: {total_rows}\n")

    narrative_col = "Consumer complaint narrative"
    channel_col = "Submitted via"

    has_narrative = df[narrative_col].notna() & df[narrative_col].astype(str).str.strip().ne("")
    df["has_narrative"] = has_narrative

    print("=== Overall Narrative Availability ===")
    present_count = int(has_narrative.sum())
    missing_count = total_rows - present_count
    print(f"With narrative   : {present_count:>6} ({(present_count / total_rows) * 100:.2f}%)")
    print(f"Without narrative: {missing_count:>6} ({(missing_count / total_rows) * 100:.2f}%)\n")

    if channel_col in df.columns:
        print("=== Submitted Via Distribution ===")
        channel_counts = df[channel_col].fillna("Missing").value_counts()
        for channel, count in channel_counts.items():
            print(f"{channel:<20}: {count:>6} ({(count / total_rows) * 100:.2f}%)")
        print()

        print("=== Narrative Availability by Submitted Via ===")
        summary = (
            df.assign(channel=df[channel_col].fillna("Missing"))
            .groupby("channel")["has_narrative"]
            .agg(total="count", with_narrative="sum")
        )
        summary["without_narrative"] = summary["total"] - summary["with_narrative"]
        summary["narrative_pct"] = (summary["with_narrative"] / summary["total"]) * 100
        summary = summary.sort_values("total", ascending=False)
        print(summary.to_string())


if __name__ == "__main__":
    main()
