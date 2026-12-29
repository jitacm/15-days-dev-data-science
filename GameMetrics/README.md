![GameMetrics banner](assets/banner.png)

# GameMetrics – Video Game Industry Analysis

**JIT ACM 15 Days Dev Challenge 2026 · Data Science · Beginner**

[Overview](#overview) · [Dataset](#dataset) · [Dictionary](#dictionary) · [Installation](#installation) · [Exploration](#exploration) · [Contributions](#contributions)

## Overview

A title with a small audience can attract excellent reviews. A widely distributed release may account for more sales despite a lower rating. Explore these different signals at the release level, keeping market size, review volume and platform availability in view.

### Problem statement

The video game industry produces thousands of games across different platforms, genres and geographical markets. Understanding historical gaming trends can help analysts explore player preferences, platform popularity, publisher performance and changes in gaming demand. Develop a Data Science project that analyzes video game records using Pandas, descriptive statistics and visualization techniques.

### Objectives

- Identify distinct releases
- Audit publisher aliases
- Compare platform availability
- Reconcile regional units
- Examine score gaps
- Measure rating coverage
- Summarize genre mix

### Real-world applications

Publishing teams could compare release portfolios and game researchers could study gaps between audience and critic coverage. In a review meeting, bring both the comparison and a count of records excluded from it. This lets readers distinguish a difference in coverage from a difference in the underlying measurements.

## Existing functionality

The [Python loader](src/load_data.py) locates input files relative to its own folder. It checks for missing files, empty tables and basic parsing errors. Call load_dataset() to obtain a Pandas DataFrame. The [notebook](notebooks/GameMetrics.ipynb) previews the first ten rows and lists raw categories for platform, genre. Later sections provide space for investigation. Running the starter leaves all input files intact.

### Technology stack

| Technology | Role |
|---|---|
| Python 3.10+ and pathlib | Run scripts and resolve portable paths |
| CSV and Pandas | Store, load and inspect tabular observations |
| NumPy | Support numerical comparisons |
| Matplotlib and Seaborn | Prepare labelled charts during exploration |
| Jupyter and ipykernel | Run Python cells alongside written interpretation |

### Data science concepts

Begin with collection assumptions and inspect the row identifiers. Plan cleaning rules for blanks and repeated records. During preprocessing, decide how to represent genre and platform. Use descriptive statistics to guide exploratory data analysis, then use visualization to check whether a summary hides distinct groups. Interpret each result in terms of the rows that support it.

## Dataset

- **video_games.csv** contains 10,605 records and 17 columns.

Original synthetic teaching data for GameMetrics. No external collection or source URL applies. The CSV files are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) for copying, adaptation and redistribution. All files use UTF-8, comma separators and a header row.

Fictional releases span 2001–2025. Mobile and VR enter the platform pool later. A shared score influences user ratings and sales volume. Review counts scale with volume. Regional weights vary by title and genre, and worldwide units reflect the four markets combined. Titles and studio names are invented.

PC, Handheld, Console, Mobile and VR describe device families. Racing, Puzzle, Adventure, Strategy, Sports, Simulation, Action and RPG describe the primary genre. All denotes a general audience and 7+, 12+, 16+ and 18+ are fictional age bands. Sales are copies in millions, so 0.01 represents 10,000 copies.

## Dictionary

Types describe intended values after parsing. A dash denotes a label, identifier or calendar field. Examples come from the raw files.

### video_games.csv

| Column | Expected type | Meaning | Unit | Example |
|---|---|---|---|---|
| `game_id` | text | Release identifier | — | G06536 |
| `game_name` | text | Fictional title | — | Solar Atlas – Drift |
| `platform` | text | Device family | — | Mobile |
| `release_year` | integer | First publication year | year | 2005.0 |
| `genre` | text | Primary play category | — | Simulation |
| `publisher` | text | Publishing label | — | Mistpin Interactive |
| `developer` | text | Production studio | — | Orliforge Studio 6 |
| `critic_score` | decimal | Mean critic rating | 0–100 | 64.0 |
| `user_score` | decimal | Mean audience rating | 0–10 | 7.7 |
| `critic_count` | integer | Critic reviews | reviews | 9 |
| `user_count` | integer | Audience reviews | reviews | 44 |
| `north_america_sales` | decimal | North American volume | million copies | 0.0086 |
| `europe_sales` | decimal | European volume | million copies | 0.0092 |
| `japan_sales` | decimal | Japanese volume | million copies | 0.0033 |
| `other_sales` | decimal | Remaining markets | million copies | 0.0036 |
| `global_sales` | decimal | Worldwide volume | million copies | 0.0247 |
| `age_rating` | text | Suggested minimum audience age | years | 7+ |

## Data quality challenges

Publisher spacing and case vary. Release year, critic score, user score and age label may be unknown. A missing score can coexist with a recorded review count. Release years are calendar integers. Missing entries can cause floating-point inference.Exact copies were appended to about 1% of the observations. Investigate extreme values before excluding them. Review unfamiliar categories against the vocabulary before treating them as invalid.

## Project structure

```text
GameMetrics/
├── assets/
│   └── banner.png
├── data/
│   ├── raw/
│   │   └── video_games.csv
│   ├── processed/
│   │   └── .gitkeep
│   └── DATASET.md
├── notebooks/
│   └── GameMetrics.ipynb
├── reports/
│   └── figures/
│       └── .gitkeep
├── src/
│   ├── developer_report.py
│   └── load_data.py
├── tests/
│   └── test_developer_report.py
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

Open [the notebook](notebooks/GameMetrics.ipynb), select the environment’s Python kernel and run the cells in order. The data files work offline after installation. If imports fail, check which Python the kernel uses.

### Compare studios

Run these commands from the project directory.

```sh
python -m src.developer_report
python -m src.developer_report --platform VR --min-titles 15
python -m unittest discover -s tests
```

The report has one row per studio, ordered by median sales per title.

- Exact duplicate rows are counted once, and the output shows how many were removed.
- Studios with fewer than `--min-titles` titles are left out. The default is 20.
- `critic_scored` and `user_scored` show how many titles have each score. A median shows `-` when that number is below the minimum.
- `--platform` and `--genre` narrow the selection.

All 80 studios pass the default minimum across the full dataset. For VR alone none do, and nine have at least 15 titles. The data is synthetic, so the order says nothing about real studios.

### Notebook walkthrough

1. Read the problem, objectives and dataset introduction. Identify the meaning of `game_id` before interpreting row counts.
2. Run imports and loading. The path check accepts either the project root or its notebooks folder.
3. Inspect the preview, dimensions, column information and inferred types. Compare field names to the dictionary.
4. Read the descriptive statistics and blank counts together. The numeric count can be smaller than the row count. Inspect category spelling before grouping.
5. Use cleaning and preprocessing sections for decisions and checks. Develop exploratory questions, visualizations and statistical comparisons in the following sections.
6. Link findings to the tables that support them. Explain limitations in the conclusion and record unresolved questions under future enhancements.

## Exploration

- How does platform release share change over time?
- Are rankings sensitive to tied global totals?
- Which genres have the broadest platform coverage?
- When do new platform categories appear?
- How do genre shares differ across regions?
- How concentrated are sales among publishers?
- Which studios have enough titles for comparison?
- Do low-review titles have wider user score ranges?
- How does critic coverage vary by year?
- Where do critics and users disagree most?
- Are rating clusters visible on both scales?
- How sensitive are genre means to blockbusters?
- Which platforms have high sales per release?
- How does the mix of releases shift across eras?
- Which age labels dominate each genre?
- Which genres account for a larger share in Japan?

### Visualization opportunities

A stacked bar shows genre composition. A paired scatter plot reveals rating agreement. A ranked dot plot highlights large releases. Use units in axis labels and include group sizes in the caption. Provide a text summary for readers who cannot distinguish the plotted colors.

### Expected outcomes

A useful analysis includes a reproducible notebook, an audit of exclusions and a visual comparison by genre and platform. Explain how a different treatment of missing observations could change the comparison.

### Current limitations and ethical use

A release can have many more user reviews than critic reviews. Compare scores on compatible scales and disclose review coverage. Fictional sales cannot measure actual demand. Keep private records out of this exercise. The simulation reflects design assumptions and cannot establish how a real organization or population behaves.

### Future enhancements

How can users compare selected platforms? Consider building the following extension — filterable offline chart panel. Document inputs and include an example that another contributor can reproduce.

## Contributions

- **Beginner** — missing release year treatment, duplicate game identification, publisher name standardization, genre distribution.
- **Intermediate** — platform popularity analysis, top-selling games, year-wise release analysis, regional sales comparison.
- **Advanced** — interactive gaming dashboard, automated analytical reports.

See [CONTRIBUTING.md](CONTRIBUTING.md) for all 25 opportunities and the pull request workflow. Multiple analyses, scripts, charts and original proposals are welcome.

### Testing and validation

Restart the kernel and run all cells. Check the raw dimensions against the dataset section. Check review counts for negative numbers and test regional sums at four decimal places. Preserve unmatched ratings when comparing scales. Run the loader again and check that no raw files changed.

### Dataset documentation and references

The [dataset guide](data/DATASET.md) records the simulation assumptions, seed, field definitions and reuse terms. The original GameMetrics banner is decorative. For implementation details see [Python](https://docs.python.org/3/), [Pandas](https://pandas.pydata.org/docs/), [NumPy](https://numpy.org/doc/), [Matplotlib](https://matplotlib.org/stable/), [Seaborn](https://seaborn.pydata.org/) and [Jupyter](https://docs.jupyter.org/).
