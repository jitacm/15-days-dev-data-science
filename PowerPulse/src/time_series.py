"""Time series for PowerPulse."""

import pandas as pd


def unique_minutes(d):
    """Use the first row per recorded minute without imputing gaps."""
    return d.loc[d.index.notna() & ~d.index.duplicated()].sort_index()


def totals(d, freq):
    from .energy_analysis import energy

    a = unique_minutes(d).Global_active_power
    groups = energy(a).resample(freq)
    result = pd.DataFrame(
        {"Energy (kWh)": groups.sum(min_count=1), "Minutes observed": groups.count()}
    )
    result["Coverage (%)"] = (
        100 * result["Minutes observed"] / {"h": 60, "D": 1440}[freq]
    )
    return result
