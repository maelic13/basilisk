#!/usr/bin/env python3
"""time_by_phase.py, by hand on small games and against C.4.1's census.

Two games written here reach every rule: a move charged to the phase it was
played from (18, then 17 after the capture), a band edge on each side, a mate
score kept out of the depth, a negative time read as 0, a move without the
comment counted nowhere, and a game outside the official sample skipped. The
last test reads ignored storage and skips without it: the tool must reproduce
the residual packet's §11.4 table (analysis/c511_residual_2026-11-27.md),
number for number, on BAS-M31's `frontier` games.
"""

import io
import pathlib
import sys
import tempfile
import unittest

import chess

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import time_by_phase

REPO = pathlib.Path(__file__).resolve().parents[2]
FRONTIER = REPO / "tools/results/c511-frontier"
HEAD, SF = "basilisk-c511-head-pext-pgo", "stockfish-16-x64-bmi2-classical-pgo"


def game(fen: str, moves: str, sample: str = "official") -> str:
    return (f'[White "basilisk-a"]\n[Black "sf"]\n[Result "*"]\n[SetUp "1"]\n[FEN "{fen}"]\n'
            f'[ColosseumSample "{sample}"]\n\n{moves} *\n')


# Phase 18 (two queens, four rooks, two knights); the capture leaves 17, the
# queen trade 12. White's second move carries no comment.
MIDDLE = game("r2q1rk1/1p6/2n5/8/3N4/8/8/R2Q1RK1 w - - 0 1",
              "1. Nxc6 {s=30 d=10 t=100ms h=0ms n=1000} bxc6 {s=#-3 d=12 t=-5ms h=0ms n=500} "
              "2. Qxd8 Raxd8 {s=-20 d=8 t=50ms h=0ms n=2000}")
# Phase 2: one rook. A mate score.
ENDING = game("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", "1. Ra8# {s=#1 d=1 t=7ms h=0ms n=40}")
# Outside the sample: skipped whole.
EXTRA = game("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", "1. Ra8# {s=#1 d=1 t=9999ms h=0ms n=99999}",
             sample="post-terminal")


class Phase(unittest.TestCase):
    def test_the_start_is_24(self):
        self.assertEqual(time_by_phase.phase(chess.Board()), 24)

    def test_extra_queens_are_capped(self):
        self.assertEqual(time_by_phase.phase(chess.Board("qqqqk3/8/8/8/8/8/8/QQQQK3 w - - 0 1")), 24)

    def test_the_band_edges(self):
        self.assertEqual([time_by_phase.band_of(v) for v in (24, 18, 17, 10, 9, 0)],
                         ["18-24", "18-24", "10-17", "10-17", "0-9", "0-9"])


class ByHand(unittest.TestCase):
    def setUp(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgn = pathlib.Path(tmp) / "games.pgn"
            pgn.write_text(MIDDLE + "\n" + ENDING + "\n" + EXTRA, encoding="utf-8")
            self.report = time_by_phase.read(pathlib.Path(tmp), "basilisk")

    def test_two_games_counted(self):
        self.assertEqual(self.report["games"], 2)

    def test_white_by_band(self):
        white = self.report["engines"]["basilisk-a"]
        self.assertEqual(white["moves"], 2)
        self.assertEqual(white["ms"], 107)
        top, middle, low = (white["bands"][b] for b in ("18-24", "10-17", "0-9"))
        self.assertEqual((top["moves"], top["ms_per_move"], top["nodes_per_move"], top["depth"]),
                         (1, 100, 1000, 10))
        self.assertAlmostEqual(top["time_share"], 100 / 107)
        self.assertEqual(top["nps"], 10_000)
        self.assertEqual(middle["moves"], 0)
        self.assertIsNone(middle["ms_per_move"])
        self.assertEqual((low["moves"], low["ms_per_move"], low["nodes_per_move"]), (1, 7, 40))
        self.assertIsNone(low["depth"])  # a mate score alone

    def test_black_by_band(self):
        middle = self.report["engines"]["sf"]["bands"]["10-17"]
        # bxc6 from phase 17 with t=-5 read as 0 and a mate score; Raxd8 from phase 12.
        self.assertEqual((middle["moves"], middle["ms_per_move"], middle["nodes_per_move"]), (2, 25, 1250))
        self.assertEqual(middle["nps"], 50_000)
        self.assertEqual(middle["depth"], 8)
        self.assertEqual(middle["time_share"], 1.0)
        self.assertEqual(self.report["engines"]["sf"]["bands"]["18-24"]["moves"], 0)

    def test_ratios_against_the_base(self):
        self.assertEqual((self.report["base"], self.report["other"]), ("basilisk-a", "sf"))
        self.assertIsNone(self.report["ratios"]["10-17"]["nps"])  # the base did not move there

    def test_markdown_renders_empty_cells(self):
        self.assertIn("| basilisk-a | 10-17 | 0 | 0.0% | - | - | - | - |", time_by_phase.markdown(self.report))


class Refusals(unittest.TestCase):
    def test_no_comment_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgn = pathlib.Path(tmp) / "games.pgn"
            pgn.write_text(game("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", "1. Ra8#"), encoding="utf-8")
            with self.assertRaises(time_by_phase.Refused):
                time_by_phase.read(pgn, "basilisk")

    def test_missing_directory_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(time_by_phase.Refused):
                time_by_phase.read(pathlib.Path(tmp), "basilisk")


@unittest.skipUnless((FRONTIER / "games.pgn").is_file(), "BAS-M31's frontier games are not on this host")
class ReproducesTheCensus(unittest.TestCase):
    """§11.4's table: ms a move, nodes a move, nodes a second, depth, and the shares."""

    @classmethod
    def setUpClass(cls):
        cls.report = time_by_phase.read(FRONTIER, "basilisk")

    def test_the_table(self):
        want = {HEAD: {"18-24": (57654, 102.3, 165053, 14.02), "10-17": (40884, 76.7, 144582, 16.28),
                       "0-9": (105944, 45.5, 110297, 21.49)},
                SF: {"18-24": (57647, 117.6, 274596, 16.13), "10-17": (40992, 73.3, 193922, 17.09),
                     "0-9": (106194, 40.3, 136216, 19.95)}}
        for engine, bands in want.items():
            for band, (moves, ms, nodes, depth) in bands.items():
                row = self.report["engines"][engine]["bands"][band]
                self.assertEqual(row["moves"], moves)
                self.assertEqual(round(row["ms_per_move"], 1), ms)
                self.assertEqual(round(row["nodes_per_move"]), nodes)
                self.assertEqual(round(row["depth"], 2), depth)

    def test_the_shares_and_ratios(self):
        self.assertEqual(round(self.report["engines"][HEAD]["bands"]["18-24"]["time_share"], 2), 0.43)
        self.assertEqual(round(self.report["engines"][SF]["bands"]["18-24"]["time_share"], 2), 0.48)
        self.assertEqual([round(self.report["ratios"][b]["nps"], 3) for b in ("18-24", "10-17", "0-9")],
                         [1.448, 1.405, 1.392])


if __name__ == "__main__":
    unittest.main()
