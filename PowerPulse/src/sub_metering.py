"""Sub metering for PowerPulse."""

from .time_series import unique_minutes


def channels(d):
    return unique_minutes(d)[["Sub_metering_1", "Sub_metering_2", "Sub_metering_3"]]


def meter_totals(d):
    return channels(d).sum(min_count=1) / 1000
