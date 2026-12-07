#!/usr/bin/env python3
"""Tests for pregame_check.py: the paired comparison, its verdict and its
refusals, on synthetic rows. Its live proof reproduces Amendment 2's tables
of analysis/c36_own_forms_2026-11-26.md from the tuner's dumps.

    python tools/texel/test_pregame_check.py
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pregame_check as pc  # noqa: E402

KRK_LIKE = "4k3/8/8/8/8/8/4P3/R3K3 w - - 0 1"          # a rook against pawns: phase 2
PAWNS = "4k3/4p3/8/8/8/8/4P3/4K3 w - - 0 1"             # pawns only: phase 0
MIDDLE = "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3"


def corpus(rows_per_game: int = 4, games: int = 300):
    """Rows file lines and the parsed rows: half pawn endings, half middlegames."""
    lines = ["# basilisk-texel-rows-v1", "fen,result,game_id,start_id,ply,phase"]
    for g in range(games):
        fen, phase = (PAWNS, 0) if g % 2 == 0 else (MIDDLE, 22)
        result = (1.0, 0.5, 0.0)[g % 3]
        for r in range(rows_per_game):
            lines.append(f"{fen},{result},{g:016x},{g:016x},{10 + r},{phase}")
    return lines


def scores(rows, base_score, worse_class=None, harm=0.0):
    """Base and candidate dumps: the candidate is the base, pushed away from
    each row's result by ``harm`` units in ``worse_class``."""
    numbers = np.array(sorted(rows), dtype=np.int64)
    base = np.full(len(numbers), float(base_score))
    cand = base.copy()
    for i, n in enumerate(numbers):
        result, _phase, _game, klass = rows[n]
        if klass == worse_class:
            cand[i] += harm if result < 0.5 else -harm if result > 0.5 else harm
    return (numbers, base), (numbers, cand)


class EndingClass(unittest.TestCase):
    def test_classes(self):
        self.assertEqual(pc.ending_class(PAWNS, 0), "pawns only")
        self.assertEqual(pc.ending_class(KRK_LIKE, 2), "phase 2 other")
        self.assertEqual(pc.ending_class("4k3/8/3b4/8/3B4/8/8/4K3 w - - 0 1", 2), "B v B same")      # d6, d4
        self.assertEqual(pc.ending_class("4k3/8/3b4/8/8/3B4/8/4K3 w - - 0 1", 2), "B v B opposite")  # d6, d3
        self.assertEqual(pc.ending_class("4k3/8/4n3/8/8/3B4/8/4K3 w - - 0 1", 2), "minor v minor (other)")
        self.assertEqual(pc.ending_class("4k3/8/8/8/8/3N4/8/4K3 w - - 0 1", 1), "one minor")
        self.assertEqual(pc.ending_class(MIDDLE, 22), "phase 20-24")


class Analyse(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.rows_path = Path(self.tmp.name) / "validation.csv"
        self.rows_path.write_text("\n".join(corpus()) + "\n", encoding="utf-8")
        self.rows = pc.load_rows(self.rows_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_identical_vectors_pass(self):
        base, cand = scores(self.rows, 50)
        report = pc.analyse(self.rows, base, cand, 3.0, 1.0)
        self.assertEqual(report["losing"], [])
        self.assertEqual(report["loss_base"], report["loss_candidate"])

    def test_a_class_made_worse_fails_by_name(self):
        base, cand = scores(self.rows, 50, worse_class="pawns only", harm=150)
        report = pc.analyse(self.rows, base, cand, 3.0, 1.0)
        self.assertIn("pawns only", report["losing"])
        self.assertIn("phase 0-1", report["losing"])
        self.assertNotIn("phase 20-24", report["losing"])
        self.assertIn("FAIL", pc.render(report))

    def test_a_better_candidate_passes(self):
        base, cand = scores(self.rows, 50, worse_class="pawns only", harm=-40)
        report = pc.analyse(self.rows, base, cand, 3.0, 1.0)
        self.assertEqual(report["losing"], [])

    def test_the_bootstrap_is_reproducible(self):
        base, cand = scores(self.rows, 50, worse_class="pawns only", harm=60)
        first = pc.analyse(self.rows, base, cand, 3.0, 1.0)
        second = pc.analyse(self.rows, base, cand, 3.0, 1.0)
        self.assertEqual(first["phases"], second["phases"])
        self.assertEqual(first["classes"], second["classes"])

    def test_dumps_of_other_rows_are_refused(self):
        base, cand = scores(self.rows, 50)
        shifted = (cand[0] + 1, cand[1])
        with self.assertRaises(pc.Refused):
            pc.analyse(self.rows, base, shifted, 3.0, 1.0)
        foreign = (base[0] + 10**6, base[1])
        with self.assertRaises(pc.Refused):
            pc.analyse(self.rows, foreign, foreign, 3.0, 1.0)

    def test_dump_lines_round_trip(self):
        path = Path(self.tmp.name) / "x.lines"
        path.write_text("3 354 0\n5 -967 1\n", encoding="utf-8")
        numbers, values = pc.load_lines(path)
        self.assertEqual(numbers.tolist(), [3, 5])
        self.assertEqual(values.tolist(), [354.0, -967.0])


class Arguments(unittest.TestCase):
    def test_missing_inputs_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = pc.main(["--tuner", "nothing", "--rows", "x.csv", "--out", str(Path(tmp) / "o")])
            self.assertEqual(code, 2)

    def test_run_with_explicit_inputs_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = pc.main(["--tuner", "nothing", "--run", tmp, "--k-eg", "3",
                            "--out", str(Path(tmp) / "o")])
            self.assertEqual(code, 2)


class TunerIdentity(unittest.TestCase):
    """A run's tuner is accepted by its hash or, rebuilt, by the run's played
    hashes; a tuner that plays another function is refused."""

    def setUp(self):
        import json
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.rows = root / "validation.csv"
        self.rows.write_text("\n".join(corpus(1, 6)) + "\n", encoding="utf-8")
        self.tuner = root / "tuner.exe"
        self.tuner.write_bytes(b"a rebuilt tuner")
        self.run = root / "run"
        self.run.mkdir()
        (self.run / "00-seed.txt").write_text("seed\n", encoding="utf-8")
        (self.run / "02-polish.txt").write_text("final\n", encoding="utf-8")
        (self.run / "run.json").write_text(json.dumps({
            "result": "fitted", "binaries": {"tuner_sha256": "00" * 32},
            "corpus": {"dir": str(root), "output": {"validation": {
                "file": "validation.csv", "sha256": pc.sha256_file(self.rows)}}},
            "stages": [{"vector": "02-polish.txt"}], "K_eg": 3.0, "K_mg": 1.0,
            "seed_loss": {"loss": 0.1}, "final_loss": {"loss": 0.1},
            "played_hash_seed": "seedhash", "played_hash_final": "finalhash"}), encoding="utf-8")
        self.saved = pc.played_hash

    def tearDown(self):
        pc.played_hash = self.saved
        self.tmp.cleanup()

    def test_a_rebuilt_tuner_playing_the_run_is_accepted(self):
        pc.played_hash = lambda tuner, vector, rows: (
            "seedhash" if vector.name == "00-seed.txt" else "finalhash")
        inputs = pc.from_run(self.run, self.tuner)
        self.assertIn("not the run's", inputs["identity"])

    def test_a_tuner_playing_another_function_is_refused(self):
        pc.played_hash = lambda tuner, vector, rows: (
            "seedhash" if vector.name == "00-seed.txt" else "otherhash")
        with self.assertRaises(pc.Refused):
            pc.from_run(self.run, self.tuner)


if __name__ == "__main__":
    unittest.main()
