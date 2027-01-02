"""Earthquake map for SeismoScope."""

import folium
from src.preprocessing import validate_coordinates
from html import escape


def points(d):
    validated = validate_coordinates(d)
    return validated.loc[validated["coordinate_valid"]].drop(
        columns=["coordinate_valid", "coordinate_issue"]
    )


def build(d):
    """Render observed locations only."""
    m = folium.Map(
        tiles="OpenStreetMap", location=[15, 0], zoom_start=2, prefer_canvas=True
    )
    m.get_root().header.add_child(
        folium.Element(
            "<style>.leaflet-tile-pane{filter:invert(1) hue-rotate(180deg) brightness(.8)}</style>"
        )
    )
    for r in points(d).itertuples():
        color = (
            "#a3a3a3"
            if r.mag != r.mag
            else "#f97316" if r.mag >= 6 else "#facc15" if r.mag >= 5 else "#22d3ee"
        )
        label = escape(
            f"{r.date} UTC · {r.latitude}, {r.longitude} · M {r.mag} · {r.depth} km"
        )
        folium.CircleMarker(
            [r.latitude, r.longitude],
            radius=max(2, (r.mag - 3) * 2),
            fill=True,
            color=color,
            popup=label,
        ).add_to(m)
    return m
