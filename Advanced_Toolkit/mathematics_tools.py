"""Symbolic equation solving and calculus helpers using SymPy."""

import sympy as sp


def solve_single_equation(expr: sp.Expr, symbol: sp.Symbol) -> list[sp.Expr]:
    """Solve expr = 0 for the given symbolic variable."""
    return sp.solve(sp.Eq(expr, 0), symbol)


def solve_linear_system(
    equations: list[sp.Eq], symbols: list[sp.Symbol]
) -> dict[sp.Symbol, sp.Expr]:
    """Solve a system of symbolic equations for the provided variables."""
    return sp.solve(equations, symbols, dict=True)[0]


def calculus_summary(
    expr: sp.Expr, symbol: sp.Symbol, lower: float, upper: float
) -> dict[str, sp.Expr]:
    """Return derivative, indefinite integral, definite integral, and critical points."""
    derivative = sp.diff(expr, symbol)
    indefinite_integral = sp.integrate(expr, symbol)
    definite_integral = sp.integrate(expr, (symbol, lower, upper))
    critical_points = sp.solve(sp.Eq(derivative, 0), symbol)

    return {
        "derivative": derivative,
        "indefinite_integral": indefinite_integral,
        "definite_integral": definite_integral,
        "critical_points": critical_points,
    }


def main() -> None:
    # Define symbolic variables
    x, y = sp.symbols("x y")

    # Example 1: Solve a quadratic equation x^2 - 5x + 6 = 0
    quadratic = x**2 - 5 * x + 6
    roots = solve_single_equation(quadratic, x)
    print("=== Single Equation Solver ===")
    print(f"Equation        : {quadratic} = 0")
    print(f"Solutions       : {roots}")

    # Example 2: Solve a 2x2 linear system
    system = [
        sp.Eq(2 * x + y, 10),
        sp.Eq(x - y, 2),
    ]
    solution = solve_linear_system(system, [x, y])
    print("\n=== System of Equations ===")
    print(f"Equations       : 2x + y = 10, x - y = 2")
    print(f"Solution        : {solution}")

    # Example 3: Calculus operations on f(x) = x^3 - 6x^2 + 9x + 1
    f = x**3 - 6 * x**2 + 9 * x + 1
    summary = calculus_summary(f, x, lower=0, upper=3)
    print("\n=== Calculus Summary ===")
    print(f"f(x)            : {f}")
    print(f"f'(x)           : {summary['derivative']}")
    print(f"integral f(x)   : {summary['indefinite_integral']} + C")
    print(f"integral [0, 3] : {summary['definite_integral']}")
    print(f"Critical points : {summary['critical_points']}")

    # Example 4: Classic limit lim_{x -> 0} sin(x) / x
    limit_val = sp.limit(sp.sin(x) / x, x, 0)
    print(f"lim sin(x)/x    : {limit_val} (as x -> 0)")


if __name__ == "__main__":
    main()
