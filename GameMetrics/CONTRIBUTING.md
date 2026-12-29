# Contributing to GameMetrics

A title with a small audience can attract excellent reviews. A widely distributed release may account for more sales despite a lower rating. Explore these different signals at the release level, keeping market size, review volume and platform availability in view.

Contributors are welcome to combine analyses, improve code and documentation, add visualizations and propose new questions. Discuss assumptions in a GitHub issue or pull request so other contributors can reproduce the work.

## Understand the project and dataset

Read the [project guide](README.md) and [data dictionary](data/DATASET.md). Fictional releases span 2001–2025. Mobile and VR enter the platform pool later. A shared score influences user ratings and sales volume. Review counts scale with volume. Regional weights vary by title and genre, and worldwide units reflect the four markets combined. Titles and studio names are invented.

A release can have many more user reviews than critic reviews. Compare scores on compatible scales and disclose review coverage. Fictional sales cannot measure actual demand.

## Development setup and GitHub workflow

Fork the [domain repository](https://github.com/jitacm/15-days-dev-data-science). Replace YOUR-USERNAME with your GitHub handle. Use a short descriptive branch name with a prefix such as `feature/`, `fix/` or `docs/`.

```sh
git clone https://github.com/YOUR-USERNAME/15-days-dev-data-science.git
cd 15-days-dev-data-science/GameMetrics
git switch -c feature/gamemetrics-platform-analysis
```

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

## Project structure and changes

Use `src/` for reusable functions and `notebooks/` for investigations. New scripts, separate notebooks and visualization files can reduce merge conflicts. Paths in the table are suggestions and can include new modules. Preserve `data/raw/` byte for byte. Store derived tables in `data/processed/` and figures under `reports/figures/`. Record provenance and exclusion counts in the notebook.

### Cleaning and preprocessing

Publisher spacing and case vary. Release year, critic score, user score and age label may be unknown. A missing score can coexist with a recorded review count. Document what a blank means before changing it. Compare repeated identifiers against other fields. Keep the original value available when standardizing labels.

### Exploration, visualization and statistics

How do genre shares differ across regions? How does critic coverage vary by year? State which records qualify for each comparison and show the sample size. Compare medians with means when extreme observations might shift the result. A stacked bar shows genre composition. A paired scatter plot reveals rating agreement. A ranked dot plot highlights large releases.

### Documentation and code quality

Describe any new units, assumptions and derived columns in the guide. Use descriptive Python names, small functions and clear exceptions. Keep imports together and use project-relative paths. Add Markdown before analytical cells to state the question and after them to explain the evidence. Clear stale output. Include text alternatives for new charts.

## Contribution opportunities

### Beginner

| Contribution title | Problem description | Expected outcome | Suggested files | Difficulty |
|---|---|---|---|---|
| Missing release year treatment | Which platforms lack release years? | Unknown-year audit | `notebooks/GameMetrics.ipynb` | Beginner |
| Duplicate game identification | Do repeated titles share game IDs? | Duplicate review table | `notebooks/GameMetrics.ipynb` | Beginner |
| Publisher name standardization | Which publisher variants split sales totals? | Canonical publisher mapping | `notebooks/GameMetrics.ipynb` | Beginner |
| Genre distribution | Which genres have the broadest platform coverage? | Genre counts by platform | `notebooks/GameMetrics.ipynb` | Beginner |
| Rating distribution visualization | Are rating clusters visible on both scales? | Aligned histograms | `notebooks/GameMetrics.ipynb` | Beginner |
| Historical gaming industry trends | How does the mix of releases shift across eras? | Era comparison with explicit boundaries | `notebooks/GameMetrics.ipynb` | Beginner |
| Dataset documentation improvements | Where could readers confuse units with revenue? | Worked glossary of sales fields | `data/DATASET.md` | Beginner |

### Intermediate

| Contribution title | Problem description | Expected outcome | Suggested files | Difficulty |
|---|---|---|---|---|
| Platform popularity analysis | How does platform release share change over time? | Annual share plot | `notebooks/GameMetrics.ipynb` | Intermediate |
| Top-selling games | Are rankings sensitive to tied global totals? | Ranked titles with tie policy | `notebooks/GameMetrics.ipynb` | Intermediate |
| Year-wise release analysis | When do new platform categories appear? | Release timeline with incomplete years flagged | `notebooks/GameMetrics.ipynb` | Intermediate |
| Regional sales comparison | How do genre shares differ across regions? | Four normalized market profiles | `notebooks/GameMetrics.ipynb` | Intermediate |
| Publisher market share | How concentrated are sales among publishers? | Publisher share table | `notebooks/GameMetrics.ipynb` | Intermediate |
| Developer performance analysis | Which studios have enough titles for comparison? | Studio summaries with counts | `notebooks/GameMetrics.ipynb` | Intermediate |
| User rating analysis | Do low-review titles have wider user score ranges? | Review volume bands | `notebooks/GameMetrics.ipynb` | Intermediate |
| Critic rating analysis | How does critic coverage vary by year? | Annual critic coverage table | `notebooks/GameMetrics.ipynb` | Intermediate |
| User and critic rating comparison | Where do critics and users disagree most? | Paired score gaps on a common scale | `notebooks/GameMetrics.ipynb` | Intermediate |
| Genre-wise average sales | How sensitive are genre means to blockbusters? | Mean and median comparison | `notebooks/GameMetrics.ipynb` | Intermediate |
| Platform-wise sales | Which platforms have high sales per release? | Platform totals and per-title figures | `notebooks/GameMetrics.ipynb` | Intermediate |
| Age rating analysis | Which age labels dominate each genre? | Cross-tab including unknowns | `notebooks/GameMetrics.ipynb` | Intermediate |
| Regional gaming preferences | Which genres account for a larger share in Japan? | Regional share differences | `notebooks/GameMetrics.ipynb` | Intermediate |
| Sales outlier identification | Which games dominate the upper sales tail? | Quantile flags with title context | `notebooks/GameMetrics.ipynb` | Intermediate |
| Data consistency verification | Are any review counts or scores outside their scales? | Validation report | `notebooks/GameMetrics.ipynb` | Intermediate |
| Global sales recalculation | Do regional units reconcile with global sales? | Rounding-aware discrepancy log | `notebooks/GameMetrics.ipynb` | Intermediate |

### Advanced

| Contribution title | Problem description | Expected outcome | Suggested files | Difficulty |
|---|---|---|---|---|
| Interactive gaming dashboard | How can users compare selected platforms? | Filterable offline chart panel | `notebooks/GameMetrics.ipynb` | Advanced |
| Automated analytical reports | Can yearly summaries be refreshed consistently? | Repeatable report script | `src/report.py` | Advanced |

## Testing and pull requests

Check review counts for negative numbers and test regional sums at four decimal places. Preserve unmatched ratings when comparing scales. Test changed loader behavior with temporary inputs. Run the script and restart the notebook kernel before running all cells. Summarize analytical assumptions, list checks performed and explain any change in record counts.

Stage the files you edited. This example stages the main notebook. Adapt the path and the commit summary to your changes. Use `feat` for functionality, `fix` for corrections and `docs` for writing.

```sh
git status --short
git add notebooks/GameMetrics.ipynb
git diff --cached --stat
git commit -m "feat: implement regional gaming sales comparison"
git push -u origin feature/gamemetrics-platform-analysis
```

Open a pull request from your fork to the original domain repository. Include the question, method, validation evidence and limitations. Respond to maintainer feedback and push revisions to the same branch.

### Pull request checklist

- [ ] Python scripts and notebook cells run in sequence with documented dependencies.
- [ ] Source CSVs remain unchanged and derived files have clear provenance.
- [ ] Cleaning assumptions, exclusions and calculations are reproducible.
- [ ] Charts have titles, axis labels, units and accessible captions.
- [ ] Evidence supports the conclusions and causal claims are avoided.
- [ ] No confidential information, caches, temporary files or unrelated project changes are included.
- [ ] Documentation reflects the updated workflow.

## Responsible use and community conduct

Keep examples synthetic. Never add personal identifiers or attempt to identify individuals. Credit reused work and verify redistribution rights. Review methods respectfully, share reproducible examples and make room for contributors learning Python.
