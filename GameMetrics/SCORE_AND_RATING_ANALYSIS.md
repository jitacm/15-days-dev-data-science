# GameMetrics – Score Disagreement & Age Rating Analysis

## 1. Critic vs. User Score Disagreement (0–100 Scale)
- **Matched records (both scores present):** 9,670
- **Mean signed gap (critic - user):** 0.00
- **Mean absolute gap:** 7.48

### Top 5 Largest Disagreements
| Game ID | Game Name | Platform | Genre | Critic Score | User Score (0–100) | Gap |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| G01925 | Hollow Compass - Tactics | Handheld | Simulation | 72.0 | 36.0 | +36.0 |
| G02775 | Neon Crown - Expedition | Console | Action | 72.0 | 38.0 | +34.0 |
| G09998 | Iron Dunes - Expedition | Console | Sports | 52.0 | 85.0 | -33.0 |
| G09704 | Silver Reef - Stories | Mobile | RPG | 60.0 | 93.0 | -33.0 |
| G01745 | Iron Station - Legends | Console | RPG | 53.0 | 86.0 | -33.0 |

### Average Absolute Disagreement by Genre
- **Strategy:** 7.62 (1,190 games)
- **Sports:** 7.54 (1,230 games)
- **Adventure:** 7.50 (1,211 games)
- **RPG:** 7.50 (1,237 games)
- **Racing:** 7.50 (1,197 games)
- **Puzzle:** 7.48 (1,233 games)
- **Action:** 7.34 (1,224 games)
- **Simulation:** 7.33 (1,148 games)

## 2. User Score Spread by Review Volume (Quartiles)
Games with more user reviews tend to have higher average scores and slightly narrower score spread (lower standard deviation):
- **Low:** 2,526 games | Mean **64.69** | Std **14.91** | Range 17.0–100.0
- **Medium-Low:** 2,525 games | Mean **67.74** | Std **14.67** | Range 15.0–100.0
- **Medium-High:** 2,522 games | Mean **70.24** | Std **14.42** | Range 28.0–100.0
- **High:** 2,523 games | Mean **74.62** | Std **14.21** | Range 27.0–100.0

## 3. Age Rating Distribution Across Genres
- **Recorded age ratings:** 10,059 (missing: 441)
- **Action** is the only genre containing **16+** (**24.5%**) and **18+** (**24.6%**) titles, with **0.0%** rated `All`.
- All other 7 genres (*Adventure, Puzzle, RPG, Racing, Simulation, Sports, Strategy*) are evenly distributed strictly among **All**, **7+**, and **12+** ratings (~31.4%–35.0% each).

## 4. Generated Outputs
- **Script:** `src/score_and_rating_analysis.py`
- **Charts:**
  - `reports/figures/score_disagreement_by_genre.png`
  - `reports/figures/age_rating_by_genre.png`
