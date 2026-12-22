import unittest,math
from parametric_geometry import involute_xy,involute_parameter_at_radius,gear_pair_geometry,contact_ratio_approx,gear_mesh_sample_data
class ParametricGeometryTests(unittest.TestCase):
 def test_base_point(self): self.assertEqual(involute_xy(10,0),(10,0))
 def test_parameter(self): self.assertAlmostEqual(involute_parameter_at_radius(10,12),math.sqrt(.44))
 def test_ratio(self): self.assertEqual(gear_pair_geometry(2,20,40)["ratio"],2)
 def test_centre(self): self.assertEqual(gear_pair_geometry(2,20,40)["standard_centre_distance_mm"],60)
 def test_contact(self): self.assertGreater(contact_ratio_approx(2,20,40),1)
 def test_samples(self): self.assertEqual(len(gear_mesh_sample_data(2,24,points=50)["involute_flank_xy_mm"]),50)
 def test_invalid(self):
  with self.assertRaises(ValueError): involute_parameter_at_radius(10,9)
if __name__=="__main__": unittest.main()
