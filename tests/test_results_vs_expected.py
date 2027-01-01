"""Check the site's scoring on small games worked out by hand.

    python -m unittest discover tests
"""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from results_vs_expected import points, score, split


def game(number, goals, xg, seconds=3600):
    return {"id": number, "date": date(2026, 10, number), "goals": goals, "seconds": seconds, "all": xg, "5v5": xg,
            "manned": {view: [*goals, *xg] for view in ("all", "5v5")}}


class Scoring(unittest.TestCase):
    winners = {"3": "AAA"}

    def test_points(self):
        for g, team, want in [
            (game(1, (3, 1), (2, 2)), "AAA", (2, 2)), (game(1, (1, 3), (2, 2)), "AAA", (0, 0)),
            (game(2, (2, 3), (2, 2), 3700), "AAA", (1, 1)),  # overtime loss
            (game(3, (2, 2), (2, 2), 3900), "AAA", (1, 2)), (game(3, (2, 2), (2, 2), 3900), "BBB", (1, 1)),  # shootout
        ]:
            self.assertEqual(points(g, team, self.winners), want)

    def test_gap(self):
        teams = {"AAA": [game(1, (3, 1), (1, 3)), game(3, (2, 2), (1, 3), 3900)],
                 "BBB": [game(1, (1, 3), (3, 1)), game(3, (2, 2), (3, 1), 3900)]}
        table = score(teams, "all", self.winners)
        self.assertAlmostEqual(table["AAA"]["expected"], 0.1)
        self.assertAlmostEqual(table["AAA"]["pct"], 0.75)
        self.assertAlmostEqual(table["AAA"]["official"], 1.0)
        self.assertAlmostEqual(table["AAA"]["gap"], 0.65)
        self.assertEqual((table["AAA"]["record"], table["BBB"]["record"]), ("2-0-0", "0-1-1"))
        self.assertAlmostEqual(sum(t["gap"] for t in table.values()), 0)
        for row in table.values():
            self.assertAlmostEqual(row["goalie"] + row["finish"] + row["rest"], row["gap"])

    def test_split(self):
        goalie, finish = split(100, 100, 0, 20)  # only the goalie beat expectations
        self.assertAlmostEqual(goalie, 100 ** 2 / (100 ** 2 + 80 ** 2) - 0.5)
        self.assertAlmostEqual(finish, 0)
        self.assertEqual(split(100, 100, 0, 0), (0, 0))


if __name__ == "__main__":
    unittest.main()
