import unittest
from keyway_design import suggest_key_size, key_stresses, key_from_shaft


class KeywayDesignTests(unittest.TestCase):
    def test_suggest(self):
        s = suggest_key_size(40)
        self.assertIn("width_mm", s)
        self.assertGreater(s["width_mm"], 0)

    def test_stresses_ok(self):
        r = key_stresses(50, 40, 12, 8, 50)
        self.assertIn("sf_shear", r)
        self.assertGreater(r["sf_shear"], 0)

    def test_from_shaft(self):
        r = key_from_shaft(80, 45)
        self.assertIn("status", r)
        self.assertIn("key_mm", r)

    def test_overstress(self):
        r = key_stresses(5000, 20, 4, 4, 10)
        self.assertEqual(r["status"], "overstressed")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            suggest_key_size(-5)


if __name__ == "__main__":
    unittest.main()
