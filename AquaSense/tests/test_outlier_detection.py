import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from outlier_detection import detect_outliers


def test_detect_outliers():
    df = pd.DataFrame({"ph": [7, 7, 7, 7, 20]})
    report = detect_outliers(df)

    assert report.loc["ph", "outlier_count"] == 1


def test_no_outliers():
    df = pd.DataFrame({"ph": [6, 7, 8, 9, 10]})
    report = detect_outliers(df)

    assert report.loc["ph", "outlier_count"] == 0


def test_missing_values_ignored():
    df = pd.DataFrame({"ph": [7, 7, None, 7, 20]})
    report = detect_outliers(df)

    assert report.loc["ph", "outlier_count"] == 1


def test_custom_multiplier():
    df = pd.DataFrame({"ph": [6, 7, 8, 9, 10, 15]})

    report = detect_outliers(df, multiplier=3)

    assert report.loc["ph", "outlier_count"] == 0

def test_empty_dataset():
    with pytest.raises(ValueError):
        detect_outliers(pd.DataFrame())


def test_no_numeric_columns():
    df = pd.DataFrame({"district": ["Nagpur", "Pune"]})

    with pytest.raises(ValueError):
        detect_outliers(df)


def test_invalid_input():
    with pytest.raises(TypeError):
        detect_outliers([1, 2, 3])


def test_invalid_multiplier():
    df = pd.DataFrame({"ph": [7, 8, 9]})

    with pytest.raises(ValueError):
        detect_outliers(df, multiplier=0)


def test_input_not_modified():
    df = pd.DataFrame({"ph": [7, 7, 7, 20]})
    original = df.copy(deep=True)

    detect_outliers(df)

    pd.testing.assert_frame_equal(df, original)