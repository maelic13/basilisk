#!/usr/bin/env python3
"""Tests for c511_table.py: the rescored draws, the flags, the differences, the meters and the refusals."""

from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c210_table  # noqa: E402
import c511_table as table  # noqa: E402
from test_c210_table import DRAW, WIN, four_games, game, write_run  # noqa: E402

KRK = "8/8/8/4k3/8/8/8/4K2R w - - 0 1"


def add_time_losses(directory: pathlib.Path, losses: tuple[int, int] = (0, 0)) -> None:
    path = directory / "run-record.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record["results"] = {"faults": {"time_losses": [{"engine": "A", "games": losses[0]},
                                                    {"engine": "B", "games": losses[1]}]}}
    path.write_text(json.dumps(record), encoding="utf-8")


def run(root: pathlib.Path, read: str, games: list[str], wdl: list[int], losses: tuple[int, int] = (0, 0)) -> None:
    write_run(root / f"c511-{read}", games, wdl)
    add_time_losses(root / f"c511-{read}", losses)


class Reads(unittest.TestCase):
    def test_a_drawn_bare_king_win_is_rescored_for_the_arm_that_held_it(self) -> None:
        games = four_games()
        # B, as white, keeps K+R against A's lone king and draws: rescored, A loses that game.
        games[3] = game(4, 2, "B", "A", "1/2-1/2", "1. Kd2 {s=0 d=5 t=10ms h=0ms n=500} 1/2-1/2", fen=KRK)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(c210_table, "GAMES", 4):
            run(pathlib.Path(tmp), "e0", games, [1, 3, 0])
            built, refused = table.build(pathlib.Path(tmp))
        self.assertEqual(refused, [])
        row = built["rows"]["e0"]
        self.assertEqual(row["pentanomial"], [0, 0, 1, 1, 0])           # pairs worth 1.5 and 1.0
        self.assertEqual(row["rescored_pentanomial"], [0, 1, 0, 1, 0])  # the second pair falls to 0.5
        self.assertEqual(row["clamped_draws"], {"B": 1})
        self.assertLess(row["rescored"]["elo"], row["elo"])

    def test_nodes_a_move_apart_are_flagged_only_where_a_read_equalises_them(self) -> None:
        # A searches 1,000 nodes a move and B 1,050: 5% apart, over the node clock's 3% and under the odds' 7%.
        a_white = '1. e4 {s=0 d=5 t=10ms h=0ms n=1000} e5 {s=0 d=5 t=10ms h=0ms n=1050} 1/2-1/2'
        b_white = '1. e4 {s=0 d=5 t=10ms h=0ms n=1050} e5 {s=0 d=5 t=10ms h=0ms n=1000} 1/2-1/2'
        games = [game(1, 1, "A", "B", "1/2-1/2", a_white), game(2, 1, "B", "A", "1/2-1/2", b_white),
                 game(3, 2, "A", "B", "1/2-1/2", a_white), game(4, 2, "B", "A", "1/2-1/2", b_white)]
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(c210_table, "GAMES", 4):
            for read in ("e0", "e0n", "odds"):
                run(pathlib.Path(tmp), read, games, [0, 4, 0])
            built, refused = table.build(pathlib.Path(tmp))
            text = table.markdown(built)
        self.assertEqual(refused, [])
        self.assertAlmostEqual(built["rows"]["e0n"]["node_ratio"], 1.05)
        self.assertTrue(built["rows"]["e0n"]["nodes_apart"])
        self.assertFalse(built["rows"]["odds"]["nodes_apart"])
        self.assertFalse(built["rows"]["e0"]["nodes_apart"])
        self.assertIn("nodes a move apart", text)

    def test_the_differences_and_the_share_of_the_deficit(self) -> None:
        # frontier: A loses a pair's first game and draws the rest; odds: A wins it instead.
        lost = [game(1, 1, "A", "B", "0-1", WIN.replace("1-0", "0-1")), game(2, 1, "B", "A", "1/2-1/2", DRAW),
                game(3, 2, "A", "B", "1/2-1/2", DRAW), game(4, 2, "B", "A", "1/2-1/2", DRAW)]
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(c210_table, "GAMES", 4):
            run(pathlib.Path(tmp), "frontier", lost, [0, 3, 1])
            run(pathlib.Path(tmp), "odds", four_games(), [1, 3, 0], losses=(0, 2))
            built, refused = table.build(pathlib.Path(tmp))
            text = table.markdown(built)
        self.assertEqual(refused, [])
        gain = built["differences"]["odds less frontier"]
        self.assertAlmostEqual(gain["elo"], built["rows"]["odds"]["elo"] - built["rows"]["frontier"]["elo"])
        self.assertAlmostEqual(gain["share_of_deficit"], 2.0)  # the odds turn the deficit into an equal lead
        self.assertNotIn("e0 less e0n", built["differences"])
        self.assertEqual(built["rows"]["odds"]["lost_on_time"], {"A": 0, "B": 2})
        self.assertIn("| B 2 |", text)

    def test_a_masked_read_gets_its_meter_as_played_and_rescored(self) -> None:
        # e0n: A scores 2.5 of 4. m8n: all four drawn, but B drew one game with K+R against A's lone king.
        masked = [game(1, 1, "A", "B", "1/2-1/2", DRAW), game(2, 1, "B", "A", "1/2-1/2", DRAW),
                  game(3, 2, "A", "B", "1/2-1/2", DRAW),
                  game(4, 2, "B", "A", "1/2-1/2", "1. Kd2 {s=0 d=5 t=10ms h=0ms n=500} 1/2-1/2", fen=KRK)]
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(c210_table, "GAMES", 4):
            run(pathlib.Path(tmp), "e0n", four_games(), [1, 3, 0])
            run(pathlib.Path(tmp), "m8n", masked, [0, 4, 0])
            built, refused = table.build(pathlib.Path(tmp))
            text = table.markdown(built)
        self.assertEqual(refused, [])
        meter = built["meters"]["m8n"]
        self.assertEqual(meter["mask"], 8)
        self.assertAlmostEqual(meter["played"]["elo"], built["rows"]["e0n"]["elo"])  # m8n reads 0 as played
        self.assertGreater(meter["rescored"]["elo"], meter["played"]["elo"])         # and below 0 rescored
        self.assertNotIn("m7n", built["meters"])
        self.assertEqual(built["rows"]["m8n"]["entry"], "BAS-O22")
        self.assertEqual(table.ENTRY["m32n"], "BAS-O23")
        self.assertIn("M(8), e0n less m8n", text)

    def test_an_arm_outside_twenty_to_eighty_percent_is_flagged(self) -> None:
        won = [game(1, 1, "A", "B", "1-0", WIN), game(2, 1, "B", "A", "0-1", WIN.replace("1-0", "0-1")),
               game(3, 2, "A", "B", "1-0", WIN), game(4, 2, "B", "A", "1/2-1/2", DRAW)]
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(c210_table, "GAMES", 4):
            run(pathlib.Path(tmp), "m127n", won, [3, 1, 0])
            built, refused = table.build(pathlib.Path(tmp))
            text = table.markdown(built)
        self.assertEqual(refused, [])
        self.assertTrue(built["rows"]["m127n"]["saturated"])
        self.assertIn("saturated", text)

    def test_a_record_without_time_losses_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(c210_table, "GAMES", 4):
            write_run(pathlib.Path(tmp) / "c511-e0n", four_games(), [1, 3, 0])
            built, refused = table.build(pathlib.Path(tmp))
        self.assertEqual(len(refused), 1)
        self.assertIn("time losses", refused[0])

    def test_a_short_read_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            run(pathlib.Path(tmp), "e0", four_games(), [1, 3, 0])
            status = table.main(["--results", tmp])
            text = (pathlib.Path(tmp) / "c511-table.md").read_text(encoding="utf-8")
        self.assertEqual(status, 1)
        self.assertIn("not 3000 games", text)


if __name__ == "__main__":
    unittest.main()
