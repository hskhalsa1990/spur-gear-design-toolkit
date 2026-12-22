import unittest
from reliability_monitor import bearing_l10_hours, shaft_critical_speed_rpm, vibration_orders, maintenance_risk_score, inspection_record
class ReliabilityMonitorTests(unittest.TestCase):
    def test_bearing_life_positive(self): self.assertGreater(bearing_l10_hours(20,5,1000),0)
    def test_critical_speed_positive(self): self.assertGreater(shaft_critical_speed_rpm(30,300),0)
    def test_mesh_frequency(self): self.assertAlmostEqual(vibration_orders(1200,30)["mesh_hz"],600)
    def test_risk_flags(self): self.assertEqual(maintenance_risk_score(2,1,100,90,.3,.2,True)["level"],"CRITICAL")
    def test_record(self): self.assertEqual(inspection_record("GBX-1",.1,1.2,60,"normal","2026-12-21")["gear_id"],"GBX-1")
    def test_invalid_bearing(self):
        with self.assertRaises(ValueError): bearing_l10_hours(0,1,100)
if __name__ == "__main__": unittest.main()
