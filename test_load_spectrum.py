import unittest
from load_spectrum import LoadBlock, fatigue_spectrum

class TestLoadSpectrum(unittest.TestCase):
    def test_low_stress_lower_damage(self):
        low = fatigue_spectrum([LoadBlock(150, 10000)])
        high = fatigue_spectrum([LoadBlock(300, 10000)])
        self.assertLess(low["miner_damage"], high["miner_damage"])

    def test_damage_accumulates(self):
        one = fatigue_spectrum([LoadBlock(300, 10000)])
        two = fatigue_spectrum([LoadBlock(300, 10000), LoadBlock(300, 10000)])
        self.assertAlmostEqual(two["miner_damage"], 2 * one["miner_damage"])

    def test_zero_stress(self):
        r = fatigue_spectrum([LoadBlock(0, 500)])
        self.assertEqual(r["miner_damage"], 0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            fatigue_spectrum([LoadBlock(-2, 10)])
        with self.assertRaises(ValueError):
            fatigue_spectrum([], exponent=4)

    def test_status(self):
        self.assertIn(fatigue_spectrum([LoadBlock(300, 900000)])["screening_status"],
                      ("MONITOR", "REVIEW"))

if __name__ == "__main__":
    unittest.main()
