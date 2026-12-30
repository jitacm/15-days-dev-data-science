"""Station analysis for UrbanFlow."""


def departures(d):
    return d.start_station_name.value_counts()


def locations(d):
    """Use the first valid observed coordinate per station name."""
    ok = (
        d.start_lat.between(-90, 90)
        & d.start_lng.between(-180, 180)
        & d.start_station_name.notna()
    )
    points = (
        d.loc[ok]
        .drop_duplicates("start_station_name")
        .set_index("start_station_name")[["start_lat", "start_lng"]]
    )
    return points.join(departures(d).rename("Departures")).sort_values(
        "Departures", ascending=False
    )
