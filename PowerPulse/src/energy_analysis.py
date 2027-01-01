"""Energy analysis for PowerPulse."""

from .time_series import unique_minutes


def energy(power):
    """Minute-average kW to interval kWh."""
    return power / 60


def summary(d):
    v = unique_minutes(d)
    a = v.Global_active_power
    return {
        "Measured · kWh": energy(a).sum(min_count=1),
        "Mean · kW": a.mean(),
        "Voltage · V": v.Voltage.mean(),
        "Peak · kW": a.max(),
    }
def detect_hourly_anomalies(hourly):
    """Flag unusually high hourly energy using IQR."""
    result = hourly.copy()
    values = result["Energy (kWh)"].dropna()

    if len(values) < 4:
        result["Anomaly"] = False
        result["Upper Threshold (kWh)"] = None
        return result

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    threshold = q3 + 1.5 * iqr

    result["Upper Threshold (kWh)"] = threshold
    result["Anomaly"] = (
        result["Energy (kWh)"] > threshold
    ).fillna(False)

    return result
