import unittest
from lead_crowning import crowning_magnitude_um, crowning_recommendation


class LeadCrowningTests(unittest.TestCase):
    def test_magnitude(self):
        r = crowning_magnitude_um(40, 3, 0.5, 60)
        self.assertGreaterEqual(r["crown_drop_um"], 3)

    def test_recommendation(self):
        r = crowning_recommendation(40, 3, 2000, helix_deg=15)
        self.assertTrue(r["recommended"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            crowning_magnitude_um(-1, 3)


if __name__ == "__main__":
    unittest.main()
