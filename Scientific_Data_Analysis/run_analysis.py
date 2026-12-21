"""End-to-end automated analysis runner for sample_scientific_data.csv.

Workflow:
1. Load sample CSV data.
2. Detect missing values and duplicate rows.
3. Clean data (remove duplicates, median-impute missing numeric entries).
4. Run descriptive statistics and Pearson correlation analysis.
5. Run SciPy hypothesis tests (Welch's t-test & one-way ANOVA).
6. Fit a Statsmodels OLS regression model (yield_pct ~ temperature_c).
7. Generate and save automated text summary, cleaned CSV, and styled Excel report.
8. Re-load the exported Excel workbook to verify Excel reading works end-to-end.
"""

from pathlib import Path
import sys

# Ensure sibling module imports cleanly when run directly
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from data_analysis_toolkit import (  # noqa: E402
    build_automated_summary,
    clean_dataset,
    compute_correlations,
    compute_descriptive_stats,
    export_results,
    inspect_data_quality,
    load_dataset,
    one_way_anova,
    run_ols_regression,
    welch_two_sample_ttest,
)


def main() -> None:
    input_csv = SCRIPT_DIR / "sample_scientific_data.csv"
    out_dir = SCRIPT_DIR / "outputs"
    cleaned_csv = out_dir / "cleaned_scientific_data.csv"
    excel_report = out_dir / "cleaned_scientific_analysis.xlsx"
    summary_txt = out_dir / "automated_analysis_summary.txt"

    # 1. Load dataset
    raw_df = load_dataset(input_csv)

    # 2. Detect missing values & duplicates
    quality_before = inspect_data_quality(raw_df)

    # 3. Clean dataset safely
    cleaned_df, cleaning_log = clean_dataset(
        raw_df, numeric_strategy="median", remove_duplicates=True
    )

    # 4. Descriptive statistics & correlation matrix
    desc_stats = compute_descriptive_stats(cleaned_df)
    corr_matrix, top_pairs = compute_correlations(cleaned_df, method="pearson")

    # 5. Hypothesis tests (SciPy)
    ttest_res = welch_two_sample_ttest(
        cleaned_df,
        group_col="group",
        value_col="yield_pct",
        group_a="Control",
        group_b="Treatment",
        alpha=0.05,
    )
    anova_res = one_way_anova(
        cleaned_df, group_col="domain", value_col="yield_pct", alpha=0.05
    )

    # 6. Linear regression (Statsmodels OLS)
    ols_res = run_ols_regression(
        cleaned_df, predictor_col="temperature_c", target_col="yield_pct"
    )

    # 7. Build and save automated text summary
    summary_text = build_automated_summary(
        source_name=input_csv.name,
        quality_before=quality_before,
        cleaning_log=cleaning_log,
        top_correlations=top_pairs,
        ttest_result=ttest_res,
        anova_result=anova_res,
        ols_result=ols_res,
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_txt.write_text(summary_text, encoding="utf-8")

    # 8. Export cleaned CSV and styled multi-sheet Excel workbook
    csv_out, xlsx_out = export_results(
        cleaned_df=cleaned_df,
        csv_output_path=cleaned_csv,
        excel_output_path=excel_report,
        descriptive_stats=desc_stats,
        corr_matrix=corr_matrix,
    )

    # 9. Verify Excel round-trip reading via load_dataset()
    excel_roundtrip_df = load_dataset(xlsx_out, sheet_name="Cleaned_Data")
    assert excel_roundtrip_df.shape == cleaned_df.shape, "Excel round-trip shape mismatch!"

    # Print full report and output paths
    print(summary_text)
    print("=== Descriptive Statistics ===")
    print(desc_stats.to_string())
    print("\n=== Exported Output Files ===")
    print(f"  [OK] {csv_out} ({csv_out.stat().st_size:,} bytes)")
    print(f"  [OK] {xlsx_out} ({xlsx_out.stat().st_size:,} bytes)")
    print(f"  [OK] {summary_txt} ({summary_txt.stat().st_size:,} bytes)")
    print(f"\nExcel round-trip check passed: {excel_roundtrip_df.shape[0]} rows x {excel_roundtrip_df.shape[1]} cols")


if __name__ == "__main__":
    main()
