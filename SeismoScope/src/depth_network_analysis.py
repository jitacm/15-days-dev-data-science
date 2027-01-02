"""Analyze earthquake depth distribution and reporting networks."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def analyze_earthquakes(data):
    """Calculate depth distribution and reporting network statistics."""

    required = {"depth", "mag", "net"}
    missing = required - set(data.columns)

    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df = data.copy()

    df["depth"] = pd.to_numeric(df["depth"], errors="coerce")
    df["mag"] = pd.to_numeric(df["mag"], errors="coerce")

    df = df.dropna(subset=["depth", "mag"])
    df = df[df["depth"] >= 0]

    bins = [0, 10, 30, 70, 150, float("inf")]
    labels = ["0-10 km", "10-30 km", "30-70 km",
              "70-150 km", "150+ km"]

    df["depth_bin"] = pd.cut(
        df["depth"],
        bins=bins,
        labels=labels,
        right=False
    )

    depth_summary = (
        df["depth_bin"]
        .value_counts(sort=False)
        .rename("count")
        .to_frame()
    )

    total = depth_summary["count"].sum()

    depth_summary["percentage"] = (
        depth_summary["count"] / total * 100
        if total else 0
    )

    network_summary = (
        df.dropna(subset=["net"])
        .groupby("net")
        .agg(
            count=("net", "size"),
            mean_magnitude=("mag", "mean"),
            median_depth=("depth", "median")
        )
        .sort_values("count", ascending=False)
        .head(5)
    )

    return depth_summary, network_summary


def create_charts(depth_summary, network_summary, output_dir):
    """Save depth and reporting network bar charts."""

    output_dir.mkdir(parents=True, exist_ok=True)

    ax = depth_summary["count"].plot(
        kind="bar",
        title="Earthquake Depth Distribution",
        xlabel="Depth range",
        ylabel="Number of earthquakes",
        figsize=(9, 5)
    )
    ax.figure.tight_layout()
    ax.figure.savefig(output_dir / "depth_distribution.png")
    plt.close(ax.figure)

    ax = network_summary["count"].plot(
        kind="bar",
        title="Top 5 Reporting Networks",
        xlabel="Reporting network",
        ylabel="Number of earthquakes",
        figsize=(9, 5)
    )
    ax.figure.tight_layout()
    ax.figure.savefig(output_dir / "top_networks.png")
    plt.close(ax.figure)


def main():
    """Load data, analyze it and save results."""

    project_dir = Path(__file__).resolve().parents[1]
    data_path = project_dir / "data" / "raw" / "earthquakes.csv"
    output_dir = project_dir / "reports" / "figures"

    data = pd.read_csv(data_path)

    depth_summary, network_summary = analyze_earthquakes(data)

    create_charts(depth_summary, network_summary, output_dir)

    print("\nEarthquake depth distribution:")
    print(depth_summary)

    print("\nTop 5 reporting networks:")
    print(network_summary)

    if not depth_summary.empty:
        print(
            "\nMost common depth range:",
            depth_summary["count"].idxmax()
        )

    if not network_summary.empty:
        print(
            "Top reporting network:",
            network_summary.index[0]
        )


if __name__ == "__main__":
    main()
