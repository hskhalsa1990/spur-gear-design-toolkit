import unittest
from noise_estimation import (
    mesh_frequency_hz,
    harmonics,
    approximate_sound_power_dba,
    noise_assessment,
    noise_from_design,
)


class NoiseEstimationTests(unittest.TestCase):
    def test_mesh_frequency(self):
        self.assertAlmostEqual(mesh_frequency_hz(1500, 20), 500.0)

    def test_harmonics(self):
        h = harmonics(200, 3)
        self.assertEqual(h, [200.0, 400.0, 600.0])

    def test_sound_power_increases_with_power(self):
        a = approximate_sound_power_dba(5, 3.0)
        b = approximate_sound_power_dba(20, 3.0)
        self.assertGreater(b["sound_power_dBA"], a["sound_power_dBA"])

    def test_helical_quieter(self):
        spur = approximate_sound_power_dba(10, 4.0, helix_deg=0)
        hel = approximate_sound_power_dba(10, 4.0, helix_deg=15)
        self.assertLess(hel["sound_power_dBA"], spur["sound_power_dBA"])

    def test_assessment(self):
        self.assertEqual(noise_assessment(80, 95, 85)["status"], "screening_ok")
        self.assertEqual(noise_assessment(90, 95, 85)["status"], "noise_elevated")
        self.assertEqual(noise_assessment(100, 95, 85)["status"], "noise_limit_exceeded")

    def test_from_design(self):
        r = noise_from_design(5, 1440, 20, 3.5)
        self.assertIn("mesh_frequency_Hz", r)
        self.assertIn("sound_power_dBA", r)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            mesh_frequency_hz(-10, 20)
        with self.assertRaises(ValueError):
            approximate_sound_power_dba(0, 3)


if __name__ == "__main__":
    unittest.main()
