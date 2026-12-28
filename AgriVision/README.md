![AgriVision banner](assets/banner.png)
# AgriVision – Agricultural Production and Climate Analysis

**JIT ACM 15 Days Dev Challenge 2026 · Data Science**

[Overview](#overview) · [Dataset](#dataset) · [Dictionary](#dictionary) · [Installation](#installation) · [Analysis](#analysis-coverage) · [Contributions](#contributions)

## Overview

A district may report several crops during a season but share the same rainfall measurement across them. This project keeps agricultural production and climate observations in separate tables so the unit of observation remains clear. A careful join matters as much as a well-labelled chart.

### Problem statement

Agricultural productivity varies across geographical regions due to rainfall, temperature, seasonal conditions, cultivation area and irrigation availability. This project combines agricultural production records with climate data to explore relationships between environmental conditions and crop productivity. It provides practical experience in working with multiple datasets, data integration, cleaning and exploratory analysis.

### Objectives

- Identify reporting units.
- Standardize state, district and season labels.
- Check climate key uniqueness.
- Audit matching coverage.
- Compare seasonal agricultural production.
- Explore crop-specific variation.
- Document data and weather assumptions.

### Real-world applications

Agricultural researchers could audit reporting coverage and regional planners could compare land use across seasons. Comparisons should include record coverage so differences in reporting are not mistaken for differences in measurements.

### Technology stack

| Technology | Role |
|---|---|
| Python 3.10+ and pathlib | Run scripts and resolve portable paths |
| CSV and Pandas | Store, load and inspect tabular observations |
| NumPy | Support numerical comparisons |
| Matplotlib and Seaborn | Prepare visualizations |
| Jupyter and ipykernel | Run Python cells alongside written interpretation |

## Existing functionality

AgriVision includes an agricultural production and climate analysis workflow using Python, Pandas, NumPy, Matplotlib and Seaborn.

The reusable data loader (`src/load_data.py`) loads crop production and climate datasets separately while preserving the original raw files.

The Jupyter notebook (`notebooks/AgriVision.ipynb`) includes:

- Data quality inspection and missing-value analysis.
- Duplicate record identification.
- Standardization of state, district and season labels.
- Validated many-to-one integration of crop and climate datasets.
- Unmatched record analysis and join quality assessment.
- Crop yield calculation in tonnes per hectare.
- Seasonal production and rainfall analysis.
- Crop-specific rainfall and yield correlation.
- Statistical comparisons and interpretation.

Three visualizations are generated and stored in `reports/figures/`:

- `production_by_season.png`
- `seasonal_rainfall_distribution.png`
- `rainfall_vs_yield_top_crop.png`

All findings are exploratory. Since the datasets are synthetic, observed associations should not be interpreted as causal relationships or real-world agricultural recommendations.

## Dataset

- **crop_production.csv** contains 15,907 records and 12 columns.
- **climate_data.csv** contains 5,250 records and 13 columns.

These are synthetic teaching datasets. No external collection or source URL applies. The CSV files are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) for copying, adaptation and redistribution. All files use UTF-8, comma separators and a header row.

The climate grid covers 50 districts across ten Indian states and three seasons in each start year from 1990 through 2024. Regional and seasonal factors shape rainfall and temperature. Three distinct crops are drawn per cell from seasonal lists. Area, crop type, irrigation, year and rainfall influence tonnage. Long crops are assigned to a reporting season.

Kharif, Rabi and Summer denote monsoon, cool and hot reporting seasons. Conventional and Integrated are broad management labels. Soil is a regional proxy drawn from Black, Alluvial, Red, Sandy and Laterite.

Match state, district, agricultural_year and season together. Expect multiple crop reports to reference one climate row. Check key uniqueness and unmatched rows before comparing measurements.

## Dictionary

Types describe intended values after parsing. A dash denotes a label, identifier or calendar field. Examples come from the raw files.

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

## Data quality challenges

An empty CSV field indicates an unknown or inapplicable value. Preserve the distinction from numeric zero.

District and crop spellings may contain extra spaces or mixed case. Irrigation area, fertilizer quantity and humidity may be unreported.

The climate key is unique. Crop observations may repeat, and spelling differences can prevent exact matches. Agricultural years are integer start years. No exact planting or harvest dates are recorded.

Exact copies were appended to about 1% of the crop observations. During analysis, 157 exact duplicate crop rows were identified. These records were retained rather than silently removed.

## Project structure

```text
AgriVision/
├── assets/
│   └── banner.png
├── data/
│   ├── raw/
│   │   ├── crop_production.csv
│   │   └── climate_data.csv
│   ├── processed/
│   │   └── .gitkeep
│   └── DATASET.md
├── notebooks/
│   └── AgriVision.ipynb
├── reports/
│   └── figures/
│       ├── production_by_season.png
│       ├── seasonal_rainfall_distribution.png
│       ├── rainfall_vs_yield_top_crop.png
│       └── .gitkeep
├── src/
│   └── load_data.py
├── requirements.txt
├── README.md
└── CONTRIBUTING.md
```

The banner in `assets` illustrates the project. The raw directory holds the original source observations. The dataset guide explains their origins and field definitions. Derived CSV files can be stored in `data/processed`, while generated charts are stored in `reports/figures`. The `.gitkeep` files preserve the directory structure in version control. The notebook contains the investigation, and the script provides reusable input checks.

## Installation

From the project directory, create an isolated environment with Python 3.10 or later and pip.

```bash
python -m venv venv
```

Activate in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## How to run

Run the loader and launch Jupyter:

```bash
python src/load_data.py
jupyter notebook
```

Open [the notebook](notebooks/AgriVision.ipynb), select the environment's Python kernel and run the cells in order. The data files work offline after installation. If imports fail, check which Python interpreter the notebook kernel uses.

### Notebook walkthrough

1. Review the problem statement, objectives and dataset documentation.
2. Load crop production and climate datasets and inspect their dimensions, columns and data types.
3. Examine missing values, duplicate records and category inconsistencies.
4. Normalize state, district and season labels and evaluate unmatched join keys.
5. Validate the many-to-one merge and compare production totals before and after integration.
6. Calculate crop yield and examine seasonal production, rainfall patterns and crop-specific rainfall-yield relationships.
7. Review statistical findings, generated visualizations, conclusions and limitations.

## Analysis coverage

The completed analysis covers:

- Data quality, missing values and duplicate records.
- State, district and season label normalization.
- Exact and normalized join matching rates.
- Production total reconciliation after merging.
- Crop yield calculation in tonnes per hectare.
- Seasonal production and rainfall distributions.
- Crop-specific rainfall and yield correlations.
- Statistical summaries and validation checks.

### Join validation results

- Crop records: 15,907.
- Exact matches before label normalization: 15,341.
- Exact matching rate before normalization: approximately 96.44%.
- Matches after label normalization: 15,907.
- Unmatched records after normalization: 0.
- Exact duplicate crop rows identified: 157.

The climate dataset has unique matching keys, allowing a validated many-to-one merge. Climate summaries use unique climate observations to avoid counting the same rainfall measurement multiple times when several crop records refer to one climate key.

### Generated visualizations

The notebook generates three figures:

1. Seasonal agricultural production comparison.
2. Seasonal rainfall distribution.
3. Rainfall versus yield for the selected top crop.

The figures are saved in `reports/figures/`.

### Completed deliverables

- A reproducible agricultural production and climate analysis notebook.
- Data quality and join validation checks.
- Crop yield and seasonal analysis.
- Three generated visualizations.
- Documented assumptions, findings and limitations.

### Further exploration

- Compare district-level yield variation within each season.
- Investigate regional differences in agricultural production.
- Explore additional relationships between climate variables and crop yield.
- Evaluate alternative approaches to handling missing observations.

### Current limitations and ethical use

Multiple crop rows can refer to the same climate observation. Counting rainfall once per crop can distort regional summaries. Simulated associations cannot establish causality or guide planting decisions. Keep private records out of this exercise. The simulation reflects design assumptions and cannot establish how a real organization or population behaves.

### Future enhancements

Consider exporting processed records while retaining both source IDs. A linked export with provenance could help other contributors reproduce the analysis. Document inputs and include an example that another contributor can reproduce.

## Contributions

- **Beginner** — agricultural data cleaning, climate data cleaning, missing value handling, duplicate record detection.
- **Intermediate** — standardization of district names, agricultural year validation, climate measurement validation, dataset merging.
- **Advanced** — join quality assessment, correlation heatmaps, geographic visualizations, agricultural dashboard.

See [CONTRIBUTING.md](CONTRIBUTING.md) for all 36 opportunities and the pull request workflow. Multiple analyses, scripts, charts and original proposals are welcome.

### Testing and validation

Before submitting changes:

- Restart the notebook kernel and run all cells in order.
- Check raw dimensions against the dataset documentation.
- Check irrigated land against planted area.
- Test duplicate climate keys and unmatched district spellings.
- Verify temperature ordering and retain crop IDs.
- Run the loader and confirm that no raw files changed.

### Dataset documentation and references

The [dataset guide](data/DATASET.md) records the simulation assumptions, seed, field definitions and reuse terms. The original AgriVision banner is decorative.

For implementation details, see [Python](https://docs.python.org/3/), [Pandas](https://pandas.pydata.org/docs/), [NumPy](https://numpy.org/doc/), [Matplotlib](https://matplotlib.org/stable/), [Seaborn](https://seaborn.pydata.org/) and [Jupyter](https://docs.jupyter.org/).