"""Load duration analysis for PowerPulse.

The curve ranks valid active-power readings from highest to lowest. Duration
is expressed as the percentage of valid observed minutes at or above each
rank; missing minutes are not imputed.
"""

import numpy as np
import pandas as pd


DEFAULT_THRESHOLDS = (1, 2, 3, 4, 5, 6)


def _valid_power(power):
    """Return finite numeric power readings, excluding missing and invalid values."""
    values = pd.to_numeric(pd.Series(power), errors="coerce").to_numpy(dtype=float)
    return values[np.isfinite(values)]


def load_duration_curve(power):
    """Build a descending load duration curve from active-power readings in kW.

    Each point's duration is its one-based rank divided by the number of valid
    readings, expressed as a percentage. Empty or entirely invalid input
    returns an empty DataFrame with the documented columns.
    """
    values = np.sort(_valid_power(power))[::-1]
    columns = ["Duration (%)", "Active power (kW)"]
    if values.size == 0:
        return pd.DataFrame(columns=columns)
    duration = np.arange(1, values.size + 1, dtype=float) / values.size * 100
    return pd.DataFrame(
        {"Duration (%)": duration, "Active power (kW)": values}
    )


def demand_summary(power, thresholds=DEFAULT_THRESHOLDS):
    """Summarize demand in kW and the share of valid readings meeting thresholds.

    Duration percentages use the count of finite, non-missing observations as
    the denominator. Empty input returns NaN for all numeric statistics.
    """
    values = _valid_power(power)
    if values.size:
        result = {
            "Peak demand (kW)": float(values.max()),
            "Average demand (kW)": float(values.mean()),
            "Minimum demand (kW)": float(values.min()),
            "Valid readings": int(values.size),
        }
    else:
        result = {
            "Peak demand (kW)": np.nan,
            "Average demand (kW)": np.nan,
            "Minimum demand (kW)": np.nan,
            "Valid readings": 0,
        }
    for threshold in thresholds:
        threshold = float(threshold)
        result[f"Duration ≥ {threshold:g} kW (%)"] = (
            float(np.count_nonzero(values >= threshold) / values.size * 100)
            if values.size
            else np.nan
        )
    return result
