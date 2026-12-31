
"""Station analysis and geographic data-quality reporting for UrbanFlow."""

import pandas as pd


def departures(d: pd.DataFrame) -> pd.Series:
    """Count recorded departures for each starting station."""
    return d["start_station_name"].value_counts()



def coordinate_quality(d: pd.DataFrame) -> dict:
    """Report missing, non-numeric and out-of-range coordinate pairs."""
    coordinate_columns = {
        "start": ("start_lat", "start_lng"),
        "end": ("end_lat", "end_lng"),
    }

    report = {}
    missing_markers = ["", "?", "None", "null"]

    for label, (lat_col, lng_col) in coordinate_columns.items():
        if lat_col not in d.columns or lng_col not in d.columns:
            report[label] = {
                "available": False,
                "missing": None,
                "non_numeric": None,
                "out_of_range": None,
                "valid": None,
            }
            continue

        raw_lat = d[lat_col]
        raw_lng = d[lng_col]

        missing_lat = raw_lat.isna() | raw_lat.isin(missing_markers)
        missing_lng = raw_lng.isna() | raw_lng.isin(missing_markers)
        missing = missing_lat | missing_lng

        lat = pd.to_numeric(raw_lat, errors="coerce")
        lng = pd.to_numeric(raw_lng, errors="coerce")

        non_numeric = (
            ~missing
            & (lat.isna() | lng.isna())
        )

        numeric_pair = ~missing & ~non_numeric

        out_of_range = (
            numeric_pair
            & (
                ~lat.between(-90, 90)
                | ~lng.between(-180, 180)
            )
        )

        valid = numeric_pair & ~out_of_range

        report[label] = {
            "available": True,
            "missing": int(missing.sum()),
            "non_numeric": int(non_numeric.sum()),
            "out_of_range": int(out_of_range.sum()),
            "valid": int(valid.sum()),
        }

    return report


def locations(d: pd.DataFrame) -> pd.DataFrame:
    """Use the first valid observed coordinate per station name."""
    ok = (
        d["start_lat"].between(-90, 90)
        & d["start_lng"].between(-180, 180)
        & d["start_station_name"].notna()
    )

    points = (
        d.loc[ok]
        .drop_duplicates("start_station_name")
        .set_index("start_station_name")[["start_lat", "start_lng"]]
    )

    return points.join(
        departures(d).rename("Departures")
    ).sort_values("Departures", ascending=False)
