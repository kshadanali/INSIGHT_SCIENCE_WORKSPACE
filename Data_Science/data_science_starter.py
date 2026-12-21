"""Beginner-friendly Data Science starter script using NumPy and Pandas."""

import numpy as np
import pandas as pd


def main() -> None:
    # 1. Create a small sample dataset in memory (no external file needed)
    df = pd.DataFrame(
        {
            "student": ["Asha", "Ben", "Chitra", "Dev", "Elena", "Farhan"],
            "track": ["Physics", "Math", "Physics", "Data", "Math", "Data"],
            "score": [88.0, 92.0, np.nan, 79.0, 95.0, 84.0],
            "hours_studied": [6.5, 8.0, 5.5, 4.0, 9.0, 5.0],
        }
    )

    print("=== Raw Dataset ===")
    print(df.to_string(index=False))

    # 2. Check for missing values and fill missing score with the column median
    missing_before = int(df["score"].isna().sum())
    median_score = float(df["score"].median())
    df["score"] = df["score"].fillna(median_score)

    print(f"\nMissing scores before imputation: {missing_before}")
    print(f"Filled missing score(s) with median: {median_score:.2f}")

    # 3. Compute overall summary statistics
    print("\n=== Summary Statistics ===")
    print(df[["score", "hours_studied"]].describe().round(2).to_string())

    # 4. Aggregate average score and study hours by track
    summary_by_track = (
        df.groupby("track", as_index=False)
        .agg(
            avg_score=("score", "mean"),
            avg_hours=("hours_studied", "mean"),
            count=("student", "count"),
        )
        .round(2)
    )

    print("\n=== Averages by Track ===")
    print(summary_by_track.to_string(index=False))


if __name__ == "__main__":
    main()
