# PowerPulse · source notes

### Individual Household Electric Power Consumption · Hébrail & Bérard (2006), UCI

[Source](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption) · [Download request](https://archive.ics.uci.edu/static/public/235/individual+household+electric+power+consumption.zip)

| Snapshot property | Value |
|---|---|
| Retrieved (UTC) | 2026-12-29 |
| Coverage | 16 December 2006 17:24 to 16 March 2007 17:23 |
| Shape | 129,600 records × 9 columns |
| Raw file | `household_power_consumption.txt` · 8,367,811 bytes |
| Format | ZIP → semicolon TXT |
| SHA-256 | `49a3bde7b6a87e50ef12c66775f418bdc10878022599472f2fe218080ff5dccd` |

First 129,600 consecutive minute rows from the semicolon text file in the UCI ZIP. This spans 90 days from a mid-day start, with partial first and last calendar days.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [DOI](https://doi.org/10.24432/C58K54). Continuous excerpt of the original measurements.

Active power uses kW. UCI labels reactive power in kilowatts in its documentation. It stays separate from active energy. The three minute channels record Wh for kitchen, laundry and water heating with air conditioning.

### Data dictionary

| Field | Type | Meaning | Unit | Example | If missing |
| --- | --- | --- | --- | --- | --- |
| Date | date/time | Observation date | DD/MM/YYYY | 16/12/2006 | Unknown, excluded from calculation |
| Time | date/time | Minute start | HH:MM:SS | 17:24:00 | Unknown, excluded from calculation |
| Global_active_power | number | Mean active power | kW | 4.216 | Unknown, excluded from calculation |
| Global_reactive_power | number | Mean reactive power | kW as labeled by UCI | 0.418 | Unknown, excluded from calculation |
| Voltage | number | Mean voltage | V | 234.840 | Unknown, excluded from calculation |
| Global_intensity | number | Mean current | A | 18.400 | Unknown, excluded from calculation |
| Sub_metering_1 | number | Kitchen energy | Wh | 0.000 | Unknown, excluded from calculation |
| Sub_metering_2 | number | Laundry energy | Wh | 1.000 | Unknown, excluded from calculation |
| Sub_metering_3 | number | Water heater and AC energy | Wh | 17.000 | Unknown, excluded from calculation |

Examples come from the distributed snapshot. Text identifiers retain leading zeros. Empty strings and explicit markers such as `?`, `None` and `null` are treated as missing on a copy. Unknown measurements never imply zero. The dictionary describes analytical types. Raw storage uses strings.

### Interpretation boundaries

One household in France cannot represent a population. Gaps reduce measured energy. Clock labels are taken as given without daylight saving adjustments. Meter channels cover only some circuits. Avoid personal inference from individual records. Source revisions can change a repeat download.

## Reproduction

From `PowerPulse/` run `python download_data.py`. With existing data the script checks schema and the saved digest. To repeat the acquisition use an isolated copy without `data/raw/household_power_consumption.txt`. The script downloads to a temporary directory and creates a new file exclusively after successful parsing. It leaves the distributed original untouched. Compare the new `metadata/snapshot.json` with the original for query, UTC retrieval date, shape, bytes and checksum. The dictionary in `metadata/fields.csv` documents the release snapshot. Derived exports belong in `processed/`.

Combine day-first date and clock, coerce invalid measurements to missing and sort by timestamp. For repeated timestamps the first row supplies the interval. Totals require a valid observation. Coverage in each bin uses 60 or 1,440 possible minutes. The overview uses the span between selected timestamps.
