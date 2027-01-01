"""Small artificial examples used only in tests."""

import pandas as pd
import pytest
from src.preprocessing import clean, window
from src import complaint_analysis as a, response_analysis as b, text_analysis as c


@pytest.fixture
def d():
    frame = pd.DataFrame(
        {
            "Date received": ["2026-01-01", "bad", "2026-02-02"],
            "Date sent to company": ["", "", ""],
            "Company": ["A", "B", "B"],
            "Product": ["Bank", "Bank", "Card"],
            "Timely response?": ["Yes", "No", ""],
            "Consumer complaint narrative": ["Debit debit XXXX", "", "Bank debit"],
        },
        dtype="string",
    )
    original = frame.copy()
    result = clean(frame)
    pd.testing.assert_frame_equal(frame, original)
    return result


def test_empty_selection(d):
    assert window(d, "1980-01-01", "1980-01-02").empty


def test_date(d):
    assert d.date.isna().sum() == 1


def test_rate_trims_whitespace():
    frame = pd.DataFrame(
        {"Timely response?": [" Yes ", "No ", "unknown", ""]},
        dtype="string",
    )

    assert b.timely(frame) == (50, 2)


def test_count(d):
    assert a.summary(d)["Complaints"] == 3


def test_products(d):
    assert a.products(d).loc["Bank"] == 2


def test_rate(d):
    assert b.timely(d) == (50, 2)


def test_missing(d):
    assert c.tokens(pd.NA) == []


def test_normalized(d):
    assert c.tokens("THE Debit XXXX 22") == ["debit"]


def test_frequency(d):
    assert c.frequencies(d)["debit"] == 3


def test_companies(d):
    assert a.summary(d)["Companies"] == 2
