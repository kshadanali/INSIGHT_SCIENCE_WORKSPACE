"""Beginner-friendly Mathematics starter script using SymPy and NumPy."""

import numpy as np
import sympy as sp


def main() -> None:
    # 1. Define a symbolic variable and polynomial function
    x = sp.Symbol("x")
    f = x**3 - 3 * x**2 + 2 * x

    # 2. Compute symbolic derivative, indefinite integral, and roots
    derivative = sp.diff(f, x)
    integral = sp.integrate(f, x)
    roots = sp.solve(sp.Eq(f, 0), x)

    print("=== Symbolic Calculus (SymPy) ===")
    print(f"f(x)         = {f}")
    print(f"f'(x)        = {derivative}")
    print(f"integral f   = {integral} + C")
    print(f"roots of f   = {roots}")

    # 3. Evaluate the derivative at x = 2
    slope_at_2 = derivative.subs(x, 2)
    print(f"f'(2)        = {slope_at_2}")

    # 4. Perform a basic linear algebra calculation with NumPy
    matrix_a = np.array([[2.0, 1.0], [1.0, 3.0]])
    vector_b = np.array([5.0, 7.0])

    # Solve A * v = b for v
    solution = np.linalg.solve(matrix_a, vector_b)
    determinant = np.linalg.det(matrix_a)

    print("\n=== Linear Algebra (NumPy) ===")
    print(f"Matrix A:\n{matrix_a}")
    print(f"det(A)       = {determinant:.4f}")
    print(f"Solution v   = {solution}")


if __name__ == "__main__":
    main()
