import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from validate import REQUIRED_COLUMNS, validate_dataset


def create_valid_dataset():
    return pd.DataFrame({
        column: [1]
        for column in REQUIRED_COLUMNS
    })


def test_valid_dataset():
    result = validate_dataset(create_valid_dataset())
    assert result["valid"] is True


def test_missing_columns():
    df = pd.DataFrame({"ph": [7]})
    result = validate_dataset(df)

    assert result["valid"] is False
    assert "hardness_mg_l" in result["missing_columns"]


def test_invalid_ph():
    df = create_valid_dataset()
    df["ph"] = [15]

    result = validate_dataset(df)

    assert result["issues"]["ph_out_of_range"] == 1


def test_negative_hardness():
    df = create_valid_dataset()
    df["hardness_mg_l"] = [-5]

    result = validate_dataset(df)

    assert result["issues"]["hardness_mg_l_negative"] == 1


def test_missing_measurement_values():
    df = create_valid_dataset()
    df["ph"] = [float("nan")]

    result = validate_dataset(df)

    assert result["valid"] is True


def test_input_dataframe_is_not_modified():
    df = create_valid_dataset()
    original = df.copy(deep=True)

    validate_dataset(df)

    pd.testing.assert_frame_equal(df, original)