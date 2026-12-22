import unittest

import autodesign


class TestAutoDesign(unittest.TestCase):
    def test_lightest_first_and_passing(self):
        rows = autodesign.lightest(5, 1440, 2)
        self.assertTrue(rows)
        masses = [d["mass_kg"] for d in rows]
        self.assertEqual(masses, sorted(masses))
        self.assertTrue(all(d["bending_sf"] >= 1.5 and d["pitting_sf"] >= 1 for d in rows))

    def test_impossible_and_bad_input(self):
        self.assertEqual(autodesign.lightest(1e6, 1440, 2), [])
        with self.assertRaises(ValueError):
            autodesign.lightest(5, 1440, 0.5)


if __name__ == "__main__":
    unittest.main()
