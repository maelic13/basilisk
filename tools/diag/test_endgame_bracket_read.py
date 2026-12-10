#!/usr/bin/env python3
"""Tests for endgame_bracket_read.py: each hold fires on a made-up bracket that
deserves it and stays quiet on the mirrored one."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import endgame_bracket_read as tool  # noqa: E402

BUDGETS = (21000, 64000, 190000)


def record(outcome: str = "mated", discard: int | None = None, moves: str = "a1a2") -> dict:
    return {"outcome": outcome, "theory_wdl": 2, "plies": 8, "graded_moves": 4,
            "win_preserving_moves": 4 if discard is None else 3, "dtz_checked_moves": 4, "dtz_progress_moves": 4,
            "first_discard_ply": discard, "fen": "8/8/8/8/8/8/8/8 w - - 0 1", "moves": moves}


def bracket(rows: dict[str, tuple[list[dict], list[dict]]], filler: int = 40) -> dict:
    """{budget: {label: (base, candidate)}} from each position's three records an arm."""
    rows = {**rows, **{f"KQ-K/F{i}": ([record()] * 3, [record()] * 3) for i in range(filler)}}
    return {b: {label: (arms[0][i], arms[1][i]) for label, arms in rows.items()} for i, b in enumerate(BUDGETS)}


WIN, LOST = [record()] * 3, [record("stalemate", 3)] * 2 + [record()]


class Holds(unittest.TestCase):
    def test_level_arms_hold_nothing(self):
        got = tool.read(bracket({"KR-K/A": (LOST, LOST), "KR-K/B": (WIN, LOST), "KR-K/C": (LOST, WIN)}))
        self.assertEqual(got["holds"], [])
        self.assertEqual((got["positions"], got["failed"]), (43, {"base": 2, "candidate": 2}))

    def test_a_worse_candidate_holds_and_a_worse_base_does_not(self):
        for count, holds in ((4, False), (5, True)):
            worse = {f"KR-K/{i}": (WIN, LOST) for i in range(count)}
            self.assertEqual(bool(tool.read(bracket(worse))["holds"]), holds, count)
            better = {f"KR-K/{i}": (LOST, WIN) for i in range(count)}
            got = tool.read(bracket(better))
            self.assertEqual(got["holds"], [])
            self.assertEqual(len(got["only_base"]), count)

    def test_the_tail_is_the_exact_binomials(self):
        self.assertAlmostEqual(tool.tail(5, 0), 1 / 32)
        self.assertAlmostEqual(tool.tail(4, 0), 1 / 16)
        self.assertAlmostEqual(tool.tail(9, 2), (55 + 11 + 1) / 2 ** 11)
        self.assertAlmostEqual(tool.tail(0, 0), 1.0)

    def test_one_budget_is_not_a_failed_position(self):
        once = [record("stalemate", 3), record(), record()]
        got = tool.read(bracket({f"KR-K/{i}": (WIN, once) for i in range(9)}))
        self.assertEqual((got["holds"], got["failed"]["candidate"]), ([], 0))

    def test_a_mate_after_a_discard_is_a_conversion(self):
        late = [record("mated", 5)] * 3
        got = tool.read(bracket({f"KR-K/{i}": (WIN, late) for i in range(9)}))
        self.assertEqual((got["holds"], got["failed"]["candidate"]), ([], 0))

    def test_running_out_of_moves_with_the_win_in_hand(self):
        for outcome in tool.OUT_OF_MOVES:
            twice = [record(outcome), record(), record(outcome)]
            got = tool.read(bracket({"KBN-K/A": (WIN, twice)}))
            self.assertEqual(len(got["holds"]), 1)
            self.assertEqual(got["clean_failures"], {"KBN-K/A": [21000, 190000]})
            # The base's own, or a base that failed there once, or a win thrown away: no such hold.
            for base, candidate in ((twice, WIN), ([record(), record("ply_limit"), record()], twice),
                                    (WIN, [record(outcome, 4), record(), record(outcome, 4)])):
                self.assertEqual(tool.read(bracket({"KBN-K/A": (base, candidate)}))["clean_failures"], {})

    def test_a_single_clean_failure_is_written_down_with_its_moves(self):
        once = [record(), record("ply_limit", moves="b1b2 c3c4"), record()]
        got = tool.read(bracket({"KBN-K/A": (WIN, once)}))
        self.assertEqual(got["holds"], [])
        self.assertEqual([(r["position"], r["budget"], r["moves"]) for r in got["recorded"]],
                         [("KBN-K/A", 64000, "b1b2 c3c4")])

    def test_a_broken_record_holds_the_candidate_and_stops_on_the_base(self):
        short = {k: v for k, v in record().items() if k != "plies"}
        for bad in (record("engine_crash"), short):
            row = [record(), record(), bad]
            got = tool.read(bracket({"KR-K/A": (WIN, row)}))
            self.assertEqual(len(got["holds"]), 1)
            with self.assertRaises(ValueError):
                tool.read(bracket({"KR-K/A": (row, WIN)}))

    def test_what_cannot_be_read_is_refused(self):
        arms = bracket({})
        with self.assertRaises(ValueError):
            tool.read({b: arms[b] for b in BUDGETS[:2]})
        drawn = {b: {label: ({**x, "theory_wdl": 0}, {**y, "theory_wdl": 0}) for label, (x, y) in rows.items()}
                 for b, rows in arms.items()}
        with self.assertRaises(ValueError):
            tool.read(drawn)


if __name__ == "__main__":
    unittest.main()
