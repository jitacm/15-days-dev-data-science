"""Compare station flow by hour and pair gaining stations with losing ones."""

import numpy as np
import pandas as pd
from .preprocessing import number

EARTH_KM = 6371.0088
MOVES = ["From", "To", "Trips", "Distance km"]


def in_hours(d: pd.DataFrame, first: int, last: int) -> pd.DataFrame:
    """Keep departures and arrivals whose own clock hour is in the window.

    Both hours are included. A window such as 22 to 5 runs past midnight. A trip
    can depart inside the window and arrive outside it, so each end is blanked
    separately and trips with neither end in the window are dropped.
    Expects valid trips.
    """
    if not all(isinstance(h, int) and 0 <= h <= 23 for h in (first, last)):
        raise ValueError("Use whole hours from 0 to 23.")
    start = d.date.dt.hour
    end = (d.date + pd.to_timedelta(d.minutes, unit="min")).dt.hour

    def inside(hour):
        if first <= last:
            return hour.between(first, last)
        return hour.ge(first) | hour.le(last)

    out, back = inside(start), inside(end)
    return d.assign(
        start_station_name=d.start_station_name.where(out),
        end_station_name=d.end_station_name.where(back),
    ).loc[out | back]


def positions(d: pd.DataFrame) -> pd.DataFrame:
    """Use the median valid coordinate of each station name, from both trip ends."""
    ends = [
        pd.DataFrame(
            {
                "Station": d[f"{side}_station_name"],
                "lat": number(d[f"{side}_lat"]),
                "lng": number(d[f"{side}_lng"]),
            }
        )
        for side in ("start", "end")
    ]
    points = pd.concat(ends).dropna()
    ok = points.lat.between(-90, 90) & points.lng.between(-180, 180)
    # Zero coordinates mark an unknown place in trip exports.
    ok &= points.lat.ne(0) | points.lng.ne(0)
    return points[ok].groupby("Station")[["lat", "lng"]].median()


def distance_km(a, b) -> np.ndarray:
    """Great-circle distance from each row of a to each row of b, in degrees."""
    a, b = (np.radians(np.asarray(x, dtype=float).reshape(-1, 2)) for x in (a, b))
    half = (a[:, None, :] - b[None, :, :]) / 2
    h = (
        np.sin(half[..., 0]) ** 2
        + np.cos(a[:, None, 0]) * np.cos(b[None, :, 0]) * np.sin(half[..., 1]) ** 2
    )
    return 2 * EARTH_KM * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def transfers(
    flow: pd.DataFrame, points: pd.DataFrame, limit_km: float, count: int = 10
) -> pd.DataFrame:
    """Offset the largest losses from the nearest stations that gain bicycles.

    Losing stations are served from the largest loss down. Each takes from the
    nearest gaining station within limit_km until its loss is covered. This is a
    simple greedy rule. It does not find the shortest total distance.
    """
    if not limit_km > 0 or count < 1:
        raise ValueError("Use a positive distance and at least one losing station.")
    known = flow.join(points, how="inner")
    need = -known.Net[known.Net < 0].sort_values(kind="stable").head(count)
    spare = known.Net[known.Net > 0].copy()
    if need.empty or spare.empty:
        return pd.DataFrame(columns=MOVES)
    place = known[["lat", "lng"]]
    km = pd.DataFrame(
        distance_km(place.loc[need.index], place.loc[spare.index]),
        index=need.index,
        columns=spare.index,
    )
    rows = []
    for station, missing in need.items():
        for source, far in km.loc[station].sort_values(kind="stable").items():
            if far > limit_km or missing == 0:
                break
            moved = min(missing, spare[source])
            if moved:
                rows.append([source, station, int(moved), float(far)])
                spare[source] -= moved
                missing -= moved
    return pd.DataFrame(rows, columns=MOVES)


def coverage(flow: pd.DataFrame, moves: pd.DataFrame, count: int = 10) -> dict:
    """Say how much of the largest losses the transfers would offset."""
    lost = -flow.Net[flow.Net < 0].sort_values(kind="stable").head(count)
    total = int(lost.sum())
    moved = int(moves.Trips.sum()) if len(moves) else 0
    return {"Lost": total, "Offset": moved, "Share": moved / total if total else np.nan}
