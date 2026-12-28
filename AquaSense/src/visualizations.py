"""Create exploratory visualizations for AquaSense."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def create_distribution_plots(
    frame: pd.DataFrame,
    output_dir=None,
) -> list[Path]:
    """Create histograms for numeric water quality measurements."""

    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if frame.empty:
        raise ValueError("Cannot visualize an empty dataset.")

    columns = [
        "ph",
        "turbidity_ntu",
        "hardness_mg_l",
        "temperature_celsius",
    ]

    missing = [column for column in columns if column not in frame.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    if output_dir is None:
        output_dir = (
            Path(__file__).resolve().parents[1]
            / "reports"
            / "figures"
        )
    else:
        output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    saved_files = []

    for column in columns:
        values = pd.to_numeric(frame[column], errors="coerce").dropna()

        if values.empty:
            continue

        plt.figure(figsize=(8, 5))
        plt.hist(values, bins=30, edgecolor="black")

        plt.title(f"Distribution of {column}")
        plt.xlabel(column)
        plt.ylabel("Frequency")
        plt.tight_layout()

        output_path = output_dir / f"{column}_distribution.png"
        plt.savefig(output_path, dpi=300, bbox_inches="tight")
        plt.close()

        saved_files.append(output_path)

    return saved_files


if __name__ == "__main__":
    from load_data import load_dataset

    dataset = load_dataset()
    files = create_distribution_plots(dataset)

    print("Generated visualizations:")
    for file in files:
        print(file)