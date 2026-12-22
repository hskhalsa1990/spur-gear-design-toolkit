import unittest
from thermal_transient import transient_temperature, thermal_limit_status, duty_cycle_thermal_load

class ThermalTransientTests(unittest.TestCase):
    def test_zero_heat_moves_to_ambient(self):
        r=transient_temperature(100,20,0,2,100,1000)
        self.assertLess(r["final_c"],100)
        self.assertGreater(r["final_c"],20)

    def test_heating_rises_toward_equilibrium(self):
        r=transient_temperature(20,20,50,0.5,100,100)
        self.assertGreater(r["final_c"],20)
        self.assertLess(r["final_c"],45)

    def test_equilibrium(self):
        r=transient_temperature(20,20,10,3,100,10000)
        self.assertAlmostEqual(r["final_c"],50,places=2)

    def test_peak_includes_initial(self):
        r=transient_temperature(90,20,0,1,10,10)
        self.assertEqual(r["peak_c"],90)

    def test_time_constant(self):
        r=transient_temperature(0,0,1,4,5,1)
        self.assertEqual(r["time_constant_s"],20)

    def test_invalid_steps(self):
        with self.assertRaises(ValueError): transient_temperature(0,0,1,1,1,1,0)

    def test_invalid_resistance(self):
        with self.assertRaises(ValueError): transient_temperature(0,0,1,0,1,1)

    def test_status_normal(self):
        self.assertEqual(thermal_limit_status(50,70,90)["status"],"NORMAL")

    def test_status_warning(self):
        self.assertEqual(thermal_limit_status(75,70,90)["status"],"WARNING")

    def test_status_exceeded(self):
        self.assertEqual(thermal_limit_status(90,70,90)["status"],"LIMIT_EXCEEDED")

    def test_threshold_order(self):
        with self.assertRaises(ValueError): thermal_limit_status(50,90,70)

    def test_margin(self):
        self.assertEqual(thermal_limit_status(60,70,90)["margin_to_limit_c"],30)

    def test_duty_weighted_average(self):
        r=duty_cycle_thermal_load([{"heat_w":10,"duration_s":2},{"heat_w":20,"duration_s":1}])
        self.assertAlmostEqual(r["average_heat_w"],40/3)

    def test_duty_peak_and_energy(self):
        r=duty_cycle_thermal_load([{"heat_w":10,"duration_s":2},{"heat_w":20,"duration_s":1}])
        self.assertEqual(r["peak_heat_w"],20)
        self.assertEqual(r["total_heat_energy_j"],40)

    def test_empty_duty(self):
        with self.assertRaises(ValueError): duty_cycle_thermal_load([])

    def test_negative_duty(self):
        with self.assertRaises(ValueError): duty_cycle_thermal_load([{"heat_w":-1,"duration_s":2}])

if __name__ == "__main__": unittest.main()
