import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from statistical_report import generate_statistical_report


def test_statistical_report_columns():
    df = pd.DataFrame({
        "ph": [6.0, 7.0, 8.0],
        "hardness_mg_l": [100, 200, 300],
    })

    report = generate_statistical_report(df)

    assert "mean" in report.columns
    assert "median" in report.columns
    assert "std" in report.columns
    assert "skewness" in report.columns


def test_mean_calculation():
    df = pd.DataFrame({"ph": [6.0, 7.0, 8.0]})

    report = generate_statistical_report(df)

    assert report.loc["ph", "mean"] == 7.0


def test_median_calculation():
    df = pd.DataFrame({"ph": [6.0, 7.0, 10.0]})

    report = generate_statistical_report(df)

    assert report.loc["ph", "median"] == 7.0


def test_missing_values():
    df = pd.DataFrame({"ph": [6.0, None, 8.0]})

    report = generate_statistical_report(df)

    assert report.loc["ph", "missing_values"] == 1
    assert report.loc["ph", "count"] == 2


def test_empty_dataset():
    with pytest.raises(ValueError):
        generate_statistical_report(pd.DataFrame())


def test_no_numeric_columns():
    df = pd.DataFrame({"district": ["Nagpur", "Pune"]})

    with pytest.raises(ValueError):
        generate_statistical_report(df)


def test_invalid_input():
    with pytest.raises(TypeError):
        generate_statistical_report([1, 2, 3])