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

## Completed analysis

- [Complete Jupyter notebook](notebooks/AquaSense.ipynb): guided cleaning, visualizations, statistics, explanations and embedded outputs.
- [Interactive analytical report](reports/AquaSense_Report.html): standalone offline HTML with 12 charts, tables, findings and district/source/measurement filters.
- [Markdown report](reports/AquaSense_Report.md): repository-friendly version with linked figures.
- [Cleaned dataset](data/processed/cleaned_water_quality.csv) and [cleaning audit](data/processed/cleaning_audit.csv): all 5,500 unique observations, original labels and date fields preserved.
- [Reusable analysis pipeline](src/analysis.py) and [regression tests](tests/test_analysis.py).

The dataset is synthetic; do not interpret the findings as a drinking-water safety assessment.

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
├── assets/banner.png
├── data/
│   ├── raw/water_quality.csv
│   ├── DATASET.md
│   └── processed/              # 16 generated CSV tables
├── notebooks/AquaSense.ipynb   # complete notebook with outputs
├── reports/
│   ├── figures/                # 12 analytical PNG charts
│   ├── AquaSense_Report.html   # standalone offline interactive report
│   └── AquaSense_Report.md     # Markdown report
├── src/
│   ├── load_data.py
│   ├── analysis.py             # shared cleaning, EDA, charts and report
│   └── build_notebook.py       # rebuild notebook with outputs
├── tests/test_analysis.py
├── requirements.txt
├── README.md
└── CONTRIBUTING.md
```

### Asset flow

```mermaid
flowchart LR
    Raw[Raw CSV] --> Loader[Loader]
    Loader --> Clean[Cleaning and validation]
    Clean --> Tables[Processed CSV summaries]
    Tables --> Charts[12 PNG visualizations]
    Tables --> Report[HTML and Markdown reports]
    Charts --> Report
    Clean --> Notebook[Jupyter notebook]
    Tables --> Notebook
    Charts --> Notebook
    Banner[Original banner] --> Report
    Banner --> Notebook
```

All numerical assets are produced from the same data by the reusable Python pipeline. The standalone report embeds its charts, banner and filterable group summaries. The notebook and Markdown report reference the shared project files.

### Processed table index

| File | Purpose |
|---|---|
| [cleaned_water_quality.csv](data/processed/cleaned_water_quality.csv) | Cleaned observations, audit labels, calendar fields |
| [cleaning_audit.csv](data/processed/cleaning_audit.csv) | Cleaning decisions and counts |
| [missingness.csv](data/processed/missingness.csv) | Before/after missing readings |
| [descriptive_statistics.csv](data/processed/descriptive_statistics.csv) | Overall summary per metric |
| [source_statistics.csv](data/processed/source_statistics.csv) | Source-level sample sizes, mean, median, IQR |
| [district_statistics.csv](data/processed/district_statistics.csv) | District-level statistics |
| [monthly_statistics.csv](data/processed/monthly_statistics.csv) | Calendar-month/source statistics |
| [annual_statistics.csv](data/processed/annual_statistics.csv) | Year/source statistics |
| [district_source_coverage.csv](data/processed/district_source_coverage.csv) | District × source count grid |
| [source_missingness_pct.csv](data/processed/source_missingness_pct.csv) | Missingness rates by source |
| [pearson_correlation.csv](data/processed/pearson_correlation.csv) | Pairwise-complete Pearson correlations |
| [correlation_pair_counts.csv](data/processed/correlation_pair_counts.csv) | Available paired readings |
| [outlier_flags.csv](data/processed/outlier_flags.csv) | Sample-level measurement flags, not deletions |
| [outlier_summary.csv](data/processed/outlier_summary.csv) | Flag counts and rates |
| [station_coverage.csv](data/processed/station_coverage.csv) | Station visits and date coverage |
| [monthly_coverage.csv](data/processed/monthly_coverage.csv) | Year-month/source sample counts |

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

From the extracted AquaSense directory:

```sh
python src/analysis.py
python -m unittest discover -s tests -v
jupyter notebook
```

Open [the notebook](notebooks/AquaSense.ipynb), select your environment and run all cells. For a quick review, open [the interactive HTML report](reports/AquaSense_Report.html) in a browser; no server or internet required. Regenerate the notebook with its precomputed outputs after rerunning the pipeline:

```sh
python src/build_notebook.py
```

### Notebook walkthrough

1. Load and inspect the raw data and identify missingness and category variants.
2. Clean and validate the sample identity, dates, labels and station mappings.
3. Generate the reproducible analytical tables, reports and figures.
4. Explore distributions, source differences, correlations, seasonal patterns, district coverage and extreme observations.
5. Read findings with limitations, sample counts, units and links to the supporting evidence.
6. Use the configurable district/source comparison or the HTML report's filters.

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

Add matched station-level longitudinal comparisons, measurement uncertainty and validated real-world laboratory context. The existing notebook and offline report already include configurable district and source comparisons.

## Contributions

- **Beginner** — missing value treatment, duplicate sample identification, ph distribution analysis, turbidity distribution.
- **Intermediate** — standardization of location names, water hardness analysis, conductivity comparison, temperature variation analysis.
- **Advanced** — data quality scoring, interactive dashboard.

See [CONTRIBUTING.md](CONTRIBUTING.md) for all 25 opportunities and the pull request workflow. Multiple analyses, scripts, charts and original proposals are welcome.

### Testing and validation

Restart the kernel and run all cells. Check the raw dimensions against the dataset section. Confirm each station maps to a consistent district and source. Test pH boundaries and verify concentration units before combining fields. Run the loader again and check that no raw files changed.

### Dataset documentation and references

The [dataset guide](data/DATASET.md) records the simulation assumptions, seed, field definitions and reuse terms. The original AquaSense banner is decorative. For implementation details see [Python](https://docs.python.org/3/), [Pandas](https://pandas.pydata.org/docs/), [NumPy](https://numpy.org/doc/), [Matplotlib](https://matplotlib.org/stable/), [Seaborn](https://seaborn.pydata.org/) and [Jupyter](https://docs.jupyter.org/).
