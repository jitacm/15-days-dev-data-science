"""Small artificial examples used only in tests."""

import pandas as pd
import pytest
from src.preprocessing import clean, window
from src import trip_analysis as a, station_analysis as b, map_visualization as c


@pytest.fixture
def d():
    frame = pd.DataFrame(
        {
            "started_at": ["2025-05-01 09:00", "2025-05-02 12:00", "bad"],
            "ended_at": ["2025-05-01 09:07:30", "2025-05-02 11:59", "bad"],
            "member_casual": ["member", "member", "casual"],
            "start_station_name": ["Hill", "Hill", "Bay"],
            "start_lat": ["42", "91", "?"],
            "start_lng": ["-70", "0", "0"],
        },
        dtype="string",
    )
    original = frame.copy()
    result = clean(frame)
    pd.testing.assert_frame_equal(frame, original)
    return result


def test_empty_selection(d):
    assert window(d, "1980-01-01", "1980-01-02").empty


def test_minute(d):
    assert d.date.iloc[0].hour == 9


def test_duration(d):
    assert d.minutes.iloc[0] == 7.5


def test_negative(d):
    assert d.status.iloc[1] == "Negative" and pd.isna(d.minutes.iloc[1])


def test_invalid(d):
    assert d.status.iloc[2] == "Invalid time"


def test_group(d):
    assert a.memberships(d).to_dict() == {"member": 1}


def test_stations(d):
    assert b.departures(d).loc["Hill"] == 2


def test_coordinates(d):
    assert list(b.locations(d).index) == ["Hill"]


@pytest.fixture
def trips():
    return pd.DataFrame(
        {
            "start_station_name": ["Hill", "Hill", "Bay", pd.NA],
            "end_station_name": ["Bay", "Bay", pd.NA, "Dock"],
        },
        dtype="string",
    )


def test_net_flow(trips):
    flow = b.net_flow(trips)
    assert list(flow.index) == ["Hill", "Bay", "Dock"]
    assert flow.loc["Hill"].tolist() == [2, 0, -2]
    assert flow.loc["Bay"].tolist() == [1, 2, 1]
    assert flow.loc["Dock"].tolist() == [0, 1, 1]


def test_net_flow_empty(trips):
    flow = b.net_flow(trips.iloc[:0])
    assert flow.empty and list(flow) == ["Departures", "Arrivals", "Net"]


def test_hour(d):
    assert a.hourly(d).loc[9] == 1
