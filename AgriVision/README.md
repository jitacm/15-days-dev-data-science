![AgriVision banner](assets/banner.png)

# AgriVision – Agricultural Production and Climate Analysis

**JIT ACM 15 Days Dev Challenge 2026 · Data Science**

[Overview](#overview) · [Dataset](#dataset) · [Dictionary](#dictionary) · [Installation](#installation) · [Exploration](#exploration) · [Contributions](#contributions)

## Overview

A district may report several crops during a season but share the same rainfall measurement across them. This project puts production and weather in separate tables so the unit of observation stays visible. A careful join matters as much as a well-labelled chart.

### Problem statement

Agricultural productivity varies across geographical regions due to rainfall, temperature, seasonal conditions, cultivation area and irrigation availability. Develop a Data Science project that combines agricultural production records with historical climate datasets to explore relationships between environmental conditions and crop productivity. The project should provide participants with practical experience in working with multiple datasets, data integration, cleaning and exploratory analysis.

### Objectives

- Identify reporting units
- Normalize crop labels
- Check climate keys
- Audit match coverage
- Compare seasonal area
- Explore within-crop variation
- Document weather assumptions

### Real-world applications

Agricultural researchers could audit reporting coverage and regional planners could compare land use across seasons. In a review meeting, bring both the comparison and a count of records excluded from it. This lets readers distinguish a difference in coverage from a difference in the underlying measurements.

## Existing functionality

The [Python loader](src/load_data.py) locates input files relative to its own folder. It checks for missing files, empty tables and basic parsing errors. Separate functions load crop and climate records without joining them. The [notebook](notebooks/AgriVision.ipynb) previews the first ten rows and lists raw categories for crop_name. Later sections provide space for investigation. Running the starter leaves all input files intact.

### Technology stack

| Technology | Role |
|---|---|
| Python 3.10+ and pathlib | Run scripts and resolve portable paths |
| CSV and Pandas | Store, load and inspect tabular observations |
| NumPy | Support numerical comparisons |
| Matplotlib and Seaborn | Prepare labelled charts during exploration |
| Jupyter and ipykernel | Run Python cells alongside written interpretation |

### Data science concepts

Begin with collection assumptions and inspect the row identifiers. Plan cleaning rules for blanks and repeated records. During preprocessing, decide how to represent crop and season. Use descriptive statistics to guide exploratory data analysis, then use visualization to check whether a summary hides distinct groups. Interpret each result in terms of the rows that support it.

## Dataset

- **crop_production.csv** contains 15,907 records and 12 columns.
- **climate_data.csv** contains 5,250 records and 13 columns.

Original synthetic teaching data for AgriVision. No external collection or source URL applies. The CSV files are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) for copying, adaptation and redistribution. All files use UTF-8, comma separators and a header row.

The climate grid covers 50 districts across ten Indian states and three seasons in each start year from 1990 through 2024. Regional and seasonal factors shape rainfall and temperature. Three distinct crops are drawn per cell from seasonal lists. Area, crop type, irrigation, year and rainfall influence tonnage. Long crops are assigned to a reporting season.

Kharif, Rabi and Summer denote monsoon, cool and hot reporting seasons. Conventional and Integrated are broad management labels. Soil is a regional proxy drawn from Black, Alluvial, Red, Sandy and Laterite. Match state, district, agricultural_year and season together. Expect many crop reports to reference a climate row. Check key uniqueness and unmatched rows before comparing measurements.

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

District and crop spellings may contain extra spaces or mixed case. Irrigation area, fertilizer quantity and humidity may be unreported. The climate key is unique. Crop observations may repeat and spelling differences can prevent exact matches. Agricultural years are integer start years. No exact planting or harvest dates are recorded.Exact copies were appended to about 1% of the crop observations. Investigate extreme values before excluding them. Review unfamiliar categories against the vocabulary before treating them as invalid.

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
│       └── .gitkeep
├── src/
│   ├── load_data.py
│   └── report.py
├── tests/
│   └── test_report.py
├── requirements.txt
├── README.md
└── CONTRIBUTING.md
```

The banner in `assets` illustrates the project. The raw directory holds the source observations described in the dictionary. The dataset guide explains their origins. Keep derived CSVs in `data/processed` and charts in `reports/figures`. Both directories use `.gitkeep` to stay in version control while empty. The notebook contains the investigation, and the script provides reusable input checks. The requirements file lists dependencies. This README covers usage and the contribution guide covers review.

## Installation

From the project directory, create an isolated environment with Python 3.10 or later and pip.

```sh
python -m venv venv
```

Activate in Windows PowerShell with `.\venv\Scripts\Activate.ps1` or in Linux and macOS shells with `source venv/bin/activate`. Install the dependencies in that environment.

```sh
python -m pip install -r requirements.txt
```

## How to run

```sh
python src/load_data.py
jupyter notebook
```

Open [the notebook](notebooks/AgriVision.ipynb), select the environment’s Python kernel and run the cells in order. The data files work offline after installation. If imports fail, check which Python the kernel uses.

### Annual crop report

```sh
python src/report.py 2020
python src/report.py 2020 --output reports/crops-2020.md
```

The report covers one start year from 1990 through 2024. It removes exact duplicate records, unifies crop spelling and lists records, districts, area, production and area-weighted yield for each crop. The raw files stay unchanged and an existing output file is never replaced. Run the checks with `python -m unittest discover -s tests -v`.

### Notebook walkthrough

1. Read the problem, objectives and dataset introduction. Identify the meaning of `climate_id` before interpreting row counts.
2. Run imports and loading. The path check accepts either the project root or its notebooks folder.
3. Inspect the preview, dimensions, column information and inferred types. Compare field names to the dictionary.
4. Read the descriptive statistics and blank counts together. The numeric count can be smaller than the row count. Inspect category spelling before grouping.
5. Use cleaning and preprocessing sections for decisions and checks. Develop exploratory questions, visualizations and statistical comparisons in the following sections.
6. Link findings to the tables that support them. Explain limitations in the conclusion and record unresolved questions under future enhancements.

## Exploration

- Which crop IDs recur?
- Which district variants prevent matches?
- Are state names consistent across files?
- Which naming variants inflate crop diversity?
- Are start years within the observation window?
- Do temperature extrema bracket the seasonal mean?
- Can each production row link to a weather cell?
- Does integration multiply production totals?
- Which keys remain unmatched?
- How much output corresponds to each hectare?
- Which states account for most output within each crop?
- How do district yields vary within a season?
- Which crops show variable output per hectare?
- How does production change between seasons?
- Are reporting years comparable?
- Where is rainfall most variable?

### Visualization opportunities

Seasonal box plots show rainfall spread. A crop-specific scatter plot explores yield and rain. Small multiples show regional area trends. Use units in axis labels and include group sizes in the caption. Provide a text summary for readers who cannot distinguish the plotted colors.

### Expected outcomes

A useful analysis includes a reproducible notebook, an audit of exclusions and a visual comparison by crop and season. Explain how a different treatment of missing observations could change the comparison.

### Current limitations and ethical use

Three crop rows can refer to the same climate observation. Counting rainfall once per crop can distort regional summaries. Simulated associations cannot establish causality or guide planting decisions. Keep private records out of this exercise. The simulation reflects design assumptions and cannot establish how a real organization or population behaves.

### Future enhancements

Can processed records retain both source IDs? Consider building the following extension — linked export with provenance. Document inputs and include an example that another contributor can reproduce.

## Contributions

- **Beginner** — agricultural data cleaning, climate data cleaning, missing value handling, duplicate record detection.
- **Intermediate** — standardization of district names, agricultural year validation, climate measurement validation, dataset merging.
- **Advanced** — join quality assessment, correlation heatmaps, geographic visualizations, agricultural dashboard.

See [CONTRIBUTING.md](CONTRIBUTING.md) for all 36 opportunities and the pull request workflow. Multiple analyses, scripts, charts and original proposals are welcome.

### Testing and validation

Restart the kernel and run all cells. Check the raw dimensions against the dataset section. Check irrigated land against planted area. Test duplicate climate keys and unmatched district spellings. Verify the temperature ordering and retain crop IDs. Run the loader again and check that no raw files changed.

### Dataset documentation and references

The [dataset guide](data/DATASET.md) records the simulation assumptions, seed, field definitions and reuse terms. The original AgriVision banner is decorative. For implementation details see [Python](https://docs.python.org/3/), [Pandas](https://pandas.pydata.org/docs/), [NumPy](https://numpy.org/doc/), [Matplotlib](https://matplotlib.org/stable/), [Seaborn](https://seaborn.pydata.org/) and [Jupyter](https://docs.jupyter.org/).
