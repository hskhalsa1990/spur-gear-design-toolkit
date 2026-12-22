import unittest
import advanced_engineering as ae

class TestAdvancedEngineering(unittest.TestCase):
    def test_duty(self):
        r = ae.load_spectrum(10, 1000, [(0.5, 0.5), (0.5, 1.5)])
        self.assertGreater(r["equivalent_torque_Nm"], r["nominal_torque_Nm"])
        self.assertAlmostEqual(r["peak_torque_Nm"], r["nominal_torque_Nm"] * 1.5)
    def test_fraction_validation(self):
        with self.assertRaises(ValueError):
            ae.load_spectrum(5, 1000, [(0.2, 1)])
    def test_thermal(self):
        r = ae.thermal_screen(5, 0.95, 1)
        self.assertAlmostEqual(r["loss_heat_W"], 250)
        self.assertGreater(r["estimated_temp_rise_C"], 0)
    def test_tolerance(self):
        r = ae.tolerance_stack(0.2, 0.02, 0.02, 0.01)
        self.assertLess(r["estimated_min_mm"], 0.2)
        self.assertGreater(r["estimated_max_mm"], 0.2)
    def test_mesh_frequency(self):
        self.assertEqual(ae.mesh_frequency_hz(20, 1440), 480)
if __name__ == "__main__":
    unittest.main()
