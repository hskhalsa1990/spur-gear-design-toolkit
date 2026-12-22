import unittest
from iso6336_factors import (
    zone_factor_zh, elasticity_factor_ze, contact_ratio_factor_zep,
    helix_factor_zb, form_factor_yf, iso6336_screening_factors,
)


class ISO6336FactorsTests(unittest.TestCase):
    def test_zh(self):
        self.assertGreater(zone_factor_zh(20), 1)

    def test_ze(self):
        self.assertGreater(elasticity_factor_ze(206), 100)

    def test_zeps(self):
        self.assertGreater(contact_ratio_factor_zep(1.5), 0.5)

    def test_zb_spur(self):
        self.assertAlmostEqual(helix_factor_zb(0, 30, 3), 1.0)

    def test_yf(self):
        self.assertGreater(form_factor_yf(20), form_factor_yf(12))

    def test_bundle(self):
        r = iso6336_screening_factors(20, 40, 3, 30, 1.55)
        self.assertIn("ZH", r)
        self.assertIn("YF_pinion", r)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            form_factor_yf(3)


if __name__ == "__main__":
    unittest.main()
