import unittest
from condition_monitoring import condition_assessment
class TestCondition(unittest.TestCase):
 def test_healthy(self): self.assertEqual(condition_assessment(1,50,.1,100,500)['status'],'healthy')
 def test_flags(self): self.assertEqual(len(condition_assessment(8,100,2,600,500)['flags']),4)
 def test_invalid(self):
  with self.assertRaises(ValueError): condition_assessment(-1,50,0,1,10)
if __name__=='__main__': unittest.main()
