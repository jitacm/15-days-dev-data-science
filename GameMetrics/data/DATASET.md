# GameMetrics data guide

Original synthetic teaching data for GameMetrics. No external collection or source URL applies. The CSV files are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) for copying, adaptation and redistribution. All files use UTF-8, comma separators and a header row.

Use these records to practice comparing genre and platform while tracking changes in coverage.

- **video_games.csv** contains 10,605 records and 17 columns.

## Design and assumptions

The simulation uses Python's seeded random stream with seed **311**. Fictional releases span 2001–2025. Mobile and VR enter the platform pool later. A shared score influences user ratings and sales volume. Review counts scale with volume. Regional weights vary by title and genre, and worldwide units reflect the four markets combined. Titles and studio names are invented. Row order is shuffled. The seed documents the original simulation and the bundled files are the reference snapshot.

## Categories and time

PC, Handheld, Console, Mobile and VR describe device families. Racing, Puzzle, Adventure, Strategy, Sports, Simulation, Action and RPG describe the primary genre. All denotes a general audience and 7+, 12+, 16+ and 18+ are fictional age bands. Sales are copies in millions, so 0.01 represents 10,000 copies. Release years are calendar integers. Missing entries can cause floating-point inference. A dash in the unit column indicates an identifier, label or calendar value. Examples show populated entries. Pandas may initially represent dates as text and nullable integers as decimals.

## Schema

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

## Blanks and deliberate quality issues

An empty CSV field indicates an unknown or inapplicable value. Preserve the distinction from numeric zero. Publisher spacing and case vary. Release year, critic score, user score and age label may be unknown. A missing score can coexist with a recorded review count. Release years are calendar integers. Missing entries can cause floating-point inference.Exact copies were appended to about 1% of the observations. Investigate extreme values before excluding them. Review unfamiliar categories against the vocabulary before treating them as invalid.

## Cleaning and validation

Record group sizes before and after each change. Keep original labels alongside proposed mappings until ambiguous cases have been reviewed. Compare repeated IDs across all fields before deciding what to retain. Check review counts for negative numbers and test regional sums at four decimal places. Preserve unmatched ratings when comparing scales.

## Load and preserve

Run `python src/load_data.py` from the project root. For a Python session in that directory use

```python
from src.load_data import load_dataset

df = load_dataset()
```

Leave [raw inputs](raw/) unchanged. Save derived tables under [processed](processed/) and document source columns, exclusions and transformation order.

## Interpretation and privacy

A release can have many more user reviews than critic reviews. Compare scores on compatible scales and disclose review coverage. Fictional sales cannot measure actual demand. Never join identifiers to personal information. Label published summaries as synthetic and include coverage limits. See the [project guide](../README.md).
