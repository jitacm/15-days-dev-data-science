# AgriVision – Cleaning, Integration & Exploratory Analysis Summary

## 1. Objective
Combine agricultural production records (`crop_production.csv`) with historical climate observations (`climate_data.csv`) using a validated 4-key many-to-one join (`state`, `district`, `agricultural_year`, `season`) without inflating weather counts or production totals.

## 2. Data Cleaning & Validation Audit
- **Climate Data (`climate_data.csv`)**:
  - Raw rows: 5,250 | Clean rows: 5,250
  - Exact duplicates removed: 0
  - Missing values audited: `average_humidity` (240 missing)
  - Duplicate composite keys: 0
  - Out-of-range years (outside 1990–2024): 0
  - Temperature order violations (`min <= avg <= max`): 0
- **Crop Production Data (`crop_production.csv`)**:
  - Cleaned & standardized text labels (`state`, `district`, `season`, `crop_name`, `soil_type`, `farming_method`).
  - Removed exact duplicate rows and flagged invalid irrigation records (`irrigated_area_hectares > cultivated_area_hectares`) instead of silently dropping them.
  - Derived metric added: `yield_t_per_ha = production_tonnes / cultivated_area_hectares`.

## 3. 4-Key Join Match Coverage Audit
- **Join keys**: `['state', 'district', 'agricultural_year', 'season']`
- **Total crop rows**: 15,750
- **Matched (`both`)**: 15,750 (100.00%)
- **Unmatched (`left_only`)**: 0 (0.00%)
- **Production total check**:
  - Before join: 389,799,234.87 tonnes
  - After join: 389,799,234.87 tonnes
  - Difference: 0.00 tonnes (no multiplication of production totals)

## 4. Outputs Generated
- **Processed CSVs (`data/processed/`)**:
  - `crop_production_clean.csv` (15,750 rows)
  - `climate_data_clean.csv` (5,250 rows)
  - `agrivision_merged.csv` (15,750 rows)
- **Visualizations (`reports/figures/`)**:
  - `seasonal_rainfall_boxplot.png` — Generated from unique `climate_data_clean.csv` (n=5,250) to avoid triple-counting rainfall across crops.
  - `yield_vs_rainfall_top6.png` — Crop-specific yield (tonnes/ha) vs. rainfall (mm) for the top 6 crops.
  - `correlation_heatmap.png` — Correlation matrix of key production and climate variables.

## 5. How to Reproduce
```bash
python src/clean_and_merge.py
python src/visualize_agrivision.py
```