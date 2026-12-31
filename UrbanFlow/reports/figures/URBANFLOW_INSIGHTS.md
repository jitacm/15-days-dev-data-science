# UrbanFlow Insights Report

Automated executive summary generated from processed UrbanFlow trip data.

## 1. Key Highlights
- **Total rows audited:** 72,094
- **Fastest segment:** `electric_bike` on `long (>3 km)` trips (**13.70 km/h** avg)
- **Most common segment:** `electric_bike` on `commute (1-3 km)` trips (**35.37%** of valid trips)

## 2. Data Quality & Duration Anomalies

![Data Quality & Anomalies](figures/anomaly_overview.png)

| Metric | Count | Percentage |
| --- | ---: | ---: |
| `total_rows` | 72,094 | 100.00% |
| `duplicate_ride_ids` | 0 | 0.00% |
| `invalid_timestamp_values` | 0 | 0.00% |
| `non_positive_duration_trips` | 0 | 0.00% |
| `short_trips_under_1_min` | 0 | 0.00% |
| `extreme_trips_over_24_hours` | 17 | 0.02% |
| `missing_start_station_name` | 26 | 0.04% |
| `missing_end_station_name` | 209 | 0.29% |
| `rows_with_missing_coords` | 235 | 0.33% |
| `rows_with_zero_coords` | 0 | 0.00% |

## 3. Speed & Distance Efficiency

![Speed by Distance Bucket](figures/speed_by_bucket.png)

![Trip Share by Distance Bucket](figures/trip_share_by_bucket.png)

| Distance Bucket | Rideable Type | Trips | Avg Duration (min) | Avg Distance (km) | Avg Speed (km/h) | Share (%) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `micro (<1 km)` | `classic_bike` | 9,493 | 7.48 | 0.56 | 7.92 | 13.21% |
| `micro (<1 km)` | `electric_bike` | 12,234 | 7.17 | 0.62 | 9.74 | 17.03% |
| `commute (1-3 km)` | `classic_bike` | 9,585 | 13.86 | 1.73 | 9.17 | 13.34% |
| `commute (1-3 km)` | `electric_bike` | 25,420 | 10.46 | 1.82 | 12.30 | 35.37% |
| `long (>3 km)` | `classic_bike` | 2,910 | 30.13 | 4.52 | 10.15 | 4.05% |
| `long (>3 km)` | `electric_bike` | 12,217 | 23.15 | 4.83 | 13.70 | 17.00% |
