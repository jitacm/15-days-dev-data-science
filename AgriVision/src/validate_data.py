"""Report consistency problems in the raw AgriVision files without changing them."""

from load_data import load_climate_data, load_crop_data

KEY = ["state", "district", "agricultural_year", "season"]


def check_crops(crops):
    """Count rows that break basic expectations for crop records."""
    return {
        "exact duplicate rows": int(crops.duplicated().sum()),
        "irrigated area above cultivated area": int(
            (crops["irrigated_area_hectares"] > crops["cultivated_area_hectares"]).sum()
        ),
        "negative production": int((crops["production_tonnes"] < 0).sum()),
    }


def check_climate(climate):
    """Count rows that break basic expectations for weather records."""
    average = climate["average_temperature_celsius"]
    humidity = climate["average_humidity"].dropna()
    return {
        "duplicate state/district/year/season keys": int(climate.duplicated(KEY).sum()),
        "temperature order (min <= average <= max) broken": int(
            ((climate["minimum_temperature_celsius"] > average)
             | (average > climate["maximum_temperature_celsius"])).sum()
        ),
        "humidity outside 0-100": int((~humidity.between(0, 100)).sum()),
    }


if __name__ == "__main__":
    for title, report in (("Crop checks", check_crops(load_crop_data())),
                          ("Climate checks", check_climate(load_climate_data()))):
        print(title)
        for name, count in report.items():
            print(f"  {name}: {count}")
