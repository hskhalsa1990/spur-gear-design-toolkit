import unittest
from tip_relief import tip_relief_magnitude_um, relief_start_roll_angle, tip_relief_recommendation


class TipReliefTests(unittest.TestCase):
    def test_magnitude(self):
        r = tip_relief_magnitude_um(3, 1500, 30)
        self.assertGreaterEqual(r["tip_relief_Ca_um"], 5)
        self.assertLessEqual(r["tip_relief_Ca_um"], 40)

    def test_start(self):
        r = relief_start_roll_angle(1.6)
        self.assertGreater(r["start_of_relief_path_fraction"], 0.5)

    def test_recommendation(self):
        r = tip_relief_recommendation(3, 1500, 30, 1.55, helix_deg=0)
        self.assertIn("tip_relief_Ca_um", r)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            tip_relief_magnitude_um(-1, 100, 30)


if __name__ == "__main__":
    unittest.main()
