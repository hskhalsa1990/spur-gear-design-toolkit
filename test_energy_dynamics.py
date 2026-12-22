import unittest
from energy_dynamics import gear_energy_and_carbon, thermal_cycle_damage, torsional_natural_frequency_hz, resonance_margin_percent, gear_oil_change_interval
class EnergyDynamicsTests(unittest.TestCase):
    def test_energy_balance(self):
        r=gear_energy_and_carbon(10,.9,100)
        self.assertAlmostEqual(r["loss_energy_kwh"],100)
    def test_baseline_savings(self):
        self.assertGreater(gear_energy_and_carbon(10,.95,100,baseline_efficiency=.9)["energy_saved_vs_baseline_kwh"],0)
    def test_cycle_ratio(self):
        self.assertAlmostEqual(thermal_cycle_damage(100,1000)["damage_fraction"],.1)
    def test_frequency(self):
        self.assertGreater(torsional_natural_frequency_hz(1000,.1),0)
    def test_resonance_margin(self):
        self.assertEqual(resonance_margin_percent(100,90),10)
    def test_oil_interval(self):
        self.assertEqual(gear_oil_change_interval(2000,2)["suggested_hours"],2000)
    def test_invalid_efficiency(self):
        with self.assertRaises(ValueError): gear_energy_and_carbon(1,1.1,1)
if __name__=="__main__": unittest.main()
