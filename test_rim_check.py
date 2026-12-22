import unittest
from rim_check import min_rim_thickness_mm, rim_status, blank_design_check


class RimCheckTests(unittest.TestCase):
    def test_min_rim(self):
        self.assertAlmostEqual(min_rim_thickness_mm(3.0, 2.5), 7.5)

    def test_status_ok(self):
        r = rim_status(80, 30, 3.0)
        self.assertEqual(r["status"], "screening_ok")
        self.assertGreater(r["available_rim_mm"], r["required_rim_mm"])

    def test_status_thin(self):
        r = rim_status(50, 45, 3.0)
        self.assertEqual(r["status"], "rim_too_thin")

    def test_pair(self):
        r = blank_design_check(50, 100, 20, 40, 2.5)
        self.assertIn("pair_status", r)
        self.assertIn("pinion", r)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            min_rim_thickness_mm(-1)
        with self.assertRaises(ValueError):
            rim_status(40, 50, 2)  # bore larger than root


if __name__ == "__main__":
    unittest.main()
