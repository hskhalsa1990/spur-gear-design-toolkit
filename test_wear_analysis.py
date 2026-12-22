import unittest
from wear_analysis import (
    archard_wear_volume_mm3,
    specific_wear_rate,
    sliding_distance_per_hour_m,
    wear_assessment,
    wear_from_design,
)


class WearAnalysisTests(unittest.TestCase):
    def test_volume_positive(self):
        v = archard_wear_volume_mm3(1000, 1000, 300)
        self.assertGreater(v, 0)

    def test_harder_less_wear(self):
        soft = archard_wear_volume_mm3(1000, 1000, 200)
        hard = archard_wear_volume_mm3(1000, 1000, 600)
        self.assertLess(hard, soft)

    def test_specific_rate(self):
        v = archard_wear_volume_mm3(500, 2000, 250)
        r = specific_wear_rate(v, 500, 2000)
        self.assertGreater(r, 0)

    def test_sliding_distance(self):
        d = sliding_distance_per_hour_m(4.0, 0.25)
        self.assertAlmostEqual(d, 4.0 * 0.25 * 3600)

    def test_assessment(self):
        self.assertEqual(wear_assessment(5)["status"], "screening_ok")
        self.assertEqual(wear_assessment(15)["status"], "wear_elevated")
        self.assertEqual(wear_assessment(30)["status"], "wear_limit_exceeded")

    def test_from_design(self):
        r = wear_from_design(1200, 4.5, 30, hardness_hv=280)
        self.assertIn("wear_depth_um", r)
        self.assertIn("status", r)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            archard_wear_volume_mm3(-1, 100, 200)


if __name__ == "__main__":
    unittest.main()
