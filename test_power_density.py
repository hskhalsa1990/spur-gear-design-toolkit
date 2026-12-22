import unittest
from power_density import (
    pair_envelope_volume_cm3,
    pair_mass_kg,
    power_density_metrics,
    rank_candidates,
)


class PowerDensityTests(unittest.TestCase):
    def test_volume_positive(self):
        v = pair_envelope_volume_cm3(60, 120, 30)
        self.assertGreater(v, 0)

    def test_mass_positive(self):
        m = pair_mass_kg(60, 120, 30)
        self.assertGreater(m, 0)

    def test_metrics(self):
        r = power_density_metrics(5.0, 60, 120, 30, centre_distance_mm=90)
        self.assertIn("power_per_mass_kW_per_kg", r)
        self.assertGreater(r["power_per_mass_kW_per_kg"], 0)

    def test_rank(self):
        a = power_density_metrics(5, 80, 160, 40)
        b = power_density_metrics(5, 50, 100, 25)
        ranked = rank_candidates([a, b])
        self.assertGreaterEqual(
            ranked[0]["power_per_mass_kW_per_kg"],
            ranked[1]["power_per_mass_kW_per_kg"],
        )

    def test_invalid(self):
        with self.assertRaises(ValueError):
            pair_mass_kg(-10, 100, 30)
        with self.assertRaises(ValueError):
            rank_candidates([])


if __name__ == "__main__":
    unittest.main()
