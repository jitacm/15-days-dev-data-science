# GameMetrics – Data Cleaning & Exploratory Analysis Summary

## 1. Data Quality Audit & Cleaning Results
- **Raw Dataset Dimensions:** 10,605 rows, 17 columns
- **Exact Duplicate Rows Removed:** 105 rows
- **Cleaned Dataset Dimensions:** 10,500 rows, 17 columns
- **Publisher Standardization:** Cleaned extra whitespace and inconsistent casing, reducing unique publisher names from **32** raw values to **8** standardized publishers.
- **Release Year Handling:** Found **441** missing `release_year` values. Converted the column to pandas nullable integer (`Int64`) so valid years remain integers without losing missing-value markers.
- **Regional Sales Reconciliation:** Verified that `north_america_sales + europe_sales + japan_sales + other_sales` matches `global_sales` rounded to 4 decimal places. **0 mismatches** found.
- **Missing Scores with Recorded Reviews:**
  - `critic_score` missing despite `critic_count > 0`: **441 rows**
  - `user_score` missing despite `user_count > 0`: **404 rows**

## 2. Generated Outputs
- **Cleaned CSV:** `data/processed/video_games_cleaned.csv`
- **Analysis Script:** `src/analyze_gamemetrics.py`
- **Visualizations:**
  - `reports/figures/regional_genre_share.png` – Stacked bar chart comparing genre share of total sales across North America, Europe, Japan, and Other regions.
  - `reports/figures/platform_releases_over_time.png` – Area chart showing platform release trends over time (**excludes 441 rows** with missing `release_year`).
  - `reports/figures/critic_vs_user_score.png` – Scatter plot comparing `critic_score` (0–100) and normalized `user_score` (scaled 0–100) with a perfect-agreement reference line. Only rows with both scores recorded are plotted.

## 3. Notes & Limitations
- Unmatched or missing ratings were preserved in the cleaned CSV and excluded only during paired score plotting so downstream analysis can apply alternative imputation strategies if needed.
- Data is synthetic and intended for exploratory analysis practice, not real-world market forecasting.
