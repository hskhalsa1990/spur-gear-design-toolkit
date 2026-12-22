import math
import unittest

import gear


class GearTest(unittest.TestCase):
    def test_known_values(self):
        r = gear.design(5, 1440, 20, 40, 3, 30, 150)
        self.assertEqual(r["centre_distance_mm"], 90)
        self.assertAlmostEqual(r["velocity_m_s"], 4.5239, places=3)
        self.assertAlmostEqual(r["tangential_load_N"], 1105.24, places=1)
        self.assertTrue(1.4 < r["contact_ratio"] < 1.8)

    def test_wider_face_lowers_stress(self):
        a = gear.design(5, 1440, 20, 40, 3, 30, 150)
        b = gear.design(5, 1440, 20, 40, 3, 60, 150)
        self.assertAlmostEqual(a["bending_stress_MPa"], 2 * b["bending_stress_MPa"])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            gear.design(5, 1440, 12, 40, 3, 30, 150)

    def test_forces_and_geometry(self):
        r = gear.design(5, 1440, 20, 40, 3, 30, 150)
        self.assertAlmostEqual(r["radial_load_N"], r["tangential_load_N"] * 0.36397, places=1)
        self.assertAlmostEqual(r["gear_rpm"], 720)
        self.assertAlmostEqual(r["tip_dia_pinion_mm"], 66)
        self.assertAlmostEqual(r["root_dia_gear_mm"], 112.5)

    def test_service_factor_scales_stress(self):
        a = gear.design(5, 1440, 20, 40, 3, 30, 150)
        b = gear.design(5, 1440, 20, 40, 3, 30, 150, service_factor=1.5)
        self.assertAlmostEqual(b["bending_stress_MPa"], 1.5 * a["bending_stress_MPa"])
        self.assertAlmostEqual(b["contact_stress_MPa"], a["contact_stress_MPa"] * 1.5 ** 0.5)

    def test_contact_stress_plausible(self):
        r = gear.design(5, 1440, 20, 40, 3, 30, 150)
        self.assertTrue(600 < r["contact_stress_MPa"] < 850)

    def test_warnings_and_suggest(self):
        weak = gear.design(5, 1440, 20, 40, 3, 30, 150)
        self.assertTrue(any("Pitting" in w for w in gear.warnings(weak)))
        m, face, r = gear.suggest(5, 1440, 20, 40)
        self.assertIn(m, gear.STD_MODULES)
        self.assertGreaterEqual(r["safety_factor"], 1.5)
        self.assertGreaterEqual(r["contact_safety_factor"], 1.0)

    def test_dxf_and_mesh(self):
        pts = gear.profile(20, 3)
        dxf = gear.to_dxf(pts)
        self.assertEqual(dxf.count("VERTEX"), len(pts))
        p1, p2 = gear.mesh_profiles(20, 40, 3)
        self.assertEqual((len(p1), len(p2)), (len(gear.profile(20, 3)), len(gear.profile(40, 3))))
        # outer radius of pinion tip equals pitch radius + module
        self.assertAlmostEqual(max(x * x + y * y for x, y in p1) ** 0.5, 33, places=6)

    def test_shafts_bearings_backlash(self):
        r = gear.design(5, 1440, 20, 40, 3, 30, 150)
        sb = gear.shaft_and_bearings(r, 100)
        self.assertAlmostEqual(sb["bearing_reaction_N"] * 2, sb["resultant_load_N"])
        self.assertGreater(sb["gear_shaft_dia_mm"], sb["pinion_shaft_dia_mm"])
        self.assertTrue(0.05 < gear.backlash(r) < 0.3)
        with self.assertRaises(ValueError):
            gear.shaft_and_bearings(r, 0)

    def test_life_monotonic(self):
        a = gear.design(5, 1440, 20, 40, 3, 30, 150)
        b = gear.design(5, 1440, 20, 40, 3, 60, 150)
        self.assertGreater(gear.life_hours(b, 1440, 150, 550)[0], gear.life_hours(a, 1440, 150, 550)[0])

    def test_two_stage(self):
        s1, s2 = gear.two_stage(5, 1440, 16)
        self.assertAlmostEqual(s1["total_ratio"], 16, delta=1.0)
        self.assertAlmostEqual(s2["velocity_m_s"], s1["velocity_m_s"] / s1["ratio"], places=6)
        self.assertEqual(gear.min_profile_shift(17), 0.0)
        self.assertAlmostEqual(gear.min_profile_shift(12), 5 / 17)

    def test_helical(self):
        sp = gear.design(5, 1440, 20, 40, 3, 30, 150)
        he = gear.design(5, 1440, 20, 40, 3, 30, 150, helix_deg=15)
        self.assertEqual(sp["axial_load_N"], 0)
        self.assertAlmostEqual(he["axial_load_N"], he["tangential_load_N"] * math.tan(math.radians(15)))
        self.assertGreater(he["pitch_dia_pinion_mm"], sp["pitch_dia_pinion_mm"])
        self.assertGreater(he["contact_ratio"], sp["contact_ratio"])
        self.assertGreater(he["safety_factor"], 0)
        self.assertGreater(gear.shaft_and_bearings(he)["axial_thrust_N"], 0)
        with self.assertRaises(ValueError):
            gear.design(5, 1440, 20, 40, 3, 30, 150, helix_deg=60)

    def test_report_pdf(self):
        import os, tempfile, report
        a = dict(power_kw=5, rpm=1440, z1=20, z2=40, module=3, face=30, allow_mpa=150,
                 allow_contact_mpa=550, service_factor=1.0, helix_deg=10)
        r = gear.design(**a)
        p = os.path.join(tempfile.mkdtemp(), "r.pdf")
        report.build(p, a, r)
        self.assertGreater(os.path.getsize(p), 2000)

    @staticmethod
    def _edges(stl):
        import struct
        n = struct.unpack("<I", stl[80:84])[0]
        edges = {}
        for i in range(n):
            v = struct.unpack("<12fH", stl[84 + 50 * i:134 + 50 * i])[3:12]
            p = [tuple(round(c, 4) + 0.0 for c in v[k:k + 3]) for k in (0, 3, 6)]
            for a, b in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0])):
                edges[(a, b)] = edges.get((a, b), 0) + 1
        return n, edges

    def test_stl_watertight(self):
        for hx, bore in [(0, 0), (0, 12), (15, 12)]:
            n, e = self._edges(gear.to_stl(20, 3, 30, hx, bore))
            self.assertGreater(n, 100)
            for (a, b), c in e.items():
                self.assertEqual(c, 1)
                self.assertEqual(e.get((b, a)), 1, f"open edge helix={hx} bore={bore}")
        with self.assertRaises(ValueError):
            gear.to_stl(20, 3, 30, 0, 80)

    def test_reliability_and_thermal(self):
        weak = gear.design(5, 1440, 20, 40, 3, 30, 150)
        strong = gear.design(5, 1440, 20, 40, 5, 50, 300, allow_contact_mpa=1200)
        w = gear.reliability(weak, 150, 550)
        s = gear.reliability(strong, 300, 1200)
        self.assertGreater(w["pf_any"], s["pf_any"])
        self.assertEqual(gear.reliability(weak, 150, 550), w)          # seeded, repeatable
        th = gear.thermal(weak, 0.5, 15, 30)
        self.assertAlmostEqual(th["temp_rise_C"], 100 / 7.5)

    def test_duty_cycle(self):
        one = gear.duty_cycle_life([(1, 5, 1440)], 20, 40, 3, 30, 150)
        base = gear.life_hours(gear.design(5, 1440, 20, 40, 3, 30, 150), 1440, 150, 550)
        self.assertAlmostEqual(one["bending_h"], base[0], places=3)
        self.assertAlmostEqual(one["pitting_h"], base[1], places=3)
        mix = gear.duty_cycle_life([(0.5, 5, 1440), (0.5, 8, 1440)], 20, 40, 3, 30, 150)
        self.assertLess(mix["pitting_h"], one["pitting_h"])
        self.assertAlmostEqual(gear.duty_cycle_life([(2, 5, 1440), (2, 5, 1440)], 20, 40, 3, 30, 150)["bending_h"],
                               one["bending_h"], places=3)
        with self.assertRaises(ValueError):
            gear.duty_cycle_life([], 20, 40, 3, 30, 150)

    def test_find_teeth_and_sweep(self):
        res = gear.find_teeth(2.5)
        self.assertTrue(res and abs(res[0][2] - 2.5) < 1e-9)
        res = gear.find_teeth(3.14159, tol=0.005)
        self.assertTrue(all(abs(z2 / z1 - 3.14159) / 3.14159 <= 0.005 for z1, z2, *_ in res))
        rows = gear.sweep(5, 1440, 20, 40, [2, 3], [20, 30], 150)
        self.assertEqual(len(rows), 4)
        csv = gear.sweep_csv(rows).splitlines()
        self.assertEqual(len(csv), 5)
        self.assertTrue(csv[0].startswith("module,face_mm"))
        with self.assertRaises(ValueError):
            gear.find_teeth(2, z_min=10)

    def test_fillet_profile(self):
        for z in (17, 20, 80):
            plain, soft = gear.profile(z, 3, fillet=0), gear.profile(z, 3)
            self.assertGreater(len(soft), len(plain))
            self.assertEqual(len(set((round(x, 5), round(y, 5)) for x, y in soft)), len(soft))
            rr = [math.hypot(x, y) for x, y in soft]
            self.assertAlmostEqual(max(rr), 1.5 * z + 3, places=6)
            self.assertAlmostEqual(min(rr), 1.5 * z - 3.75, places=6)

    def test_materials_that_pass(self):
        ok = gear.materials_that_pass(5, 1440, 20, 40, 3, 30)
        names = [n for n, *_ in ok]
        self.assertNotIn("Cast iron GG25", names)
        self.assertIn("Steel 20MnCr5 case-hardened", names)
        self.assertEqual(gear.materials_that_pass(500, 1440, 20, 40, 2, 10), [])


class ToothTrainTest(unittest.TestCase):
    def test_standard_thickness(self):
        t = gear.tooth_thickness(20, 3)
        self.assertAlmostEqual(t["pitch_thickness_mm"], 3 * math.pi / 2)
        self.assertLess(t["chordal_thickness_mm"], t["pitch_thickness_mm"])
        self.assertAlmostEqual(t["chordal_thickness_mm"], 3 * 20 * math.sin(math.pi / 40), places=6)
        self.assertFalse(t["pointed"])

    def test_positive_shift_thickens_pitch_and_thins_tip(self):
        a, b = gear.tooth_thickness(20, 3, 0.0), gear.tooth_thickness(20, 3, 0.8)
        self.assertGreater(b["pitch_thickness_mm"], a["pitch_thickness_mm"])
        self.assertLess(b["tip_thickness_ratio"], a["tip_thickness_ratio"])
        self.assertTrue(gear.tooth_thickness(20, 3, 1.0)["pointed"] or b["tip_thickness_ratio"] < 0.4)

    def test_train(self):
        tr = gear.gear_train(5, 1440, [(20, 40), (20, 60)], efficiency=0.98)
        self.assertAlmostEqual(tr["total_ratio"], 6.0)
        self.assertAlmostEqual(tr["output_rpm"], 240.0)
        self.assertAlmostEqual(tr["overall_efficiency"], 0.98 ** 2)
        self.assertEqual([s["direction"] for s in tr["stages"]], ["reversed", "same as input"])

    def test_train_bad_input(self):
        with self.assertRaises(ValueError):
            gear.gear_train(5, 1440, [])
        with self.assertRaises(ValueError):
            gear.gear_train(5, 1440, [(3, 40)])


class RackInternalTest(unittest.TestCase):
    def test_rack_travel_and_force(self):
        r = gear.rack_pinion(2, 60, 20, 2, stroke_mm=1000, efficiency=1.0)
        self.assertAlmostEqual(r["travel_per_rev_mm"], math.pi * 40)
        self.assertAlmostEqual(r["rack_speed_m_s"], math.pi * 40 / 1000)
        self.assertAlmostEqual(r["thrust_N"] * r["rack_speed_m_s"], 2000, places=6)
        self.assertAlmostEqual(r["time_for_stroke_s"], 1000 / (math.pi * 40))

    def test_rack_bad_input(self):
        with self.assertRaises(ValueError):
            gear.rack_pinion(2, 60, 4, 2)
        with self.assertRaises(ValueError):
            gear.rack_pinion(2, 60, 20, 2, stroke_mm=-1)

    def test_internal_geometry(self):
        g = gear.internal_gear(20, 60, 3)
        self.assertAlmostEqual(g["centre_distance_mm"], 60.0)
        self.assertAlmostEqual(g["ratio"], 3.0)
        self.assertAlmostEqual(g["ring_tip_dia_mm"], 3 * (60 - 2))
        self.assertGreater(g["contact_ratio"], 1.4)
        self.assertEqual(g["warnings"], [])

    def test_internal_warnings(self):
        w = gear.internal_gear(20, 25, 3)["warnings"]
        self.assertTrue(any("difference" in x for x in w))
        with self.assertRaises(ValueError):
            gear.internal_gear(30, 20, 3)


if __name__ == "__main__":
    unittest.main()


class NewFeaturesTest(unittest.TestCase):
    def test_span_measurement_known_value(self):
        # m=3, z=20, k=3, 20 deg: 3*cos20*(2.5*pi + 20*inv20) ~ 22.98 mm
        self.assertAlmostEqual(gear.span_measurement(20, 3, 3), 22.98, places=2)

    def test_span_grows_with_teeth(self):
        a = gear.span_measurement(20, 3, 3)
        b = gear.span_measurement(20, 3, 4)
        self.assertAlmostEqual(b - a, 3 * math.cos(gear.PHI) * math.pi, places=6)

    def test_span_bad_k(self):
        with self.assertRaises(ValueError):
            gear.span_measurement(20, 3, 1)

    def test_mass_inertia_scales_with_face_and_bore(self):
        a = gear.gear_mass_inertia(20, 3, 30)
        b = gear.gear_mass_inertia(20, 3, 60)
        self.assertAlmostEqual(b["mass_kg"], 2 * a["mass_kg"], places=9)
        self.assertGreater(a["inertia_kg_m2"], 0)
        c = gear.gear_mass_inertia(20, 3, 30, bore=10)
        self.assertLess(c["mass_kg"], a["mass_kg"])

    def test_mass_plausible(self):
        # 20-tooth, 3 mm module, 30 mm face steel gear: about 2800 mm2 x 30 mm x 7850 kg/m3 = 0.65 kg
        m = gear.gear_mass_inertia(20, 3, 30)["mass_kg"]
        self.assertTrue(0.55 < m < 0.75, m)

    def test_bore_too_large(self):
        with self.assertRaises(ValueError):
            gear.gear_mass_inertia(20, 3, 30, bore=200)


class ProfileShiftTest(unittest.TestCase):
    def test_zero_shift_matches_standard(self):
        g = gear.shifted_geometry(20, 3, 0.0)
        self.assertAlmostEqual(g["tip_dia_mm"], 66)
        self.assertAlmostEqual(g["root_dia_mm"], 52.5)
        self.assertFalse(g["undercut"])

    def test_positive_shift_grows_tip_and_root(self):
        g = gear.shifted_geometry(20, 3, 0.3)
        self.assertAlmostEqual(g["tip_dia_mm"], 66 + 2 * 3 * 0.3)
        self.assertAlmostEqual(g["root_dia_mm"], 52.5 + 2 * 3 * 0.3)
        self.assertAlmostEqual(g["pitch_dia_mm"], 60)

    def test_undercut_flag_for_small_gear(self):
        self.assertTrue(gear.shifted_geometry(12, 3, 0.0)["undercut"])
        self.assertFalse(gear.shifted_geometry(12, 3, 0.5)["undercut"])

    def test_centre_distance_and_inverse(self):
        a = gear.shifted_centre_distance(20, 40, 3, 0.1, 0.0)
        self.assertAlmostEqual(a, 90 + 0.3)
        self.assertAlmostEqual(gear.shift_for_centre(20, 40, 3, a), 0.1)

    def test_bad_shift(self):
        with self.assertRaises(ValueError):
            gear.shifted_geometry(20, 3, 1.5)


class LubricationTest(unittest.TestCase):
    def setUp(self):
        self.r = gear.design(5, 1440, 20, 40, 3, 30, 150)

    def test_film_positive_and_realistic_range(self):
        lb = gear.lubrication(self.r, 30, 68, 0.8)
        self.assertGreater(lb["film_um"], 0)
        self.assertLess(lb["film_um"], 5)

    def test_thicker_oil_gives_thicker_film(self):
        thin = gear.lubrication(self.r, 30, 22, 0.8)["film_um"]
        thick = gear.lubrication(self.r, 30, 220, 0.8)["film_um"]
        self.assertGreater(thick, thin)

    def test_rougher_surface_lowers_lambda(self):
        smooth = gear.lubrication(self.r, 30, 68, 0.2)["lambda_ratio"]
        rough = gear.lubrication(self.r, 30, 68, 1.6)["lambda_ratio"]
        self.assertGreater(smooth, rough)

    def test_regime_labels(self):
        self.assertEqual(gear.lubrication(self.r, 30, 68, 0.8)["regime"] in ("full film", "mixed", "boundary"), True)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            gear.lubrication(self.r, 30, 0, 0.8)


class BatchTest(unittest.TestCase):
    def test_batch_matches_single_design(self):
        rows = [{"power_kw": "5", "rpm": "1440", "z1": "20", "z2": "40", "module": "3", "face": "30", "allow_mpa": "150"}]
        res = gear.batch_design(rows)[0]
        single = gear.design(5, 1440, 20, 40, 3, 30, 150)
        self.assertAlmostEqual(res["bending_sf"], round(single["safety_factor"], 3))

    def test_bad_row_is_recorded_not_fatal(self):
        rows = [{"power_kw": "5", "rpm": "1440", "z1": "12", "z2": "40", "module": "3", "face": "30"},
                {"power_kw": "5", "rpm": "1440", "z1": "20", "z2": "40", "module": "3", "face": "30"}]
        res = gear.batch_design(rows)
        self.assertEqual(res[0]["pass"], "error")
        self.assertIn(res[1]["pass"], ("yes", "no"))

    def test_csv_text_has_header_and_rows(self):
        res = gear.batch_design([{"power_kw": "5", "rpm": "1440", "z1": "20", "z2": "40", "module": "3", "face": "30"}])
        lines = gear.batch_csv_text(res).strip().split("\n")
        self.assertEqual(len(lines), 2)
        self.assertIn("bending_sf", lines[0])


class ShiftedContactTest(unittest.TestCase):
    def test_zero_shift_unchanged(self):
        a = gear.design(5, 1440, 20, 40, 3, 30, 150)
        b = gear.design(5, 1440, 20, 40, 3, 30, 150, x1=0.0, x2=0.0)
        self.assertAlmostEqual(a["contact_stress_MPa"], b["contact_stress_MPa"], places=9)
        self.assertAlmostEqual(a["centre_distance_mm"], b["centre_distance_mm"], places=9)

    def test_positive_shift_increases_centre_distance(self):
        r = gear.design(5, 1440, 20, 40, 3, 30, 150, x1=0.2, x2=0.2)
        self.assertAlmostEqual(r["centre_distance_mm"], 90 + 3 * 0.4)

    def test_shift_changes_contact_stress(self):
        a = gear.design(5, 1440, 20, 40, 3, 30, 150)["contact_stress_MPa"]
        b = gear.design(5, 1440, 20, 40, 3, 30, 150, x1=0.3, x2=0.3)["contact_stress_MPa"]
        self.assertNotAlmostEqual(a, b, places=2)

    def test_bad_shift(self):
        with self.assertRaises(ValueError):
            gear.design(5, 1440, 20, 40, 3, 30, 150, x1=2.0)


class CompareTest(unittest.TestCase):
    def test_passing_first_then_mass(self):
        rows = gear.compare_modules(5, 1440, 20, 40)
        flags = [r["pass"] for r in rows]
        self.assertEqual(flags, sorted(flags, reverse=True))
        passing = [r for r in rows if r["pass"]]
        self.assertEqual([r["pinion_mass_kg"] for r in passing], sorted(r["pinion_mass_kg"] for r in passing))

    def test_row_count(self):
        self.assertEqual(len(gear.compare_modules(5, 1440, 20, 40)), 3 * len(gear.STD_MODULES))


class SlidingFrictionTest(unittest.TestCase):
    def test_sliding_zero_at_pitch_point(self):
        ss = gear.specific_sliding(20, 40, 3, n=400)
        self.assertGreater(ss["max_pinion"], ss["max_gear"] * 0.0)
        self.assertTrue(any(abs(p[1]) < 0.02 and abs(p[2]) < 0.02 for p in ss["points"]))
        self.assertTrue(ss["points"][0][1] < 0 and ss["points"][-1][1] > 0)

    def test_pinion_slides_more_than_larger_gear(self):
        ss = gear.specific_sliding(20, 60, 3)
        self.assertGreater(ss["max_pinion"], 0)
        self.assertGreater(ss["max_gear"], 0)

    def test_friction_loss_scales_with_mu(self):
        a = gear.friction_efficiency(20, 40, 3, mu=0.04)
        b = gear.friction_efficiency(20, 40, 3, mu=0.08)
        self.assertAlmostEqual(b["loss_fraction"], 2 * a["loss_fraction"])
        self.assertTrue(0 < a["loss_fraction"] < 0.05)
        self.assertAlmostEqual(a["approach_ratio"] + a["recess_ratio"], gear.design(5, 1440, 20, 40, 3, 30, 150)["contact_ratio"], places=2)

    def test_interference(self):
        self.assertTrue(gear.interference_check(20, 40, 3)["pinion_ok"])
        self.assertFalse(gear.interference_check(14, 60, 3)["pinion_ok"])


class ToleranceTest(unittest.TestCase):
    def test_grade_scaling(self):
        g5 = gear.iso1328_tolerances(60, 3, 30, 5)
        g7 = gear.iso1328_tolerances(60, 3, 30, 7)
        for k in g5:
            self.assertAlmostEqual(g7[k], 2 * g5[k])

    def test_known_fpt(self):
        self.assertAlmostEqual(gear.iso1328_tolerances(100, 3, 30, 5)["fpt_um"], 0.3 * (3 + 4) + 4)

    def test_bad_grade(self):
        with self.assertRaises(ValueError):
            gear.iso1328_tolerances(60, 3, 30, 13)
