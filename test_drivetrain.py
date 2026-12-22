import unittest

import drivetrain as dt
import gear


class TestDrivetrain(unittest.TestCase):
    def test_planetary(self):
        r = dt.planetary(24, 72, 3, 5, 1440)
        self.assertEqual((r["planet_teeth"], r["ratio"], r["carrier_rpm"]), (24, 4, 360))
        self.assertAlmostEqual(r["planet_spin_rpm"], -720)
        self.assertEqual(r["warnings"], [])

    def test_planetary_checks(self):
        self.assertTrue(dt.planetary(24, 72, 5)["warnings"])
        with self.assertRaises(ValueError):
            dt.planetary(24, 71)

    def test_key(self):
        k = dt.key_design(100, 25)
        self.assertEqual((k["width_mm"], k["height_mm"]), (8, 7))
        self.assertAlmostEqual(k["min_length_mm"], 8000 / (3.5 * 100) + 8)

    def test_bearing(self):
        b = dt.bearing_select(1000, 1000, 10000, 20)
        self.assertEqual(b["bearing"], "6205" if b["required_C_kN"] > 13.5 else "6204")
        self.assertGreaterEqual(b["L10_hours"], 10000)
        self.assertIsNone(dt.bearing_select(1e6, 1000)["bearing"])

    def test_hardware(self):
        h = dt.shaft_hardware(gear.design(5, 1440, 20, 40, 3, 30, 150), 1440)
        self.assertEqual(set(h), {"pinion", "gear"})


if __name__ == "__main__":
    unittest.main()
