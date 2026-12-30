# UrbanFlow · source notes

### Citi Bike NYC Trip Histories · Lyft Bikes and Scooters, LLC

[Source](https://citibikenyc.com/system-data) · [Download request](https://s3.amazonaws.com/tripdata/202505-citibike-tripdata.zip)

| Snapshot property | Value |
|---|---|
| Retrieved (UTC) | 2026-12-29 |
| Coverage | 30 April to 31 May 2025 (the May release includes April starts) |
| Shape | 72,094 records × 13 columns |
| Raw file | `citibike_trips.csv` · 14,072,518 bytes |
| Format | Zipped monthly CSV parts → CSV |
| SHA-256 | `805babddc5746201cce60d7b5e4a5a51352be4c4050ddba352dda292f3c566d0` |

NYC May 2025 monthly ZIP. Read each CSV in filename order, keeping row 1 and every 60th row thereafter in each part. Preserve the header and original records.

[Citi Bike Data Sharing Policy](https://citibikenyc.com/data-sharing-policy). Included as source material for this noncommercial educational analysis only. Standalone redistribution is restricted. No endorsement is implied.

Station coordinates are decimal degrees. IDs are labels even when they resemble decimals. Local times retain the precision of the trip export.

### Data dictionary

| Field | Type | Meaning | Unit | Example | If missing |
| --- | --- | --- | --- | --- | --- |
| ride_id | text | Ride identifier | — | 9DD48ABED65F7015 | Unreported or inapplicable |
| rideable_type | text | Bicycle category | — | classic_bike | Unreported or inapplicable |
| started_at | date/time | Departure clock | local time | 2025-05-04 14:19:21.329 | Unknown, excluded from calculation |
| ended_at | date/time | Arrival clock | local time | 2025-05-04 14:24:15.721 | Unknown, excluded from calculation |
| start_station_name | text | Origin name | — | W Broadway & Spring St | Unreported or inapplicable |
| start_station_id | text | Origin code | — | 5569.06 | Unreported or inapplicable |
| end_station_name | text | Destination name | — | Lafayette St & Grand St | Unreported or inapplicable |
| end_station_id | text | Destination code | — | 5422.09 | Unreported or inapplicable |
| start_lat | number | Origin latitude | degrees | 40.72494672359416 | Unknown, excluded from calculation |
| start_lng | number | Origin longitude | degrees | -74.00165855884552 | Unknown, excluded from calculation |
| end_lat | number | Arrival latitude | degrees | 40.72028 | Unknown, excluded from calculation |
| end_lng | number | Arrival longitude | degrees | -73.99879 | Unknown, excluded from calculation |
| member_casual | text | Membership class | — | member | Unreported or inapplicable |

Examples come from the distributed snapshot. Text identifiers retain leading zeros. Empty strings and explicit markers such as `?`, `None` and `null` are treated as missing on a copy. Unknown measurements never imply zero. The dictionary describes analytical types. Raw storage uses strings.

### Interpretation boundaries

Departures reflect sampled ride starts, never dock inventory. Ordering can bias systematic samples. A station name can span multiple docks. Clock times are local and have no timezone offset. Avoid personal inference from individual records. Source revisions can change a repeat download.

## Reproduction

From `UrbanFlow/` run `python download_data.py`. With existing data the script checks schema and the saved digest. To repeat the acquisition use an isolated copy without `data/raw/citibike_trips.csv`. The script downloads to a temporary directory and creates a new file exclusively after successful parsing. It leaves the distributed original untouched. Compare the new `metadata/snapshot.json` with the original for query, UTC retrieval date, shape, bytes and checksum. The dictionary in `metadata/fields.csv` documents the release snapshot. Derived exports belong in `processed/`.

Parse ISO start and end clocks independently. The overview counts all selected rows and shows invalid timestamps and negative intervals separately. Valid trips include zero minutes. Group valid rows by local hour, weekday and membership. Rank named origins by departures and use the first valid latitude and longitude for each name.
