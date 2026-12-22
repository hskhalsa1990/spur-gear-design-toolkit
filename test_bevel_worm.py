import math
import unittest

import bevel_worm as bw


class TestBevelWorm(unittest.TestCase):
    def test_bevel_geometry_and_power(self):
        r = bw.bevel(face=20)
        self.assertAlmostEqual(r["pinion_pitch_angle_deg"] + r["gear_pitch_angle_deg"], 90)
        self.assertAlmostEqual(r["tangential_load_N"] * r["mean_velocity_m_s"], 5000)
        with self.assertRaises(ValueError):
            bw.bevel(face=100)

    def test_worm(self):
        r = bw.worm()
        self.assertEqual((r["ratio"], r["centre_distance_mm"]), (40, 100))
        self.assertAlmostEqual(r["lead_angle_deg"], math.degrees(math.atan(0.1)))
        self.assertTrue(0 < r["efficiency"] < 1)
        self.assertAlmostEqual(bw.worm(mu=0)["efficiency"], 1)

    def test_self_locking(self):
        self.assertTrue(bw.worm(mu=0.12)["self_locking"])
        self.assertFalse(bw.worm(starts=4)["self_locking"])


if __name__ == "__main__":
    unittest.main()
