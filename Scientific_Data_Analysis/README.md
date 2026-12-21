# Scientific Data Analysis & Automation Toolkit

A reusable, automated data analysis pipeline inside `INSIGHT_SCIENCE_WORKSPACE`, built with the workspace's existing `.venv` environment and pre-installed **Pandas**, **NumPy**, **SciPy**, **Statsmodels**, and **OpenPyXL**.

## Included Files

| File | Description |
| :--- | :--- |
| [`data_analysis_toolkit.py`](./data_analysis_toolkit.py) | Modular functions for CSV/Excel loading, data quality checks, cleaning, descriptive stats, correlation, hypothesis testing (SciPy), OLS regression (Statsmodels), automated summary generation, and styled CSV/Excel export |
| [`sample_scientific_data.csv`](./sample_scientific_data.csv) | Synthetic 32-row dataset (including 2 intentional duplicate rows and 3 missing values) to demonstrate end-to-end cleaning and statistical testing |
| [`run_analysis.py`](./run_analysis.py) | Automated runner that executes the full pipeline and saves all outputs inside `outputs/` |
| [`README.md`](./README.md) | Setup, usage, and beginner-friendly examples |

## Features

- **CSV & Excel reading:** `load_dataset(path)` supports `.csv` and `.xlsx` (via OpenPyXL).
- **Data quality checks:** Detects missing values (counts and percentages) and exact duplicate rows.
- **Automated cleaning:** Safely drops duplicates and imputes missing numeric values with median or mean (without modifying raw input files).
- **Descriptive statistics:** Count, mean, median, std, min, Q1, Q3, IQR, max, skewness, and kurtosis.
- **Correlation analysis:** Pearson (or Spearman) correlation matrix plus top strongest pairs.
- **Hypothesis testing & modeling:** Welch's two-sample t-test and one-way ANOVA (SciPy) plus OLS linear regression (Statsmodels).
- **Automated summary & exports:** Writes a plain-text summary report, a cleaned CSV, and a styled multi-sheet Excel workbook (`Cleaned_Data`, `Descriptive_Stats`, `Correlation_Matrix`).

## How to Run (Using `.venv`)

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`):

```powershell
# Quick library self-check
.\.venv\Scripts\python.exe Scientific_Data_Analysis\data_analysis_toolkit.py

# Run the full automated analysis pipeline
.\.venv\Scripts\python.exe Scientific_Data_Analysis\run_analysis.py
```

Outputs are created in `Scientific_Data_Analysis\outputs\`:

- `cleaned_scientific_data.csv`
- `cleaned_scientific_analysis.xlsx`
- `automated_analysis_summary.txt`

## Example: Reusing the Toolkit on Your Own File

```python
from Scientific_Data_Analysis.data_analysis_toolkit import (
    clean_dataset,
    compute_descriptive_stats,
    inspect_data_quality,
    load_dataset,
)

df = load_dataset("path/to/your_data.xlsx")
print(inspect_data_quality(df))

cleaned_df, log = clean_dataset(df, numeric_strategy="median")
print(compute_descriptive_stats(cleaned_df))
```

## Notes

- No additional packages are required beyond the workspace's existing `.venv`.
- `sample_scientific_data.csv` is **synthetic demonstration data** created to exercise cleaning, duplicate removal, hypothesis testing, regression, and export automation.
