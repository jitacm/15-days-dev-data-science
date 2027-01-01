import pandas as pd
from src.preprocessing import clean


def test_normalizes_missing_markers():
    frame = pd.DataFrame(
        {
            "Date received": ["2026-01-01"] * 7,
            "Date sent to company": ["2026-01-02"] * 7,
            "Company": [
                " None ",
                "NULL",
                " ? ",
                "",
                "None",
                "Unknown",
                "Valid Company",
            ],
        },
        dtype="string",
    )

    result = clean(frame)

    assert result["Company"].isna().tolist() == [
        True,
        True,
        True,
        True,
        True,
        False,
        False,
    ]


def test_clean_does_not_modify_original_frame():
    frame = pd.DataFrame(
        {
            "Date received": ["2026-01-01"],
            "Date sent to company": ["2026-01-02"],
            "Company": [" None "],
        },
        dtype="string",
    )

    original = frame.copy()

    clean(frame)

    pd.testing.assert_frame_equal(frame, original)