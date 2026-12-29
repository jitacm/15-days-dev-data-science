# GameMetrics – Basic Data Overview Report

**Challenge:** JIT ACM 15 Days Dev Challenge 2026 (Day 5 – Data Science Track)  
**Contributor:** Dimpal Girhe (`@shanugirhe-netizen`)

## Summary
This contribution adds a beginner-friendly Python script (`src/basic_stats.py`) to quickly inspect the **GameMetrics** dataset without modifying raw data files.

## What `src/basic_stats.py` Checks
- **Dataset loading:** Automatically finds the first CSV file inside `data/raw/` or `data/processed/`.
- **Shape (`df.shape`):** Displays the total number of rows and columns.
- **Duplicates (`df.duplicated().sum()`):** Counts exact duplicate rows.
- **Missing values (`df.isnull().sum()`):** Shows empty entries per column.
- **Summary statistics (`df.describe()`):** Prints count, mean, standard deviation, min, and max for numeric columns.

## How to Run
```bash
python GameMetrics/src/basic_stats.py
