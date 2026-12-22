import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import smp_read


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        smp_read.main(argv)
    return out.getvalue()


class ScalingTest(unittest.TestCase):
    """The legs are replaced by their estimates: (Elo of arm B, standard error)."""

    def verdict(self, subject):
        legs = {"st": subject, "so": (90.0, 5.0), "rt": (135.0, 4.5), "ro": (90.0, 5.0)}
        kept, smp_read.leg = smp_read.leg, legs.__getitem__
        try:
            return run(["scaling", "--engine", "s", "st", "so", "--engine", "r1", "rt", "ro", "--engine", "r2", "rt", "ro"])
        finally:
            smp_read.leg = kept

    def test_both_verdicts_and_the_figures(self):
        out = self.verdict((90.0, 4.5))  # D 1.00 against 1.50 twice
        self.assertIn("s: G4 +90.0 ± 8.8, G2 +90.0 ± 9.8, D 1.00 [0.85, 1.15], X 2.00", out)
        self.assertIn("s - the references' mean: -0.50 ± 0.20: DEFICIENT", out)
        self.assertIn(": NOT DEFICIENT", self.verdict((126.0, 4.5)))  # a gap of 0.1 is not resolved
        self.assertIn(": NOT DEFICIENT", self.verdict((160.0, 4.5)))  # better than both

    def test_an_unresolved_time_leg_prices_nothing(self):
        with self.assertRaises(SystemExit):
            smp_read.doublings((100.0, 5.0), (8.0, 5.0))

    def test_the_control_fails_on_the_score_or_on_the_speedup(self):
        def passes(elo, r):
            with mock.patch.object(smp_read, "leg", {"new": (elo, 10.0), "ref": (134.0, 4.4)}.__getitem__), \
                    mock.patch.object(smp_read, "speedup", {"new": r, "ref": 4.43}.__getitem__), \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                code = smp_read.main(["control", "new", "ref"])
            self.assertIn("PASSED" if code == 0 else "FAILED", out.getvalue())
            return code == 0
        self.assertTrue(passes(120.0, 4.35))   # 14 below, inside ±21.4
        self.assertFalse(passes(110.0, 4.43))  # 24 below
        self.assertFalse(passes(158.0, 4.43))  # 24 above
        self.assertFalse(passes(134.0, 3.47))  # the packed slot's speedup


def report(*ratios, **changes):
    """The runner's report of a match whose arm A searches 1,000 nodes a second."""
    side = lambda name, nps: {"engine": name, "non_mate_depth": 12.0, "engine_time_nps": nps}  # noqa: E731
    fifths = [{"fifth": i, "games": 2, "engines": [side("a", 1000.0), side("b", 1000.0 * r)]}
              for i, r in enumerate(ratios, 1)]
    return {"paired_statistics": {"logistic_elo": {"elo": -134.1, "lower": -142.9, "upper": -125.3}},
            "excluded_games": 0, "unpaired_games": 0,
            "telemetry": {"sides": {"engines": ["a", "b"], "engine_time_nps_b_over_a": sum(ratios) / len(ratios),
                                    "fifths": fifths}}, **changes}


class RunnerFiguresTest(unittest.TestCase):
    def code(self, stated):
        with mock.patch.object(smp_read, "pinned_cli"), mock.patch.object(smp_read, "run_stats", return_value=stated), \
                contextlib.redirect_stdout(io.StringIO()):
            return smp_read.main(["speed", "run"])

    def test_the_gain_is_arm_bs(self):
        with mock.patch.object(smp_read, "pinned_cli"), mock.patch.object(smp_read, "run_stats", return_value=report(4.0)):
            elo, error = smp_read.leg("run")
        self.assertAlmostEqual(elo, 134.1)
        self.assertAlmostEqual(1.96 * error, 8.8)

    def test_one_packed_fifth_voids_the_leg(self):
        self.assertEqual(self.code(report(4.1, 4.0, 4.0, 4.1, 3.9)), 0)
        self.assertEqual(self.code(report(4.4, 4.4, 4.4, 4.4, 2.6)), smp_read.VOID)

    def test_an_unfinished_match_is_refused(self):
        for broken in ({"unpaired_games": 1}, {"excluded_games": 2}, {"paired_statistics": None}):
            with self.assertRaises(SystemExit):
                self.code(report(4.0, **broken))


class TreeAndResultTest(unittest.TestCase):
    def test_the_tree_is_read_position_by_position(self):
        def counters(nodes, hits, wrong):
            return {"interior_nodes": nodes, "qs_nodes": 0, "tt_probes": 100, "tt_hits": hits,
                    "root_tt_probe_first": 10, "root_tt_mismatch_first": wrong}
        def write(path, records, depth=16):
            path.write_text(json.dumps({"depth": depth, "hash_mb": 256, "suite": "s", "positions": 2,
                                        "counter_records": [{"counters": c} for c in records]}), encoding="utf-8")
            return str(path)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            base = write(tmp / "b.json", [counters(100, 40, 0), counters(1000, 40, 0)])
            cand = write(tmp / "c.json", [counters(200, 45, 1), counters(500, 47, 3)])
            out = run(["tree", base, cand])
            other = write(tmp / "d.json", [counters(200, 45, 1), counters(500, 47, 3)], depth=17)
            with self.assertRaises(SystemExit):
                run(["tree", base, other])
        self.assertIn("nodes over the base's: 1.000", out)  # x2 and x0.5
        self.assertIn("+6.0 points", out)
        self.assertIn("candidate: an iteration's first window 20.0% of 20", out)

    def test_who_the_pool_answers_from(self):
        def row(move, main, label, searched, *helpers):
            return {"move": move, "main_move": main, "main_depth": label, "main_searched": searched,
                    "thread_depths": [label, *helpers], "hashfull": 100, "tt_hits": 1, "tt_probes": 2}
        rows = [row("e2e4", "e2e4", 12, 12, 11, 12),   # level: the main thread's
                row("d2d4", "e2e4", 12, 12, 13, 11),   # a deeper helper's move
                row("e2e4", "e2e4", 12, 10, 11, 10),   # passed over for the label
                row("e2e4", "e2e4", 12, 10, 10, 9)]    # held, and still the deepest
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "rows.jsonl"
            path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            out = run(["result", str(path)])
        self.assertIn("another move than the main thread's played: 25.0%", out)
        self.assertIn("than the main thread's label: 25.0%", out)
        self.assertIn("for the main thread's label alone: 25.0%", out)
        self.assertIn("hit rate 50.0%", out)


if __name__ == "__main__":
    unittest.main()
