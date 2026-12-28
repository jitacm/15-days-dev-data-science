import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from correlation_analysis import (
    generate_correlation_report,
    plot_correlation_heatmap,
)


def test_correlation_matrix():
    df = pd.DataFrame({
        "ph": [1, 2, 3, 4],
        "hardness": [2, 4, 6, 8],
    })

    result = generate_correlation_report(df)

    assert result.loc["ph", "hardness"] == 1.0


def test_negative_correlation():
    df = pd.DataFrame({
        "a": [1, 2, 3, 4],
        "b": [4, 3, 2, 1],
    })

    result = generate_correlation_report(df)

    assert result.loc["a", "b"] == -1.0


def test_spearman_method():
    df = pd.DataFrame({
        "a": [1, 2, 3, 4],
        "b": [2, 4, 6, 8],
    })

    result = generate_correlation_report(df, method="spearman")

    assert result.loc["a", "b"] == 1.0


def test_invalid_method():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})

    with pytest.raises(ValueError):
        generate_correlation_report(df, method="invalid")


def test_missing_numeric_columns():
    df = pd.DataFrame({"district": ["Nagpur", "Pune"]})

    with pytest.raises(ValueError):
        generate_correlation_report(df)


def test_empty_dataset():
    with pytest.raises(ValueError):
        generate_correlation_report(pd.DataFrame())


def test_invalid_input():
    with pytest.raises(TypeError):
        generate_correlation_report([1, 2, 3])


def test_heatmap_saves_file(tmp_path):
    correlation = pd.DataFrame({
        "a": [1.0, 0.5],
        "b": [0.5, 1.0],
    })

    output = tmp_path / "heatmap.png"

    plot_correlation_heatmap(correlation, save_path=output)

    assert output.exists()
    assert output.stat().st_size > 0