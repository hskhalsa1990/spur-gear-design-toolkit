import unittest
from cost_estimator import gear_blank_mass_kg, estimate_pair_cost


class CostEstimatorTests(unittest.TestCase):
    def test_mass_positive(self):
        m = gear_blank_mass_kg(100, 30)
        self.assertGreater(m, 0)

    def test_bore_reduces_mass(self):
        solid = gear_blank_mass_kg(100, 30, 0)
        bored = gear_blank_mass_kg(100, 30, 40)
        self.assertLess(bored, solid)

    def test_pair_cost_structure(self):
        r = estimate_pair_cost(60, 120, 30, 20, 40, material="C45", quantity=10)
        self.assertIn("unit_cost_usd", r)
        self.assertIn("total_cost_usd", r)
        self.assertGreater(r["total_cost_usd"], r["unit_cost_usd"])

    def test_quantity_reduces_unit_cost(self):
        one = estimate_pair_cost(60, 120, 30, 20, 40, quantity=1)
        many = estimate_pair_cost(60, 120, 30, 20, 40, quantity=50)
        self.assertLess(many["unit_cost_usd"], one["unit_cost_usd"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            gear_blank_mass_kg(-10, 30)
        with self.assertRaises(ValueError):
            estimate_pair_cost(60, 120, 30, 20, 40, quantity=0)


if __name__ == "__main__":
    unittest.main()
