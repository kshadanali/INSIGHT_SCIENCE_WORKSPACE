# Data Science

Workspace folder for end-to-end data wrangling, exploratory data analysis (EDA), visualization, and reproducible notebooks or scripts.

## What Belongs Here

- Data cleaning, transformation, and feature engineering pipelines
- Exploratory data analysis (EDA) scripts and Jupyter notebooks
- Publication-ready charts and summary tables
- Reproducible analysis reports and key insights

## Starter File

- [`data_science_starter.py`](./data_science_starter.py) — Uses NumPy and Pandas to create a small sample dataset, handle missing values safely, summarize numeric columns, and compute grouped averages.

## How to Run

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`) using the existing `.venv` environment:

```powershell
.\.venv\Scripts\python.exe Data_Science\data_science_starter.py
```

## Sample Project Idea

**Exploratory Data Analysis Pipeline:** Load a CSV dataset from `../Data_Files/`, profile missing values, duplicates, and outliers, generate summary tables by category, save clean visual charts with Matplotlib, and write a concise findings report in `../Reports/`.

## Suggested Organization

Keep raw source data untouched in `../Data_Files/`, place per-project scripts or notebooks in subfolders under `Data_Science/`, and save final deliverables to `../Reports/`.
