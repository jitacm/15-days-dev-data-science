"""Summarize the number of game releases by genre and platform.

Run from the GameMetrics directory:
    python src/genre_platform_summary.py

The script reads the original CSV without modifying it and writes a
reproducible count table to data/processed/genre_platform_counts.csv.
"""

from pathlib import Path

import pandas as pd

from load_data import load_dataset


def build_genre_platform_summary(frame):
    """Return release counts for each genre/platform combination."""
    required = {"genre", "platform"}
    missing = required.difference(frame.columns)
    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Dataset is missing required columns: {names}")

    clean = frame.dropna(subset=["genre", "platform"]).copy()
    clean["genre"] = clean["genre"].astype("string").str.strip()
    clean["platform"] = clean["platform"].astype("string").str.strip()
    clean = clean[(clean["genre"] != "") & (clean["platform"] != "")]

    summary = (
        pd.crosstab(clean["genre"], clean["platform"])
        .sort_index()
        .sort_index(axis=1)
    )
    summary["Total"] = summary.sum(axis=1)
    summary.loc["Total"] = summary.sum(axis=0)
    return summary


def main():
    """Create the summary CSV and print it for quick inspection."""
    frame = load_dataset()
    summary = build_genre_platform_summary(frame)

    output_path = Path(__file__).resolve().parents[1] / "data" / "processed" / "genre_platform_counts.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(output_path, index_label="genre")

    print("Game releases by genre and platform")
    print(summary.to_string())
    print(f"\nSaved summary to: {output_path}")


if __name__ == "__main__":
    main()
