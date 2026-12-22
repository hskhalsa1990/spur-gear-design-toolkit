import unittest
from tolerance_stackup import worst_case_stack, rss_stack, backlash_stackup, centre_distance_stackup


class ToleranceStackupTests(unittest.TestCase):
    def test_worst(self):
        r = worst_case_stack([0.02, 0.03, 0.01])
        self.assertAlmostEqual(r["stack_mm"], 0.06)

    def test_rss_less_than_worst(self):
        w = worst_case_stack([0.02, 0.03, 0.01])
        r = rss_stack([0.02, 0.03, 0.01])
        self.assertLess(r["stack_mm"], w["stack_mm"])

    def test_backlash(self):
        r = backlash_stackup(0.02, 0.02, 0.03)
        self.assertIn("stack_mm", r)

    def test_cd(self):
        r = centre_distance_stackup(0.02, 0.01, 0.01)
        self.assertGreater(r["stack_mm"], 0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            worst_case_stack([])


if __name__ == "__main__":
    unittest.main()
