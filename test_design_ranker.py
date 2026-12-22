import unittest
from design_ranker import score_candidate, rank_designs, rank_from_metrics


class DesignRankerTests(unittest.TestCase):
    def test_score_range(self):
        s = score_candidate(2.0, 1.5, 3.0, 85, 2.0)
        self.assertGreaterEqual(s["score"], 0)
        self.assertLessEqual(s["score"], 100)

    def test_better_sf_higher(self):
        a = score_candidate(1.2, 1.0, 3.0)
        b = score_candidate(2.5, 2.0, 3.0)
        self.assertGreater(b["score"], a["score"])

    def test_rank(self):
        rows = [
            {"bending_sf": 1.2, "contact_sf": 1.0, "mass_kg": 4.0},
            {"bending_sf": 2.0, "contact_sf": 1.8, "mass_kg": 3.0},
        ]
        ranked = rank_from_metrics(rows)
        self.assertGreaterEqual(ranked[0]["score"], ranked[1]["score"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            rank_designs([])
        with self.assertRaises(ValueError):
            score_candidate(1, 1, -1)


if __name__ == "__main__":
    unittest.main()
