import unittest
from scuffing_analysis import (
    blok_flash_temperature,
    scuffing_assessment,
    scuffing_from_design,
)


class ScuffingAnalysisTests(unittest.TestCase):
    def test_flash_positive(self):
        r = blok_flash_temperature(5.0, 2000.0, 30.0, 0.015, 2.3e11)
        self.assertGreater(r["flash_temp_rise_K"], 0)
        self.assertGreater(r["hertz_half_width_mm"], 0)

    def test_higher_load_higher_flash(self):
        a = blok_flash_temperature(5.0, 1000.0, 30.0, 0.015, 2.3e11)
        b = blok_flash_temperature(5.0, 3000.0, 30.0, 0.015, 2.3e11)
        self.assertGreater(b["flash_temp_rise_K"], a["flash_temp_rise_K"])

    def test_assessment_statuses(self):
        self.assertEqual(scuffing_assessment(60, 20, 180)["status"], "screening_ok")
        self.assertEqual(scuffing_assessment(140, 20, 180)["status"], "scuffing_risk_elevated")
        self.assertEqual(scuffing_assessment(170, 20, 180)["status"], "scuffing_risk_high")

    def test_from_design_runs(self):
        r = scuffing_from_design(4.5, 2500, 35, 60, 120, bulk_temp_c=65)
        self.assertIn("contact_temp_c", r)
        self.assertIn("status", r)

    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            blok_flash_temperature(-1, 1000, 30, 0.01, 2e11)
        with self.assertRaises(ValueError):
            scuffing_assessment(70, -5, 180)


if __name__ == "__main__":
    unittest.main()
