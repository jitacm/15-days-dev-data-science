# PowerPulse — Weekday vs. Weekend Peak-Load Analysis

## Objective
Compare hourly household `Global_active_power` demand between weekdays (Monday–Friday) and weekends (Saturday–Sunday) using `PowerPulse/data/raw/household_power_consumption.txt`.

## Method
- Reuses `data_loader.load()` and `preprocessing.clean()` to parse `Date`/`Time` (`%d/%m/%Y %H:%M:%S`) and convert numeric power columns while normalizing missing markers (`""`, `"?"`, `"None"`, `"null"`).
- Drops rows with invalid timestamps or missing `Global_active_power`.
- Extracts `hour` (0–23) and classifies each observation as `Weekday` (`dayofweek < 5`) or `Weekend` (`dayofweek >= 5`).
- Aggregates `sample_count`, `mean_active_power_kw`, and `median_active_power_kw` per `(day_type, hour)` and identifies the peak-load hour for each `day_type` (breaking ties by the earliest hour).

## Usage
From the `PowerPulse/` directory:

```bash
python src/peak_load_analysis.py
python -m unittest discover -s tests
