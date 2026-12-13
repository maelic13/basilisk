#!/usr/bin/env python3
"""Tests for reference_read.py: the rule of the square, the fitted scale and the margin's sign."""

from __future__ import annotations

import sys
import tempfile
import types
import unittest
from pathlib import Path

import chess
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reference_read as rr  # noqa: E402


class Race(unittest.TestCase):
    def check(self, fen: str, want: bool) -> None:
        self.assertEqual(rr.in_race(chess.Board(fen)), want, fen)

    def test_the_square_depends_on_the_side_to_move(self) -> None:
        self.check("8/8/8/P4k2/8/8/8/7K w - - 0 1", True)   # f5 is four files from a8's square
        self.check("8/8/8/P3k3/8/8/8/7K w - - 0 1", True)
        self.check("8/8/8/P3k3/8/8/8/7K b - - 0 1", False)  # to move, the king steps into it
        self.check("8/8/8/P2k4/8/8/8/7K w - - 0 1", False)

    def test_a_pawn_on_its_first_rank_counts_its_double_step(self) -> None:
        self.check("8/8/8/8/8/6k1/P7/7K w - - 0 1", True)
        self.check("8/8/1k6/8/8/8/P7/7K w - - 0 1", False)

    def test_black_pawns_race_downwards_and_a_stopped_pawn_does_not(self) -> None:
        self.check("7k/8/8/8/p4K2/8/8/8 b - - 0 1", True)
        self.check("7k/8/8/P6k/8/8/8/K7 w - - 0 1".replace("7k/8", "8/1p6", 1), False)


class Read(unittest.TestCase):
    def test_the_scale_is_recovered(self) -> None:
        x = np.linspace(-600, 600, 2001)
        self.assertAlmostEqual(rr.fit_scale(1 / (1 + np.exp(-x / 170.0)), x), 170.0, delta=0.5)

    def test_tied_ranks_share_their_mean(self) -> None:
        self.assertEqual(rr.ranks(np.array([3.0, 1.0, 3.0])).tolist(), [2.5, 1.0, 2.5])

    def test_the_head_leads_a_noisier_copy_of_itself(self) -> None:
        rng = np.random.default_rng(3)
        with tempfile.TemporaryDirectory() as name:
            out = Path(name)
            fens = ["4k3/pp6/8/8/8/8/PP6/4K3 w - - 0 1", "4k3/pp6/8/8/8/8/PP6/4K3 b - - 0 1"]
            rows = [(i, i // 2, "", fens[i % 2]) for i in range(2000)]
            rr.write_positions(out, rows)
            true = rng.normal(0, 200, len(rows))  # the side to move's view
            with (out / "labels-0.csv").open("w", encoding="utf-8") as sink:
                sink.write("id,expected,best\n")
                sink.writelines(f"{i},{1 / (1 + np.exp(-v / 150))},\n" for i, v in enumerate(true))
            with (out / "evals.csv").open("w", encoding="utf-8") as sink:
                sink.write("id,head,noisy\n")
                for i, v in enumerate(true):
                    white = v if i % 2 == 0 else -v
                    sink.write(f"{i},{white},{white + rng.normal(0, 150)}\n")
            rr.read(types.SimpleNamespace(out=out))
            import json
            table = json.loads((out / "report.json").read_text(encoding="utf-8"))["populations"]["all"]
            self.assertGreater(table["evaluations"]["noisy"]["margin_ci"][0], 0)
            self.assertGreater(table["classes"][0]["margins"]["noisy"]["overall"]["mean"], 0)
            self.assertEqual(table["classes"][0]["class"], "pawns only")


if __name__ == "__main__":
    unittest.main()
