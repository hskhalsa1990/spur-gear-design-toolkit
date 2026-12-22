import unittest

import view3d

BASE = dict(power_kw=5, rpm=1440, z1=20, z2=40, module=3, face=30, allow_mpa=150)


class View3DTest(unittest.TestCase):
    def test_mesh_is_closed(self):
        g = view3d.gear_mesh([(1, 0), (0, 1), (-1, 0), (0, -1)], 0, 2, "red", "g")
        edges = {}
        for tri in zip(g["i"], g["j"], g["k"]):
            for a, b in zip(tri, tri[1:] + tri[:1]):
                edges[frozenset((a, b))] = edges.get(frozenset((a, b)), 0) + 1
        self.assertEqual(set(edges.values()), {2})

    def test_page(self):
        html = view3d.page(BASE)
        self.assertNotIn("__DATA__", html)
        self.assertIn("Pitting SF", html)

    def test_helix_twists_top_face(self):
        g = view3d.gear_mesh([(1, 0), (0, 1), (-1, 0)], 0, 2, "red", "g", twist=0.5, layers=4)
        self.assertNotAlmostEqual(g["x"][0], g["x"][12])
        self.assertIn("Speed", view3d.page({**BASE, "helix_deg": 20}))

    def test_force_view(self):
        spur = view3d.force_view(BASE, {"data": []})
        helical = view3d.force_view({**BASE, "helix_deg": 20}, {"data": []})
        self.assertEqual((len(spur["data"]), len(helical["data"])), (4, 6))

    def test_power_map_rises_with_face(self):
        z = view3d.power_map(BASE)["data"][0]["z"]
        self.assertGreater(z[-1][0], z[0][0])

    def test_design_space_has_pass_and_fail(self):
        good, bad = view3d.design_space(BASE)["data"]
        self.assertTrue(good["x"] and bad["x"])

    def test_new_views_animate(self):
        for f in (view3d.planetary, view3d.rack_pinion_view, view3d.two_stage_view,
                  view3d.internal_view, view3d.bevel_view, view3d.worm_view,
                  view3d.gearbox_view, view3d.bearing_view, view3d.herringbone_view,
                  view3d.cycloidal_view, view3d.belt_view,
                  view3d.slider_crank_view, view3d.geneva_view,
                  view3d.universal_joint_view, view3d.scotch_yoke_view,
                  view3d.cam_follower_view,
                  view3d.lead_screw_view, view3d.oldham_view,
                  view3d.four_bar_view,
                  view3d.quick_return_view,
                  view3d.radial_engine_view):
            v = f(BASE)
            self.assertTrue(v["anim"] and v["data"])
            for g in (t for t in v["data"] if t["type"] == "mesh3d"):
                self.assertLess(max(g["i"] + g["j"] + g["k"]), len(g["x"]))

    def test_piston_stroke(self):
        frames = view3d.slider_crank_view(BASE)["data"][2]["meta"]["frames"]
        self.assertAlmostEqual(max(f[1] for f in frames) - min(f[1] for f in frames), 12 * BASE["module"])

    def test_universal_joint_quarter_turns_match(self):
        angles = view3d.universal_joint_view(BASE)["data"][1]["meta"]["angles"]
        self.assertAlmostEqual(angles[90], 1.5707963, places=5)


if __name__ == "__main__":
    unittest.main()
