import unittest
from bom_generator import gear_pair_bom, bom_to_csv, bom_to_markdown


class BomGeneratorTests(unittest.TestCase):
    def test_basic(self):
        b = gear_pair_bom(20, 40, 3, 30)
        self.assertGreaterEqual(b["line_count"], 2)

    def test_housing(self):
        b = gear_pair_bom(20, 40, 3, 30, include_housing=True)
        items = [ln["item"] for ln in b["lines"]]
        self.assertIn("HOUSING", items)

    def test_csv(self):
        b = gear_pair_bom(20, 40, 3, 30)
        csv = bom_to_csv(b)
        self.assertIn("PINION", csv)

    def test_md(self):
        b = gear_pair_bom(20, 40, 3, 30)
        md = bom_to_markdown(b)
        self.assertIn("# BOM", md)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            gear_pair_bom(5, 40, 3, 30)


if __name__ == "__main__":
    unittest.main()
