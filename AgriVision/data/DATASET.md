# AgriVision data guide

Original synthetic teaching data for AgriVision. No external collection or source URL applies. The CSV files are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) for copying, adaptation and redistribution. All files use UTF-8, comma separators and a header row.

Use these records to practice comparing crop and season while tracking changes in coverage.

- **crop_production.csv** contains 15,907 records and 12 columns.
- **climate_data.csv** contains 5,250 records and 13 columns.

## Design and assumptions

The simulation uses Python's seeded random stream with seed **314**. The climate grid covers 50 districts across ten Indian states and three seasons in each start year from 1990 through 2024. Regional and seasonal factors shape rainfall and temperature. Three distinct crops are drawn per cell from seasonal lists. Area, crop type, irrigation, year and rainfall influence tonnage. Long crops are assigned to a reporting season. Row order is shuffled. The seed documents the original simulation and the bundled files are the reference snapshot.

## Categories and time

Kharif, Rabi and Summer denote monsoon, cool and hot reporting seasons. Conventional and Integrated are broad management labels. Soil is a regional proxy drawn from Black, Alluvial, Red, Sandy and Laterite. Match state, district, agricultural_year and season together. Expect many crop reports to reference a climate row. Check key uniqueness and unmatched rows before comparing measurements. Agricultural years are integer start years. No exact planting or harvest dates are recorded. A dash in the unit column indicates an identifier, label or calendar value. Examples show populated entries. Pandas may initially represent dates as text and nullable integers as decimals.

## Schema

### crop_production.csv

| Column | Expected type | Meaning | Unit | Example |
|---|---|---|---|---|
| `record_id` | text | Crop report code | — | F13722 |
| `state` | text | Reporting state | — | Tamil Nadu |
| `district` | text | Reporting district | — | Thanjavur |
| `agricultural_year` | integer | Season cycle start | year | 2009 |
| `season` | text | Reporting window | — | Summer |
| `crop_name` | text | Reported crop | — | sugarcane |
| `cultivated_area_hectares` | decimal | Planted land | ha | 762.35 |
| `production_tonnes` | decimal | Harvested mass | t | 60956.62 |
| `irrigated_area_hectares` | decimal | Watered portion of land | ha | 431.09 |
| `soil_type` | text | Dominant soil class | — | Red |
| `farming_method` | text | Management category | — | Conventional |
| `fertilizer_usage_kg` | decimal | Total fertilizer applied | kg | 133861.99 |

### climate_data.csv

| Column | Expected type | Meaning | Unit | Example |
|---|---|---|---|---|
| `climate_id` | text | Weather record code | — | C04966 |
| `state` | text | Reporting state | — | Odisha |
| `district` | text | Reporting district | — | Ganjam |
| `agricultural_year` | integer | Season cycle start | year | 2000 |
| `season` | text | Reporting window | — | Rabi |
| `average_temperature_celsius` | decimal | Season mean | °C | 25.1 |
| `maximum_temperature_celsius` | decimal | Season high | °C | 35.88 |
| `minimum_temperature_celsius` | decimal | Season low | °C | 14.32 |
| `rainfall_mm` | decimal | Seasonal precipitation | mm | 77.12 |
| `average_humidity` | decimal | Mean relative humidity | % | 46.37 |
| `rainy_days` | integer | Days with rain | days | 5 |
| `sunshine_hours` | decimal | Mean daily sunshine | h/day | 8.5 |
| `wind_speed_kmh` | decimal | Mean wind speed | km/h | 5.28 |

## Blanks and deliberate quality issues

An empty CSV field indicates an unknown or inapplicable value. Preserve the distinction from numeric zero. District and crop spellings may contain extra spaces or mixed case. Irrigation area, fertilizer quantity and humidity may be unreported.

The climate key is unique. Crop observations may repeat, and spelling differences can prevent exact matches. Agricultural years are integer start years. No exact planting or harvest dates are recorded.

Exact copies were appended to about 1% of the crop observations. During analysis, 157 exact duplicate crop rows were identified. These records were retained rather than silently removed. Investigate extreme values before excluding them. Review unfamiliar categories against the vocabulary before treating them as invalid.

## Cleaning and validation

The analysis standardizes state, district and season labels by trimming whitespace and normalizing case while retaining the original raw datasets unchanged.

Crop and climate records are linked using state, district, agricultural_year and season. The climate dataset contains unique matching keys, allowing a validated many-to-one merge.

Before label normalization, 15,341 of 15,907 crop records matched climate records. After normalization, all 15,907 records matched.

The analysis also checks missing values, exact duplicate crop records, unmatched keys, production totals before and after merging, temperature ordering and irrigation-area bounds.

Yield is calculated as production in tonnes divided by cultivated area in hectares, with checks for non-positive cultivated area.

Climate summaries use unique climate observations to avoid counting the same rainfall measurement multiple times when several crop records refer to one climate key.

## Load and preserve

Run `python src/load_data.py` from the project root. For a Python session in that directory use

```python
from src.load_data import load_crop_data, load_climate_data

crops = load_crop_data()
climate = load_climate_data()
```

Leave [raw inputs](raw/) unchanged. Save derived tables under [processed](processed/) and document source columns, exclusions and transformation order.

## Interpretation and privacy

Three crop rows can refer to the same climate observation. Counting rainfall once per crop can distort regional summaries. Simulated associations cannot establish causality or guide planting decisions. Never join identifiers to personal information. Label published summaries as synthetic and include coverage limits. See the [project guide](../README.md).
