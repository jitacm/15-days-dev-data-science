"""Map visualization for UrbanFlow."""

import folium
import pandas as pd
from html import escape


def build(stations):
    """Render one observed position per selected station."""
    m = folium.Map(location=[40.74, -73.98], zoom_start=12)
    for name, row in stations.iterrows():
        folium.CircleMarker(
            [row.start_lat, row.start_lng],
            radius=7,
            color="#2563eb",
            fill=True,
            popup=f"{escape(name)} · {int(row.Departures)} departures",
        ).add_to(m)
    if len(stations) > 1:
        m.fit_bounds(stations[["start_lat", "start_lng"]].values.tolist())
    elif len(stations):
        m.location = stations.iloc[0, :2].tolist()
    return m


def build_transfers(moves, flow, points):
    """Draw each suggested transfer between its gaining and losing station."""
    m = folium.Map(location=[40.74, -73.98], zoom_start=12)
    place = points.loc[pd.unique(moves[["From", "To"]].to_numpy().ravel())]
    for move in moves.itertuples(index=False):
        folium.PolyLine(
            [place.loc[name].tolist() for name in (move.From, move.To)],
            color="#475569",
            weight=2 + min(move.Trips, 20) / 4,
            tooltip=f"{escape(move.From)} → {escape(move.To)} · {move.Trips} trips",
        ).add_to(m)
    for name, row in place.iterrows():
        net = int(flow.Net[name])
        folium.CircleMarker(
            [row.lat, row.lng],
            radius=7,
            color="#10B981" if net > 0 else "#DC2626",
            fill=True,
            popup=f"{escape(name)} · net {net:+d}",
        ).add_to(m)
    if len(place):
        m.fit_bounds(place.to_numpy().tolist())
    return m
