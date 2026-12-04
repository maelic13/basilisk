from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import endgame_search_occurrence as occ  # noqa: E402

PAWN_ENDING = "8/8/4k3/8/8/4K3/4P3/8 w - -"
SEVEN = "4k3/ppp5/8/8/8/8/PP6/4K3 w - - 0 1"
EIGHT = "4k3/ppp5/8/8/8/8/PPP5/4K3 w - - 0 1"
TEN = "4k3/pppp4/8/8/8/8/PPPP4/4K3 w - - 0 1"


class RootTests(unittest.TestCase):
    def test_an_epd_lines_operations_give_way_to_counters(self):
        self.assertEqual(occ.root_fen(PAWN_ENDING + ' bm e4; id "x";'), PAWN_ENDING + " 0 1")
        self.assertEqual(occ.root_fen(PAWN_ENDING), PAWN_ENDING + " 0 1")

    def test_a_fen_line_keeps_its_counters(self):
        self.assertEqual(occ.root_fen(PAWN_ENDING + " 12 40"), PAWN_ENDING + " 12 40")
        self.assertEqual(occ.root_fen(PAWN_ENDING + " 12 40;"), PAWN_ENDING + " 12 40")

    def test_men_counts_every_piece_and_nothing_else(self):
        self.assertEqual(occ.men(PAWN_ENDING + " 0 1"), 3)
        self.assertEqual(occ.men("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"), 32)


class SplitTests(unittest.TestCase):
    def test_only_roots_above_the_census_are_read(self):
        per_root = [
            (PAWN_ENDING + " 0 1", {"KPK": 1000, "KRPKR": 7}),
            (TEN, {"KPK": 30, "KRPKR": 5}),
            (EIGHT, {"KPK": 10}),
        ]
        big, spread = occ.split_by_root(per_root, ["KPK", "KRPKR", "KQKR"])
        self.assertEqual(big, 2)
        self.assertEqual(spread["KPK"], {"count_big_roots": 40, "big_roots_with": 2, "top_root_share": 0.75})
        self.assertEqual(spread["KRPKR"], {"count_big_roots": 5, "big_roots_with": 1, "top_root_share": 1.0})
        self.assertEqual(spread["KQKR"], {"count_big_roots": 0, "big_roots_with": 0, "top_root_share": 0.0})

    def test_a_root_of_exactly_the_census_size_is_not_above_it(self):
        big, spread = occ.split_by_root([(SEVEN, {"KPK": 9}), (EIGHT, {"KPK": 1})], ["KPK"])
        self.assertEqual((occ.men(SEVEN), occ.men(EIGHT)), (7, 8))
        self.assertEqual(big, 1)
        self.assertEqual(spread["KPK"]["count_big_roots"], 1)


if __name__ == "__main__":
    unittest.main()
