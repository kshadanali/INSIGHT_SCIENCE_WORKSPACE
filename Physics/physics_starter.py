"""Beginner-friendly Physics starter script: ideal projectile motion."""

import numpy as np
from scipy import constants


def analyze_projectile(speed_m_s: float, angle_deg: float) -> dict[str, float]:
    """Calculate key flight metrics for a projectile launched from ground level."""
    # Convert launch angle from degrees to radians for trigonometric functions
    theta = np.deg2rad(angle_deg)
    g = constants.g  # Standard gravitational acceleration (m/s^2)

    # Split initial velocity into horizontal (vx) and vertical (vy) components
    vx = speed_m_s * np.cos(theta)
    vy = speed_m_s * np.sin(theta)

    # Standard kinematics equations (neglecting air resistance)
    time_of_flight = 2.0 * vy / g
    max_height = (vy**2) / (2.0 * g)
    horizontal_range = vx * time_of_flight

    return {
        "vx_m_s": vx,
        "vy_m_s": vy,
        "time_of_flight_s": time_of_flight,
        "max_height_m": max_height,
        "range_m": horizontal_range,
    }


def main() -> None:
    initial_speed = 25.0  # m/s
    launch_angle = 40.0   # degrees

    metrics = analyze_projectile(initial_speed, launch_angle)

    print("=== Ideal Projectile Motion ===")
    print(f"Initial speed    : {initial_speed:.2f} m/s")
    print(f"Launch angle     : {launch_angle:.1f} deg")
    print(f"g (standard)     : {constants.g:.5f} m/s^2")
    print(f"Initial vx, vy   : {metrics['vx_m_s']:.2f} m/s, {metrics['vy_m_s']:.2f} m/s")
    print(f"Time of flight   : {metrics['time_of_flight_s']:.2f} s")
    print(f"Maximum height   : {metrics['max_height_m']:.2f} m")
    print(f"Horizontal range : {metrics['range_m']:.2f} m")

    # Sample 5 evenly spaced time points along the flight path
    times = np.linspace(0.0, metrics["time_of_flight_s"], 5)
    x_positions = metrics["vx_m_s"] * times
    y_positions = metrics["vy_m_s"] * times - 0.5 * constants.g * times**2

    print("\nSampled trajectory points:")
    for t, x, y in zip(times, x_positions, y_positions):
        print(f"  t = {t:5.2f} s -> x = {x:6.2f} m, y = {max(y, 0.0):6.2f} m")


if __name__ == "__main__":
    main()
