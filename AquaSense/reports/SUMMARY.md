# AquaSense Water Quality Analysis Summary

## 1. Overview
This report summarizes the data cleaning, exploratory analysis, seasonal trend evaluation, and data quality scoring performed on the **AquaSense** dataset (`water_quality.csv`).

## 2. Data Quality & Cleaning Findings
- **Duplicate Removal & Standardization:** Removed duplicate records and standardized location names, water source labels, and mixed-format dates (`format="mixed", dayfirst=True`).
- **Top Columns with Missing Values (Raw Audit):**
  - `temperature_celsius`: 226 missing
  - `ph`: 211 missing
  - `sulphate_mg_l`: 197 missing
- **Outlier Detection:** Applied within-source IQR flagging so extreme values are flagged relative to each water source type rather than globally.
- **Outputs Generated:**
  - `data/processed/water_quality_clean.csv` — Cleaned dataset preserving the raw file unchanged.
  - `data/processed/data_quality_scores.csv` — District and water-source completeness/quality scoring (0–100 scale).
  - `data/processed/seasonal_summary.csv` — Seasonal aggregates across water quality metrics.

## 3. Seasonal & Correlation Analysis
- Ran `src/seasonal_analysis.py` to group cleaned records into Indian weather seasons (**Winter**, **Summer**, **Monsoon**, **Post-Monsoon**).
- Exported seasonal count, mean, and median metrics to `data/processed/seasonal_summary.csv` and logged parameter correlations (including pH, turbidity, hardness, solids, and conductivity where available).

## 4. Visual Insights
![pH Distribution](figures/ph_distribution.png)

![Turbidity by Source](figures/turbidity_by_source.png)

## 5. How to Reproduce
```bash
python AquaSense/src/clean_data.py
python AquaSense/src/seasonal_analysis.py
