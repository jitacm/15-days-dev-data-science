# AquaSense – Data Quality & Analysis Report

**Challenge:** JIT ACM 15 Days Dev Challenge 2026 (Day 3 – Data Science Track)  
**Contributor:** Dimpal Girhe (`@shanugirhe-netizen`)

## Overview
This report documents the modular analysis pipeline added for the **AquaSense** water quality dataset. The workflow is split into focused, reusable scripts so contributors can run data validation and statistical profiling independently.

## Pipeline Scripts Added
1. **`src/data_quality_check.py`**
   - Automatically locates the dataset inside `data/raw/` or `data/processed/` (supports CSV and Excel).
   - Audits dataset dimensions, duplicate rows, and column-wise missing-value counts/percentages.
   - Detects numeric outliers using the standard **1.5 × IQR** rule and prints lower/upper bounds.

2. **`src/water_quality_analysis.py`**
   - Computes descriptive statistics (`count`, `mean`, `std`, `min`, quartiles, `max`, `median`, and `missing_count`) for all numeric water quality parameters.
   - Exports the summary table to `data/processed/water_quality_summary_stats.csv`.
   - Identifies and prints strong pairwise correlations (`|r| >= 0.5`).

## How to Reproduce
Run the scripts from the repository root or inside `AquaSense/`:

```bash
# Step 1: Run data quality and outlier checks
python AquaSense/src/data_quality_check.py

# Step 2: Generate summary statistics CSV and correlation report
python AquaSense/src/water_quality_analysis.py
