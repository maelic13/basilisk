import contextlib
import hashlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import smp_read

T0 = 1_800_000_000_000_000  # unix microseconds


def game_text(number, fen_side, comments):
    moves = []
    sans = ["e4", "e5", "Nf3", "Nc6", "Bb5", "a6"]
    for i, comment in enumerate(comments):
        prefix = f"{i // 2 + 1}. " if (i % 2 == 0) == (fen_side == "w") else ""
        moves.append(f"{prefix}{sans[i]} {{{comment}}}")
    fen = f"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR {fen_side} KQkq - 0 1"
    return "\n".join([f'[White "x"]', f'[Black "y"]', f'[FEN "{fen}"]', f'[GameNumber "{number}"]', "",
                      " ".join(moves) + " 1/2-1/2", "", ""])


def write_run(root, games):
    """games: (white arm, fen side, comments); game i ends at T0 + i seconds."""
    root = pathlib.Path(root)
    raw, lines = b"", []
    for i, (white, side, comments) in enumerate(games):
        text = game_text(i + 1, side, comments).encode("utf-8")
        lines.append(json.dumps({"game": {"number": i + 1, "white": white,
                                          "slot": {"index": 0, "started_unix_us": T0 + i * 1_000_000,
                                                   "ended_unix_us": T0 + (i + 1) * 1_000_000}},
                                 "pgn": {"offset": len(raw), "length": len(text),
                                         "sha256": hashlib.sha256(text).hexdigest()}}))
        raw += text
    (root / "games.pgn").write_bytes(raw)
    (root / "games.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")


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
        kept = smp_read.leg, smp_read.load_games, smp_read.side_stats
        def passes(elo, r):
            smp_read.leg = {"new": (elo, 10.0), "ref": (134.0, 4.4)}.__getitem__
            smp_read.load_games, smp_read.side_stats = str, {"new": {"r": r}, "ref": {"r": 4.43}}.__getitem__
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = smp_read.main(["control", "new", "ref"])
            self.assertIn("PASSED" if code == 0 else "FAILED", out.getvalue())
            return code == 0
        try:
            self.assertTrue(passes(120.0, 4.35))   # 14 below, inside ±21.4
            self.assertFalse(passes(110.0, 4.43))  # 24 below
            self.assertFalse(passes(158.0, 4.43))  # 24 above
            self.assertFalse(passes(134.0, 3.47))  # the packed slot's speedup
        finally:
            smp_read.leg, smp_read.load_games, smp_read.side_stats = kept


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


class SidesTest(unittest.TestCase):
    def test_nps_ratio_and_non_mate_depth(self):
        # Arm a: 1M nodes in 1 s per move at depth 10; arm b: 4M in 1 s at
        # depth 12, and one mate-score move at depth 40 that the non-mate
        # column must leave out. h is subtracted from t.
        a = "s=10 d=10 t=1001ms h=1ms n=1000000"
        b = "s=-10 d=12 t=1002ms h=2ms n=4000000"
        mate = "s=#3 d=40 t=1001ms h=1ms n=4000000"
        games = [("a", "w", [a, b, a, b]), ("b", "w", [b, a, mate, a]), ("a", "b", [b, a, b, a])]
        with tempfile.TemporaryDirectory() as tmp:
            write_run(tmp, games)
            report_path = pathlib.Path(tmp) / "r.json"
            run(["sides", tmp, "--fifths", "3", "--json", str(report_path)])
            report = json.loads(report_path.read_text(encoding="utf-8"))
        whole = report["whole"]
        self.assertEqual(whole["a"]["moves"], 6)
        self.assertEqual(whole["b"]["moves"], 6)
        self.assertEqual(whole["b"]["mate_score_moves"], 1)
        self.assertAlmostEqual(whole["a"]["nps"], 1e6)
        self.assertAlmostEqual(whole["b"]["nps"], 4e6)
        self.assertAlmostEqual(whole["r"], 4.0)
        self.assertAlmostEqual(whole["b"]["depth_non_mate"], 12.0)
        self.assertAlmostEqual(whole["b"]["depth_all"], (5 * 12 + 40) / 6)
        self.assertEqual(len(report["fifths"]), 3)

    def test_colosseum_060_clock_field(self):
        # 0.6.0 appends the mover's clock (c=); the figures are unchanged.
        a = "s=10 d=10 t=1001ms h=1ms n=1000000 c=2500ms"
        b = "s=-10 d=12 t=1002ms h=2ms n=4000000 c=2400ms"
        with tempfile.TemporaryDirectory() as tmp:
            write_run(tmp, [("a", "w", [a, b, a, b])])
            report_path = pathlib.Path(tmp) / "r.json"
            run(["sides", tmp, "--fifths", "1", "--json", str(report_path)])
            report = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(report["whole"]["a"]["moves"], 2)
        self.assertAlmostEqual(report["whole"]["r"], 4.0)

    def test_unread_comments_are_refused(self):
        # A comment form the reader does not know matches no move: refuse, never report None.
        odd = "score=10 depth=10"
        with tempfile.TemporaryDirectory() as tmp:
            write_run(tmp, [("a", "w", [odd, odd, odd, odd])])
            with self.assertRaises(SystemExit) as caught:
                run(["sides", tmp])
        self.assertIn("matched", str(caught.exception.code))

    def test_tampered_pgn_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_run(tmp, [("a", "w", ["s=1 d=1 t=2ms h=1ms n=10", "s=1 d=1 t=2ms h=1ms n=10"])])
            pgn = pathlib.Path(tmp) / "games.pgn"
            pgn.write_bytes(pgn.read_bytes().replace(b"e4", b"d4"))
            with self.assertRaises(SystemExit):
                run(["sides", tmp])


class PlacementTest(unittest.TestCase):
    def test_packed_and_spread_turns(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            sampler = root / "sampler"
            sampler.mkdir()
            write_run(root, [("a", "w", ["s=1 d=1 t=2ms h=1ms n=10"] * 2)] * 4)
            (root / "resolved-config.json").write_text(json.dumps({"execution": {"slots": [
                {"slot_index": 0, "engine_a": {"allocation": {"cpus": [
                    {"group": 0, "number": c} for c in (2, 4, 6, 8)]}}}]}}), encoding="utf-8")
            (sampler / "topology.json").write_text(json.dumps(
                {"cores": [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9]]}), encoding="utf-8")
            head = ['"(PDH-CSV 4.0)"'] + [f'"\\\\HOST\\Processor Information(0,{c})\\% Processor Time"' for c in range(10)]
            rows = [",".join(head)]
            packed = [0, 0, 95, 95, 95, 95, 0, 0, 0, 0]   # four threads on two cores' siblings
            spread = [0, 0, 95, 0, 95, 0, 95, 0, 95, 0]   # one thread per core
            for i, busy in enumerate([packed, packed, packed, spread]):
                stamp = datetime.fromtimestamp((T0 + i * 1_000_000 + 500_000) / 1e6)
                rows.append(",".join([f'"{stamp.strftime("%m/%d/%Y %H:%M:%S.%f")[:-3]}"'] + [f'"{v}"' for v in busy]))
            (sampler / "cpu-001.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
            report_path = root / "p.json"
            run(["placement", tmp, str(sampler), "--json", str(report_path)])
            report = json.loads(report_path.read_text(encoding="utf-8"))
        slot = report["slots"][0]
        self.assertEqual(slot["seconds"], 4)
        self.assertEqual(slot["cores_spanned"], {"2": 3, "4": 1})
        self.assertAlmostEqual(slot["mean_busy"]["3"], 95 * 3 / 4, delta=0.05)


if __name__ == "__main__":
    unittest.main()
