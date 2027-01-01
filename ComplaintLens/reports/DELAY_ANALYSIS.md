# ComplaintLens — Routing Delay & Timely-Response Analysis

## Objective
Measure the routing delay (in calendar days) between `Date received` and `Date sent to company`, and compare average delays and timely-response rates across `Product` categories and `Submitted via` channels using `ComplaintLens/data/raw/consumer_complaints.csv`.

## Method
- Reuses `data_loader.load()` and `preprocessing.clean()` to normalize null markers (`""`, `"?"`, `"None"`, `"null"`) and parse ISO-8601 timestamps into `date` and `sent`.
- Drops rows with missing or invalid timestamps and excludes records with negative delays (`sent < date`).
- Computes `delay_days = (sent - date).dt.days` and treats `Timely response? == "yes"` (case-insensitive) as timely.
- Aggregates `complaint_count`, `mean_delay_days`, `median_delay_days`, `max_delay_days`, and `timely_rate_pct` by `Product` and by `Submitted via`.

## Usage
From the `ComplaintLens/` directory:

```bash
python src/delay_analysis.py
python -m unittest discover -s tests
