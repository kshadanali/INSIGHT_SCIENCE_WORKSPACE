"""Beginner-friendly Statistics starter script using NumPy and SciPy."""

import numpy as np
from scipy import stats


def main() -> None:
    # Sample measurement data (e.g., reaction times or test scores)
    sample = np.array([102.4, 98.7, 105.1, 101.2, 99.8, 104.3, 100.5, 103.6, 97.9, 106.0])
    null_mean = 100.0  # Hypothesized population mean
    alpha = 0.05       # Significance level

    # 1. Descriptive statistics
    mean = float(np.mean(sample))
    median = float(np.median(sample))
    std_dev = float(np.std(sample, ddof=1))  # ddof=1 gives sample standard deviation
    q1, q3 = np.percentile(sample, [25, 75])
    iqr = float(q3 - q1)

    print("=== Descriptive Statistics ===")
    print(f"n        : {len(sample)}")
    print(f"Mean     : {mean:.3f}")
    print(f"Median   : {median:.3f}")
    print(f"Std Dev  : {std_dev:.3f} (sample, ddof=1)")
    print(f"IQR      : {iqr:.3f} (Q1={q1:.3f}, Q3={q3:.3f})")

    # 2. One-sample two-sided t-test: H0 = population mean equals null_mean
    test_result = stats.ttest_1samp(sample, popmean=null_mean)
    t_stat = float(test_result.statistic)
    p_value = float(test_result.pvalue)

    print("\n=== One-Sample t-Test ===")
    print(f"H0 mean  : {null_mean:.2f}")
    print(f"t-stat   : {t_stat:.4f}")
    print(f"p-value  : {p_value:.4f}")
    print(f"alpha    : {alpha:.2f}")

    if p_value < alpha:
        print("Result   : Reject H0 (statistically significant difference from null mean).")
    else:
        print("Result   : Fail to reject H0 (no significant difference detected).")


if __name__ == "__main__":
    main()
