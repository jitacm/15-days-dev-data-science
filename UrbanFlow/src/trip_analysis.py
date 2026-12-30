"""Trip analysis for UrbanFlow."""

from .station_analysis import departures


def valid(d):
    return d.loc[d.minutes.notna()]


def memberships(d):
    return valid(d).member_casual.value_counts(dropna=False)


def hourly(d):
    return valid(d).date.dt.hour.value_counts().reindex(range(24), fill_value=0)


def weekdays(d):
    return (
        valid(d)
        .date.dt.day_name()
        .value_counts()
        .reindex(
            "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split(),
            fill_value=0,
        )
    )


def summary(d):
    v = valid(d)
    return {
        "Valid trips": len(v),
        "Mean · min": v.minutes.mean(),
        "Start stations": len(departures(v)),
        "Recorded rows": len(d),
    }
