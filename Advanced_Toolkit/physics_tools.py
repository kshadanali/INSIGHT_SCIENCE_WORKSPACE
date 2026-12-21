"""Basic physics calculations using NumPy and SciPy constants."""

import numpy as np
from scipy import constants, integrate


def free_fall_position(times_s: np.ndarray, initial_height_m: float) -> np.ndarray:
    """Compute height y(t) = h0 - 0.5 * g * t^2 for an object dropped from rest."""
    g = constants.g  # Standard gravity (~9.80665 m/s^2)
    heights = initial_height_m - 0.5 * g * times_s**2
    return np.maximum(heights, 0.0)


def kinetic_energy_j(mass_kg: float, speed_m_s: float) -> float:
    """Compute classical kinetic energy KE = 0.5 * m * v^2 (Joules)."""
    return 0.5 * mass_kg * speed_m_s**2


def potential_energy_j(mass_kg: float, height_m: float) -> float:
    """Compute gravitational potential energy PE = m * g * h (Joules)."""
    return mass_kg * constants.g * height_m


def gravitational_force_n(mass1_kg: float, mass2_kg: float, distance_m: float) -> float:
    """Compute Newtonian gravitational force F = G * m1 * m2 / r^2 (Newtons)."""
    if distance_m <= 0:
        raise ValueError("Distance must be positive.")
    return constants.G * mass1_kg * mass2_kg / (distance_m**2)


def work_from_variable_force(force_fn, x_start_m: float, x_end_m: float) -> float:
    """Numerically integrate F(x) dx using SciPy's quad to compute work (Joules)."""
    work, _error = integrate.quad(force_fn, x_start_m, x_end_m)
    return float(work)


def main() -> None:
    print("=== Physics Constants (SciPy) ===")
    print(f"g (gravity)     : {constants.g:.5f} m/s^2")
    print(f"G (Newton)      : {constants.G:.6e} m^3/(kg*s^2)")
    print(f"c (light speed) : {constants.c:.0f} m/s")

    # Example 1: Free-fall trajectory from 20 m
    t = np.linspace(0.0, 2.0, 5)
    h = free_fall_position(t, initial_height_m=20.0)
    print("\n=== Free-Fall Trajectory (h0 = 20.0 m) ===")
    for ti, hi in zip(t, h):
        print(f"  t = {ti:4.2f} s -> height = {hi:6.2f} m")

    # Example 2: Energy conservation check for a 2.5 kg object
    mass = 2.5
    height = 10.0
    pe = potential_energy_j(mass, height)
    # Speed upon reaching ground if all PE converts to KE: v = sqrt(2gh)
    impact_speed = float(np.sqrt(2.0 * constants.g * height))
    ke = kinetic_energy_j(mass, impact_speed)
    print("\n=== Energy Calculations (m = 2.5 kg, h = 10.0 m) ===")
    print(f"Potential energy: {pe:.3f} J")
    print(f"Impact speed    : {impact_speed:.3f} m/s")
    print(f"Kinetic energy  : {ke:.3f} J")

    # Example 3: Gravitational force between Earth and a 100 kg satellite on the surface
    earth_mass_kg = 5.972e24
    earth_radius_m = 6.371e6
    force = gravitational_force_n(earth_mass_kg, 100.0, earth_radius_m)
    print("\n=== Newtonian Gravitation ===")
    print(f"Weight of 100 kg on Earth surface: {force:.2f} N")

    # Example 4: Work required to stretch a spring (k = 50 N/m) from 0 m to 0.4 m
    k_spring = 50.0
    work = work_from_variable_force(lambda x: k_spring * x, 0.0, 0.4)
    print("\n=== Numerical Work Integral ===")
    print(f"Spring work (k=50 N/m, 0 -> 0.4 m): {work:.3f} J")


if __name__ == "__main__":
    main()
