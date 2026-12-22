import unittest

import design_insights as di

BASE = dict(power_kw=5, rpm=1440, z1=20, z2=40, module=3, face=30, allow_mpa=150)


class InsightsTest(unittest.TestCase):
    def test_capacity_hits_target(self):
        c = di.power_capacity(BASE)
        _, rows = di.health_check({**BASE, "power_kw": c["max_power_kw"] * 0.999})
        self.assertEqual([x["status"] for x in rows[:2]], ["PASS", "PASS"])

    def test_overload_fails(self):
        score, rows = di.health_check({**BASE, "power_kw": 100})
        self.assertEqual(rows[0]["status"], "FAIL")
        self.assertLess(score, 100)

    def test_sensitivity_direction(self):
        rows = {x["input"]: x for x in di.sensitivity(BASE)}
        self.assertGreater(rows["face"]["high_%"], 0)
        self.assertLess(rows["power_kw"]["high_%"], 0)

    def test_compare_same(self):
        self.assertTrue(all(x["change_%"] == 0 for x in di.compare(BASE, BASE)))

    def test_fix_options_pass(self):
        rows = di.fix_options(BASE)
        self.assertTrue(rows)
        for x in rows:
            _, checks = di.health_check({**BASE, "module": x["module"], "face": x["face_mm"]})
            self.assertEqual([c["status"] for c in checks[:2]], ["PASS", "PASS"])

    def test_material_and_report(self):
        self.assertTrue(di.material_options(BASE))
        self.assertIn("Score", di.report_markdown(BASE))

    def test_project_roundtrip(self):
        self.assertEqual(di.load_project(di.save_project(BASE)), BASE)
        with self.assertRaises(ValueError):
            di.load_project('{"rpm": 1}')

    def test_curve_and_punjabi(self):
        self.assertEqual(len(di.speed_curve(BASE)), 30)
        self.assertEqual(len(di.to_punjabi(di.health_check(BASE)[1])), 5)

    def test_ratio_and_mass(self):
        rows = di.ratio_options(BASE, 720)
        self.assertEqual(rows[0]["output_rpm"], 720)
        self.assertTrue(all(x["mass_kg"] > 0 for x in di.with_mass(BASE, di.fix_options(BASE))))

    def test_fit_centre(self):
        rows = di.fit_centre(BASE, 120, 720)
        self.assertTrue(rows)
        for x in rows:
            self.assertEqual(x["module"] * (x["z1"] + x["z2"]) / 2, 120)
        self.assertEqual(di.fit_centre(BASE, 20, 720), [])

    def test_application_factor(self):
        self.assertEqual(di.application_factor("uniform", "uniform"), 1.0)
        self.assertEqual(di.application_factor("moderate shock", "light shock"), 1.5)

    def test_punjabi_report(self):
        text = di.report_punjabi(BASE)
        self.assertIn("ਸਕੋਰ: 80/100", text)

    def test_csv(self):
        self.assertEqual(di.to_csv([{"a": 1, "b": 2}]), "a,b\n1,2\n")
        self.assertEqual(di.to_csv([]), "")

    def test_identify_gear(self):
        self.assertEqual(di.identify_gear(20, 66)["standard"], "module 3")
        self.assertEqual(di.identify_gear(20, 55.88)["standard"], "diametral pitch 10")


if __name__ == "__main__":
    unittest.main()
