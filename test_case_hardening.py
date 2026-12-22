import unittest
from case_hardening import recommended_case_depth_mm, recommended_surface_hardness, case_hardening_plan


class CaseHardeningTests(unittest.TestCase):
    def test_depth(self):
        r = recommended_case_depth_mm(3, "normal")
        self.assertGreater(r["effective_case_depth_mm"], 0)

    def test_heavy_deeper(self):
        light = recommended_case_depth_mm(4, "light")
        heavy = recommended_case_depth_mm(4, "heavy")
        self.assertGreater(heavy["effective_case_depth_mm"], light["effective_case_depth_mm"])

    def test_hardness(self):
        h = recommended_surface_hardness("carburize")
        self.assertEqual(h["surface_HRC"], (58, 62))

    def test_plan(self):
        p = case_hardening_plan(3, "carburize", "normal", 1200)
        self.assertIn("effective_case_depth_mm", p)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            recommended_case_depth_mm(-1)
        with self.assertRaises(ValueError):
            recommended_surface_hardness("unknown")


if __name__ == "__main__":
    unittest.main()
