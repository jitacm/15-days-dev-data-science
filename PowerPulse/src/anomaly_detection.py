
"""IQR-based hourly energy anomaly detection for PowerPulse."""

import pandas as pd

from .time_series import totals


def detect_hourly_anomalies(d: pd.DataFrame) -> pd.DataFrame:
    """Identify unusually high hourly energy consumption using IQR.

    Args:
        d: Cleaned PowerPulse observations indexed by timestamp.

    Returns:
        Hourly energy values with an anomaly flag and upper IQR threshold.
        Energy is measured in kWh.
    """
    hourly = totals(d, "h").copy()

    result = hourly.loc[hourly["Energy (kWh)"].notna()].copy()

    if result.empty:
        result["Upper threshold (kWh)"] = pd.Series(dtype=float)
        result["Is anomaly"] = pd.Series(dtype=bool)
        return result

    q1 = result["Energy (kWh)"].quantile(0.25)
    q3 = result["Energy (kWh)"].quantile(0.75)
    iqr = q3 - q1

    upper_bound = q3 + (1.5 * iqr)

    result["Upper threshold (kWh)"] = upper_bound
    result["Is anomaly"] = result["Energy (kWh)"] > upper_bound

    return result
