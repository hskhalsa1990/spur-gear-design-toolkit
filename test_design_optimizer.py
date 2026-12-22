import unittest
from design_optimizer import gear_pair_sweep,simple_ratio_stage_search,gear_mesh_to_json,gear_design_score
class OptimizerTests(unittest.TestCase):
 def test_sweep(self): self.assertEqual(gear_pair_sweep(2,20,[40])[0]["ratio"],2)
 def test_sweep_screen(self): self.assertIn("passes_screen",gear_pair_sweep(2,20,[40],max_contact_ratio=1.1)[0])
 def test_ratio_search(self): self.assertEqual(simple_ratio_stage_search(9,2)["stage_count"],2)
 def test_json(self): self.assertIn("{}",gear_mesh_to_json({}))
 def test_score_bounds(self): self.assertLessEqual(gear_design_score(2,0,50)["score"],100)
 def test_invalid(self):
  with self.assertRaises(ValueError): simple_ratio_stage_search(0)
if __name__=="__main__": unittest.main()
