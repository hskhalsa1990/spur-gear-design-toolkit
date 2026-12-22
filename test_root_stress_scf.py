import unittest
from root_stress_scf import fillet_radius_mm, stress_concentration_kt, root_stress_with_scf


class RootStressScfTests(unittest.TestCase):
    def test_fillet(self):
        self.assertAlmostEqual(fillet_radius_mm(3), 1.14, places=2)

    def test_kt(self):
        r = stress_concentration_kt(5.0, 1.0)
        self.assertGreaterEqual(r["Kt"], 1.2)

    def test_root(self):
        r = root_stress_with_scf(100, 3, 20)
        self.assertGreater(r["local_root_stress_MPa"], r["nominal_bending_MPa"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            stress_concentration_kt(-1, 1)


if __name__ == "__main__":
    unittest.main()
