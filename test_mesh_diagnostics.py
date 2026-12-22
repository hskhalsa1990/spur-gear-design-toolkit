import unittest
from mesh_diagnostics import mesh_frequency

class TestMeshDiagnostics(unittest.TestCase):
    def test_base_frequency(self):
        self.assertAlmostEqual(mesh_frequency(1200, 30)["mesh_frequency_hz"], 600)

    def test_harmonics(self):
        r = mesh_frequency(600, 20, harmonics=4)
        self.assertEqual(len(r["harmonics"]), 4)
        self.assertAlmostEqual(r["harmonics"][2]["frequency_hz"], 600)

    def test_sidebands(self):
        r = mesh_frequency(600, 20, modulation_hz=2)
        self.assertAlmostEqual(r["harmonics"][0]["lower_sideband_hz"], 198)
        self.assertAlmostEqual(r["harmonics"][0]["upper_sideband_hz"], 202)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            mesh_frequency(-1, 20)
        with self.assertRaises(ValueError):
            mesh_frequency(100, 0)

if __name__ == "__main__":
    unittest.main()
