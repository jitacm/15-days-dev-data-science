![House and utility meter at dusk — illustrative artwork](assets/images/banner.webp)

# PowerPulse · Household Electricity Consumption Analysis

**Understand the energy behind everyday life.**

Data Science · JIT ACM Student Chapter · 15 Days Dev Challenge 2026 · 25 December 2026 – 8 January 2027

[Overview](#overview) · [Workspace](#workspace) · [Setup](#setup) · [Dataset](#dataset) · [Methods](#methods) · [Architecture](#architecture) · [Notebook](#notebook) · [Testing](#testing) · [Troubleshooting](#troubleshooting) · [Contributing](#contributing) · [References](#references)

## Overview

A household meter reports power at a point in the recording sequence. Energy students need to know both the interval length and how many intervals were measured before comparing a short day with a complete one.

The objective is to trace each chart back to recorded observations. Use the dashboard to compare selections, the terminal to check an unfiltered result and the notebook to follow the calculations in Pandas.

## Workspace

- **Overview** — Check measured kWh, mean and peak kW, voltage and minute coverage.
- **Consumption Trends** — Switch between daily and hourly totals. Read time on x and kWh on y, then inspect coverage in the table.
- **Sub-Metering** — Compare channel totals and daily lines in kWh. The descriptive table retains original minute Wh.
- **Load Duration** — Inspect demand readings from highest to lowest, summary demand statistics and the share of valid minutes above selected thresholds.
- **Dataset Explorer** — Search source strings and parsed timestamps. Compare missing markers with numeric counts.
- **About** — Review provenance, selection, credits and the complete field dictionary.

### Example session

1. Start with **Overview** and note the selected period and counts.
2. Set the sidebar selection to **16 December 2006**. The table shows a partial observation day.
3. Restore the full range and clear category or search controls. Open **Consumption Trends**. Switch to hourly. Energy bins use 60 possible minutes.
4. Use the table toolbar for local search. Table search affects only the visible grid. Sidebar filters apply to the analysis. Source notes describe the complete snapshot.

### Design and access

The interface pairs a `#082F2A` sidebar with a `#F4F8F6` canvas. Primary `#059669` and secondary `#84CC16` accents distinguish controls and data. Rounded metrics and a coverage strip distinguish interval totals from power. Numeric tables and text labels supplement colors. Use the sidebar toggle at narrow widths and scroll wide tables horizontally. All artwork is conceptual and AI-generated, including the banner. Only data-derived figures represent observations.

## Setup

Use Python 3.11, pip, a modern browser and Git for repository work. A laptop with 4–8 GB RAM should accommodate one dashboard. Allow roughly 2–3 GB of disk for packages, data and temporary files. Dependencies and fresh acquisitions need internet. The bundled snapshot supports local analysis. 

Fork [the JIT ACM repository](https://github.com/jitacm/15-days-dev-data-science), then replace YOUR-USERNAME with your GitHub handle.

```sh
git clone https://github.com/YOUR-USERNAME/15-days-dev-data-science.git
cd 15-days-dev-data-science
cd PowerPulse
python -m venv .venv
```

For a ZIP checkout, start in the extracted `PowerPulse` folder and run just the environment creation command. Activate in the same terminal using the matching command.

| Shell | Activation |
|---|---|
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `.venv\Scripts\activate.bat` |
| Linux or macOS | `source .venv/bin/activate` |

```sh
python -m pip install -r requirements.txt
python download_data.py
python -m streamlit run app.py
```

Stop the server with Ctrl+C. Run the terminal summary and tests separately.

```sh
python main.py
python -m pytest
```

## Dataset

See [data notes](data/README.md) for acquisition and verification.

### Individual Household Electric Power Consumption · Hébrail & Bérard (2006), UCI

[Source](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption) · [Download request](https://archive.ics.uci.edu/static/public/235/individual+household+electric+power+consumption.zip)

| Snapshot property | Value |
|---|---|
| Retrieved (UTC) | 2026-12-29 |
| Coverage | 16 December 2006 17:24 to 16 March 2007 17:23 |
| Shape | 129,600 records × 9 columns |
| Raw file | `household_power_consumption.txt` · 8,367,811 bytes |
| Format | ZIP → semicolon TXT |
| SHA-256 | `49a3bde7b6a87e50ef12c66775f418bdc10878022599472f2fe218080ff5dccd` |

First 129,600 consecutive minute rows from the semicolon text file in the UCI ZIP. This spans 90 days from a mid-day start, with partial first and last calendar days.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [DOI](https://doi.org/10.24432/C58K54). Continuous excerpt of the original measurements.

Active power uses kW. UCI labels reactive power in kilowatts in its documentation. It stays separate from active energy. The three minute channels record Wh for kitchen, laundry and water heating with air conditioning.

### Data dictionary

| Field | Type | Meaning | Unit | Example | If missing |
| --- | --- | --- | --- | --- | --- |
| Date | date/time | Observation date | DD/MM/YYYY | 16/12/2006 | Unknown, excluded from calculation |
| Time | date/time | Minute start | HH:MM:SS | 17:24:00 | Unknown, excluded from calculation |
| Global_active_power | number | Mean active power | kW | 4.216 | Unknown, excluded from calculation |
| Global_reactive_power | number | Mean reactive power | kW as labeled by UCI | 0.418 | Unknown, excluded from calculation |
| Voltage | number | Mean voltage | V | 234.840 | Unknown, excluded from calculation |
| Global_intensity | number | Mean current | A | 18.400 | Unknown, excluded from calculation |
| Sub_metering_1 | number | Kitchen energy | Wh | 0.000 | Unknown, excluded from calculation |
| Sub_metering_2 | number | Laundry energy | Wh | 1.000 | Unknown, excluded from calculation |
| Sub_metering_3 | number | Water heater and AC energy | Wh | 17.000 | Unknown, excluded from calculation |

Examples come from the distributed snapshot. Text identifiers retain leading zeros. Empty strings and explicit markers such as `?`, `None` and `null` are treated as missing on a copy. Unknown measurements never imply zero. The dictionary describes analytical types. Raw storage uses strings.

### Interpretation boundaries

One household in France cannot represent a population. Gaps reduce measured energy. Clock labels are taken as given without daylight saving adjustments. Meter channels cover only some circuits. Avoid personal inference from individual records. Source revisions can change a repeat download.

## Methods

Combine day-first date and clock, coerce invalid measurements to missing and sort by timestamp. For repeated timestamps the first row supplies the interval. Totals require a valid observation. Coverage in each bin uses 60 or 1,440 possible minutes. The overview uses the span between selected timestamps. The Load Duration page sorts valid, unique active-power observations in descending order and plots power against the percentage of observed minutes at or above each rank. Threshold percentages use valid readings as the denominator; missing minutes are not imputed.

**Calculation.** For each valid minute, E = P × (1/60 h). Two readings of 3 kW contribute 0.1 kWh. Coverage = valid unique minutes / clock minutes in the window. Sub-meters already record Wh per minute.

A DataFrame holds one source record per row. Grouping combines rows with a common label. Counts measure frequency, while the arithmetic mean divides the observed sum by its valid count. Empty groups and missing measurements have distinct meanings. Exact duplicates remain in the raw file. Short boundary days have partial coverage. Wh and kWh differ by a factor of 1,000.

## Architecture

```mermaid
flowchart TD
  A["Official source"] --> B["Download and validate"]
  B --> C["Local snapshot"]
  C --> D["Load source strings"]
  D --> E["Parse a copy"]
  E --> F["Selected observations"]
  F --> G["Energy Analysis"]
  G --> H["Charts and tables"]
  E --> I["Notebook and CLI"]
```

The app caches the loaded frames by raw file modification time. It applies the sidebar selection before page calculations. The CLI uses the complete snapshot.

### Dependencies

| Library | Role | Version constraint |
|---|---|---|
| pandas | Table operations and parsing | `pandas>=2.2,<3` |
| numpy | Finite numeric values and arrays | `numpy>=1.26,<2.4` |
| matplotlib | Notebook figures | `matplotlib>=3.8,<3.11` |
| seaborn | Statistical notebook graphics | `seaborn>=0.13,<0.14` |
| streamlit | Dashboard and filters | `streamlit>=1.50,<2` |
| plotly | Interactive figures | `plotly>=6,<7` |
| requests | Streaming acquisition | `requests>=2.32,<3` |
| Pillow | Image support | `Pillow>=10,<13` |
| pytest | Regression tests | `pytest>=8,<10` |
| notebook | Interactive notebook environment | `notebook>=7,<8` |

### Folder contents

Paths are relative to `PowerPulse/`.

| File | Purpose |
|---|---|
| `.gitattributes` | Preserve source file line endings |
| `.gitignore` | Local exclusions |
| `.streamlit/config.toml` | Streamlit theme |
| `CONTRIBUTING.md` | Development and review process |
| `README.md` | Documentation |
| `app.py` | Streamlit navigation, selection and displays |
| `assets/favicon.png` | Browser tab icon |
| `assets/icons/source.svg` | Source panel icon |
| `assets/images/banner.webp` | README and notebook artwork |
| `assets/images/context.webp` | Dataset illustration |
| `assets/images/hero.webp` | Dashboard artwork |
| `assets/logo.svg` | Project mark |
| `assets/style.css` | Responsive dashboard styling |
| `data/README.md` | Documentation |
| `data/metadata/fields.csv` | Source dictionary |
| `data/metadata/snapshot.json` | Retrieval provenance and digest |
| `data/processed/.gitkeep` | Empty output directory marker |
| `data/raw/household_power_consumption.txt` | Original observations for analysis |
| `download_data.py` | Snapshot acquisition and integrity checks |
| `main.py` | Terminal summary |
| `notebooks/PowerPulse.ipynb` | Executable analysis |
| `reports/figures/.gitkeep` | Empty output directory marker |
| `requirements.txt` | Package versions |
| `src/__init__.py` | Python package marker |
| `src/charts.py` | Chart construction and labels |
| `src/data_loader.py` | Raw validation and loading |
| `src/energy_analysis.py` | Interval conversion |
| `src/load_duration_analysis.py` | Load duration curve and demand statistics |
| `src/preprocessing.py` | Typed copy and calendar selection |
| `src/sub_metering.py` | Channel selection and Wh conversion |
| `src/time_series.py` | Unique timestamps and coverage |
| `tests/test_energy_calculations.py` | Offline regression tests |
| `tests/test_load_duration_analysis.py` | Load duration calculations and edge cases |
| `tests/test_preprocessing.py` | Offline regression tests |

## Notebook

From the activated environment run

```sh
python -m jupyter notebook
```

Open [the analysis notebook](notebooks/PowerPulse.ipynb) with the Python 3.11 environment. Restart the kernel and run all cells in order. The audit examines storage types, gaps and duplicates before the typed summary and consumption trends figures. Compare the displayed group totals with the eligible observations. The notebook reads the full file independently of the browser session.

## Testing

Run `python -m pytest` in this folder. Tests use the local snapshot and isolated fixtures. Use a disposable copy for file error checks.

| ID | Test | Input | Expected result |
|---|---|---|---|
| T01 | Local reuse | Run download_data.py twice | Digest stays unchanged |
| T02 | Console | Run main.py | 129,600 rows on bundled data |
| T03 | Navigation | Open Overview | Summary and attribution appear |
| T04 | Filter | 16 December 2006 | The table shows a partial observation day |
| T05 | Period | Restrict the range to the first available date or year | Only that period remains after clearing category filters |
| T06 | Restore | Reload in a fresh tab | Full selection is available |
| T07 | Schema | Open About | 9 field definitions |
| T08 | Inspection | Open Dataset Explorer | Table shows selected records and field counts |
| T09 | Missingness | Compare a blank count to the selected row count | Percentage equals count divided by rows times 100 |
| T10 | Consumption Trends | Switch to hourly | Energy bins use 60 possible minutes |
| T11 | Chart | Hover a bar or point | Tooltip identifies its plotted value |
| T12 | Small screen | Narrow browser and reopen sidebar | Controls remain reachable |
| T13 | Absent file | Start the app in a disposable copy without raw data | Recovery message identifies the data path |
| T14 | Invalid file | Use a header-only file in a separate copy | Loader rejects the empty dataset |

## Troubleshooting

- **Interpreter** — check `python --version`. On Windows use `py -3.11 -m venv .venv` if multiple interpreters are installed.
- **Activation** — if PowerShell blocks scripts, open Command Prompt and use the batch activation command. On Unix use `python3.11` to create the environment.
- **Imports** — verify `python -m pip --version` points inside the environment, then reinstall from this folder's requirements.
- **Data** — run from `PowerPulse/`. Restore absent metadata from the distribution. For an absent raw file run `python download_data.py`. If offline, use the packaged copy.
- **Download errors** — check the source link, connection and free space. Retry in a clean copy. A digest mismatch warrants preserving the local file and comparing it with the original.
- **Parsing** — use the documented delimiter and UTF-8. Re-extract a clean copy if spreadsheet software changed quoting, identifiers or dates.
- **Memory** — close other kernels and run one dashboard at a time. Avoid opening large exports in spreadsheet software.
- **Server** — if the default port is busy, run `python -m streamlit run app.py --server.port 8502`.
- **PowerPulse** — Short boundary days have partial coverage. Wh and kWh differ by a factor of 1,000.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for review standards and the pull request template.

Check open and closed issues and pull requests for overlap. From the project directory, create a branch before editing. Use a descriptive branch name such as `fix/short-description` or `docs/short-description`.

```sh
git switch -c fix/short-description
# After editing and testing
git status --short
git add -p .
git diff --cached
git commit -m "fix(PowerPulse): describe the verified change"
git push -u origin HEAD
```

Stage new files explicitly by path. Open a pull request from your fork to the official repository's default branch. Review the Files changed tab and explain the evidence. **The pull request is the submission.**

## References

- [Individual Household Electric Power Consumption · Hébrail & Bérard (2006), UCI](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption)
- [Pandas documentation](https://pandas.pydata.org/docs/) and [Streamlit documentation](https://docs.streamlit.io/)
- [Plotly Python](https://plotly.com/python/) and [Seaborn](https://seaborn.pydata.org/)
- [NIST statistical handbook](https://www.itl.nist.gov/div898/handbook/)

Thanks to the JIT ACM Student Chapter, the data providers and the maintainers of the open-source libraries listed above. Artwork was generated for this project and carries no provider endorsement.
