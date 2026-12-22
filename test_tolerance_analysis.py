import unittest
from tolerance_analysis import monte_carlo_mesh
class TestTolerance(unittest.TestCase):
 def test_reproducible(self): self.assertEqual(monte_carlo_mesh(20,40,2,samples=500,seed=7),monte_carlo_mesh(20,40,2,samples=500,seed=7))
 def test_probability_range(self): self.assertTrue(0<=monte_carlo_mesh(20,40,2,samples=200)['negative_backlash_probability']<=1)
 def test_invalid(self):
  with self.assertRaises(ValueError): monte_carlo_mesh(4,40,2)
if __name__=='__main__': unittest.main()
