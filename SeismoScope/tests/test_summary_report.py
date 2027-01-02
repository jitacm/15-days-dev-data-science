import pandas as pd
from src.summary_report import build_summary_text, save_report


def test_build_summary_text():
    df = pd.DataFrame({
        "time": pd.to_datetime(["2023-01-01T00:00:00Z", "2023-01-05T00:00:00Z"], utc=True),
        "mag": [4.5, 6.0],
        "depth": [10.0, 50.0],
        "place": ["10 km N of Tokyo, Japan", "20 km E of Osaka, Japan"],
    })
    text = build_summary_text(df)
    assert "Total earthquakes: 2" in text
    assert "Japan: 2" in text


def test_save_report(tmp_path):
    df = pd.DataFrame({
        "time": pd.to_datetime(["2023-02-01T00:00:00Z"], utc=True),
        "mag": [5.2],
        "depth": [25.0],
        "place": ["5 km S of Lima, Peru"],
    })
    out_file = tmp_path / "summary.md"
    result = save_report(df, out_file)
    assert result.exists()
    assert "Peru: 1" in result.read_text(encoding="utf-8")
