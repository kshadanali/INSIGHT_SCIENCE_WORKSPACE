"""CSV analysis toolkit using Pandas with an in-memory sample CSV dataset."""

import io
from pathlib import Path
import pandas as pd

# Built-in sample CSV so this script runs cleanly with zero external files
SAMPLE_CSV_TEXT = """experiment_id,domain,temperature_c,yield_pct,duration_min
EXP-01,Chemistry,25.0,82.4,45
EXP-02,Chemistry,30.0,87.1,42
EXP-03,Chemistry,35.0,,40
EXP-04,Biology,37.0,91.2,120
EXP-05,Biology,37.0,89.5,115
EXP-06,Biology,39.0,84.0,130
EXP-07,Physics,22.0,95.3,30
EXP-08,Physics,24.0,96.1,28
"""


def load_csv(source: str | Path | io.StringIO) -> pd.DataFrame:
    """Load CSV data from a file path or in-memory StringIO stream."""
    return pd.read_csv(source)


def profile_dataframe(df: pd.DataFrame) -> dict[str, object]:
    """Inspect shape, column types, missing counts, and duplicate rows."""
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isna().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
    }


def clean_numeric_missing(df: pd.DataFrame, strategy: str = "median") -> pd.DataFrame:
    """Return a copy with missing numeric values filled using median or mean."""
    cleaned = df.copy()
    numeric_cols = cleaned.select_dtypes(include="number").columns
    for col in numeric_cols:
        if cleaned[col].isna().any():
            fill_value = (
                cleaned[col].median() if strategy == "median" else cleaned[col].mean()
            )
            cleaned[col] = cleaned[col].fillna(fill_value)
    return cleaned


def main() -> None:
    # 1. Load sample CSV (replace io.StringIO(...) with a file path to analyze your own CSV)
    df = load_csv(io.StringIO(SAMPLE_CSV_TEXT))
    profile = profile_dataframe(df)

    print("=== CSV Data Profile ===")
    print(f"Shape          : {profile['rows']} rows x {profile['columns']} columns")
    print(f"Duplicate rows : {profile['duplicate_rows']}")
    print(f"Missing values : {profile['missing_values']}")

    # 2. Fill missing numeric entries safely without mutating the original DataFrame
    cleaned_df = clean_numeric_missing(df, strategy="median")

    # 3. Print overall descriptive statistics
    print("\n=== Numeric Summary (After Median Imputation) ===")
    print(cleaned_df.describe().round(2).to_string())

    # 4. Aggregate key metrics by scientific domain
    grouped = (
        cleaned_df.groupby("domain", as_index=False)
        .agg(
            experiments=("experiment_id", "count"),
            avg_yield_pct=("yield_pct", "mean"),
            avg_duration_min=("duration_min", "mean"),
        )
        .round(2)
    )
    print("\n=== Domain Summary ===")
    print(grouped.to_string(index=False))


if __name__ == "__main__":
    main()
