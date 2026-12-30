"""Station analysis for UrbanFlow."""

import pandas as pd


def departures(d):
    return d.start_station_name.value_counts()


def net_flow(d: pd.DataFrame) -> pd.DataFrame:
    """Count departures, arrivals and arrivals minus departures per station.

    Blank station names are skipped, so the two totals can differ. Stations
    seen on only one side stay in the table with a zero on the other.
    """
    table = (
        pd.concat(
            {
                "Departures": departures(d),
                "Arrivals": d.end_station_name.value_counts(),
            },
            axis=1,
        )
        .fillna(0)
        .astype(int)
        .rename_axis("Station")
    )
    table["Net"] = table.Arrivals - table.Departures
    return table.reset_index().sort_values(["Net", "Station"]).set_index("Station")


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
