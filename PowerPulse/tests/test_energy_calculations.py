"""Small artificial examples used only in tests."""

import pandas as pd
import pytest
from src.preprocessing import clean, window
from src import energy_analysis as a, time_series as b, sub_metering as c


@pytest.fixture
def d():
    frame = pd.DataFrame(
        {
            "Date": ["1/2/2007", "1/2/2007", "1/2/2007"],
            "Time": ["00:00:00", "00:01:00", "02:00:00"],
            "Global_active_power": ["3", "?", "6"],
            "Voltage": ["240", "230", "bad"],
            "Sub_metering_1": ["5", "2", "3"],
            "Sub_metering_2": ["1", "1", "1"],
            "Sub_metering_3": ["?", "?", "?"],
        },
        dtype="string",
    )
    original = frame.copy()
    result = clean(frame)
    pd.testing.assert_frame_equal(frame, original)
    return result


def test_empty_selection(d):
    assert window(d, "1980-01-01", "1980-01-02").empty


def test_clock(d):
    assert d.index[0] == pd.Timestamp("2007-02-01")


def test_marker(d):
    assert pd.isna(d.Global_active_power.iloc[1])


def test_numeric(d):
    assert d.Voltage.mean() == 235


def test_hour(d):
    assert b.totals(d, "h").iloc[0, 0] == 0.05


def test_day(d):
    assert abs(b.totals(d, "D").iloc[0, 0] - 0.15) < 1e-9


def test_conversion(d):
    assert a.energy(3) == 0.05


def test_gap(d):
    assert pd.isna(b.totals(d, "h").iloc[1, 0])


def test_sub(d):
    assert c.meter_totals(d).iloc[0] == 0.01


def test_absent(d):
    assert pd.isna(c.meter_totals(d).iloc[2])


def test_unsupported_frequency(d):
    with pytest.raises(ValueError, match="Unsupported frequency"):
        b.totals(d, "M")
