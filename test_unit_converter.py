import unittest
from unit_converter import mm_to_in, in_to_mm, module_to_dp, dp_to_module, kw_to_hp, mpa_to_psi


class UnitConverterTests(unittest.TestCase):
    def test_length_roundtrip(self):
        self.assertAlmostEqual(in_to_mm(mm_to_in(25.4)), 25.4, places=6)

    def test_module_dp(self):
        self.assertAlmostEqual(module_to_dp(25.4 / 10), 10.0, places=6)
        self.assertAlmostEqual(dp_to_module(10), 2.54, places=6)

    def test_power(self):
        self.assertAlmostEqual(kw_to_hp(0.745699872), 1.0, places=5)

    def test_stress(self):
        self.assertGreater(mpa_to_psi(100), 14000)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            module_to_dp(-1)


if __name__ == "__main__":
    unittest.main()
