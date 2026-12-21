"""Reusable Science Data Visualization Toolkit built on NumPy, Pandas, and Matplotlib.

Supports:
- CSV loading and basic exploratory data analysis.
- Six high-resolution scientific chart types (default 300 DPI PNG):
  1. Line chart     (`plot_line`)
  2. Bar chart      (`plot_bar`)
  3. Scatter plot   (`plot_scatter`)
  4. Histogram      (`plot_histogram`)
  5. Box plot       (`plot_box`)
  6. Pie chart      (`plot_pie`)

Uses Matplotlib's non-interactive 'Agg' backend so graphs save cleanly without
requiring a GUI window.
"""

from pathlib import Path
from typing import Optional

import matplotlib

# Select non-interactive backend BEFORE importing pyplot
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Colorblind-friendly scientific palette (Okabe-Ito inspired)
PALETTE = [
    "#1B365D",  # Deep Navy
    "#0072B2",  # Ocean Blue
    "#D55E00",  # Vermilion
    "#009E73",  # Bluish Green
    "#E69F00",  # Amber
    "#CC79A7",  # Reddish Purple
]

DEFAULT_DPI = 300


# ---------------------------------------------------------------------------
# CSV Loading & Basic Data Analysis Helpers
# ---------------------------------------------------------------------------
def load_csv_data(csv_path: str | Path) -> pd.DataFrame:
    """Load a CSV file into a Pandas DataFrame with clear error handling."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")
    return pd.read_csv(path)


def analyze_dataframe(df: pd.DataFrame) -> dict[str, object]:
    """Compute basic profiling metrics and descriptive stats for a DataFrame."""
    numeric_summary = df.select_dtypes(include="number").describe().round(2)
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "missing_values": df.isna().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_summary": numeric_summary,
    }


def group_mean_summary(
    df: pd.DataFrame, group_cols: str | list[str], value_col: str
) -> pd.DataFrame:
    """Return count, mean, and std of `value_col` grouped by `group_cols`."""
    return (
        df.groupby(group_cols, as_index=False)[value_col]
        .agg(count="count", mean="mean", std="std")
        .round(2)
    )


# ---------------------------------------------------------------------------
# Shared Styling & Save Helpers
# ---------------------------------------------------------------------------
def _apply_axes_style(
    ax: plt.Axes,
    title: str,
    xlabel: str,
    ylabel: str,
    show_grid: bool = True,
    show_legend: bool = False,
    grid_axis: str = "both",
) -> None:
    """Apply consistent scientific typography, labels, grid, and legend styling."""
    ax.set_title(title, fontsize=12.5, fontweight="bold", pad=12, color="#1E293B")
    ax.set_xlabel(xlabel, fontsize=10.5, labelpad=8, color="#1E293B")
    ax.set_ylabel(ylabel, fontsize=10.5, labelpad=8, color="#1E293B")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if show_grid:
        ax.grid(True, axis=grid_axis, linestyle="--", alpha=0.35, color="#64748B")
    if show_legend:
        ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9)


def _save_figure(fig: plt.Figure, output_path: str | Path, dpi: int = DEFAULT_DPI) -> Path:
    """Ensure parent directory exists, save a high-resolution PNG, and close figure."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 1. Line Chart
# ---------------------------------------------------------------------------
def plot_line(
    series: dict[str, tuple[np.ndarray | pd.Series, np.ndarray | pd.Series]],
    output_path: str | Path,
    title: str = "Line Chart",
    xlabel: str = "X",
    ylabel: str = "Y",
    show_grid: bool = True,
    dpi: int = DEFAULT_DPI,
) -> Path:
    """Plot one or more labeled (x, y) series as a high-resolution line chart."""
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    for idx, (label, (x_vals, y_vals)) in enumerate(series.items()):
        color = PALETTE[idx % len(PALETTE)]
        ax.plot(x_vals, y_vals, marker="o", linewidth=2.2, markersize=5.5, color=color, label=label)

    _apply_axes_style(
        ax, title=title, xlabel=xlabel, ylabel=ylabel, show_grid=show_grid, show_legend=True
    )
    return _save_figure(fig, output_path, dpi=dpi)


# ---------------------------------------------------------------------------
# 2. Bar Chart (supports single-series or grouped multi-series bars)
# ---------------------------------------------------------------------------
def plot_bar(
    categories: list[str],
    values: dict[str, list[float] | np.ndarray],
    output_path: str | Path,
    title: str = "Bar Chart",
    xlabel: str = "Category",
    ylabel: str = "Value",
    show_grid: bool = True,
    annotate: bool = True,
    dpi: int = DEFAULT_DPI,
) -> Path:
    """Plot a single or grouped bar chart with optional numeric labels above bars."""
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    x = np.arange(len(categories))
    num_groups = len(values)
    bar_width = 0.72 / max(num_groups, 1)

    for idx, (label, heights) in enumerate(values.items()):
        offset = (idx - (num_groups - 1) / 2.0) * bar_width
        bars = ax.bar(
            x + offset,
            heights,
            width=bar_width,
            label=label,
            color=PALETTE[idx % len(PALETTE)],
            edgecolor="#1E293B",
            linewidth=0.6,
        )
        if annotate:
            for bar, val in zip(bars, heights):
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    val + max(heights) * 0.015,
                    f"{val:.1f}",
                    ha="center",
                    va="bottom",
                    fontsize=8.5,
                    color="#1E293B",
                )

    max_height = max(float(np.max(h)) for h in values.values())
    ax.set_ylim(0, max_height * 1.2)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    _apply_axes_style(
        ax,
        title=title,
        xlabel=xlabel,
        ylabel=ylabel,
        show_grid=show_grid,
        show_legend=False,
        grid_axis="y",
    )
    if num_groups > 1:
        ax.legend(
            frameon=True,
            facecolor="white",
            edgecolor="#CBD5E1",
            fontsize=9,
            loc="upper left",
            ncol=num_groups,
        )
    return _save_figure(fig, output_path, dpi=dpi)


# ---------------------------------------------------------------------------
# 3. Scatter Plot (with optional linear trend line)
# ---------------------------------------------------------------------------
def plot_scatter(
    groups: dict[str, tuple[np.ndarray | pd.Series, np.ndarray | pd.Series]],
    output_path: str | Path,
    title: str = "Scatter Plot",
    xlabel: str = "X",
    ylabel: str = "Y",
    show_grid: bool = True,
    add_trendline: bool = True,
    dpi: int = DEFAULT_DPI,
) -> Path:
    """Plot grouped (x, y) scatter data with an optional overall linear trend line."""
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    all_x: list[float] = []
    all_y: list[float] = []

    for idx, (label, (x_vals, y_vals)) in enumerate(groups.items()):
        x_arr = np.asarray(x_vals, dtype=float)
        y_arr = np.asarray(y_vals, dtype=float)
        ax.scatter(
            x_arr,
            y_arr,
            s=58,
            alpha=0.85,
            color=PALETTE[idx % len(PALETTE)],
            edgecolor="white",
            linewidth=0.7,
            label=label,
        )
        all_x.extend(x_arr.tolist())
        all_y.extend(y_arr.tolist())

    if add_trendline and len(all_x) >= 2:
        slope, intercept = np.polyfit(all_x, all_y, deg=1)
        x_line = np.linspace(min(all_x), max(all_x), 100)
        ax.plot(
            x_line,
            slope * x_line + intercept,
            color="#475569",
            linestyle="--",
            linewidth=1.6,
            label=f"Linear fit (y = {slope:.2f}x + {intercept:.1f})",
        )

    _apply_axes_style(
        ax, title=title, xlabel=xlabel, ylabel=ylabel, show_grid=show_grid, show_legend=True
    )
    return _save_figure(fig, output_path, dpi=dpi)


# ---------------------------------------------------------------------------
# 4. Histogram (with mean & median reference lines)
# ---------------------------------------------------------------------------
def plot_histogram(
    values: np.ndarray | pd.Series,
    output_path: str | Path,
    bins: int = 10,
    title: str = "Histogram",
    xlabel: str = "Value",
    ylabel: str = "Frequency",
    show_grid: bool = True,
    dpi: int = DEFAULT_DPI,
) -> Path:
    """Plot a histogram of numeric values with mean and median vertical markers."""
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    ax.hist(arr, bins=bins, color=PALETTE[1], alpha=0.8, edgecolor="white", linewidth=0.9)

    mean_val = float(np.mean(arr))
    median_val = float(np.median(arr))
    ax.axvline(mean_val, color="#D55E00", linestyle="--", linewidth=2.0, label=f"Mean: {mean_val:.1f}")
    ax.axvline(
        median_val, color="#009E73", linestyle="-.", linewidth=2.0, label=f"Median: {median_val:.1f}"
    )

    _apply_axes_style(
        ax,
        title=title,
        xlabel=xlabel,
        ylabel=ylabel,
        show_grid=show_grid,
        show_legend=True,
        grid_axis="y",
    )
    return _save_figure(fig, output_path, dpi=dpi)


# ---------------------------------------------------------------------------
# 5. Box Plot
# ---------------------------------------------------------------------------
def plot_box(
    grouped_values: dict[str, np.ndarray | pd.Series],
    output_path: str | Path,
    title: str = "Box Plot",
    xlabel: str = "Group",
    ylabel: str = "Value",
    show_grid: bool = True,
    dpi: int = DEFAULT_DPI,
) -> Path:
    """Plot side-by-side box plots comparing distributions across categories."""
    labels = list(grouped_values.keys())
    data = [np.asarray(v, dtype=float) for v in grouped_values.values()]

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    # Matplotlib 3.9+ uses `tick_labels` instead of deprecated `labels`
    bp = ax.boxplot(
        data,
        tick_labels=labels,
        patch_artist=True,
        medianprops={"color": "#1E293B", "linewidth": 1.8},
        whiskerprops={"color": "#475569", "linewidth": 1.2},
        capprops={"color": "#475569", "linewidth": 1.2},
    )

    for idx, patch in enumerate(bp["boxes"]):
        patch.set_facecolor(PALETTE[idx % len(PALETTE)])
        patch.set_alpha(0.75)

    _apply_axes_style(
        ax,
        title=title,
        xlabel=xlabel,
        ylabel=ylabel,
        show_grid=show_grid,
        show_legend=False,
        grid_axis="y",
    )
    return _save_figure(fig, output_path, dpi=dpi)


# ---------------------------------------------------------------------------
# 6. Pie Chart
# ---------------------------------------------------------------------------
def plot_pie(
    labels: list[str],
    sizes: list[float] | np.ndarray,
    output_path: str | Path,
    title: str = "Pie Chart",
    legend_title: Optional[str] = "Category",
    dpi: int = DEFAULT_DPI,
) -> Path:
    """Plot a clean pie chart with percentage labels and a side legend."""
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(labels))]

    wedges, _texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        colors=colors,
        autopct="%1.1f%%",
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 1.2},
        textprops={"fontsize": 9.5, "color": "#1E293B"},
    )
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontweight("bold")

    ax.set_title(title, fontsize=12.5, fontweight="bold", pad=12, color="#1E293B")
    ax.axis("equal")  # Keep circle aspect ratio
    ax.legend(
        wedges,
        labels,
        title=legend_title,
        loc="center left",
        bbox_to_anchor=(0.95, 0.5),
        frameon=True,
        facecolor="white",
        edgecolor="#CBD5E1",
        fontsize=9,
    )
    return _save_figure(fig, output_path, dpi=dpi)


def main() -> None:
    """Quick self-check displaying basic CSV analysis for sample_dataset.csv."""
    sample_csv = Path(__file__).resolve().parent / "sample_dataset.csv"
    df = load_csv_data(sample_csv)
    analysis = analyze_dataframe(df)

    print("=== Science Data Visualization Toolkit Self-Check ===")
    print(f"Loaded CSV     : {sample_csv}")
    print(f"Shape          : {analysis['rows']} rows x {analysis['columns']} columns")
    print(f"Duplicate rows : {analysis['duplicate_rows']}")
    print(f"Missing values : {analysis['missing_values']}")
    print("\nNumeric Summary:")
    print(analysis["numeric_summary"].to_string())
    print("\nAvailable plotting functions:")
    print("  plot_line, plot_bar, plot_scatter, plot_histogram, plot_box, plot_pie")


if __name__ == "__main__":
    main()
