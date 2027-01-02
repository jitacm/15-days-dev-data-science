from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "earthquakes.csv"
OUT_PATH = Path(__file__).resolve().parents[1] / "reports" / "seismo_summary.md"


def load_data(path=DATA_PATH):
    df = pd.read_csv(path)
    df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
    df["mag"] = pd.to_numeric(df["mag"], errors="coerce")
    df["depth"] = pd.to_numeric(df["depth"], errors="coerce")
    return df.dropna(subset=["time", "mag", "depth"])


def build_summary_text(df):
    total = len(df)
    start = df["time"].min().strftime("%Y-%m-%d")
    end = df["time"].max().strftime("%Y-%m-%d")

    lines = [
        "# SeismoScope Quick Summary",
        "",
        f"- Total earthquakes: {total}",
        f"- Date range: {start} to {end}",
        f"- Magnitude (min / avg / max): {df['mag'].min():.2f} / {df['mag'].mean():.2f} / {df['mag'].max():.2f}",
        f"- Depth km (min / avg / max): {df['depth'].min():.2f} / {df['depth'].mean():.2f} / {df['depth'].max():.2f}",
        "",
        "## Top 5 Regions",
    ]

    if "place" in df.columns:
        regions = df["place"].fillna("Unknown").apply(lambda x: x.split(",")[-1].strip())
        for name, count in regions.value_counts().head(5).items():
            lines.append(f"- {name}: {count}")

    return "\n".join(lines) + "\n"


def save_report(df, out_path=OUT_PATH):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    text = build_summary_text(df)
    out_path.write_text(text, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    data = load_data()
    saved = save_report(data)
    print(f"Saved report to: {saved}")
    print()
    print(build_summary_text(data))
