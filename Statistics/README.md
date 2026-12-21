# Statistics

Workspace folder for probability, descriptive statistics, hypothesis testing, regression, experimental design, and statistical inference.

## What Belongs Here

- Descriptive summaries, distributions, and confidence intervals
- Parametric and non-parametric hypothesis tests
- Power analysis, A/B test evaluations, and experimental design
- Regression diagnostics and assumption checks

## Starter File

- [`statistics_starter.py`](./statistics_starter.py) — Uses NumPy and SciPy (`scipy.stats`) to calculate descriptive statistics (mean, median, sample standard deviation, IQR) and run a one-sample t-test with a plain-English interpretation.

## How to Run

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`) using the existing `.venv` environment:

```powershell
.\.venv\Scripts\python.exe Statistics\statistics_starter.py
```

## Sample Project Idea

**A/B Test Evaluation Toolkit:** Write a script that compares a control group and a treatment group using Welch's t-test (or a proportion z-test for conversion rates), reports 95% confidence intervals, effect size (Cohen's d), and checks basic normality assumptions.

## Suggested Organization

Place each analysis in its own subfolder (for example, `Statistics/ab_test_study/`), keep raw datasets in `../Data_Files/`, and document assumption checks in `../Verification/`.
