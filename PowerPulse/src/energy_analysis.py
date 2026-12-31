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
