import os, tempfile, unittest
from advanced_screening import fatigue_life_screening, operating_envelope, fault_triage, export_screening_csv

class AdvancedScreeningTests(unittest.TestCase):
    def test_fatigue_proxy_decreases_with_stress(self):
        a=fatigue_life_screening(100,300,1000)
        b=fatigue_life_screening(200,300,1000)
        self.assertGreater(a["estimated_hours"],b["estimated_hours"])
    def test_damage_and_review(self):
        r=fatigue_life_screening(300,300,1000,9000)
        self.assertGreaterEqual(r["screening_damage_fraction"],0.8)
        self.assertEqual(r["status"],"review")
    def test_invalid_fatigue(self):
        with self.assertRaises(ValueError): fatigue_life_screening(-1,300,1000)
    def test_envelope_pass(self):
        self.assertTrue(operating_envelope(4,1500,30,5,500,2000,40)["within_envelope"])
    def test_envelope_failures(self):
        r=operating_envelope(8,300,55,5,500,2000,40)
        self.assertEqual(len(r["violations"]),3)
    def test_triage_empty(self):
        self.assertEqual(fault_triage(1,50,0.1)["priority"],"routine")
    def test_triage_multiple(self):
        self.assertEqual(fault_triage(8,100,2)["priority"],"urgent_inspection")
        self.assertEqual(len(fault_triage(8,100,2)["alerts"]),3)
    def test_csv_export(self):
        with tempfile.TemporaryDirectory() as td:
            p=os.path.join(td,"out.csv")
            export_screening_csv(p,[{"status":"ok","score":90},{"status":"watch","score":60}])
            self.assertTrue(os.path.exists(p))
            self.assertIn("watch",open(p,encoding="utf-8").read())
    def test_csv_invalid(self):
        with self.assertRaises(ValueError): export_screening_csv("x.csv",[])
if __name__=="__main__": unittest.main()
