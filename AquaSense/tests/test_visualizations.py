import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from visualizations import create_distribution_plots


def sample_dataset():
    return pd.DataFrame({
        "ph": [6.5, 7.0, 7.5, 8.0],
        "turbidity_ntu": [1.0, 2.0, 3.0, 4.0],
        "hardness_mg_l": [100, 120, 140, 160],
        "temperature_celsius": [20, 22, 24, 26],
    })


def test_creates_four_plots(tmp_path):
    files = create_distribution_plots(sample_dataset(), tmp_path)

    assert len(files) == 4
    assert all(file.exists() for file in files)


def test_plot_files_are_png(tmp_path):
    files = create_distribution_plots(sample_dataset(), tmp_path)

    assert all(file.suffix == ".png" for file in files)


def test_empty_dataset():
    with pytest.raises(ValueError):
        create_distribution_plots(pd.DataFrame())


def test_invalid_input():
    with pytest.raises(TypeError):
        create_distribution_plots([1, 2, 3])


def test_missing_required_column():
    df = sample_dataset().drop(columns=["ph"])

    with pytest.raises(ValueError):
        create_distribution_plots(df)


def test_missing_measurements_are_handled(tmp_path):
    df = sample_dataset()
    df["ph"] = [None, 7.0, None, 8.0]

    files = create_distribution_plots(df, tmp_path)

    assert len(files) == 4
    assert all(file.exists() for file in files)