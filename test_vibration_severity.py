import unittest
from vibration_severity import (
    severity_zone,
    estimate_mesh_vibration_rms,
    vibration_from_design,
)


class VibrationSeverityTests(unittest.TestCase):
    def test_zones(self):
        self.assertEqual(severity_zone(0.5, "II")["zone"], "A")
        self.assertEqual(severity_zone(2.0, "II")["zone"], "B")
        self.assertEqual(severity_zone(5.0, "II")["zone"], "C")
        self.assertEqual(severity_zone(10.0, "II")["zone"], "D")

    def test_estimate_increases_with_speed(self):
        a = estimate_mesh_vibration_rms(2.0)
        b = estimate_mesh_vibration_rms(8.0)
        self.assertGreater(b, a)

    def test_from_design_predicted(self):
        r = vibration_from_design(4.0, quality_grade=7)
        self.assertEqual(r["source"], "predicted")
        self.assertIn("zone", r)

    def test_from_design_measured(self):
        r = vibration_from_design(4.0, measured_rms_mm_s=3.5)
        self.assertEqual(r["source"], "measured")
        self.assertEqual(r["rms_mm_s"], 3.5)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            severity_zone(-1)
        with self.assertRaises(ValueError):
            severity_zone(1.0, "Z")


if __name__ == "__main__":
    unittest.main()
