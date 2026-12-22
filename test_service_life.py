import unittest
from service_life import hours_from_sf, reliability_adjustment, miner_remaining, service_life_summary


class ServiceLifeTests(unittest.TestCase):
    def test_hours_increase_with_sf(self):
        a = hours_from_sf(1.2, 1500, 20)
        b = hours_from_sf(2.0, 1500, 20)
        self.assertGreater(b, a)

    def test_reliability(self):
        h = reliability_adjustment(10000, 0.99)
        self.assertLess(h, 10000)

    def test_miner(self):
        r = miner_remaining([1000, 500], [1.5, 1.2], 1500, 20, 20000)
        self.assertIn("total_damage", r)
        self.assertIn("status", r)

    def test_summary(self):
        r = service_life_summary(1.8, 1.4, 1440, 20)
        self.assertIn("limiting_life_hours", r)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            hours_from_sf(1.5, -10, 20)


if __name__ == "__main__":
    unittest.main()
