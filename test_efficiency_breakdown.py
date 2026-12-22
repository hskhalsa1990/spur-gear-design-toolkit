import unittest
from efficiency_breakdown import (
    mesh_loss_kw,
    bearing_loss_kw,
    seal_loss_kw,
    churning_loss_kw,
    efficiency_breakdown,
)


class EfficiencyBreakdownTests(unittest.TestCase):
    def test_mesh(self):
        self.assertAlmostEqual(mesh_loss_kw(10, 0.98), 0.2, places=4)

    def test_bearing(self):
        self.assertGreater(bearing_loss_kw(1500, 2000), 0)

    def test_seal(self):
        self.assertGreater(seal_loss_kw(1500, 2), 0)

    def test_churning(self):
        self.assertGreaterEqual(churning_loss_kw(5, 30), 0)

    def test_breakdown(self):
        r = efficiency_breakdown(10, 1500, 0.98, 1500, 4.0, 30)
        self.assertIn("overall_efficiency", r)
        self.assertLess(r["overall_efficiency"], 1.0)
        self.assertGreater(r["total_loss_kw"], 0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            mesh_loss_kw(-1, 0.98)


if __name__ == "__main__":
    unittest.main()
