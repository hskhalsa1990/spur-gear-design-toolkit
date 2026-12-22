import unittest
from oil_selection import load_intensity_class, recommend_iso_vg


class OilSelectionTests(unittest.TestCase):
    def test_intensity(self):
        self.assertEqual(load_intensity_class(20), "light")
        self.assertEqual(load_intensity_class(100), "medium")
        self.assertEqual(load_intensity_class(200), "heavy")

    def test_high_speed_thinner_oil(self):
        slow = recommend_iso_vg(0.8, 2000, 30)
        fast = recommend_iso_vg(12.0, 2000, 30)
        self.assertGreater(slow["recommended_iso_vg"], fast["recommended_iso_vg"])

    def test_heavy_load_thicker(self):
        light = recommend_iso_vg(3.0, 500, 40)
        heavy = recommend_iso_vg(3.0, 8000, 40)
        self.assertGreaterEqual(heavy["recommended_iso_vg"], light["recommended_iso_vg"])

    def test_structure(self):
        r = recommend_iso_vg(4.0, 1500, 30, 55)
        self.assertIn("recommended_iso_vg", r)
        self.assertIn("alternatives", r)
        self.assertIn(r["recommended_iso_vg"], r["alternatives"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            recommend_iso_vg(-1, 1000, 30)


if __name__ == "__main__":
    unittest.main()
