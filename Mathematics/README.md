# Mathematics

Workspace folder for pure and applied mathematics projects, derivations, proofs, and symbolic or numerical computations.

## What Belongs Here

- Algebra, calculus, linear algebra, and differential equations tasks
- Symbolic derivations and proof outlines
- Numerical experiments and matrix/vector calculations
- Solution write-ups and step-by-step checks

## Starter File

- [`math_starter.py`](./math_starter.py) — Demonstrates symbolic differentiation, integration, equation solving (SymPy), and a quick matrix operation (NumPy).

## How to Run

From the workspace root (`INSIGHT_SCIENCE_WORKSPACE`) using the existing `.venv` environment:

```powershell
.\.venv\Scripts\python.exe Mathematics\math_starter.py
```

## Sample Project Idea

**Critical Points & Optimization Explorer:** Write a script that takes a multivariable function $f(x, y)$, computes its symbolic gradient and Hessian matrix with SymPy, finds candidate critical points, classifies each as a local minimum, local maximum, or saddle point, and verifies the result numerically on a grid using NumPy.

## Suggested Organization

As your projects grow, place each task in its own subfolder (for example, `Mathematics/linear_algebra_review/`), keep final summaries in `../Reports/`, and place independent verification checks in `../Verification/`.
