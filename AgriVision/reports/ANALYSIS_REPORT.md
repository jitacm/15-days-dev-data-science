# AgriVision – Climate & Crop Production Analysis Report

**Challenge:** JIT ACM 15 Days Dev Challenge 2026 (Day 4 – Data Science Track)  
**Issue:** Closes #35  
**Contributor:** Dimpal Girhe (`@shanugirhe-netizen`)

## Overview
This contribution adds a modular data validation and statistical profiling pipeline for the **AgriVision** dataset without modifying raw data files.

## Files Added
1. **`src/climate_crop_analysis.py`**
   - Automatically locates and loads the CSV/Excel dataset from `data/raw/` or `data/processed/`.
   - Audits dataset shape, duplicate rows, and missing-value percentages.
   - Detects numeric outliers using the **1.5 × IQR** rule.
   - Exports descriptive statistics to `data/processed/agrivision_summary_stats.csv` and prints strong pairwise correlations (`|r| >= 0.5`).

2. **`src/data_validator.py`**
   - Reusable validation helpers to check empty datasets, required columns, duplicate rows, and numeric column ranges/null counts.

3. **`reports/ANALYSIS_REPORT.md`**
   - Documents the workflow and reproduction commands.

## How to Run
```bash
# 1. Validate dataset structure and numeric ranges
python AgriVision/src/data_validator.py

# 2. Run full quality audit, outlier detection, and statistical summary export
python AgriVision/src/climate_crop_analysis.py
