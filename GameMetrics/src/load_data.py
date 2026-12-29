"""Read raw records for GameMetrics without modifying the source files."""

from pathlib import Path

import pandas as pd


def get_dataset_path(filename="video_games.csv"):
    """Resolve a raw filename relative to this module."""
    return Path(__file__).resolve().parents[1] / "data" / "raw" / filename


def load_dataset(filename="video_games.csv"):
    """Return the original columns and rows with pandas type inference."""
    path = get_dataset_path(filename)
    if not path.is_file():
        raise FileNotFoundError(f"Missing dataset at {path}")
    try:
        frame = pd.read_csv(path, encoding="utf-8")
    except pd.errors.EmptyDataError as error:
        raise ValueError(f"No CSV header in {path.name}") from error
    except (pd.errors.ParserError, UnicodeDecodeError) as error:
        raise ValueError(f"Check CSV formatting in {path.name}") from error
    if frame.empty:
        raise ValueError(f"No observations in {path.name}")
    return frame


def display_dataset_info(frame):
    """Print a preview and basic checks without changing the frame."""
    print(frame.head(10).to_string(index=False))
    print("Dimensions", frame.shape)
    frame.info()
    print(frame.describe().T)
    print("Missing values per column")
    print(frame.isna().sum())


if __name__ == "__main__":
    display_dataset_info(load_dataset())
