![Research desk with laptop and documents — illustrative artwork](assets/images/banner.webp)

# ComplaintLens · Consumer Financial Complaint Analysis

**Understand the patterns behind consumer complaints.**

Data Science · JIT ACM Student Chapter · 15 Days Dev Challenge 2026 · 25 December 2026 – 8 January 2027

[Overview](#overview) · [Workspace](#workspace) · [Setup](#setup) · [Dataset](#dataset) · [Methods](#methods) · [Architecture](#architecture) · [Notebook](#notebook) · [Testing](#testing) · [Troubleshooting](#troubleshooting) · [Contributing](#contributing) · [References](#references)

## Overview

Consumer researchers encounter categories, response flags and optional narratives in the same record. A product mix can change the apparent timely response rate. Separate views let readers trace each denominator back to selected rows.

The objective is to trace each chart back to recorded observations. Use the dashboard to compare selections, the terminal to check an unfiltered result and the notebook to follow the calculations in Pandas.

## Workspace

- **Overview** — Read total records, company and product counts and the timely percentage.
- **Product Analysis** — Compare products, the ten most frequent issue labels and complaint counts by month.
- **Complaint Explorer** — Combine calendar, company, product and intake filters. Inspect structured records, state and channel counts.
- **Response Analysis** — Compare response categories and check the known reply count under the timely rate.
- **Text Insights** — Read narrative availability before comparing the word bars and cloud. Area and size illustrate frequency only.
- **Data Sources** — Review provenance, selection, credits and the complete field dictionary.

### Example session

1. Start with **Overview** and note the selected period and counts.
2. Set the sidebar selection to **One product**. Only the selected product appears.
3. Restore the full range and clear category or search controls. Open **Text Insights**. Use the complete archive sample. Available narrative count and aggregate terms appear.
4. Use the table toolbar for local search. Table search affects only the visible grid. Sidebar filters apply to the analysis. Source notes describe the complete snapshot.

### Design and access

The interface pairs a `#14213D` sidebar with a `#F6F7FB` canvas. Primary `#1D4ED8` and secondary `#D4A017` accents distinguish controls and data. Serif headings, a gold rule and a vertical summary column frame the structured records. Numeric tables and text labels supplement colors. Use the sidebar toggle at narrow widths and scroll wide tables horizontally. All artwork is conceptual and AI-generated, including the banner. Only data-derived figures represent observations.

## Setup

Use Python 3.11, pip, a modern browser and Git for repository work. A laptop with 4–8 GB RAM should accommodate one dashboard. Allow roughly 2–3 GB of disk for packages, data and temporary files. Dependencies and fresh acquisitions need internet. The bundled snapshot supports local analysis. 

Fork [the JIT ACM repository](https://github.com/jitacm/15-days-dev-data-science), then replace YOUR-USERNAME with your GitHub handle.

```sh
git clone https://github.com/YOUR-USERNAME/15-days-dev-data-science.git
cd 15-days-dev-data-science
cd ComplaintLens
python -m venv .venv
```

For a ZIP checkout, start in the extracted `ComplaintLens` folder and run just the environment creation command. Activate in the same terminal using the matching command.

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

### Consumer Financial Protection Bureau · Consumer Complaint Database

[Source](https://www.consumerfinance.gov/data-research/consumer-complaints/) · [Download request](https://files.consumerfinance.gov/f/documents/CCDB_Export_15_January_2026_through_February_2026.zip)

| Snapshot property | Value |
|---|---|
| Retrieved (UTC) | 2026-12-29 |
| Coverage | 1 January to 28 February 2026 |
| Shape | 25,960 records × 16 columns |
| Raw file | `consumer_complaints.csv` · 9,194,455 bytes |
| Format | ZIP → CSV with quoted narratives |
| SHA-256 | `cacf76f7d8f7b3f655ae6755d98ad1b48f1c3f5a947d5e9d561de6b527a67a75` |

CFPB [narrative archive](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/), January and February 2026 ZIP. Keep the first record then every 40th record in export order. CSV quoting is serialized again without changing field values.

CFPB permits public use and analysis of published data. No separate license is asserted here. Keep narrative text out of screenshots and reports.

The unit is a complaint record. Blank narratives indicate unavailable text. The explorer hides narratives, postal codes and tags. The structured records remain in the local raw file.

### Data dictionary

| Field | Type | Meaning | Unit | Example | If missing |
| --- | --- | --- | --- | --- | --- |
| Date received | date/time | Receipt day | calendar date | 2026-02-08 | Unknown, excluded from calculation |
| Product | text | Financial product | — | Credit reporting or other personal consumer reports | Unreported or inapplicable |
| Sub-product | text | Product detail | — | Credit reporting | Unreported or inapplicable |
| Issue | text | Issue category | — | Problem with a company's investigation into an existing problem | Unreported or inapplicable |
| Sub-issue | text | Issue detail | — | Problem with personal statement of dispute | Unreported or inapplicable |
| Consumer complaint narrative | text | Public redacted text | — | Withheld for privacy | No public narrative |
| Company public response | text | Company public statement | — | Company has responded to the consumer and the CFPB and chooses not to provide  | Unreported or inapplicable |
| Company | text | Company name | — | CITIBANK, N.A. | Unreported or inapplicable |
| State | text | State or territory | — | NY | Unreported or inapplicable |
| ZIP code | text | Published postal code | — | Withheld for privacy | Unreported or inapplicable |
| Tags | text | Consumer tags | — | Withheld for privacy | Unreported or inapplicable |
| Submitted via | text | Intake channel | — | Web | Unreported or inapplicable |
| Date sent to company | date/time | Dispatch day | calendar date | 2026-02-08 | Unknown, excluded from calculation |
| Company response to consumer | text | Response category | — | Closed with non-monetary relief | Unreported or inapplicable |
| Timely response? | text | Timeliness flag | — | Yes | Unreported or inapplicable |
| Complaint ID | text | Complaint identifier | — | Withheld for privacy | Unreported or inapplicable |

Examples come from the distributed snapshot. Text identifiers retain leading zeros. Empty strings and explicit markers such as `?`, `None` and `null` are treated as missing on a copy. Unknown measurements never imply zero. The dictionary describes analytical types. Raw storage uses strings.

### Interpretation boundaries

Volumes lack customer population denominators. Reports are self-selected and unverified. The archive snapshot and row order affect the sample. Never infer company quality, identify consumers or reconstruct redactions. This analysis offers no financial advice. Avoid personal inference from individual records. Source revisions can change a repeat download.

## Methods

Parse receipt and dispatch dates separately. Count selected records and distinct reported companies. Group by receipt month, product, state, issue and channel. Text counts include repeated occurrences only in supplied narratives. The stop list is wordcloud.STOPWORDS plus would, could, also, get, got, said, one, redacted, xxx, xxxx and cfpb. The tokenizer keeps lowercase ASCII words of three or more letters and excludes runs containing xx.

**Calculation.** Timeliness = 100 × Yes / (Yes + No). For 9 Yes, 1 No and 2 unknown, the result is 90%. A timely reply says nothing about resolution.

A DataFrame holds one source record per row. Grouping combines rows with a common label. Counts measure frequency, while the arithmetic mean divides the observed sum by its valid count. Empty groups and missing measurements have distinct meanings. Exact duplicates remain in the raw file. Missing text does not reduce complaint counts. Timeliness uses only Yes and No.

## Architecture

```mermaid
flowchart TD
  A["Official source"] --> B["Download and validate"]
  B --> C["Local snapshot"]
  C --> D["Load source strings"]
  D --> E["Parse a copy"]
  E --> F["Selected observations"]
  F --> G["Complaint Analysis"]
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
| wordcloud | Frequency illustration and stop list | `wordcloud>=1.9.4,<2` |

### Folder contents

Paths are relative to `ComplaintLens/`.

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
| `data/raw/consumer_complaints.csv` | Original observations for analysis |
| `download_data.py` | Snapshot acquisition and integrity checks |
| `main.py` | Terminal summary |
| `notebooks/ComplaintLens.ipynb` | Executable analysis |
| `reports/figures/.gitkeep` | Empty output directory marker |
| `requirements.txt` | Package versions |
| `src/__init__.py` | Python package marker |
| `src/charts.py` | Chart construction and labels |
| `src/complaint_analysis.py` | Record and product counts |
| `src/data_loader.py` | Raw validation and loading |
| `src/preprocessing.py` | Typed copy and calendar selection |
| `src/response_analysis.py` | Valid response denominator |
| `src/text_analysis.py` | Token filtering and term frequencies |
| `tests/test_complaint_analysis.py` | Offline regression tests |
| `tests/test_data_loader.py` | Offline regression tests |

## Notebook

From the activated environment run

```sh
python -m jupyter notebook
```

Open [the analysis notebook](notebooks/ComplaintLens.ipynb) with the Python 3.11 environment. Restart the kernel and run all cells in order. The audit examines storage types, gaps and duplicates before the typed summary and product analysis figures. Compare the displayed group totals with the eligible observations. The notebook reads the full file independently of the browser session.

## Testing

Run `python -m pytest` in this folder. Tests use the local snapshot and isolated fixtures. Use a disposable copy for file error checks.

| ID | Test | Input | Expected result |
|---|---|---|---|
| T01 | Local reuse | Run download_data.py twice | Digest stays unchanged |
| T02 | Console | Run main.py | 25,960 rows on bundled data |
| T03 | Navigation | Open Overview | Summary and attribution appear |
| T04 | Filter | One product | Only the selected product appears |
| T05 | Period | Restrict the range to the first available date or year | Only that period remains after clearing category filters |
| T06 | Restore | Reload in a fresh tab | Full selection is available |
| T07 | Schema | Open Data Sources | 16 field definitions |
| T08 | Inspection | Open Complaint Explorer | Table shows selected records and field counts |
| T09 | Missingness | Compare a blank count to the selected row count | Percentage equals count divided by rows times 100 |
| T10 | Text Insights | Use the complete archive sample | Available narrative count and aggregate terms appear |
| T11 | Chart | Hover a bar or point | Tooltip identifies its plotted value |
| T12 | Small screen | Narrow browser and reopen sidebar | Controls remain reachable |
| T13 | Absent file | Start the app in a disposable copy without raw data | Recovery message identifies the data path |
| T14 | Invalid file | Use a header-only file in a separate copy | Loader rejects the empty dataset |

## Troubleshooting

- **Interpreter** — check `python --version`. On Windows use `py -3.11 -m venv .venv` if multiple interpreters are installed.
- **Activation** — if PowerShell blocks scripts, open Command Prompt and use the batch activation command. On Unix use `python3.11` to create the environment.
- **Imports** — verify `python -m pip --version` points inside the environment, then reinstall from this folder's requirements.
- **Data** — run from `ComplaintLens/`. Restore absent metadata from the distribution. For an absent raw file run `python download_data.py`. If offline, use the packaged copy.
- **Download errors** — check the source link, connection and free space. Retry in a clean copy. A digest mismatch warrants preserving the local file and comparing it with the original.
- **Parsing** — use the documented delimiter and UTF-8. Re-extract a clean copy if spreadsheet software changed quoting, identifiers or dates.
- **Memory** — close other kernels and run one dashboard at a time. Avoid opening large exports in spreadsheet software.
- **Server** — if the default port is busy, run `python -m streamlit run app.py --server.port 8502`.
- **ComplaintLens** — Missing text does not reduce complaint counts. Timeliness uses only Yes and No.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for review standards and the pull request template.

Check open and closed issues and pull requests for overlap. From the project directory, create a branch before editing. Use a descriptive branch name such as `fix/short-description` or `docs/short-description`.

```sh
git switch -c fix/short-description
# After editing and testing
git status --short
git add -p .
git diff --cached
git commit -m "fix(ComplaintLens): describe the verified change"
git push -u origin HEAD
```

Stage new files explicitly by path. Open a pull request from your fork to the official repository's default branch. Review the Files changed tab and explain the evidence. **The pull request is the submission.**

## References

- [Consumer Financial Protection Bureau · Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/)
- [Pandas documentation](https://pandas.pydata.org/docs/) and [Streamlit documentation](https://docs.streamlit.io/)
- [Plotly Python](https://plotly.com/python/) and [Seaborn](https://seaborn.pydata.org/)
- [NIST statistical handbook](https://www.itl.nist.gov/div898/handbook/)

Thanks to the JIT ACM Student Chapter, the data providers and the maintainers of the open-source libraries listed above. Artwork was generated for this project and carries no provider endorsement.
