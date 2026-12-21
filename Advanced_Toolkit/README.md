# Advanced Toolkit

A multidisciplinary collection of reusable, beginner-friendly Python tools inside `INSIGHT_SCIENCE_WORKSPACE`, built strictly on the workspace's existing `.venv` environment and pre-installed scientific libraries (NumPy, Pandas, SciPy, SymPy, Matplotlib, and Scikit-learn).

## Included Files

| File | Purpose | Libraries Used |
| :--- | :--- | :--- |
| [`mathematics_tools.py`](./mathematics_tools.py) | Symbolic equation solving, systems of equations, derivatives, integrals, and limits | `sympy` |
| [`physics_tools.py`](./physics_tools.py) | Kinematics, kinetic/potential energy, gravitational force, and unit/constant calculations | `numpy`, `scipy` |
| [`chemistry_tools.py`](./chemistry_tools.py) | Molecular formula parsing and molar mass calculation from a documented sample atomic-weight dataset | stdlib (`re`, `dataclasses`) |
| [`biology_tools.py`](./biology_tools.py) | DNA validation, base composition, GC content, melting temperature estimate, transcription, translation, and basic sample summary | stdlib (`collections`) |
| [`data_analysis_tools.py`](./data_analysis_tools.py) | CSV loading, schema/missing-value profiling, summary statistics, and grouped aggregation | `pandas`, stdlib (`io`) |
| [`visualization_tools.py`](./visualization_tools.py) | Multi-panel scientific plot generation (damped harmonic oscillation & phase-space curve) saved as a PNG image | `numpy`, `matplotlib` |
| [`ml_tools.py`](./ml_tools.py) | End-to-end binary classification pipeline with train/test split, scaling, cross-validation, and evaluation report | `numpy`, `sklearn` |

## Prerequisites

No extra installations are needed. Run scripts with the existing virtual environment:

```powershell
.\.venv\Scripts\python.exe Advanced_Toolkit\<script_name>.py
```

## Quick Run Examples

From the root of `INSIGHT_SCIENCE_WORKSPACE`:

```powershell
.\.venv\Scripts\python.exe Advanced_Toolkit\mathematics_tools.py
.\.venv\Scripts\python.exe Advanced_Toolkit\physics_tools.py
.\.venv\Scripts\python.exe Advanced_Toolkit\chemistry_tools.py
.\.venv\Scripts\python.exe Advanced_Toolkit\biology_tools.py
.\.venv\Scripts\python.exe Advanced_Toolkit\data_analysis_tools.py
.\.venv\Scripts\python.exe Advanced_Toolkit\visualization_tools.py
.\.venv\Scripts\python.exe Advanced_Toolkit\ml_tools.py
```

## How to Reuse Functions

Every module guards its example run with `if __name__ == "__main__":`, so you can import its helper functions into your own project scripts or notebooks without triggering the demo output:

```python
from Advanced_Toolkit.chemistry_tools import calculate_molecular_mass
from Advanced_Toolkit.mathematics_tools import solve_single_equation
import sympy as sp

print(calculate_molecular_mass("C6H12O6"))
x = sp.Symbol("x")
print(solve_single_equation(x**2 - 4, x))
```

## Notes

- `visualization_tools.py` uses Matplotlib's non-interactive `Agg` backend and saves its sample figure to `Advanced_Toolkit/sample_scientific_plot.png` so it runs safely in terminal/headless environments.
- `data_analysis_tools.py` demonstrates `pandas.read_csv` with an in-memory CSV string and supports passing any real `.csv` file path directly to `load_csv(path)`.
