import unittest
from system_simulation import gear_stage_power_flow,gearbox_train_power_flow,gear_pair_force_components,gear_train_summary
class SystemSimulationTests(unittest.TestCase):
 def test_stage_output(self): self.assertAlmostEqual(gear_stage_power_flow(10,2,.9,1000)["output_rpm"],500)
 def test_stage_power_loss(self): self.assertAlmostEqual(gear_stage_power_flow(10,2,.9,1000)["loss_kw"],1)
 def test_train_ratio(self): self.assertEqual(gearbox_train_power_flow(10,1000,[2,3],[.9,.95])["overall_ratio"],6)
 def test_train_efficiency(self): self.assertAlmostEqual(gear_train_summary([2,3],[.9,.95])["overall_efficiency"],.855)
 def test_spur_axial_zero(self): self.assertEqual(gear_pair_force_components(100,50)["axial_force_n"],0)
 def test_helical_axial_nonzero(self): self.assertGreater(gear_pair_force_components(100,50,20,15)["axial_force_n"],0)
 def test_invalid_efficiency(self):
  with self.assertRaises(ValueError): gear_stage_power_flow(10,2,0,1000)
if __name__=="__main__": unittest.main()
