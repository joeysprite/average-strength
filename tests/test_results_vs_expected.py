"""Check the site's scoring on small games worked out by hand.

    python -m unittest discover tests
"""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from results_vs_expected import MIN_GAMES, build, fit_slope, goal_spread, luck_bands, points, points_spread, score


def game(number, goals, xg, seconds=3600):
    return {"id": number, "date": date(2026, 10, number), "goals": goals, "seconds": seconds, "all": xg, "5v5": xg,
            "manned": {view: [goals[1], xg[1], goal_spread(xg[1], 20)] for view in ("all", "5v5")}}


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
        self.assertAlmostEqual(table["AAA"]["share"], 0.1)
        self.assertAlmostEqual(table["AAA"]["pct"], 0.75)
        self.assertAlmostEqual(table["AAA"]["official"], 1.0)
        self.assertAlmostEqual(table["AAA"]["gap"], 0.65)
        self.assertEqual((table["AAA"]["record"], table["BBB"]["record"]), ("2-0-0", "0-1-1"))
        self.assertAlmostEqual(sum(t["gap"] for t in table.values()), 0)
        for row in table.values():
            self.assertAlmostEqual(row["saved"], row["faced"] - row["allowed"])

    def season(self, count):
        """Three teams with different chances and results, and a cold last 10 games for AAA."""
        start, teams = date(2026, 10, 1), {}
        for team, xg, wins in (("AAA", (3, 2), 0.7), ("BBB", (2.5, 2.5), 0.4), ("CCC", (2, 3), 0.3)):
            teams[team] = []
            for n in range(count):
                won = (n % 10) < wins * 10 and not (team == "AAA" and n >= count - 10)
                teams[team].append(game(1, (3, 1) if won else (1, 3), xg) | {"id": n, "date": start + timedelta(days=n)})
        return teams

    def test_line(self):
        _, views, lines, _ = build(self.season(40), {})
        for view, windows in views.items():
            self.assertTrue(lines[view]["fitted"])
            for table in windows.values():
                self.assertAlmostEqual(sum(row["gap"] for row in table.values()), 0)
                for row in table.values():
                    self.assertAlmostEqual(row["pct"] - row["expected"], row["gap"])
                a, c = table["AAA"], table["CCC"]  # every window uses the season's slope
                self.assertAlmostEqual((a["expected"] - c["expected"]) / (a["share"] - c["share"]), lines[view]["slope"], places=4)

    def test_luck(self):
        self.assertAlmostEqual(goal_spread(3, 30), 30 * 0.1 * 0.9)  # 30 shots at 10%
        self.assertEqual(goal_spread(0, 0), 0)
        self.assertAlmostEqual(points_spread(0, 0), 2 / 9)  # always tied: 2 points a third of the time, otherwise 1
        self.assertLess(points_spread(6, 1), points_spread(3, 3))  # lopsided games leave less to luck
        teams = self.season(40)
        full, ten = luck_bands(teams, "all"), luck_bands(teams, "all", 10)
        self.assertAlmostEqual(ten["gap"], 2 * full["gap"], places=4)  # a quarter of the games, twice the band
        self.assertAlmostEqual(ten["saved"], 2 * full["saved"], places=4)

    def test_slope(self):
        self.assertEqual(fit_slope(score(self.season(MIN_GAMES - 1), "all", {})), 1)
        self.assertNotAlmostEqual(fit_slope(score(self.season(MIN_GAMES), "all", {})), 1, places=2)
        made_up = {t: {"gp": 40, "share": x, "pct": 0.1 + 0.8 * x} for t, x in zip("ABC", (0.4, 0.5, 0.7))}
        self.assertAlmostEqual(fit_slope(made_up), 0.8)


if __name__ == "__main__":
    unittest.main()
