
"""Unit tests for HS-PHYS-001 Projectile Motion."""

import math
import sys
import unittest
from pathlib import Path

from scipy.constants import g

# Locate the solution file.
SOLUTION_DIR = (
    Path(__file__).resolve().parents[1]
    / "outputs"
    / "HS-PHYS-001"
)
sys.path.insert(0, str(SOLUTION_DIR))

from projectile_solution import projectile_motion


class TestProjectileMotion(unittest.TestCase):

    def setUp(self):
        self.speed = 25.0
        self.angle = 40.0
        self.results = projectile_motion(self.speed, self.angle)

    def test_result_keys(self):
        self.assertEqual(
            set(self.results),
            {
                "time_of_flight_s",
                "maximum_height_m",
                "horizontal_range_m",
            },
        )

    def test_time_of_flight(self):
        expected = (
            2 * self.speed * math.sin(math.radians(self.angle)) / g
        )
        self.assertAlmostEqual(
            self.results["time_of_flight_s"], expected, places=7
        )

    def test_maximum_height(self):
        expected = (
            (self.speed * math.sin(math.radians(self.angle))) ** 2
            / (2 * g)
        )
        self.assertAlmostEqual(
            self.results["maximum_height_m"], expected, places=7
        )

    def test_horizontal_range(self):
        expected = (
            self.speed ** 2
            * math.sin(math.radians(2 * self.angle))
            / g
        )
        self.assertAlmostEqual(
            self.results["horizontal_range_m"], expected, places=7
        )

    def test_negative_speed_rejected(self):
        with self.assertRaises(ValueError):
            projectile_motion(-5.0, 40.0)

    def test_angle_below_zero_rejected(self):
        with self.assertRaises(ValueError):
            projectile_motion(25.0, -1.0)

    def test_angle_above_ninety_rejected(self):
        with self.assertRaises(ValueError):
            projectile_motion(25.0, 91.0)

    def test_zero_gravity_rejected(self):
        with self.assertRaises(ValueError):
            projectile_motion(25.0, 40.0, gravity=0.0)

    def test_zero_speed_boundary(self):
        result = projectile_motion(0.0, 40.0)
        self.assertAlmostEqual(result["time_of_flight_s"], 0.0)
        self.assertAlmostEqual(result["maximum_height_m"], 0.0)
        self.assertAlmostEqual(result["horizontal_range_m"], 0.0)

    def test_vertical_launch_boundary(self):
        result = projectile_motion(25.0, 90.0)
        self.assertAlmostEqual(
            result["horizontal_range_m"], 0.0, places=10
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
