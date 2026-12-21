"""Generate 6 high-resolution sample scientific graphs from sample_dataset.csv.

Demonstrates every chart type supported by `visualization_toolkit.py`:
1. Line chart     -> Mean yield (%) over time by scientific domain
2. Bar chart      -> Mean yield (%) comparing Standard vs. Optimized methods
3. Scatter plot   -> Temperature (°C) vs. yield (%) with linear trend line
4. Histogram      -> Distribution of yield (%) with mean & median lines
5. Box plot       -> Energy consumption (kJ) distribution by domain
6. Pie chart      -> Share of total experiments by domain
"""

from pathlib import Path
import sys

# Ensure sibling module `visualization_toolkit.py` imports cleanly when run directly
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from visualization_toolkit import (  # noqa: E402
    analyze_dataframe,
    group_mean_summary,
    load_csv_data,
    plot_bar,
    plot_box,
    plot_histogram,
    plot_line,
    plot_pie,
    plot_scatter,
)


def main() -> None:
    csv_path = SCRIPT_DIR / "sample_dataset.csv"
    out_dir = SCRIPT_DIR / "output_charts"

    # 1. Load dataset and print basic exploratory analysis
    df = load_csv_data(csv_path)
    profile = analyze_dataframe(df)
    print("=== Dataset Analysis Summary ===")
    print(f"Rows x Columns : {profile['rows']} x {profile['columns']}")
    print(f"Duplicates     : {profile['duplicate_rows']}")
    print(f"Missing values : {profile['missing_values']}")

    domain_stats = group_mean_summary(df, "domain", "yield_pct")
    print("\nMean Yield (%) by Domain:")
    print(domain_stats.to_string(index=False))

    domains = sorted(df["domain"].unique())
    saved_files: list[Path] = []

    # 2. Line Chart: mean yield over time by domain
    line_series = {}
    for domain in domains:
        sub = (
            df[df["domain"] == domain]
            .groupby("time_min", as_index=False)["yield_pct"]
            .mean()
            .sort_values("time_min")
        )
        line_series[domain] = (sub["time_min"], sub["yield_pct"])

    saved_files.append(
        plot_line(
            series=line_series,
            output_path=out_dir / "01_line_yield_over_time.png",
            title="Mean Reaction Yield Over Time by Scientific Domain",
            xlabel="Time (minutes)",
            ylabel="Mean Yield (%)",
            show_grid=True,
        )
    )

    # 3. Grouped Bar Chart: Standard vs. Optimized mean yield by domain
    bar_values = {}
    for method in ["Standard", "Optimized"]:
        bar_values[method] = [
            float(df[(df["domain"] == d) & (df["method"] == method)]["yield_pct"].mean())
            for d in domains
        ]

    saved_files.append(
        plot_bar(
            categories=domains,
            values=bar_values,
            output_path=out_dir / "02_bar_mean_yield_by_method.png",
            title="Average Yield Comparison: Standard vs. Optimized Method",
            xlabel="Scientific Domain",
            ylabel="Mean Yield (%)",
            show_grid=True,
            annotate=True,
        )
    )

    # 4. Scatter Plot: temperature vs. yield with overall linear trend line
    scatter_groups = {
        domain: (
            df[df["domain"] == domain]["temperature_c"],
            df[df["domain"] == domain]["yield_pct"],
        )
        for domain in domains
    }

    saved_files.append(
        plot_scatter(
            groups=scatter_groups,
            output_path=out_dir / "03_scatter_temp_vs_yield.png",
            title="Temperature vs. Yield Across Multidisciplinary Trials",
            xlabel="Temperature (°C)",
            ylabel="Yield (%)",
            show_grid=True,
            add_trendline=True,
        )
    )

    # 5. Histogram: distribution of yields across all 36 runs
    saved_files.append(
        plot_histogram(
            values=df["yield_pct"],
            output_path=out_dir / "04_histogram_yield_distribution.png",
            bins=8,
            title="Distribution of Experimental Yields (n = 36)",
            xlabel="Yield (%)",
            ylabel="Number of Experiments",
            show_grid=True,
        )
    )

    # 6. Box Plot: energy consumption distribution by domain
    box_groups = {domain: df[df["domain"] == domain]["energy_kj"] for domain in domains}
    saved_files.append(
        plot_box(
            grouped_values=box_groups,
            output_path=out_dir / "05_boxplot_energy_by_domain.png",
            title="Energy Consumption Distribution by Scientific Domain",
            xlabel="Scientific Domain",
            ylabel="Energy Consumption (kJ)",
            show_grid=True,
        )
    )

    # 7. Pie Chart: proportion of recorded experiments per domain
    counts = [int((df["domain"] == d).sum()) for d in domains]
    saved_files.append(
        plot_pie(
            labels=domains,
            sizes=counts,
            output_path=out_dir / "06_pie_experiment_share.png",
            title="Share of Recorded Experiments by Domain",
            legend_title="Domain",
        )
    )

    print("\n=== Generated High-Resolution Graphs (300 DPI PNG) ===")
    for path in saved_files:
        print(f"  [OK] {path} ({path.stat().st_size:,} bytes)")
    print(f"Total charts generated: {len(saved_files)}")


if __name__ == "__main__":
    main()
