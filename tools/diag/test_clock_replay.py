#!/usr/bin/env python3
"""clock_replay.py on rows written out by hand."""

import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock_replay  # noqa: E402


def rows(spent, clock=3000, falling=None):
    out = {}
    for k, ms in enumerate(spent):
        row = {"game": 1, "ply": 2 * k, "clock": clock, "elapsed": ms}
        if falling:
            row["factors"] = {"falling": falling[k], "reduction": 1.0, "instability": 2.0, "effort": 0.5}
        out[(1, 2 * k)] = row
    return out


class Compare(unittest.TestCase):
    def test_ratios_by_the_engines_own_move(self):
        # Twenty-one moves at 10 ms; the other spends 5 ms on the first ten, 20 after.
        report = clock_replay.compare(rows([10] * 21), rows([5] * 10 + [20] * 11))["spent"]
        self.assertEqual(report["own moves 1-10"]["ratio"], 0.5)
        self.assertEqual(report["own moves 11-20"]["ratio"], 2.0)
        self.assertEqual(report["own moves 21-40"]["searches"], 1)
        self.assertEqual(report[clock_replay.OPENING]["ratio"], 250 / 200)
        self.assertAlmostEqual(report["all"]["ratio"], 270 / 210)

    def test_the_factors_shares(self):
        report = clock_replay.compare(rows([1] * 4), rows([1] * 4, falling=[0.576, 0.576, 1.0, 1.728]))["factors"]
        self.assertEqual((report["score_at_floor"], report["score_at_ceiling"]), (0.5, 0.25))
        self.assertAlmostEqual(report["mean_product"], (0.576 * 2 + 1.0 + 1.728) / 4)
        self.assertNotIn("factors", clock_replay.compare(rows([1]), rows([1])))

    def test_other_searches_or_clocks_are_refused(self):
        with self.assertRaisesRegex(ValueError, "different searches"):
            clock_replay.compare(rows([1, 1]), rows([1]))
        with self.assertRaisesRegex(ValueError, "different clocks"):
            clock_replay.compare(rows([1]), rows([1], clock=2000))

    def test_a_doubled_or_empty_file_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "rows.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no rows"):
                clock_replay.load(path)
            path.write_text((json.dumps(rows([1])[(1, 0)]) + "\n") * 2, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "twice"):
                clock_replay.load(path)


def games(spent, n=30, depth=12, clock=3000, scale=None):
    """n games of the same moves; `scale(game)` multiplies a game's time."""
    out = {}
    for g in range(n):
        factor = scale(g) if scale else 1.0
        for k, ms in enumerate(spent):
            out[(g, 2 * k)] = {"game": g, "ply": 2 * k, "clock": clock, "elapsed": ms * factor,
                               "depth": depth}
    return out


class FitReads(unittest.TestCase):
    def setUp(self):
        self.base = games([10] * 30)

    def test_ratio_interval(self):
        ratio, lo, hi = clock_replay.ratio_interval(self.base, games([10] * 30, scale=lambda g: 1.2))
        self.assertAlmostEqual(ratio, 1.2)
        self.assertAlmostEqual(lo, 1.2)
        self.assertAlmostEqual(hi, 1.2)
        # Games that differ give an interval around the ratio.
        ratio, lo, hi = clock_replay.ratio_interval(self.base, games([10] * 30, scale=lambda g: 0.8 + 0.4 * (g % 2)))
        self.assertAlmostEqual(ratio, 1.0)
        self.assertTrue(lo < 1.0 < hi)
        # Only own moves 1-20 in the opening band.
        late = games([10] * 20 + [30] * 10)
        self.assertAlmostEqual(clock_replay.ratio_interval(self.base, late, clock_replay.OPENING)[0], 1.0)
        self.assertAlmostEqual(clock_replay.ratio_interval(self.base, late)[0], 500 / 300)

    def test_depth_difference(self):
        mean, lo, hi = clock_replay.depth_difference(self.base, games([10] * 30, depth=13))
        self.assertEqual((mean, lo, hi), (1.0, 1.0, 1.0))
        other = games([10] * 30)
        other[(0, 0)]["depth"] = None
        self.assertEqual(clock_replay.depth_difference(self.base, other)[0], 0.0)

    def test_level_interpolates_and_rounds(self):
        runs = [(100, games([9] * 30)), (115, games([10.5] * 30)), (130, games([12] * 30))]
        report = clock_replay.level(self.base, runs)
        self.assertAlmostEqual(report["raw"], 110.0)
        self.assertEqual(report["L"], 110)
        self.assertFalse(report["extrapolated"] or report["stop"])
        self.assertTrue(report["monotone"])
        runs = [(100, games([9.6] * 30)), (115, games([11] * 30))]
        self.assertEqual(clock_replay.level(self.base, runs)["L"], 105)  # 104.29 rounds to 105
        # Only own moves 1-20 set the level: later moves at three times leave L alone.
        runs = [(100, games([9] * 20 + [30] * 10)), (130, games([12] * 20 + [30] * 10))]
        self.assertEqual(clock_replay.level(self.base, runs)["L"], 110)

    def test_level_extrapolates_and_stops(self):
        high = [(100, games([12] * 30)), (115, games([13] * 30)), (130, games([14] * 30))]
        report = clock_replay.level(self.base, high)
        self.assertTrue(report["extrapolated"])
        self.assertEqual(report["L"], 70)
        self.assertTrue(report["stop"])
        edge = [(100, games([9] * 30)), (150, games([10] * 30))]
        self.assertFalse(clock_replay.level(self.base, edge)["stop"])
        self.assertEqual(clock_replay.level(self.base, edge)["L"], 150)

    def test_acts_and_its_checks(self):
        same = games([10] * 30)
        slower = games([10] * 30, scale=lambda g: 1.1)
        deeper = games([10] * 30, depth=13)
        half = games([10] * 30, scale=lambda g: 0.5)
        report = clock_replay.acts(self.base, same, half,
                                   [("A-", same), ("A+", slower), ("B-", same), ("B+", same), ("C+", deeper)])
        self.assertEqual(report["coordinates"], {"A": True, "B": False, "C": True})
        self.assertEqual(report["checks"], {"floor_under_0.75": True, "second_seed_quiet": True})
        report = clock_replay.acts(self.base, slower, games([10] * 30, scale=lambda g: 0.8), [("A-", same)])
        self.assertEqual(report["checks"], {"floor_under_0.75": False, "second_seed_quiet": False})


if __name__ == "__main__":
    unittest.main()
