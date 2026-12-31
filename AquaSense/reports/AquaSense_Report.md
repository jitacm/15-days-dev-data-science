# AquaSense — Analytical report

**Synthetic teaching data; not a drinking-water safety assessment.**

Retained 5,500 of 5,555 rows; 10 states, 50 districts, 300 stations, 6 sources. Dates 2021-01-01 to 2025-12-31.

## Findings

### Hardness and conductivity separate source types

Groundwater median hardness is 335.8 mg/L versus 113.4 mg/L for municipal supply. Median conductivity is 828.9 versus 381.4 µS/cm, respectively. These are descriptive source profiles, not safety categories.

### Dissolved solids are closely associated with conductivity

Pearson r = 0.983 across 5,500 paired readings; hardness and solids r = 0.939. The simulator intentionally links these variables, so this does not establish an independent real-world discovery.

### Surface turbidity varies by calendar period

River, lake and reservoir samples have median turbidity 6.89 NTU in Jun–Sep (n=925) versus 1.49 NTU in other months (n=1,825). These month groups are illustrative; no observed rainfall data exists.

### Municipal chloramines have a distinct profile

Median municipal-supply chloramines are 1.47 mg/L versus 0.06 mg/L in river samples. The distribution reflects simulation assumptions, not treatment effectiveness.

### Missingness matters

After exact deduplication, 211 pH, 197 sulphate and 226 temperature readings remain unknown. Each metric uses its own available sample count; correlations use pairwise complete records.

### Districts are not directly interchangeable

District median conductivity spans 409.6–589.2 µS/cm (Kota and Purnia). Source and station mix can explain some of the difference; compare matched sources before drawing geographic conclusions.

### Unusual readings require review, not automatic deletion

631 measurement-level flags across 577 samples fall outside their source-specific 1.5×IQR fences. These values remain in all summaries. The flags are not regulatory thresholds.

## Visual evidence

### Data completeness
![Data completeness](figures/01_data_quality.png)
Missing measurements before and after removing exact copies. Rates use the corresponding total rows.

### Sampling coverage
![Sampling coverage](figures/02_sampling_coverage.png)
Counts represent retained observations, not population prevalence or water safety.

### Measurement distributions
![Measurement distributions](figures/03_distributions.png)
Histograms show available readings; dashed lines mark medians. Missing readings are not replaced.

### Source-level distributions
![Source-level distributions](figures/04_source_comparison.png)
Boxes show the median and middle 50%; whiskers use 1.5×IQR. Individual points outside whiskers are retained.

### Measurement relationships
![Measurement relationships](figures/05_correlation.png)
Pearson coefficients use pairwise complete observations; see pair counts in the tables. Correlation is not causation.

### Hardness, solids and conductivity
![Hardness, solids and conductivity](figures/06_relationships.png)
Individual samples colored by source; strong associations are expected from the synthetic generator.

### Monthly seasonal patterns
![Monthly seasonal patterns](figures/07_seasonality.png)
Calendar-month medians pool 2021–2025; shaded bands show the 25th–75th percentiles, not confidence intervals.

### Year-by-year monitoring
![Year-by-year monitoring](figures/08_time_trends.png)
Annual medians and sample counts; variation can reflect changes in the mix of stations or sources.

### District coverage by source
![District coverage by source](figures/09_district_coverage.png)
Each cell counts retained samples. District comparisons must consider sample coverage and source mix.

### District conductivity
![District conductivity](figures/10_district_conductivity.png)
Median and interquartile range for every district; descriptive ordering, not a safety ranking.

### Unusual readings
![Unusual readings](figures/11_extremes.png)
Within-source 1.5×IQR flags are exploratory, not errors or regulatory exceedances.

### Missingness by source
![Missingness by source](figures/12_missingness_by_source.png)
Percentage of missing readings per source; suggests where measurement coverage differs.

## Data and methods

[Cleaning audit](../data/processed/cleaning_audit.csv) · [Source statistics](../data/processed/source_statistics.csv) · [District statistics](../data/processed/district_statistics.csv) · [Pair counts](../data/processed/correlation_pair_counts.csv) · [Outlier flags](../data/processed/outlier_flags.csv)

[Interactive report](AquaSense_Report.html) · [Notebook](../notebooks/AquaSense.ipynb) · [Project guide](../README.md)