import unittest
from thermal_expansion import (
    expand_length_mm,
    centre_distance_shift,
    backlash_change,
    thermal_mesh_assessment,
)


class ThermalExpansionTests(unittest.TestCase):
    def test_expand(self):
        d = expand_length_mm(100, 50, "steel")
        self.assertAlmostEqual(d, 100 * 12e-6 * 50, places=6)

    def test_shift(self):
        r = centre_distance_shift(100, 40, 20, "steel", "housing_aluminum")
        self.assertIn("net_centre_shift_mm", r)

    def test_backlash(self):
        r = backlash_change(0.15, 0.05)
        self.assertGreater(r["operating_backlash_mm"], r["nominal_backlash_mm"])

    def test_interference(self):
        r = backlash_change(0.01, -0.05)
        self.assertEqual(r["status"], "interference_risk")

    def test_assessment(self):
        r = thermal_mesh_assessment(90, 0.12, 50, 30)
        self.assertIn("operating_backlash_mm", r)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            expand_length_mm(-10, 20)


if __name__ == "__main__":
    unittest.main()
