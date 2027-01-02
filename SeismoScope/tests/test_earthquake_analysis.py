"""Small artificial examples used only in tests."""

import pandas as pd
import pytest
from src.preprocessing import clean, window, validate_coordinates
from src import magnitude_analysis as a, temporal_analysis as b, earthquake_map as c


@pytest.fixture
def d():
    frame = pd.DataFrame(
        {
            "time": [
                "2023-01-01T00:00:00Z",
                "2023-01-23T00:00:00Z",
                "2023-02-01T00:00:00Z",
            ],
            "mag": ["4.6", "", "6"],
            "latitude": ["0", "-99", "30"],
            "longitude": ["0", "2", "185"],
            "depth": ["2", "8", ""],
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
    assert d.date.iloc[0].year == 2023


def test_range(d):
    assert len(a.magnitude_range(d, 4, 5)) == 1


def test_unknown(d):
    assert pd.isna(d.mag.iloc[1])


def test_coordinates(d):
    assert len(c.points(d)) == 1


def test_median(d):
    assert a.summary(d)["Median depth · km"] == 5


def test_monthly(d):
    assert b.monthly(d).Events.tolist() == [2, 1]


def test_mean(d):
    assert a.summary(d)["Mean M"] == 5.3


def test_empty(d):
    assert a.summary(d.iloc[:0])["Events"] == 0


from src.preprocessing import validate_coordinates


def test_valid_coordinates():
    frame = pd.DataFrame({
        "latitude": ["0", "90", "-90"],
        "longitude": ["0", "180", "-180"],
    })

    result = validate_coordinates(frame)

    assert result["coordinate_valid"].all()


@pytest.mark.parametrize(
    "latitude,longitude,expected_issue",
    [
        ("", "10", "latitude_missing"),
        ("abc", "10", "latitude_non_numeric"),
        ("inf", "10", "latitude_non_finite"),
        ("91", "10", "latitude_out_of_range"),
        ("10", "181", "longitude_out_of_range"),
        ("10", "?", "longitude_missing"),
    ],
)
def test_invalid_coordinates(latitude, longitude, expected_issue):
    frame = pd.DataFrame({
        "latitude": [latitude],
        "longitude": [longitude],
    })

    result = validate_coordinates(frame)

    assert not result["coordinate_valid"].iloc[0]
    assert expected_issue in result["coordinate_issue"].iloc[0]


def test_coordinate_validation_preserves_source():
    frame = pd.DataFrame({
        "latitude": ["91"],
        "longitude": ["10"],
    })
    original = frame.copy()

    validate_coordinates(frame)

    pd.testing.assert_frame_equal(frame, original)
