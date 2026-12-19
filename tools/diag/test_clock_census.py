#!/usr/bin/env python3
"""clock_census.py on a game worked out by hand, and its budget's fixed points.

That the budget is the engine's is not tested here but by `clock_census.py
check ENGINE`, which asks the engine itself.
"""

import io
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock_census  # noqa: E402
from clock_census import budget  # noqa: E402

HEADER = ('[White "basilisk-a"]\n[Black "other"]\n[Result "*"]\n'
          '[TimeControl "white 3000ms+30ms; black 3000ms+30ms"]\n{extra}\n')


def game(moves, extra=""):
    return HEADER.format(extra=extra) + moves + " *\n\n"


def read(*games, engine="basilisk"):
    return clock_census.read(io.StringIO("".join(games)), engine, {})


class Budget(unittest.TestCase):
    def test_values_the_engine_printed(self):
        # basilisk-c9-head's own TM_Debug lines, whole milliseconds.
        for (time, inc, ply), printed in ENGINE_PRINTED.items():
            self.assertEqual(tuple(int(v) for v in budget(time, inc, ply)), printed, (time, inc, ply))

    def test_the_maximum_keeps_two_overheads_and_never_falls_under_the_optimum(self):
        for time in (1, 15, 30, 100, 1000, 180000):
            for ply in (0, 40, 200):
                optimum, maximum = budget(time, 30, ply)
                self.assertLessEqual(optimum, maximum)
                self.assertLessEqual(maximum, max(time - 20, 1))


def budget_second(*args, **options):
    """At Stockfish's constants, which the numbers here are worked out for."""
    return clock_census.budget_second(*args, **{"behind": 90, "mult": 100, **options})


class SecondForm(unittest.TestCase):
    def test_the_multiplier_moves_the_optimum_and_not_the_maximum(self):
        plain, tuned = budget_second(3000, 3000, 30, 40), budget_second(3000, 3000, 30, 40, mult=113)
        self.assertAlmostEqual(tuned[0], 1.13 * plain[0])
        self.assertEqual(tuned[1:], plain[1:])
        # It never passes the maximum.
        self.assertEqual(*budget_second(100, 100, 2000, 40, mult=1000)[:2])

    def test_hand_values(self):
        optimum, maximum, scale = budget_second(3000, 3000, 30, 40)
        self.assertAlmostEqual(optimum, 91.8839, 3)
        self.assertAlmostEqual(maximum, 631.5179, 3)
        self.assertAlmostEqual(scale, 0.762707, 5)
        # Behind two to one the optimum loses 30%; ahead it gains nothing.
        self.assertAlmostEqual(budget_second(1500, 3000, 30, 40)[0] / budget_second(1500, 1500, 30, 40)[0], 0.700067, 5)
        self.assertEqual(budget_second(1500, 700, 30, 40), budget_second(1500, 1500, 30, 40))

    def test_the_scale_of_the_first_clock_is_kept(self):
        _, _, scale = budget_second(3000, 3000, 30, 0)
        self.assertAlmostEqual(budget_second(1500, 1500, 30, 40, scale)[0], 55.8885, 3)
        self.assertAlmostEqual(budget_second(1500, 1500, 30, 40)[0], 50.9151, 3)
        self.assertIsNone(budget_second(5, 5, 0, 10)[2])

    def test_read_follows_the_game_for_the_named_engine(self):
        # White is behind from its second move: 3000 - 1500 + 30 against 3000 - 5 + 30.
        moves = "1. d4 {s=0 d=9 t=1500ms} d5 {s=0 d=9 t=5ms} 2. c4 {s=0 d=9 t=100ms}"
        second = clock_census.budget_second
        _, _, scale = second(3000, 3000, 30, 0)
        optima = [second(3000, 3000, 30, 0)[0], second(1530, 3025, 30, 2, scale)[0]]
        report = clock_census.read(io.StringIO(game(moves)), "basilisk", {}, second="basilisk-a")
        self.assertAlmostEqual(report["engines"]["basilisk-a"]["all: all"]["mean_ratio"],
                               (1500 / optima[0] + 100 / optima[1]) / 2)
        with self.assertRaisesRegex(ValueError, "second form"):
            clock_census.read(io.StringIO(game(moves)), "basilisk", {}, second="absent")
        first = read(game(moves))["engines"]["basilisk-a"]["all: all"]["mean_ratio"]
        self.assertNotAlmostEqual(first, report["engines"]["basilisk-a"]["all: all"]["mean_ratio"], 2)


class Census(unittest.TestCase):
    def test_a_move_over_the_optimum_is_split_at_it(self):
        optimum, _ = budget(3000, 30, 0)
        spent = round(4 * optimum)
        report = read(game(f"1. d4 {{s=0 d=9 t={spent}ms}} d5 {{s=0 d=9 t=5ms}} 2. c4 {{s=400 d=9 t=1ms}}"))
        rows = report["engines"]["basilisk-a"]
        self.assertEqual(rows["all: all"]["moves"], 2)
        self.assertAlmostEqual(rows["own score: even"]["time_past_optimum"], (spent - optimum) / spent)
        self.assertEqual((rows["own score: even"]["moves_at_3x"], rows["own score: won"]["moves_at_3x"]), (1.0, 0.0))
        self.assertNotIn("other", report["engines"])

    def test_the_clock_carries_the_increment(self):
        # White's clock: 3000, then 3000 - 2100 + 30 = 930, under one second.
        report = read(game("1. d4 {s=0 d=9 t=2100ms} d5 {s=0 d=9 t=5ms} 2. c4 {s=0 d=9 t=40ms}"))
        rows = report["engines"]["basilisk-a"]
        self.assertEqual(rows["clock left: 2 s and more"]["moves"], 1)
        self.assertEqual(rows["clock left: 0.5-1 s"]["moves"], 1)
        self.assertEqual(report["below_one_second"], {"basilisk-a": {"moves": 1, "ms_per_move": 40.0}})

    def test_the_base_spent_counts_only_games_that_reach_the_mark(self):
        shuffle = ["Nf3", "Nf6", "Ng1", "Ng8"] * 5
        text = " ".join(f"{san} {{s=0 d=9 t={30 if k % 2 == 0 else 60}ms}}" for k, san in enumerate(shuffle))
        report = read(game(text), game("1. d4 {s=0 d=9 t=9ms}"))
        self.assertEqual(report["base_spent_after"]["basilisk-a"], {10: {"games": 1, "share": 0.1}})
        self.assertEqual(report["base_spent_after"]["other"], {10: {"games": 1, "share": 0.2}})

    def test_games_outside_the_sample_and_absent_engines(self):
        move = "1. d4 {s=0 d=9 t=9ms}"
        self.assertEqual(read(game(move), game(move, '[ColosseumSample "extra"]\n'))["games"], 1)
        with self.assertRaisesRegex(ValueError, "no timed move"):
            read(game(move), engine="absent")


ENGINE_PRINTED = {
    (3000, 30, 2): (75, 403),
    (1000, 30, 60): (65, 450),
    (250, 30, 141): (48, 192),
    (30, 0, 17): (1, 4),
    (10000, 100, 17): (372, 2562),
    (180000, 2000, 60): (10736, 73790),
}


if __name__ == "__main__":
    unittest.main()
