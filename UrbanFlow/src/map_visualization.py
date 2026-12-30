"""Map visualization for UrbanFlow."""

import folium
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
