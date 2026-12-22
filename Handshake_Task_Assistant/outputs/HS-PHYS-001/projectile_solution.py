
"""HS-PHYS-001: Ideal Projectile Motion Calculator.

Assumptions:
- Launch and landing heights are equal.
- Air resistance is neglected.
- Gravitational acceleration is constant.
"""

import math
from scipy.constants import g


def projectile_motion(
    initial_speed: float,
    launch_angle_degrees: float,
    gravity: float = g,
) -> dict[str, float]:

    if initial_speed < 0:
        raise ValueError("Initial speed cannot be negative.")

    if not 0 <= launch_angle_degrees <= 90:
        raise ValueError("Launch angle must be between 0 and 90 degrees.")

    if gravity <= 0:
        raise ValueError("Gravity must be positive.")

    angle = math.radians(launch_angle_degrees)

    time_of_flight = (
        2 * initial_speed * math.sin(angle) / gravity
    )

    maximum_height = (
        (initial_speed * math.sin(angle)) ** 2 / (2 * gravity)
    )

    horizontal_range = (
        initial_speed ** 2 * math.sin(2 * angle) / gravity
    )

    return {
        "time_of_flight_s": time_of_flight,
        "maximum_height_m": maximum_height,
        "horizontal_range_m": horizontal_range,
    }


def main():
    speed = 25.0
    angle = 40.0

    results = projectile_motion(speed, angle)

    print("=== HS-PHYS-001 Projectile Motion ===")
    print(f"Initial speed: {speed:.2f} m/s")
    print(f"Launch angle: {angle:.2f} degrees")
    print(f"Gravity: {g:.5f} m/s^2")
    print(f"Time of flight: {results['time_of_flight_s']:.4f} s")
    print(f"Maximum height: {results['maximum_height_m']:.4f} m")
    print(f"Horizontal range: {results['horizontal_range_m']:.4f} m")
    print("Air resistance: Neglected")
    print("Status: Calculation completed; independent verification pending.")


if __name__ == "__main__":
    main()
