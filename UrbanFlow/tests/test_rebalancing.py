"""Hour windows and transfers on small artificial trips."""

import folium
import numpy as np
import pandas as pd
import pytest
from src import map_visualization as c, rebalancing as r
from src.data_loader import load
from src.preprocessing import clean
from src.station_analysis import net_flow
from src.trip_analysis import valid


@pytest.fixture
def trips():
    frame = pd.DataFrame(
        {
            "started_at": ["2025-05-01 08:10", "2025-05-01 08:50", "2025-05-01 23:55"],
            "ended_at": ["2025-05-01 08:20", "2025-05-01 09:05", "2025-05-02 00:05"],
            "start_station_name": ["Hill", "Hill", "Bay"],
            "end_station_name": ["Bay", "Dock", "Hill"],
            "start_lat": ["40.70", "40.72", "40.80"],
            "start_lng": ["-74.00", "-74.00", "-74.00"],
            "end_lat": ["40.80", "0", "bad"],
            "end_lng": ["-74.00", "0", "-74.00"],
        },
        dtype="string",
    )
    return valid(clean(frame))


@pytest.fixture
def flow():
    return pd.DataFrame(
        {"Net": [-5, -2, 3, 4, 1]}, index=["Low", "Dip", "Near", "Far", "Lost"]
    )


@pytest.fixture
def points():
    # One hundredth of a degree of latitude is about 1.11 km. Lost has no place.
    return pd.DataFrame(
        {"lat": [40.70, 40.75, 40.71, 40.72], "lng": [-74.0] * 4},
        index=["Low", "Dip", "Near", "Far"],
    )


def test_window_splits_trip_ends(trips):
    flow = net_flow(r.in_hours(trips, 8, 8))
    assert flow.loc["Hill", ["Departures", "Arrivals"]].tolist() == [2, 0]
    assert flow.loc["Bay", ["Departures", "Arrivals"]].tolist() == [0, 1]
    assert "Dock" not in flow.index


def test_window_past_midnight(trips):
    flow = net_flow(r.in_hours(trips, 23, 0))
    assert flow.Net.to_dict() == {"Bay": -1, "Hill": 1}


def test_window_leaves_trips_unchanged(trips):
    before = trips.copy()
    r.in_hours(trips, 9, 9)
    pd.testing.assert_frame_equal(trips, before)


@pytest.mark.parametrize("hours", [(-1, 5), (0, 24), (1.5, 3)])
def test_window_rejects_bad_hours(trips, hours):
    with pytest.raises(ValueError):
        r.in_hours(trips, *hours)


def test_positions_skip_bad_coordinates(trips):
    points = r.positions(trips)
    assert sorted(points.index) == ["Bay", "Hill"]
    assert points.lat["Hill"] == pytest.approx(40.71)


def test_distance():
    km = r.distance_km([[0, 0], [0, 10]], [[0, 1]])
    assert km.shape == (2, 1)
    assert km[0, 0] == pytest.approx(111.195, abs=0.001)
    assert r.distance_km([[40.7, -74]], [[40.7, -74]])[0, 0] == 0


def test_transfers_use_nearest_first(flow, points):
    moves = r.transfers(flow, points, limit_km=3)
    assert moves[["From", "To", "Trips"]].values.tolist() == [
        ["Near", "Low", 3],
        ["Far", "Low", 2],
    ]
    assert moves["Distance km"].tolist() == pytest.approx([1.112, 2.224], abs=0.001)


def test_transfers_never_overdraw(flow, points):
    moves = r.transfers(flow, points, limit_km=100)
    given = moves.groupby("From").Trips.sum()
    taken = moves.groupby("To").Trips.sum()
    assert (given <= flow.Net[given.index]).all()
    assert (taken <= -flow.Net[taken.index]).all()
    assert r.coverage(flow, moves) == {"Lost": 7, "Offset": 7, "Share": 1}


def test_transfers_respect_limits(flow, points):
    assert r.transfers(flow, points, limit_km=1).empty
    assert set(r.transfers(flow, points, limit_km=100, count=1).To) == {"Low"}
    for limit, count in ((0, 5), (float("nan"), 5), (1, 0)):
        with pytest.raises(ValueError):
            r.transfers(flow, points, limit, count)


def test_nothing_to_move(flow, points):
    moves = r.transfers(flow[flow.Net > 0], points, limit_km=5)
    assert moves.empty and list(moves) == r.MOVES
    assert np.isnan(r.coverage(flow[flow.Net > 0], moves)["Share"])


def test_transfer_map_escapes_names(flow, points):
    names = {"Near": "<b>Near</b>"}
    flow, points = flow.rename(names), points.rename(names)
    page = c.build_transfers(r.transfers(flow, points, 3), flow, points)
    assert isinstance(page, folium.Map)
    html = page.get_root().render()
    assert "<b>Near</b>" not in html and "&lt;b&gt;Near" in html


def test_snapshot_flow():
    trips = valid(clean(load()))
    pd.testing.assert_frame_equal(net_flow(r.in_hours(trips, 0, 23)), net_flow(trips))
    flow = net_flow(r.in_hours(trips, 7, 10))
    moves = r.transfers(flow, r.positions(trips), 1.0)
    assert moves["Distance km"].le(1).all()
    result = r.coverage(flow, moves)
    assert (result["Lost"], result["Offset"]) == (244, 173)
