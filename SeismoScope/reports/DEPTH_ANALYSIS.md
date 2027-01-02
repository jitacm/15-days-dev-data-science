# SeismoScope — Depth-Band & Magnitude Risk Analysis

## Objective
Classify seismic events into standard focal depth bands (`Shallow <70 km`, `Intermediate 70–300 km`, `Deep >=300 km`) and summarize magnitude distributions and major-event (`mag >= 5.0`) shares by depth band and event `type` using `SeismoScope/data/raw/earthquakes.csv`.

## Method
- Reuses `data_loader.load()` and `preprocessing.clean()` to normalize null markers (`""`, `"?"`, `"None"`, `"null"`) and convert numeric columns (`mag`, `depth`, `latitude`, `longitude`).
- Drops rows with missing `depth`/`mag` or negative `depth` values.
- Assigns each valid record to a depth band and flags events with `mag >= 5.0` as major.
- Aggregates `event_count`, `mean_mag`, `max_mag`, `mean_depth_km`, and `major_event_pct` per depth band and per `type`.

## Usage
From the `SeismoScope/` directory:

```bash
python src/depth_analysis.py
python -m unittest discover -s tests
