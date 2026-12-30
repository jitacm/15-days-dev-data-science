![Cyclists beside an urban dock — illustrative artwork](assets/images/banner.webp)

# UrbanFlow · Urban Mobility and Bicycle Sharing Analysis

**Understand how a city moves.**

Data Science · JIT ACM Student Chapter · 15 Days Dev Challenge 2026 · 25 December 2026 – 8 January 2027

[Overview](#overview) · [Workspace](#workspace) · [Setup](#setup) · [Dataset](#dataset) · [Methods](#methods) · [Architecture](#architecture) · [Notebook](#notebook) · [Testing](#testing) · [Troubleshooting](#troubleshooting) · [Contributing](#contributing) · [References](#references)

## Overview

Transport planners need to distinguish the time people start a ride from the duration of that ride. A busy origin can see frequent departures even when few bicycles remain. UrbanFlow connects clock patterns to individual starting locations for students studying urban mobility.

The objective is to trace each chart back to recorded observations. Use the dashboard to compare selections, the terminal to check an unfiltered result and the notebook to follow the calculations in Pandas.

## Workspace

- **Overview** — Compare valid trips, all rows, mean minutes, station count and membership bars.
- **Trip Explorer** — Use membership and calendar bounds, then search the table using its toolbar. Check missing counts against selected rows.
- **Travel Patterns** — Read departure counts by hour and weekday, the ten busiest named starts, a duration histogram in minutes and the net flow of each station. Choose an hour window, such as 7 to 10, to see which stations lose bicycles at that time. **Suggested transfers** pairs them with nearby stations that gain bicycles, on a map and as CSV.
- **Station Map** — Choose station names and open blue markers. The coordinate table includes departure counts.
- **About Dataset** — Review provenance, selection, credits and the complete field dictionary.

### Example session

1. Start with **Overview** and note the selected period and counts.
2. Set the sidebar selection to **member**. Only member rides remain in the trip table.
3. Restore the full range and clear category or search controls. Open **Station Map**. Select a single origin. One marker and its observed count.
4. Use the table toolbar for local search. Table search affects only the visible grid. Sidebar filters apply to the analysis. Source notes describe the complete snapshot.

### Design and access

The interface pairs a `#10233F` sidebar with a `#F5F8FC` canvas. Primary `#2563EB` and secondary `#10B981` accents distinguish controls and data. Compact sans-serif headings and a split overview place membership below ride totals. Numeric tables and text labels supplement colors. Use the sidebar toggle at narrow widths and scroll wide tables horizontally. All artwork is conceptual and AI-generated, including the banner. Only data-derived figures represent observations.

## Setup

Use Python 3.11, pip, a modern browser and Git for repository work. A laptop with 4–8 GB RAM should accommodate one dashboard. Allow roughly 2–3 GB of disk for packages, data and temporary files. Dependencies and fresh acquisitions need internet. The bundled snapshot supports local analysis. Map scripts and tiles require connectivity. The coordinate table remains usable offline.

Fork [the JIT ACM repository](https://github.com/jitacm/15-days-dev-data-science), then replace YOUR-USERNAME with your GitHub handle.

```sh
git clone https://github.com/YOUR-USERNAME/15-days-dev-data-science.git
cd 15-days-dev-data-science
cd UrbanFlow
python -m venv .venv
```

For a ZIP checkout, start in the extracted `UrbanFlow` folder and run just the environment creation command. Activate in the same terminal using the matching command.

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

### Citi Bike NYC Trip Histories · Lyft Bikes and Scooters, LLC

[Source](https://citibikenyc.com/system-data) · [Download request](https://s3.amazonaws.com/tripdata/202505-citibike-tripdata.zip)

| Snapshot property | Value |
|---|---|
| Retrieved (UTC) | 2026-12-29 |
| Coverage | 30 April to 31 May 2025 (the May release includes April starts) |
| Shape | 72,094 records × 13 columns |
| Raw file | `citibike_trips.csv` · 14,072,518 bytes |
| Format | Zipped monthly CSV parts → CSV |
| SHA-256 | `805babddc5746201cce60d7b5e4a5a51352be4c4050ddba352dda292f3c566d0` |

NYC May 2025 monthly ZIP. Read each CSV in filename order, keeping row 1 and every 60th row thereafter in each part. Preserve the header and original records.

[Citi Bike Data Sharing Policy](https://citibikenyc.com/data-sharing-policy). Included as source material for this noncommercial educational analysis only. Standalone redistribution is restricted. No endorsement is implied.

Station coordinates are decimal degrees. IDs are labels even when they resemble decimals. Local times retain the precision of the trip export.

### Data dictionary

| Field | Type | Meaning | Unit | Example | If missing |
| --- | --- | --- | --- | --- | --- |
| ride_id | text | Ride identifier | — | 9DD48ABED65F7015 | Unreported or inapplicable |
| rideable_type | text | Bicycle category | — | classic_bike | Unreported or inapplicable |
| started_at | date/time | Departure clock | local time | 2025-05-04 14:19:21.329 | Unknown, excluded from calculation |
| ended_at | date/time | Arrival clock | local time | 2025-05-04 14:24:15.721 | Unknown, excluded from calculation |
| start_station_name | text | Origin name | — | W Broadway & Spring St | Unreported or inapplicable |
| start_station_id | text | Origin code | — | 5569.06 | Unreported or inapplicable |
| end_station_name | text | Destination name | — | Lafayette St & Grand St | Unreported or inapplicable |
| end_station_id | text | Destination code | — | 5422.09 | Unreported or inapplicable |
| start_lat | number | Origin latitude | degrees | 40.72494672359416 | Unknown, excluded from calculation |
| start_lng | number | Origin longitude | degrees | -74.00165855884552 | Unknown, excluded from calculation |
| end_lat | number | Arrival latitude | degrees | 40.72028 | Unknown, excluded from calculation |
| end_lng | number | Arrival longitude | degrees | -73.99879 | Unknown, excluded from calculation |
| member_casual | text | Membership class | — | member | Unreported or inapplicable |

Examples come from the distributed snapshot. Text identifiers retain leading zeros. Empty strings and explicit markers such as `?`, `None` and `null` are treated as missing on a copy. Unknown measurements never imply zero. The dictionary describes analytical types. Raw storage uses strings.

### Interpretation boundaries

Departures reflect sampled ride starts, never dock inventory. Ordering can bias systematic samples. A station name can span multiple docks. Clock times are local and have no timezone offset. Avoid personal inference from individual records. Source revisions can change a repeat download.

## Methods

Parse ISO start and end clocks independently. The overview counts all selected rows and shows invalid timestamps and negative intervals separately. Valid trips include zero minutes. Group valid rows by local hour, weekday and membership. Rank named origins by departures and use the first valid latitude and longitude for each name. Net flow is arrivals minus departures per station name and skips blank names. It describes sampled rides, not dock inventory.

**Hour window.** A departure counts at its start hour and an arrival at its end hour, both included. One trip can therefore count on one side only. A window such as 22 to 5 runs past midnight.

**Transfers.** Take the stations with the largest losses, starting from the largest. Cover each from the nearest stations that gain trips, up to the chosen distance and without taking more than they gained. Station positions are median coordinates from both trip ends. Distances are great-circle kilometres, so streets make them longer. The rule is greedy. It does not find the shortest total distance or plan a truck route. On all dates, 7 to 10 within 1 km offsets 173 of the 244 trips lost by the ten stations.

**Calculation.** Duration = (end − start) in seconds / 60. For example, 450 seconds gives 7.5 minutes. A negative interval is flagged separately from a failed parse.

A DataFrame holds one source record per row. Grouping combines rows with a common label. Counts measure frequency, while the arithmetic mean divides the observed sum by its valid count. Empty groups and missing measurements have distinct meanings. Exact duplicates remain in the raw file. Zero minutes remain valid. Negative and invalid intervals appear separately.

## Architecture

```mermaid
flowchart TD
  A["Official source"] --> B["Download and validate"]
  B --> C["Local snapshot"]
  C --> D["Load source strings"]
  D --> E["Parse a copy"]
  E --> F["Selected observations"]
  F --> G["Trip Analysis"]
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
| folium | Location maps | `folium>=0.19,<1` |
| streamlit-folium | Map embedding | `streamlit-folium>=0.25,<0.30` |

### Folder contents

Paths are relative to `UrbanFlow/`.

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
| `data/raw/citibike_trips.csv` | Original observations for analysis |
| `download_data.py` | Snapshot acquisition and integrity checks |
| `main.py` | Terminal summary |
| `notebooks/UrbanFlow.ipynb` | Executable analysis |
| `reports/figures/.gitkeep` | Empty output directory marker |
| `requirements.txt` | Package versions |
| `src/__init__.py` | Python package marker |
| `src/charts.py` | Chart construction and labels |
| `src/data_loader.py` | Raw validation and loading |
| `src/map_visualization.py` | Departure markers and transfer lines |
| `src/preprocessing.py` | Typed copy and calendar selection |
| `src/rebalancing.py` | Hour windows, distances and transfers |
| `src/station_analysis.py` | Station ranks and point selection |
| `src/trip_analysis.py` | Duration and calendar groups |
| `tests/test_data_loader.py` | Offline regression tests |
| `tests/test_rebalancing.py` | Offline regression tests |
| `tests/test_trip_analysis.py` | Offline regression tests |

## Notebook

From the activated environment run

```sh
python -m jupyter notebook
```

Open [the analysis notebook](notebooks/UrbanFlow.ipynb) with the Python 3.11 environment. Restart the kernel and run all cells in order. The audit examines storage types, gaps and duplicates before the typed summary and travel patterns figures. Compare the displayed group totals with the eligible observations. The notebook reads the full file independently of the browser session.

## Testing

Run `python -m pytest` in this folder. Tests use the local snapshot and isolated fixtures. Use a disposable copy for file error checks.

| ID | Test | Input | Expected result |
|---|---|---|---|
| T01 | Local reuse | Run download_data.py twice | Digest stays unchanged |
| T02 | Console | Run main.py | 72,094 rows on bundled data |
| T03 | Navigation | Open Overview | Summary and attribution appear |
| T04 | Filter | member | Only member rides remain in the trip table |
| T05 | Period | Restrict the range to the first available date or year | Only that period remains after clearing category filters |
| T06 | Restore | Reload in a fresh tab | Full selection is available |
| T07 | Schema | Open About Dataset | 13 field definitions |
| T08 | Inspection | Open Trip Explorer | Table shows selected records and field counts |
| T09 | Missingness | Compare a blank count to the selected row count | Percentage equals count divided by rows times 100 |
| T10 | Station Map | Select a single origin | One marker and its observed count |
| T11 | Chart | Hover a bar or point | Tooltip identifies its plotted value |
| T12 | Small screen | Narrow browser and reopen sidebar | Controls remain reachable |
| T13 | Absent file | Start the app in a disposable copy without raw data | Recovery message identifies the data path |
| T14 | Invalid file | Use a header-only file in a separate copy | Loader rejects the empty dataset |
| T15 | Net flow | Open Travel Patterns with no filters | E 1 St & 1 Ave shows 174 departures, 127 arrivals and net -47 |
| T16 | Hour window | Set 7 to 10 with no filters | Grand St & Samuel Dickstein Plaza shows net -31 |
| T17 | Transfers | Keep 1 km and ten stations for 7 to 10 | 173 of 244 lost trips are offset |

## Troubleshooting

- **Interpreter** — check `python --version`. On Windows use `py -3.11 -m venv .venv` if multiple interpreters are installed.
- **Activation** — if PowerShell blocks scripts, open Command Prompt and use the batch activation command. On Unix use `python3.11` to create the environment.
- **Imports** — verify `python -m pip --version` points inside the environment, then reinstall from this folder's requirements.
- **Data** — run from `UrbanFlow/`. Restore absent metadata from the distribution. For an absent raw file run `python download_data.py`. If offline, use the packaged copy.
- **Download errors** — check the source link, connection and free space. Retry in a clean copy. A digest mismatch warrants preserving the local file and comparing it with the original.
- **Parsing** — use the documented delimiter and UTF-8. Re-extract a clean copy if spreadsheet software changed quoting, identifiers or dates.
- **Memory** — close other kernels and run one dashboard at a time. Avoid opening large exports in spreadsheet software.
- **Server** — if the default port is busy, run `python -m streamlit run app.py --server.port 8502`.
- **UrbanFlow** — Zero minutes remain valid. Negative and invalid intervals appear separately.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for review standards and the pull request template.

Check open and closed issues and pull requests for overlap. From the project directory, create a branch before editing. Use a descriptive branch name such as `fix/short-description` or `docs/short-description`.

```sh
git switch -c fix/short-description
# After editing and testing
git status --short
git add -p .
git diff --cached
git commit -m "fix(UrbanFlow): describe the verified change"
git push -u origin HEAD
```

Stage new files explicitly by path. Open a pull request from your fork to the official repository's default branch. Review the Files changed tab and explain the evidence. **The pull request is the submission.**

## References

- [Citi Bike NYC Trip Histories · Lyft Bikes and Scooters, LLC](https://citibikenyc.com/system-data)
- [Pandas documentation](https://pandas.pydata.org/docs/) and [Streamlit documentation](https://docs.streamlit.io/)
- [Plotly Python](https://plotly.com/python/) and [Seaborn](https://seaborn.pydata.org/)
- [NIST statistical handbook](https://www.itl.nist.gov/div898/handbook/)

Thanks to the JIT ACM Student Chapter, the data providers and the maintainers of the open-source libraries listed above. Artwork was generated for this project and carries no provider endorsement.
