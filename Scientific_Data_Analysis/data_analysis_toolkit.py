"""Scientific Data Analysis & Automation Toolkit.

Built on the workspace's pre-installed libraries:
- Pandas       : CSV/Excel I/O, data cleaning, and aggregation
- NumPy        : Numerical calculations
- SciPy        : Hypothesis testing (Welch's t-test, one-way ANOVA)
- Statsmodels  : Ordinary Least Squares (OLS) linear regression
- OpenPyXL     : Styled multi-sheet Excel export
"""

from pathlib import Path
from typing import Optional

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
import pandas as pd
from scipy import stats
import statsmodels.api as sm


# ---------------------------------------------------------------------------
# 1. File Reading (CSV & Excel)
# ---------------------------------------------------------------------------
def load_dataset(file_path: str | Path, sheet_name: str | int = 0) -> pd.DataFrame:
    """Load a scientific dataset from a CSV (.csv) or Excel (.xlsx/.xls) file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in {".xlsx", ".xls"}:
        # Uses OpenPyXL for modern .xlsx files
        return pd.read_excel(path, sheet_name=sheet_name, engine="openpyxl")
    raise ValueError(f"Unsupported file format '{suffix}'. Use .csv or .xlsx.")


# ---------------------------------------------------------------------------
# 2. Data Quality Detection & Cleaning
# ---------------------------------------------------------------------------
def inspect_data_quality(df: pd.DataFrame) -> dict[str, object]:
    """Detect missing values (counts & %) and exact duplicate records."""
    missing_counts = df.isna().sum()
    missing_pct = (missing_counts / len(df) * 100.0).round(2) if len(df) else missing_counts
    duplicate_count = int(df.duplicated().sum())

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "duplicate_rows": duplicate_count,
        "total_missing_cells": int(missing_counts.sum()),
        "missing_by_column": {
            col: int(cnt) for col, cnt in missing_counts.items() if cnt > 0
        },
        "missing_pct_by_column": {
            col: float(pct) for col, pct in missing_pct.items() if pct > 0
        },
    }


def clean_dataset(
    df: pd.DataFrame,
    numeric_strategy: str = "median",
    remove_duplicates: bool = True,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Clean duplicates and missing values without mutating the input DataFrame."""
    if numeric_strategy not in {"median", "mean"}:
        raise ValueError("numeric_strategy must be 'median' or 'mean'.")

    cleaned = df.copy()
    duplicates_removed = 0
    if remove_duplicates:
        before = len(cleaned)
        cleaned = cleaned.drop_duplicates().reset_index(drop=True)
        duplicates_removed = before - len(cleaned)

    imputed_values: dict[str, str | float] = {}
    for col in cleaned.columns:
        if cleaned[col].isna().any():
            if pd.api.types.is_numeric_dtype(cleaned[col]):
                fill_val = (
                    float(cleaned[col].median())
                    if numeric_strategy == "median"
                    else float(cleaned[col].mean())
                )
                cleaned[col] = cleaned[col].fillna(fill_val)
                imputed_values[col] = round(fill_val, 3)
            else:
                mode_vals = cleaned[col].mode(dropna=True)
                fill_text = str(mode_vals.iloc[0]) if not mode_vals.empty else "Unknown"
                cleaned[col] = cleaned[col].fillna(fill_text)
                imputed_values[col] = fill_text

    cleaning_log = {
        "duplicates_removed": duplicates_removed,
        "numeric_strategy": numeric_strategy,
        "imputed_values": imputed_values,
        "rows_after_cleaning": int(len(cleaned)),
    }
    return cleaned, cleaning_log


# ---------------------------------------------------------------------------
# 3. Descriptive Statistics & Correlation Analysis
# ---------------------------------------------------------------------------
def compute_descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Compute descriptive statistics (including IQR, skewness, kurtosis)."""
    numeric_df = df.select_dtypes(include="number")
    summary = numeric_df.describe().T
    summary["median"] = numeric_df.median()
    summary["iqr"] = summary["75%"] - summary["25%"]
    summary["skewness"] = numeric_df.skew()
    summary["kurtosis"] = numeric_df.kurt()

    ordered_cols = [
        "count",
        "mean",
        "median",
        "std",
        "min",
        "25%",
        "75%",
        "iqr",
        "max",
        "skewness",
        "kurtosis",
    ]
    return summary[ordered_cols].round(3)


def compute_correlations(
    df: pd.DataFrame, method: str = "pearson"
) -> tuple[pd.DataFrame, list[tuple[str, str, float]]]:
    """Compute correlation matrix and return top strongest unique variable pairs."""
    numeric_df = df.select_dtypes(include="number")
    corr_matrix = numeric_df.corr(method=method).round(3)

    pairs: list[tuple[str, str, float]] = []
    cols = list(corr_matrix.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            val = float(corr_matrix.iloc[i, j])
            pairs.append((cols[i], cols[j], val))

    pairs.sort(key=lambda item: abs(item[2]), reverse=True)
    return corr_matrix, pairs


# ---------------------------------------------------------------------------
# 4. Hypothesis Testing (SciPy) & OLS Regression (Statsmodels)
# ---------------------------------------------------------------------------
def welch_two_sample_ttest(
    df: pd.DataFrame,
    group_col: str,
    value_col: str,
    group_a: str,
    group_b: str,
    alpha: float = 0.05,
) -> dict[str, object]:
    """Perform Welch's two-sample t-test (unequal variances) using SciPy."""
    a_vals = df.loc[df[group_col] == group_a, value_col].dropna().to_numpy(dtype=float)
    b_vals = df.loc[df[group_col] == group_b, value_col].dropna().to_numpy(dtype=float)

    # Compare group_b minus group_a so the t-statistic sign matches diff_b_minus_a
    result = stats.ttest_ind(b_vals, a_vals, equal_var=False)
    t_stat = float(result.statistic)
    p_value = float(result.pvalue)

    return {
        "test": f"Welch's t-test ({group_b} vs. {group_a} on {value_col})",
        "n_a": len(a_vals),
        "n_b": len(b_vals),
        "mean_a": round(float(np.mean(a_vals)), 3),
        "mean_b": round(float(np.mean(b_vals)), 3),
        "diff_b_minus_a": round(float(np.mean(b_vals) - np.mean(a_vals)), 3),
        "t_statistic": round(t_stat, 4),
        "p_value": p_value,
        "alpha": alpha,
        "significant": bool(p_value < alpha),
    }


def one_way_anova(
    df: pd.DataFrame, group_col: str, value_col: str, alpha: float = 0.05
) -> dict[str, object]:
    """Run one-way ANOVA across all categories in `group_col` using SciPy."""
    grouped_arrays = [
        grp[value_col].dropna().to_numpy(dtype=float)
        for _name, grp in df.groupby(group_col)
    ]
    labels = [str(name) for name, _grp in df.groupby(group_col)]

    result = stats.f_oneway(*grouped_arrays)
    f_stat = float(result.statistic)
    p_value = float(result.pvalue)

    return {
        "test": f"One-way ANOVA ({value_col} across {group_col})",
        "groups": labels,
        "f_statistic": round(f_stat, 4),
        "p_value": p_value,
        "alpha": alpha,
        "significant": bool(p_value < alpha),
    }


def run_ols_regression(
    df: pd.DataFrame, predictor_col: str, target_col: str
) -> dict[str, float | str]:
    """Fit a simple OLS linear regression model using Statsmodels."""
    subset = df[[predictor_col, target_col]].dropna()
    X = sm.add_constant(subset[predictor_col].astype(float))
    y = subset[target_col].astype(float)

    model = sm.OLS(y, X).fit()
    return {
        "formula": f"{target_col} ~ {predictor_col}",
        "n_obs": int(model.nobs),
        "intercept": round(float(model.params["const"]), 4),
        "slope": round(float(model.params[predictor_col]), 4),
        "r_squared": round(float(model.rsquared), 4),
        "adj_r_squared": round(float(model.rsquared_adj), 4),
        "p_value_slope": float(model.pvalues[predictor_col]),
        "f_statistic": round(float(model.fvalue), 4),
    }


# ---------------------------------------------------------------------------
# 5. Automated Summary Report Generator
# ---------------------------------------------------------------------------
def build_automated_summary(
    source_name: str,
    quality_before: dict[str, object],
    cleaning_log: dict[str, object],
    top_correlations: list[tuple[str, str, float]],
    ttest_result: dict[str, object],
    anova_result: dict[str, object],
    ols_result: dict[str, float | str],
) -> str:
    """Create a plain-text automated analysis summary for quick review."""
    lines = [
        "================================================================",
        "AUTOMATED SCIENTIFIC DATA ANALYSIS SUMMARY",
        "================================================================",
        f"Source dataset      : {source_name}",
        "",
        "1. DATA QUALITY & CLEANING",
        f"   Rows before clean : {quality_before['rows']} x {quality_before['columns']} cols",
        f"   Duplicates found  : {quality_before['duplicate_rows']} (removed: {cleaning_log['duplicates_removed']})",
        f"   Missing cells     : {quality_before['total_missing_cells']} {quality_before['missing_by_column']}",
        f"   Imputation ({cleaning_log['numeric_strategy']}): {cleaning_log['imputed_values']}",
        f"   Rows after clean  : {cleaning_log['rows_after_cleaning']}",
        "",
        "2. TOP CORRELATIONS (PEARSON)",
    ]
    for col1, col2, r_val in top_correlations[:5]:
        direction = "positive" if r_val >= 0 else "negative"
        lines.append(f"   - {col1} vs. {col2}: r = {r_val:+.3f} ({direction})")

    sig_t = "SIGNIFICANT (reject H0)" if ttest_result["significant"] else "not significant"
    sig_a = "SIGNIFICANT (reject H0)" if anova_result["significant"] else "not significant"

    lines.extend(
        [
            "",
            "3. HYPOTHESIS TESTING (SCIPY, alpha = 0.05)",
            f"   - {ttest_result['test']}",
            f"     Means: {ttest_result['mean_a']} vs. {ttest_result['mean_b']} "
            f"(diff = {ttest_result['diff_b_minus_a']:+.3f})",
            f"     t = {ttest_result['t_statistic']:.4f}, p = {ttest_result['p_value']:.4e} -> {sig_t}",
            f"   - {anova_result['test']}",
            f"     Groups: {', '.join(anova_result['groups'])}",
            f"     F = {anova_result['f_statistic']:.4f}, p = {anova_result['p_value']:.4e} -> {sig_a}",
            "",
            "4. LINEAR REGRESSION (STATSMODELS OLS)",
            f"   - Model    : {ols_result['formula']} (n = {ols_result['n_obs']})",
            f"   - Equation : y = {ols_result['slope']} * x + {ols_result['intercept']}",
            f"   - R^2      : {ols_result['r_squared']} (adj. R^2 = {ols_result['adj_r_squared']})",
            f"   - F-stat   : {ols_result['f_statistic']}, slope p = {ols_result['p_value_slope']:.4e}",
            "================================================================",
        ]
    )
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# 6. Export to CSV and Styled Multi-Sheet Excel (OpenPyXL)
# ---------------------------------------------------------------------------
def _style_excel_workbook(excel_path: Path) -> None:
    """Apply clean header styling and auto-fit column widths using OpenPyXL."""
    wb = openpyxl.load_workbook(excel_path)
    header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        # Style header row
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # Auto-fit column widths with modest padding
        for col_cells in ws.columns:
            max_len = max(len(str(c.value)) if c.value is not None else 0 for c in col_cells)
            col_letter = col_cells[0].column_letter
            ws.column_dimensions[col_letter].width = min(max_len + 4, 32)

    wb.save(excel_path)


def export_results(
    cleaned_df: pd.DataFrame,
    csv_output_path: str | Path,
    excel_output_path: str | Path,
    descriptive_stats: Optional[pd.DataFrame] = None,
    corr_matrix: Optional[pd.DataFrame] = None,
) -> tuple[Path, Path]:
    """Export cleaned data to CSV and a styled multi-sheet Excel workbook."""
    csv_path = Path(csv_output_path)
    xlsx_path = Path(excel_output_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    xlsx_path.parent.mkdir(parents=True, exist_ok=True)

    cleaned_df.to_csv(csv_path, index=False)

    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        cleaned_df.to_excel(writer, sheet_name="Cleaned_Data", index=False)
        if descriptive_stats is not None:
            descriptive_stats.to_excel(writer, sheet_name="Descriptive_Stats", index=True)
        if corr_matrix is not None:
            corr_matrix.to_excel(writer, sheet_name="Correlation_Matrix", index=True)

    _style_excel_workbook(xlsx_path)
    return csv_path, xlsx_path


def main() -> None:
    """Quick self-check verifying imports and helper availability."""
    print("=== Scientific Data Analysis Toolkit Self-Check ===")
    print(f"pandas      : {pd.__version__}")
    print(f"numpy       : {np.__version__}")
    print(f"openpyxl    : {openpyxl.__version__}")
    print("scipy.stats & statsmodels.api imported successfully.")
    print("Run `run_analysis.py` to execute the full sample pipeline.")


if __name__ == "__main__":
    main()
