import unittest
from contact_hertz import line_contact, reduced_radius_pitch, hertz_from_design


class ContactHertzTests(unittest.TestCase):
    def test_line(self):
        r = line_contact(2000, 30, 0.015, 2.3e11)
        self.assertGreater(r["half_width_mm"], 0)
        self.assertGreater(r["peak_pressure_MPa"], 0)

    def test_higher_load_higher_p(self):
        a = line_contact(1000, 30, 0.015, 2.3e11)
        b = line_contact(3000, 30, 0.015, 2.3e11)
        self.assertGreater(b["peak_pressure_MPa"], a["peak_pressure_MPa"])

    def test_radius(self):
        R = reduced_radius_pitch(60, 120)
        self.assertGreater(R, 0)

    def test_from_design(self):
        r = hertz_from_design(1500, 30, 60, 120)
        self.assertIn("peak_pressure_MPa", r)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            line_contact(-1, 30, 0.01, 2e11)


if __name__ == "__main__":
    unittest.main()
