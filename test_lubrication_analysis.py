import unittest
from lubrication_analysis import viscosity_at_temperature, film_parameter, lubrication_assessment


class LubricationAnalysisTests(unittest.TestCase):
    def test_viscosity_decreases_when_hotter(self):
        self.assertLess(viscosity_at_temperature(100, 40, 80), 100)

    def test_reference_temperature_returns_reference_viscosity(self):
        self.assertAlmostEqual(viscosity_at_temperature(68, 40, 40), 68)

    def test_film_regimes(self):
        self.assertEqual(film_parameter(0.7)["regime"], "boundary")
        self.assertEqual(film_parameter(2.0)["regime"], "mixed")
        self.assertEqual(film_parameter(4.0)["regime"], "full_film")

    def test_temp_limit_status(self):
        self.assertEqual(lubrication_assessment(40, 3.5, 115)["status"], "limit_exceeded")

    def test_boundary_film_requests_inspection(self):
        self.assertEqual(lubrication_assessment(40, 0.8, 60)["status"], "inspect")

    def test_invalid_values_raise(self):
        with self.assertRaises(ValueError):
            viscosity_at_temperature(-1, 40, 80)
        with self.assertRaises(ValueError):
            film_parameter(-0.1)
        with self.assertRaises(ValueError):
            lubrication_assessment(40, 2, 80, 110, 100)


if __name__ == "__main__":
    unittest.main()
