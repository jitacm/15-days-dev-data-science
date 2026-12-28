import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from quality_report import generate_quality_report


def test_quality_report_counts():
    df = pd.DataFrame({
        "ph": [7.0, None, 8.0],
        "hardness_mg_l": [100, 120, 130],
    })

    report = generate_quality_report(df)

    assert report["total_rows"] == 3
    assert report["total_columns"] == 2
    assert report["missing_cells"] == 1
    assert report["duplicate_rows"] == 0


def test_missing_percentage():
    df = pd.DataFrame({
        "ph": [7.0, None, None, 8.0],
    })

    report = generate_quality_report(df)

    assert report["missing_percentage"] == 50.0


def test_duplicate_rows():
    df = pd.DataFrame({
        "ph": [7.0, 7.0, 8.0],
        "hardness_mg_l": [100, 100, 120],
    })

    report = generate_quality_report(df)

    assert report["duplicate_rows"] == 1


def test_column_report():
    df = pd.DataFrame({
        "ph": [7.0, None, 8.0],
    })

    report = generate_quality_report(df)
    ph_report = report["column_report"]["ph"]

    assert ph_report["missing_values"] == 1
    assert ph_report["unique_values"] == 2
    assert ph_report["data_type"] == "float64"


def test_empty_dataset():
    df = pd.DataFrame(columns=["ph"])

    with pytest.raises(ValueError):
        generate_quality_report(df)


def test_invalid_input():
    with pytest.raises(TypeError):
        generate_quality_report([1, 2, 3])