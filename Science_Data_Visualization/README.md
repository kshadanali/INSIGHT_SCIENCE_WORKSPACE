# Science Data Visualization Toolkit

A reusable, beginner-friendly scientific plotting and CSV analysis toolkit inside `INSIGHT_SCIENCE_WORKSPACE`, built with the existing `.venv` environment and pre-installed **NumPy**, **Pandas**, and **Matplotlib**.

## Included Files

| File | Description |
| :--- | :--- |
| [`visualization_toolkit.py`](./visualization_toolkit.py) | Reusable CSV analysis helpers and 6 high-resolution (300 DPI) chart generators |
| [`sample_dataset.csv`](./sample_dataset.csv) | Synthetic 36-row lab dataset across Physics, Chemistry, and Biology |
| [`sample_visualizations.py`](./sample_visualizations.py) | Demo script that loads `sample_dataset.csv`, runs basic stats, and generates 6 PNG graphs |
| [`README.md`](./README.md) | Overview, run commands, and beginner-friendly examples |

## Supported Chart Types

1. **Line chart** — `plot_line(...)`
2. **Bar chart** (single or grouped) — `plot_bar(...)`
3. **Scatter plot** (with optional linear trend line) — `plot_scatter(...)`
4. **Histogram** (with mean & median reference lines) — `plot_histogram(...)`
5. **Box plot** — `plot_box(...)`
6. **Pie chart** — `plot_pie(...)`

Every chart saves as a crisp, high-resolution PNG (`dpi=300` by default) with titles, axis labels, legends, colorblind-friendly styling, and optional gridlines (`show_grid=True`).

## How to Run (Using `.venv`)

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`):

```powershell
# Run the toolkit self-check (CSV load & summary stats)
.\.venv\Scripts\python.exe Science_Data_Visualization\visualization_toolkit.py

# Generate all 6 sample scientific graphs in Science_Data_Visualization\output_charts\
.\.venv\Scripts\python.exe Science_Data_Visualization\sample_visualizations.py
```

## Example: Plot Your Own CSV Data

```python
from Science_Data_Visualization.visualization_toolkit import (
    analyze_dataframe,
    load_csv_data,
    plot_scatter,
)

df = load_csv_data("Science_Data_Visualization/sample_dataset.csv")
print(analyze_dataframe(df)["numeric_summary"])

plot_scatter(
    groups={"All Runs": (df["temperature_c"], df["yield_pct"])},
    output_path="Reports/temp_vs_yield.png",
    title="Temperature vs. Yield",
    xlabel="Temperature (°C)",
    ylabel="Yield (%)",
    show_grid=True,
    add_trendline=True,
)
```

## Notes

- Uses Matplotlib's non-interactive `Agg` backend so graphs save directly to disk without opening GUI windows.
- `sample_dataset.csv` contains **synthetic demonstration data** created solely to showcase all six chart types.
- No extra packages are required beyond the workspace's existing `.venv`.
