#!/usr/bin/env python3
"""replay_games.py's controls and clocks, against games of Colosseum PGNs.

The expected clocks are written out by hand from each comment's `t=` and the
header's control, to the millisecond: a mover's clock falls by what the move spent
and gains the increment (and the next period's time at a period's end), and the
other side's clock stands still. Games written to the 0.6.0 spec add `c=`, the
clock after the move, which is the clock when present; the controls are read in
both the 0.5.0 form and the PGN standard's.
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

    def test_the_pools_choice_is_read_against_the_main_threads_own_line(self):
        # The main thread labels its last iteration 12 and searched 10; helper
        # t2 completed 13 and its move is played, on the pool's own line after
        # the main thread's counters.
        lines = [depth(11, "e2e4"), "info string tm iter depth=11 searched=11 score=1 total_ms=9.0",
                 depth(12, "e2e4"), "info string tm iter depth=12 searched=10 score=1 total_ms=9.0",
                 KV, TM,
                 "info string diag pool depths main=12 t1=10 t2=13 t3=11  (diagnostic only: +/-2 iterations)",
                 depth(13, "d2d4"), "bestmove d2d4 ponder d7d5"]
        row = replay_games.parse_row(lines, 1.0)
        self.assertEqual((row["move"], row["main_move"]), ("d2d4", "e2e4"))
        self.assertEqual((row["main_depth"], row["main_searched"]), (12, 10))
        self.assertEqual(row["thread_depths"], [12, 10, 13, 11])

    def test_a_missing_counter_or_tm_line_stops_the_read(self):
        with self.assertRaisesRegex(SystemExit, "root_effort_lo"):
            replay_games.parse_row([depth(1, "e2e4"), KV.replace("root_effort_lo=5 ", ""), TM], 1.0)
        with self.assertRaisesRegex(SystemExit, "no tm line"):
            replay_games.parse_row([depth(1, "e2e4"), KV], 1.0)


def headers(**tags):
    return {key: value for key, value in tags.items()}


class Controls(unittest.TestCase):
    """Both Colosseum forms of the control, by the spec of each writer."""

    def side(self, text):
        return replay_games.control_value(text)[chess.WHITE]

    def test_the_standard_forms_in_seconds(self):
        S = replay_games.SideControl
        self.assertEqual(self.side("3+0.03"), S("clock", base_ms=3000, inc_ms=30))
        self.assertEqual(self.side("300"), S("clock", base_ms=300000))
        self.assertEqual(self.side("40/10"), S("clock", base_ms=10000, moves=40))
        self.assertEqual(self.side("40/10+0.1"), S("clock", base_ms=10000, inc_ms=100, moves=40))
        self.assertEqual(self.side("0.1/move"), S("movetime", movetime_ms=100))
        self.assertEqual(self.side("-"), S("none"))

    def test_the_old_form_in_milliseconds(self):
        S = replay_games.SideControl
        both = replay_games.control_value("white 3000ms+30ms; black 2000ms")
        self.assertEqual(both, {chess.WHITE: S("clock", base_ms=3000, inc_ms=30), chess.BLACK: S("clock", base_ms=2000)})
        odd = replay_games.control_value("white movetime/100ms; black nodes/5000")
        self.assertEqual(odd, {chess.WHITE: S("movetime", movetime_ms=100), chess.BLACK: S("none")})
        self.assertEqual(replay_games.control_value("white depth/9; black depth/9")[chess.BLACK], S("none"))

    def test_per_side_tags_replace_the_single_tag(self):
        controls = replay_games.game_control(headers(WhiteTimeControl="4+0.04", BlackTimeControl="40/6"))
        self.assertEqual((controls[chess.WHITE].base_ms, controls[chess.WHITE].inc_ms), (4000, 40))
        self.assertEqual((controls[chess.BLACK].base_ms, controls[chess.BLACK].moves), (6000, 40))

    def test_unreadable_or_ambiguous_controls_are_refused(self):
        for value in ("?", "*60", "40/9000:300", "0/10", "0.0005+0", "3 + 0.03", "white 3000ms+30ms"):
            with self.assertRaisesRegex(ValueError, "time control", msg=value):
                replay_games.game_control(headers(TimeControl=value))
        for tags in (headers(), headers(WhiteTimeControl="3+0.03"),
                     headers(TimeControl="3+0.03", WhiteTimeControl="3+0.03", BlackTimeControl="3+0.03")):
            with self.assertRaisesRegex(ValueError, "time control", msg=str(tags)):
                replay_games.game_control(tags)

    def test_parse_control_keeps_its_shape_and_refuses_what_is_no_base_and_increment(self):
        W, B = chess.WHITE, chess.BLACK
        self.assertEqual(replay_games.parse_control("3+0.03"), ({W: 3000, B: 3000}, {W: 30, B: 30}))
        self.assertEqual(replay_games.parse_control("300"), ({W: 300000, B: 300000}, {W: 0, B: 0}))
        self.assertEqual(replay_games.parse_control("white 5000ms+50ms; black 2000ms+0ms"),
                         ({W: 5000, B: 2000}, {W: 50, B: 0}))
        for value in ("40/10", "40/10+0.1", "0.1/move", "-", "white 3000ms+30ms; black nodes/9"):
            with self.assertRaisesRegex(ValueError, "game_control", msg=value):
                replay_games.parse_control(value)

    def test_a_period_counts_down_and_refills_at_its_end(self):
        control = self.side("2/1+0.01")
        self.assertEqual([control.moves_to_go(played) for played in range(4)], [2, 1, 2, 1])
        self.assertEqual([control.credit_after(played) for played in (1, 2, 3, 4)], [10, 1010, 10, 1010])
        self.assertEqual(self.side("3+0.03").credit_after(2), 30)
        self.assertIsNone(self.side("3+0.03").moves_to_go(2))


class MoveFields(unittest.TestCase):
    def test_every_field_of_the_comment(self):
        self.assertEqual(replay_games.move_fields("s=#-3 d=18 t=250ms h=-1ms n=500000 c=9750ms"),
                         {"s": "#-3", "d": 18, "t": 250, "h": -1, "n": 500000, "c": 9750})

    def test_an_absent_field_stays_absent(self):
        self.assertEqual(replay_games.move_fields("s=24 t=0ms"), {"s": "24", "t": 0})
        self.assertEqual(replay_games.move_fields(None), {})

    def test_book_and_a_forfeit_joined_to_the_last_move(self):
        self.assertEqual(replay_games.move_fields("book"), {"book": True})
        fields = replay_games.move_fields("s=1 d=2 t=50ms c=2980ms forfeit t=3100ms h=2ms")
        self.assertEqual((fields["t"], fields["c"], fields["forfeit"]), (50, 2980, "t=3100ms h=2ms"))


GAME_C = """[White "a"]
[Black "b"]
[Result "*"]
[TimeControl "3+0.03"]

1. d4 {s=10 d=5 t=100ms h=1ms n=5 c=2929ms} d5 {s=-10 d=5 t=50ms h=0ms n=5 c=2980ms}
2. c4 {t=10ms c=2950ms} e6 {t=1ms} *
"""
GAME_PERIOD = """[White "a"]
[Black "b"]
[Result "*"]
[TimeControl "2/1+0.01"]

1. d4 {t=100ms} d5 {t=200ms} 2. c4 {t=300ms} e6 {t=50ms} 3. Nc3 {t=400ms} *
"""
GAME_SIDES = """[White "a"]
[Black "b"]
[Result "*"]
[WhiteTimeControl "4+0.04"]
[BlackTimeControl "3+0.03"]

1. d4 {t=100ms} d5 {t=200ms} 2. c4 {t=1ms} *
"""
GAME_BOOK = """[White "a"]
[Black "b"]
[Result "*"]
[TimeControl "2/1"]

1. d4 {book} d5 {book} 2. c4 {t=100ms} e6 {t=100ms} 3. Nc3 {t=100ms} e5 {t=100ms} 4. Nf3 {t=100ms} *
"""
GAME_FORFEIT = """[White "a"]
[Black "b"]
[Result "0-1"]
[TimeControl "3+0.03"]
[Termination "time forfeit"]

1. d4 {s=1 d=1 t=100ms c=2930ms} d5 {s=1 d=1 t=50ms c=2980ms} {forfeit t=3100ms h=2ms} 0-1
"""


class WrittenClocks(unittest.TestCase):
    def test_c_is_the_clock_within_its_rounding(self):
        # White: 3000 - 100 + 30 = 2930 rebuilt, 2929 written; then 2929 - 10 + 30
        # = 2949 rebuilt, 2950 written. Each within a millisecond: no disagreement.
        rows = replay_games.rebuild_clocks(read(GAME_C))
        self.assertEqual([(r["wtime"], r["btime"]) for r in rows],
                         [(3000, 3000), (2929, 3000), (2929, 2980), (2950, 2980)])
        self.assertEqual([r["clock_disagreement"] for r in rows], [None] * 4)

    def test_a_disagreement_is_reported_and_c_still_used(self):
        rows = replay_games.rebuild_clocks(read(GAME_C.replace("c=2980ms", "c=2900ms")))
        self.assertEqual([r["clock_disagreement"] for r in rows], [None, -80, None, None])
        self.assertEqual(rows[3]["btime"], 2900)
        trace = replay_games.trace_clocks(read(GAME_C.replace("c=2980ms", "c=2900ms")))
        self.assertEqual(replay_games.disagreements(trace), [{"ply": 1, "side": "black", "c": 2900, "rebuilt": 2980}])

    def test_the_forfeits_time_is_not_the_last_moves(self):
        rows = replay_games.rebuild_clocks(read(GAME_FORFEIT))
        self.assertEqual([r["spent"] for r in rows], [100, 50])


class OtherControls(unittest.TestCase):
    def test_a_period_control_refills_and_sends_moves_to_go(self):
        # White: 1000, 1000 - 100 + 10 = 910, then 910 - 300 + 10 + 1000 = 1620 at
        # the period's end. Black: 1000, 810, then 810 - 50 + 10 + 1000 = 1770.
        rows = replay_games.rebuild_clocks(read(GAME_PERIOD))
        self.assertEqual([(r["wtime"], r["btime"], r["movestogo"]) for r in rows],
                         [(1000, 1000, 2), (910, 1000, 2), (910, 810, 1), (1620, 810, 1), (1620, 1770, 2)])
        self.assertEqual(replay_games.go_command(rows[2]), "go wtime 910 btime 810 winc 10 binc 10 movestogo 1")
        self.assertEqual(replay_games.go_command(replay_games.rebuild_clocks(read(GAME_C))[0]),
                         "go wtime 3000 btime 3000 winc 30 binc 30")

    def test_per_side_tags(self):
        rows = replay_games.rebuild_clocks(read(GAME_SIDES))
        self.assertEqual([(r["wtime"], r["btime"]) for r in rows], [(4000, 3000), (3940, 3000), (3940, 2830)])
        self.assertEqual({(r["winc"], r["binc"]) for r in rows}, {(40, 30)})

    def test_book_moves_are_off_the_clock_and_out_of_the_period(self):
        rows = replay_games.rebuild_clocks(read(GAME_BOOK))
        self.assertEqual([(r["wtime"], r["btime"], r["movestogo"], r["book"]) for r in rows], [
            (1000, 1000, None, True), (1000, 1000, None, True), (1000, 1000, 2, False), (900, 1000, 2, False),
            (900, 900, 1, False), (1800, 900, 1, False), (1800, 1800, 2, False)])

    def test_a_side_without_a_clock_cannot_be_replayed(self):
        for control in ("-", "0.1/move"):
            with self.assertRaisesRegex(ValueError, "no clock"):
                replay_games.rebuild_clocks(read(GAME_C.replace('"3+0.03"', f'"{control}"')))


if __name__ == "__main__":
    unittest.main()
