"""Offline unit tests reusing Advanced_Toolkit/physics_tools.py."""

from pathlib import Path
import sys
import unittest

import numpy as np
from scipy import constants

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from Advanced_Toolkit.physics_tools import (  # noqa: E402
    free_fall_position,
    gravitational_force_n,
    kinetic_energy_j,
    potential_energy_j,
)


class TestPhysicsToolkitDemo(unittest.TestCase):
    def test_energy_conservation(self) -> None:
        mass, height = 2.5, 10.0
        pe = potential_energy_j(mass, height)
        speed = float(np.sqrt(2.0 * constants.g * height))
        ke = kinetic_energy_j(mass, speed)
        self.assertAlmostEqual(pe, ke, places=6)

    def test_free_fall_clamps_at_ground(self) -> None:
        times = np.array([0.0, 10.0])
        heights = free_fall_position(times, initial_height_m=20.0)
        self.assertAlmostEqual(float(heights[0]), 20.0, places=6)
        self.assertEqual(float(heights[1]), 0.0)

    def test_gravitational_force_rejects_zero_distance(self) -> None:
        with self.assertRaises(ValueError):
            gravitational_force_n(10.0, 10.0, 0.0)


if __name__ == "__main__":
    unittest.main()
