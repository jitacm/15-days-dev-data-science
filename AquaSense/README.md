![AquaSense banner](assets/banner.png)

# AquaSense – Water Quality Data Analysis

**JIT ACM 15 Days Dev Challenge 2026 · Data Science **

[Overview](#overview) · [Dataset](#dataset) · [Dictionary](#dictionary) · [Installation](#installation) · [Exploration](#exploration) · [Contributions](#contributions)

## Overview

A river reading taken after rain and a well reading taken in summer may differ for several reasons. Start with the station and collection date before comparing the chemistry. A district average can hide changes in which sources were sampled.

### Problem statement

Water quality varies across geographical locations, environmental conditions and water sources. Environmental researchers and local authorities require structured data analysis to understand variation in water characteristics and identify unusual measurements. Develop a Data Science project that explores water quality records using basic statistical analysis, data cleaning and visualization techniques.

### Objectives

- Trace the sample key to a station
- Check concentration units
- Audit pH coverage
- Compare source groups
- Examine seasonal variation
- Review extreme readings
- Document monitoring gaps

### Real-world applications

Water monitoring teams could plan repeat sampling and laboratory staff could review unusual readings before publication. In a review meeting, bring both the comparison and a count of records excluded from it. This lets readers distinguish a difference in coverage from a difference in the underlying measurements.

## Existing functionality

The [Python loader](src/load_data.py) locates input files relative to its own folder. It checks for missing files, empty tables and basic parsing errors. Call load_dataset() to obtain a Pandas DataFrame. The [notebook](notebooks/AquaSense.ipynb) previews the first ten rows and lists raw categories for water_source. Later sections provide space for investigation. Running the starter leaves all input files intact.

### Technology stack

| Technology | Role |
|---|---|
| Python 3.10+ and pathlib | Run scripts and resolve portable paths |
| CSV and Pandas | Store, load and inspect tabular observations |
| NumPy | Support numerical comparisons |
| Matplotlib and Seaborn | Prepare labelled charts during exploration |
| Jupyter and ipykernel | Run Python cells alongside written interpretation |

### Data science concepts

Begin with collection assumptions and inspect the row identifiers. Plan cleaning rules for blanks and repeated records. During preprocessing, decide how to represent district and water source. Use descriptive statistics to guide exploratory data analysis, then use visualization to check whether a summary hides distinct groups. Interpret each result in terms of the rows that support it.

## Dataset

- **water_quality.csv** contains 5,555 records and 15 columns.

Original synthetic teaching data for AquaSense. No external collection or source URL applies. The CSV files are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) for copying, adaptation and redistribution. All files use UTF-8, comma separators and a header row.

The sampler draws dates across 2021–2025 and sites in 50 districts. Each site represents a source. Hardness varies by source, dissolved solids track hardness and conductivity tracks solids. Rainy months broaden surface turbidity. Temperature follows an annual cycle. Chloramine levels differ for municipal supply.

River and Lake denote open surface sites. Reservoir denotes stored surface water. Groundwater represents a bore source, Well a dug source and Municipal supply a distribution point. Concentrations are simulated with no safety threshold.

## Dictionary

Types describe intended values after parsing. A dash denotes a label, identifier or calendar field. Examples come from the raw files.

### water_quality.csv

| Column | Expected type | Meaning | Unit | Example |
|---|---|---|---|---|
| `sample_id` | text | Sample code | — | W00017 |
| `collection_date` | date | Day of collection | — | 2023-09-30 |
| `state` | text | Sampling state | — | Madhya Pradesh |
| `district` | text | Sampling district | — | Indore |
| `sampling_location` | text | Station name | — | Indore station 5 |
| `water_source` | text | Origin of water | — | Well |
| `ph` | decimal | Acidity scale | pH | 7.24 |
| `hardness_mg_l` | decimal | Hardness as CaCO₃ | mg/L | 256.89 |
| `solids_mg_l` | decimal | Dissolved solids | mg/L | 428.54 |
| `chloramines_mg_l` | decimal | Chloramine concentration | mg/L | 0.04 |
| `sulphate_mg_l` | decimal | Sulphate concentration | mg/L | 18.69 |
| `conductivity_us_cm` | decimal | Electrical conductivity | µS/cm | 692.0 |
| `organic_carbon_mg_l` | decimal | Organic carbon concentration | mg/L | 6.76 |
| `turbidity_ntu` | decimal | Water cloudiness | NTU | 6.92 |
| `temperature_celsius` | decimal | Water temperature | °C | 28.47 |

## Data quality challenges

Mixed collection dates and spelling variants in source and district labels can split groups. Missing pH, sulphate and temperature readings are unknown. Calendar dates use YYYY-MM-DD with occasional DD/MM/YYYY entries. Exact copies were appended to about 1% of the observations. Investigate extreme values before excluding them. Review unfamiliar categories against the vocabulary before treating them as invalid.

## Project structure

```text
AquaSense/
├── assets/
│   └── banner.png
├── data/
│   ├── raw/
│   │   └── water_quality.csv
│   ├── processed/
│   │   └── .gitkeep
│   └── DATASET.md
├── notebooks/
│   └── AquaSense.ipynb
├── reports/
│   └── figures/
│       └── .gitkeep
├── src/
│   └── load_data.py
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

Open [the notebook](notebooks/AquaSense.ipynb), select the environment’s Python kernel and run the cells in order. The data files work offline after installation. If imports fail, check which Python the kernel uses.

### Notebook walkthrough

1. Read the problem, objectives and dataset introduction. Identify the meaning of `sample_id` before interpreting row counts.
2. Run imports and loading. The path check accepts either the project root or its notebooks folder.
3. Inspect the preview, dimensions, column information and inferred types. Compare field names to the dictionary.
4. Read the descriptive statistics and blank counts together. The numeric count can be smaller than the row count. Inspect category spelling before grouping.
5. Use cleaning and preprocessing sections for decisions and checks. Develop exploratory questions, visualizations and statistical comparisons in the following sections.
6. Link findings to the tables that support them. Explain limitations in the conclusion and record unresolved questions under future enhancements.

## Exploration

- How does pH spread vary across sources?
- Where is typical hardness highest?
- How long is the upper tail of turbidity?
- Does conductivity vary among wells with similar solids?
- Which months have the widest temperature range?
- Which source groups have comparable sample coverage?
- Which districts lack consecutive observations?
- How does source mix vary between states?
- Do rainy months show different river turbidity?
- How stable is monthly pH at repeat stations?
- Which readings exceed within-source IQR fences?
- Which numeric fields move together?
- Which associations depend on sparse measurements?
- How does bin width affect the solids distribution?
- Which sources show unusual sulphate ranges?
- How do hardness and solids relate across sources?

### Visualization opportunities

A histogram shows the shape of pH readings. Source box plots show turbidity spread. A station line chart exposes sampling gaps. Use units in axis labels and include group sizes in the caption. Provide a text summary for readers who cannot distinguish the plotted colors.

### Expected outcomes

A useful analysis includes a reproducible notebook, an audit of exclusions and a visual comparison by district and water source. Explain how a different treatment of missing observations could change the comparison.

### Current limitations and ethical use

A station can be sampled repeatedly. Distinguish a repeat visit from a repeated sample ID. Results describe simulated measurements and cannot establish drinking water safety. Keep private records out of this exercise. The simulation reflects design assumptions and cannot establish how a real organization or population behaves.

### Future enhancements

How can readers explore a station over time? Consider building the following extension — offline filterable notebook view. Document inputs and include an example that another contributor can reproduce.

## Contributions

- **Beginner** — missing value treatment, duplicate sample identification, ph distribution analysis, turbidity distribution.
- **Intermediate** — standardization of location names, water hardness analysis, conductivity comparison, temperature variation analysis.
- **Advanced** — data quality scoring, interactive dashboard.

See [CONTRIBUTING.md](CONTRIBUTING.md) for all 25 opportunities and the pull request workflow. Multiple analyses, scripts, charts and original proposals are welcome.

### Testing and validation

Restart the kernel and run all cells. Check the raw dimensions against the dataset section. Confirm each station maps to a consistent district and source. Test pH boundaries and verify concentration units before combining fields. Run the loader again and check that no raw files changed.

### Dataset documentation and references

The [dataset guide](data/DATASET.md) records the simulation assumptions, seed, field definitions and reuse terms. The original AquaSense banner is decorative. For implementation details see [Python](https://docs.python.org/3/), [Pandas](https://pandas.pydata.org/docs/), [NumPy](https://numpy.org/doc/), [Matplotlib](https://matplotlib.org/stable/), [Seaborn](https://seaborn.pydata.org/) and [Jupyter](https://docs.jupyter.org/).

## Dataset Overview
- **Records:** 5,555 water quality monitoring entries (2021–2025)
- **Sources:** 6 water source types (rivers, lakes, wells, reservoirs, etc.)
- **Key Columns:** `date`, `location` / `station`, `district`, `source_type`, `pH`, `turbidity`, `dissolved_oxygen`, `tds`, `temperature` (check `data/raw/` for exact column names)

## Quick Start & Usage Examples

 ## Dataset Overview
- **Records:** 5,555 water quality monitoring entries (2021–2025)
- **Sources:** 6 water source types (rivers, lakes, wells, reservoirs, etc.)
- **Key Columns:** `date`, `location` / `station`, `district`, `source_type`, `pH`, `turbidity`, `dissolved_oxygen`, `tds`, `temperature` (check `data/raw/` for exact column names)

 ## Quick Start & Usage Examples

### 1. Setup
```bash
pip install -r requirements.txt
```

### 2. Load & Inspect the Dataset
```python
import pandas as pd

df = pd.read_csv("data/raw/water_quality.csv")  # update filename if needed
print("Shape:", df.shape)
print(df.head())
print("\nMissing values:\n", df.isnull().sum())
```

### 3. Run Analysis Pipeline
```bash
python src/load_data.py
python src/clean_data.py
python src/seasonal_analysis.py
python src/quality_alerts.py
python src/visualize_trends.py
```

## Outputs & Reports
- **Processed CSVs:** Cleaned dataset, station/district quality scores, seasonal summaries, and high-risk alerts under `data/processed/`
- **Visualizations:** Trend charts and distribution plots under `reports/figures/`
- **Summary Report:** Key insights documented in `reports/SUMMARY.md`
