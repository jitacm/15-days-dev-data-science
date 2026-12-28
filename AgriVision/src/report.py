"""Build a reproducible crop report for one agricultural year."""

import argparse
from pathlib import Path

from load_data import load_crop_data


def clean_crops(frame):
    """Drop exact copies and unify crop labels without changing the input."""
    cleaned = frame.drop_duplicates().copy()
    cleaned["crop_name"] = cleaned["crop_name"].str.strip().str.title()
    return cleaned


def summarize_year(cleaned, year):
    """Total area and production per crop with area-weighted yield."""
    rows = cleaned[cleaned["agricultural_year"] == year]
    if rows.empty:
        first = cleaned["agricultural_year"].min()
        last = cleaned["agricultural_year"].max()
        raise ValueError(f"No records for {year}. Choose {first} to {last}.")
    summary = rows.groupby("crop_name").agg(
        records=("record_id", "size"),
        districts=("district", lambda names: names.str.strip().str.title().nunique()),
        area_ha=("cultivated_area_hectares", "sum"),
        production_t=("production_tonnes", "sum"),
    )
    # Total production over total area, so large fields count for more.
    area = summary["area_ha"].where(summary["area_ha"] > 0)
    summary["yield_t_per_ha"] = summary["production_t"] / area
    return summary


def build_report(frame, year):
    """Return the report as Markdown text."""
    cleaned = clean_crops(frame)
    summary = summarize_year(cleaned, year)
    copies = int((frame["agricultural_year"] == year).sum() - summary["records"].sum())
    lines = [
        f"# AgriVision crop report {year}",
        "",
        "Synthetic teaching data. Do not use it for planting decisions.",
        "",
        f"- Records used: {summary['records'].sum():,}",
        f"- Exact duplicate records removed: {copies:,}",
        "",
        "| Crop | Records | Districts | Area (ha) | Production (t) | Yield (t/ha) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for crop, row in summary.iterrows():
        rate = "n/a" if row.isna()["yield_t_per_ha"] else f"{row['yield_t_per_ha']:.2f}"
        lines.append(
            f"| {crop} | {row['records']:,.0f} | {row['districts']:,.0f} "
            f"| {row['area_ha']:,.2f} | {row['production_t']:,.2f} | {rate} |"
        )
    lines += [
        "",
        "Yield is total production divided by total cultivated area. Compare "
        "yields within a crop, because crops differ widely in harvested mass.",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("year", type=int, help="agricultural start year")
    parser.add_argument("--output", type=Path, help="write a new Markdown file")
    args = parser.parse_args()
    try:
        report = build_report(load_crop_data(), args.year)
        if args.output is None:
            print(report, end="")
        else:
            # Mode "x" refuses to replace an existing file.
            with args.output.open("x", encoding="utf-8") as file:
                file.write(report)
            print(f"Saved {args.output}")
    except (OSError, ValueError) as error:
        raise SystemExit(f"Cannot build the report: {error}")


if __name__ == "__main__":
    main()
