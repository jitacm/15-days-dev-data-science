# GameMetrics – Publisher Concentration & Sales Sensitivity Analysis

## 1. Publisher Market Share
All 8 standardized publishers hold a fairly balanced share of total global sales (ranging from **11.34%** to **13.38%**):
- **Flintdock Interactive:** 390.27M copies (1,323 games, 13.38% share)
- **Cloudvale Interactive:** 386.14M copies (1,370 games, 13.24% share)
- **Tidefen Interactive:** 385.24M copies (1,386 games, 13.21% share)
- **Petalport Interactive:** 376.80M copies (1,298 games, 12.92% share)
- **Novacove Interactive:** 372.26M copies (1,290 games, 12.77% share)
- **Mistpin Interactive:** 339.15M copies (1,236 games, 11.63% share)
- **Mossgear Interactive:** 335.14M copies (1,359 games, 11.49% share)
- **Ashquill Interactive:** 330.78M copies (1,238 games, 11.34% share)

## 2. Top-Selling Releases & Studios
- **#1 Game:** *Lunar Harbour - Dawn* (PC, Racing, Flintdock Interactive) – **19.7293M** copies
- **#2 Game:** *Paper Falcon - Legends* (Console, Strategy, Cloudvale Interactive) – **15.7869M** copies
- **#3 Game:** *Broken Vale - Expedition* (Console, RPG, Novacove Interactive) – **14.6619M** copies
- **Studios with >= 20 releases:** **80** studios qualify for fair comparison. Top 3 by average sales:
  1. **Orliforge Studio 5** – 127 games, 54.654M total, **0.430M** avg
  2. **Pavoforge Studio 6** – 124 games, 50.841M total, **0.410M** avg
  3. **Orliforge Studio 6** – 125 games, 46.341M total, **0.371M** avg

## 3. Blockbuster Sensitivity (Genre Mean vs. Median)
Mean global sales are more than **2x** higher than median sales across every genre, showing strong skew from blockbuster outliers:
- **Strategy:** Mean 0.3137M vs. Median 0.1259M (Ratio: **2.4913**)
- **RPG:** Mean 0.3042M vs. Median 0.1315M (Ratio: **2.3129**)
- **Simulation:** Mean 0.2765M vs. Median 0.1198M (Ratio: **2.3071**)
- **Sports:** Mean 0.2815M vs. Median 0.1222M (Ratio: **2.3034**)
- **Racing:** Mean 0.2617M vs. Median 0.1219M (Ratio: **2.1469**, highest max at **19.7293M**)

## 4. Generated Outputs
- **Script:** `src/publisher_and_sales_analysis.py`
- **Charts:**
  - `reports/figures/publisher_market_share.png`
  - `reports/figures/genre_mean_vs_median.png`
