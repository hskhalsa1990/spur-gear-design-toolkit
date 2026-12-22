import unittest
from dynamic_factor import (
    agma_dynamic_factor_kv,
    dynamic_load_N,
    bending_stress_with_kv,
)


class DynamicFactorTests(unittest.TestCase):
    def test_kv_at_least_one(self):
        r = agma_dynamic_factor_kv(3.0, 7)
        self.assertGreaterEqual(r["Kv"], 1.0)

    def test_higher_speed_higher_kv(self):
        a = agma_dynamic_factor_kv(1.0, 7)
        b = agma_dynamic_factor_kv(10.0, 7)
        self.assertGreater(b["Kv"], a["Kv"])

    def test_finer_grade_lower_kv(self):
        coarse = agma_dynamic_factor_kv(5.0, 10)
        fine = agma_dynamic_factor_kv(5.0, 4)
        self.assertLess(fine["Kv"], coarse["Kv"])

    def test_dynamic_load(self):
        self.assertAlmostEqual(dynamic_load_N(1000, 1.25), 1250.0)

    def test_bending(self):
        r = bending_stress_with_kv(100.0, 1.2)
        self.assertAlmostEqual(r["dynamic_bending_MPa"], 120.0)
        self.assertAlmostEqual(r["increase_pct"], 20.0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            agma_dynamic_factor_kv(-1)
        with self.assertRaises(ValueError):
            dynamic_load_N(100, 0.5)


if __name__ == "__main__":
    unittest.main()
