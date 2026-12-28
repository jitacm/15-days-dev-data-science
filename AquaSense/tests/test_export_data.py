import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from export_data import export_processed_data


def test_export_creates_csv(tmp_path, monkeypatch):
    df = pd.DataFrame({"ph": [7.0, 8.0]})

    monkeypatch.setattr(
        "export_data.Path.resolve",
        lambda self: tmp_path / "src" / "export_data.py",
    )

    output = export_processed_data(df)

    assert output.exists()
    assert output.suffix == ".csv"


def test_export_preserves_data(tmp_path, monkeypatch):
    df = pd.DataFrame({"ph": [7.0, 8.0]})

    monkeypatch.setattr(
        "export_data.Path.resolve",
        lambda self: tmp_path / "src" / "export_data.py",
    )

    output = export_processed_data(df)
    exported = pd.read_csv(output)

    pd.testing.assert_frame_equal(df, exported)


def test_empty_dataframe():
    with pytest.raises(ValueError):
        export_processed_data(pd.DataFrame())


def test_invalid_input():
    with pytest.raises(TypeError):
        export_processed_data([1, 2, 3])


def test_invalid_filename():
    df = pd.DataFrame({"ph": [7.0]})

    with pytest.raises(ValueError):
        export_processed_data(df, "data.txt")


def test_path_traversal_rejected():
    df = pd.DataFrame({"ph": [7.0]})

    with pytest.raises(ValueError):
        export_processed_data(df, "../outside.csv")