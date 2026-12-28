"""Export processed AquaSense datasets safely."""

from pathlib import Path

import pandas as pd


def export_processed_data(
    frame: pd.DataFrame,
    filename: str = "water_quality_processed.csv",
) -> Path:
    """Export a DataFrame to the processed data directory."""

    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if frame.empty:
        raise ValueError("Cannot export an empty dataset.")

    if not filename.endswith(".csv"):
        raise ValueError("Export filename must end with .csv")

    if Path(filename).name != filename:
        raise ValueError("Filename must not contain directory paths.")

    output_dir = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename

    frame.to_csv(output_path, index=False)

    return output_path


if __name__ == "__main__":
    from load_data import load_dataset

    dataset = load_dataset()

    output = export_processed_data(dataset)

    print(f"Processed dataset exported successfully: {output}")