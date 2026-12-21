# Chemistry

Workspace folder for chemical analysis, stoichiometry, molecular and reaction calculations, and laboratory data processing.

## What Belongs Here

- Molar mass, solution concentration, and stoichiometry calculations
- Thermodynamics, equilibrium, and kinetics tasks
- Titration curve analysis and spectroscopy notes
- Reaction balancing and safety/unit verification checklists

## Starter File

- [`chemistry_starter.py`](./chemistry_starter.py) — Uses the Python standard library to compute molar mass from a simple element composition and calculate gas volume with the Ideal Gas Law (`PV = nRT`).

## How to Run

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`) using the existing `.venv` environment:

```powershell
.\.venv\Scripts\python.exe Chemistry\chemistry_starter.py
```

## Sample Project Idea

**Acid–Base Titration Analyzer:** Build a script that reads simulated or experimental volume-vs-pH data, computes the first and second derivatives to locate the equivalence point, and estimates the unknown molarity of a monoprotic acid solution.

## Suggested Organization

Create one subfolder per project (for example, `Chemistry/ideal_gas_analysis/`), store raw lab CSV files in `../Data_Files/`, and keep final write-ups in `../Reports/`.
