#!/usr/bin/env python3
"""replay_games.py's clock reconstruction, against three games of a Colosseum PGN.

The expected clocks are written out by hand from each comment's `t=` and the
header's control, to the millisecond: a mover's clock falls by what the move spent
and gains the increment, and the other side's clock stands still.
"""

import io
import pathlib
import sys
import unittest

import chess
import chess.pgn

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import replay_games

# The first moves of games 1 and 2 of the B.4.7 gate (a) PGN and of game 1 of
# its 10+0.1 direction run, then a game written here for unequal controls, which
# the gates never play.
GAME_BLACK_FIRST = """[White "basilisk-b47-on-pext-pgo"]
[Black "basilisk-b47-off-pext-pgo"]
[Result "*"]
[TimeControl "white 3000ms+30ms; black 3000ms+30ms"]
[SetUp "1"]
[FEN "rnbqk1nr/pppp1ppp/3b4/8/1PPP4/8/P4PPP/RNBQKBNR b KQkq - 0 1"]

1... Bxb4+ {s=73 d=14 t=101ms h=1ms n=176775} 2. Bd2
{s=-91 d=15 t=57ms h=0ms n=102860} Bxd2+ {s=47 d=15 t=69ms h=1ms n=126447} 3.
Qxd2 {s=-57 d=16 t=53ms h=0ms n=94186} *
"""
GAME_SECOND = """[White "basilisk-b47-off-pext-pgo"]
[Black "basilisk-b47-on-pext-pgo"]
[Result "*"]
[TimeControl "white 3000ms+30ms; black 3000ms+30ms"]
[SetUp "1"]
[FEN "rnbqk1nr/pppp1ppp/3b4/8/1PPP4/8/P4PPP/RNBQKBNR b KQkq - 0 1"]

1... Bxb4+ {s=95 d=14 t=37ms h=1ms n=70102} 2. Bd2
{s=-106 d=16 t=44ms h=0ms n=79592} Bxd2+ {s=58 d=16 t=96ms h=0ms n=174312} 3.
Qxd2 {s=-63 d=14 t=111ms h=1ms n=198882} d5 {s=66 d=16 t=55ms h=1ms n=101552} *
"""
GAME_WHITE_FIRST = """[White "basilisk-b47-off-pext-pgo"]
[Black "basilisk-b47-on-pext-pgo"]
[Result "*"]
[TimeControl "white 10000ms+100ms; black 10000ms+100ms"]
[SetUp "1"]
[FEN "r1bqkb1r/p4ppp/2p5/2ppN3/4nP2/8/PPPP2PP/RNBQK2R w KQkq - 0 1"]

1. Qf3 {s=-84 d=17 t=182ms h=1ms n=285025} c4 {s=82 d=15 t=233ms h=1ms n=384758}
2. Nxc6 {s=-107 d=15 t=687ms h=0ms n=1250189} Qc7
{s=60 d=15 t=315ms h=1ms n=538363} *
"""
GAME_UNEQUAL = """[White "a"]
[Black "b"]
[Result "*"]
[TimeControl "white 5000ms+50ms; black 2000ms+0ms"]

1. d4 {t=1000ms} d5 {t=7ms} 2. c4 {t=3ms} e6 {t=1993ms} *
"""


def read(text: str) -> chess.pgn.Game:
    game = chess.pgn.read_game(io.StringIO(text))
    assert game is not None
    return game


class ClockReconstruction(unittest.TestCase):
    def test_a_set_position_with_black_to_move(self):
        rows = replay_games.rebuild_clocks(read(GAME_BLACK_FIRST))
        self.assertEqual([(r["san"], r["wtime"], r["btime"], r["spent"]) for r in rows], [
            ("Bxb4+", 3000, 3000, 101),
            ("Bd2", 3000, 2929, 57),
            ("Bxd2+", 2973, 2929, 69),
            ("Qxd2", 2973, 2890, 53),
        ])
        self.assertEqual(rows[0]["side"], chess.BLACK)
        self.assertEqual(rows[2]["moves"], ["d6b4", "c1d2"])

    def test_the_other_side_replays_the_same_opening(self):
        rows = replay_games.rebuild_clocks(read(GAME_SECOND))
        self.assertEqual([(r["wtime"], r["btime"]) for r in rows],
                         [(3000, 3000), (3000, 2993), (2986, 2993), (2986, 2927), (2905, 2927)])
        self.assertEqual(rows[4]["moves"], ["d6b4", "c1d2", "b4d2", "d1d2"])

    def test_white_to_move_at_the_longer_control(self):
        rows = replay_games.rebuild_clocks(read(GAME_WHITE_FIRST))
        self.assertEqual([(r["wtime"], r["btime"]) for r in rows],
                         [(10000, 10000), (9918, 10000), (9918, 9867), (9331, 9867)])
        self.assertEqual({(r["winc"], r["binc"]) for r in rows}, {(100, 100)})

    def test_each_side_keeps_its_own_control(self):
        rows = replay_games.rebuild_clocks(read(GAME_UNEQUAL))
        self.assertEqual([(r["wtime"], r["btime"]) for r in rows],
                         [(5000, 2000), (4050, 2000), (4050, 1993), (4097, 1993)])
        self.assertEqual({(r["winc"], r["binc"]) for r in rows}, {(50, 0)})

    def test_an_unreadable_control_or_a_missing_time_is_refused(self):
        with self.assertRaisesRegex(ValueError, "time control"):
            replay_games.parse_control("40/120")
        no_time = GAME_UNEQUAL.replace("{t=7ms}", "{s=1}")
        with self.assertRaisesRegex(ValueError, "no t="):
            replay_games.rebuild_clocks(read(no_time))


KV = ("info string diag kv asp_windows=9 asp_fail_low=1 asp_fail_high=2 asp_researches=3 asp_giveup=0 "
      "asp_nodes_windowed=8 asp_nodes_failed=4 asp_nodes_giveup=0 asp_fail_high_research_nodes=2 fhstop_fired=1 "
      "ply_cap_hits=0 ply_cap_in_check=0 qs_ply_cap_hits=0 qs_ply_cap_in_check=0 root_effort_hi=3 root_effort_lo=5 "
      "interior_nodes=70 qs_nodes=30")
TM = "info string tm soft_ms=75 hard_ms=403 elapsed_ms=38 dispatch_ms=0 longest_window_start_ms=16 longest_window_ms=8"


def depth(number, move, kind=""):
    return f"info depth {number} seldepth {number} multipv 1 score cp 50{kind} nodes 9 nps 1 time 1 pv {move} a7a6"


class SearchRow(unittest.TestCase):
    LINES = [depth(1, "e2e4"), depth(2, "d2d4"), depth(3, "g1f3", " lowerbound"), depth(3, "d2d4"), depth(4, "e2e4"),
             depth(5, "c2c4", " upperbound"), KV, TM, "bestmove e2e4"]

    def test_a_row_counts_the_best_move_changes_of_its_completed_iterations(self):
        row = replay_games.parse_row(self.LINES, 40.0)
        self.assertEqual((row["iterations"], row["changes"]), (4, 2))

    def test_the_row_reads_the_last_line_as_before(self):
        row = replay_games.parse_row(self.LINES, 40.0)
        self.assertEqual((row["depth"], row["score"], row["wall_ms"], row["elapsed"]), (5, "cp 50", 40.0, 38))
        self.assertEqual((row["optimum"], row["maximum"], row["longest_window_start"], row["longest_window"]), (75, 403, 16, 8))

    def test_a_row_carries_the_time_managers_inputs(self):
        row = replay_games.parse_row(self.LINES, 40.0)
        self.assertEqual((row["root_effort_hi"], row["root_effort_lo"], row["asp_windows"], row["fhstop_fired"]), (3, 5, 9, 1))

    def test_the_second_clocks_factors_are_the_last_iterations(self):
        line = "info string tm iter depth={} searched={} score=9 average=9 elapsed_ms=1.0 falling={} reduction=1.613 instability=1.077 effort=0.838 total_ms=9.5"
        row = replay_games.parse_row([depth(1, "e2e4"), line.format(1, 1, 1.728), line.format(2, 2, 0.576), KV, TM], 1.0)
        self.assertEqual(row["factors"], {"falling": 0.576, "reduction": 1.613, "instability": 1.077, "effort": 0.838})
        self.assertEqual(row["optimum"], 75)
        self.assertNotIn("factors", replay_games.parse_row([depth(1, "e2e4"), KV, TM], 1.0))

    def test_a_missing_counter_or_tm_line_stops_the_read(self):
        with self.assertRaisesRegex(SystemExit, "root_effort_lo"):
            replay_games.parse_row([depth(1, "e2e4"), KV.replace("root_effort_lo=5 ", ""), TM], 1.0)
        with self.assertRaisesRegex(SystemExit, "no tm line"):
            replay_games.parse_row([depth(1, "e2e4"), KV], 1.0)


if __name__ == "__main__":
    unittest.main()
