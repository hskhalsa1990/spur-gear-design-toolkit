import unittest
from shaft_critical_speed import (
    shaft_mass_kg,
    simply_supported_critical_rpm,
    critical_speed_margin,
)


class ShaftCriticalSpeedTests(unittest.TestCase):
    def test_mass(self):
        self.assertGreater(shaft_mass_kg(30, 200), 0)

    def test_critical_positive(self):
        r = simply_supported_critical_rpm(30, 250, 2.5)
        self.assertGreater(r["critical_rpm"], 0)

    def test_larger_diameter_higher_nc(self):
        a = simply_supported_critical_rpm(25, 300, 3.0)
        b = simply_supported_critical_rpm(40, 300, 3.0)
        self.assertGreater(b["critical_rpm"], a["critical_rpm"])

    def test_margin_zones(self):
        self.assertEqual(critical_speed_margin(500, 2000)["status"], "subcritical_ok")
        self.assertEqual(critical_speed_margin(1000, 1000)["status"], "near_resonance")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            simply_supported_critical_rpm(-10, 200, 1)


if __name__ == "__main__":
    unittest.main()
