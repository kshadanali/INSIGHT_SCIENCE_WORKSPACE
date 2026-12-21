# Physics

Workspace folder for classical and modern physics tasks, simulations, unit-checked calculations, and problem-solving.

## What Belongs Here

- Mechanics, thermodynamics, electromagnetism, optics, and quantum problems
- Numerical simulations and ODE-based motion models
- Dimensional analysis and unit conversion scripts
- Lab data analysis and uncertainty propagation

## Starter File

- [`physics_starter.py`](./physics_starter.py) — Computes ideal projectile motion metrics (time of flight, maximum height, horizontal range) and samples the trajectory using NumPy and SciPy physical constants.

## How to Run

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`) using the existing `.venv` environment:

```powershell
.\.venv\Scripts\python.exe Physics\physics_starter.py
```

## Sample Project Idea

**Projectile Motion with Air Drag:** Extend the ideal kinematics model by adding quadratic air resistance and solving the coupled ODEs with `scipy.integrate.solve_ivp`. Compare launch angles and ranges against the vacuum solution and summarize the difference in a table or plot.

## Suggested Organization

Place each task in its own subfolder (for example, `Physics/projectile_drag/`), keep raw measurements in `../Data_Files/`, and store final deliverables in `../Reports/`.
