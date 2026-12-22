import math
import unittest

import datasheet
import gear


class TestDatasheet(unittest.TestCase):
    def test_contents(self):
        s = datasheet.build()
        self.assertIn("| Pitch dia (mm) | 60.000 | 120.000 |", s)
        self.assertIn("Span W_k", s)

    def test_helical_span_is_normal_plane(self):
        b = math.radians(20)
        at = math.atan(math.tan(gear.PHI) / math.cos(b))
        want = 3 * math.cos(gear.PHI) * (2.5 * math.pi + 20 * (math.tan(at) - at))
        self.assertAlmostEqual(gear.span_measurement(20, 3, 3, 20), want)


if __name__ == "__main__":
    unittest.main()
