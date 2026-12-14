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


if __name__ == "__main__":
    unittest.main()
