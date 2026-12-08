#!/usr/bin/env python3
"""Tests for relational.py: every family on positions counted by hand, the
symmetries the definitions claim, and the counts against the engine's own.

    python tools/texel/test_relational.py

The comparison with the engine needs the traced tuner, named by the
BASILISK_TEXEL environment variable, and is skipped without it.
"""

from __future__ import annotations

import contextlib
import io
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path

import chess
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import relational as rel  # noqa: E402

PAWNS_OWN = "4k3/6pp/8/8/P7/1P6/P7/4K3 w - - 0 1"
PAWNS_FACING = "4k3/3p4/4p1p1/4P3/8/8/8/4K3 w - - 0 1"
WINGS = "2k5/8/1n6/8/8/5N2/8/R5K1 w - - 0 1"

# Every entry is a position, and the family's nonzero cells counted by hand.
BY_HAND = {
    "F1": [(PAWNS_OWN, {"phase slope": 1}),
           (PAWNS_OWN.replace(" w ", " b "), {"phase slope": -1})],
    # a2 a4 b3 against g7 h7, which are g2 h2 in Black's view.
    "F2": [(PAWNS_OWN, {"0 2 4": 1, "1 2 3": 1, "1 3 4": 1, "1 2 2": -1})],
    "F11": [(PAWNS_OWN, {"0 2 0 4": 1, "0 2 1 3": 1, "0 4 1 3": 1, "0 2 1 2": -1}),
            # A central duo is one cell; the d- and e-files mirror into each other.
            ("4k3/8/8/8/3PP3/8/8/4K3 w - - 0 1", {"3 4 4 4": 1}),
            ("4k3/8/8/3P4/4P3/8/8/4K3 w - - 0 1", {"3 4 4 5": 1}),
            ("4k3/8/8/4P3/3P4/8/8/4K3 w - - 0 1", {"3 4 4 5": 1})],
    # e5 against e6, d7 and g6: each read from Black's side, where the sum of
    # the two ranks is the smaller. A ram on 4 and 5 is the same for both sides.
    "F3": [(PAWNS_FACING, {"0 3 4": -1, "1 2 4": -1, "2 3 4": -1}),
           ("4k3/8/8/4p3/4P3/8/8/4K3 w - - 0 1", {}),
           ("4k3/4p3/8/8/4P3/8/8/4K3 w - - 0 1", {"0 2 5": -1})],
    "F12": [(PAWNS_FACING, {"3 3 3 4": -1, "3 2 4 4": -1, "1 3 3 4": -1}),
            # e4 against d5 is its own mirrored swap, so it has no cell; b4
            # against a5 is not.
            ("4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1", {}),
            ("4k3/8/8/p7/1P6/8/8/4K3 w - - 0 1", {"0 4 1 5": -1})],
    # f4 with Ke1, h7 with Kg8; then a7, past both clips.
    "F4": [("6k1/7p/8/8/5P2/8/8/4K3 w - - 0 1", {"file 1 rank +3": 1, "file 1 rank +1": -1}),
           ("6k1/P7/8/8/8/8/8/4K3 w - - 0 1", {"file 4+ rank +4": 1})],
    "F5": [("6k1/7p/8/8/5P2/8/8/4K3 w - - 0 1", {"file 1 rank -2": 1, "file 3 rank -2": -1}),
           ("8/8/8/4P3/5k2/8/8/4K3 w - - 0 1", {"file 1 rank +1": 1})],
    # Nd4 sees 8, Ba1 stops at the knight after 3, Rh1 has 7 up and g1 f1.
    "F6": [("4k3/8/8/8/3N4/8/8/B3K2R w K - 0 1", {"N 8": 1, "B 3": 1, "R 9": 1}),
           ("3qk3/8/8/8/3N4/8/8/B3K2R w K - 0 1", {}),
           # The knight on e4 is pinned on the e-file; the rook on e8 has d8 to
           # b8, f8 to h8, and e7 to e4.
           ("k3r3/8/8/8/4N3/8/8/4K3 w - - 0 1", {"N 0": 1, "R 10": -1})],
    "F7": [("r5k1/8/8/8/8/8/8/1N2K3 w - - 0 1", {"N 3": 1, "R 6": -1})],
    "F8": [("r5k1/8/8/8/8/8/8/1N2K3 w - - 0 1", {"N 5": 1, "R 4": -1})],
    "F9": [("8/8/4k3/8/4K3/8/8/8 w - - 0 1", {"files 0 ranks 2": 1}),
           ("8/8/4k3/8/4K3/8/8/8 b - - 0 1", {"files 0 ranks 2": -1}),
           ("8/8/6k1/8/8/3K4/8/8 b - - 0 1", {"files 3 ranks 3": -1})],
    # d6 before a knight, g4 before the king, a3 behind its own rook.
    "F10": [("8/3n4/3P4/6k1/6P1/p7/r7/4K3 w - - 0 1",
             {"rank 6 their N": 1, "rank 4 their K": 1, "rank 6 ours": -1}),
            # A passer on its third rank, and one with a free square, count nothing.
            ("8/8/8/3P4/6k1/6P1/8/4K3 w - - 0 1", {})],
    # Kg1: the knight on f3 is on its king's wing, the rook on a1 away from it.
    # Kc8: the knight on b6 is b3 in Black's view, turned to g3.
    "F13": [(WINGS, {"N f3": 1, "R h1": -1, "N g3": -1}),
            ("2k5/8/8/8/8/2N2N2/8/6K1 w - - 0 1", {}),
            (WINGS.replace("R5K1", "R2K4").replace("2k5", "4k3"), {})],
    # The same pieces by the other king's wing.
    "F14": [(WINGS, {"N f3": -1, "R h1": 1, "N g3": 1}),
            (WINGS.replace("R5K1", "R2K4").replace("2k5", "4k3"), {})],
    "F15": [("4k3/8/8/8/8/8/4P3/4K3 w - - 0 1", {"P e2": 1}),
            ("3k4/8/8/8/8/8/4P3/4K3 w - - 0 1", {"P e2": 1, "K e1": 1, "K d1": -1}),
            ("3k4/8/8/8/8/8/4P3/4K2Q w - - 0 1", {})],
    "KING_PROTECTOR": [("4k3/8/8/8/8/8/8/N3K2B w - - 0 1", {"N": -4, "B": -3}),
                       ("4k2b/8/8/8/8/8/8/4K3 w - - 0 1", {"B": 3})],
    # d4 supported by c3; c3 alone has no neighbour beside or behind it.
    "CONNECTED": [("4k3/3p4/8/8/3P4/2P5/8/4K3 w - - 0 1", {"rank 4 phalanx 0 opposed 1 support 1": 1}),
                  ("4k3/8/8/8/3PP3/8/8/4K3 w - - 0 1", {"rank 4 phalanx 1 opposed 0 support 0": 2})],
}

LEFT_RIGHT = ("F2", "F3", "F4", "F5", "F7", "F8", "F9", "F11", "F12", "F13", "F14")


def named(fid: str, fen: str) -> dict[str, int]:
    f = rel.family(fid)
    return {f.cells[cell]: n for cell, n in f.counts(rel.Position(fen)).items()}


def random_fens(count: int, seed: int = 7) -> list[str]:
    """Positions from random games: pieces everywhere, queens gone in some."""
    rng = random.Random(seed)
    out = []
    while len(out) < count:
        board = chess.Board()
        for _ in range(rng.randrange(10, 160)):
            moves = list(board.legal_moves)
            if not moves:
                break
            board.push(rng.choice(moves))
        if rng.random() < 0.5:
            for square in board.pieces(chess.QUEEN, True) | board.pieces(chess.QUEEN, False):
                board.remove_piece_at(square)
        out.append(board.fen())
    return out


class ByHand(unittest.TestCase):
    def test_every_family_is_counted_by_hand(self):
        self.assertEqual(set(rel.FAMILIES) - set(BY_HAND), set())
        for fid, cases in BY_HAND.items():
            self.assertTrue(any(expected for _, expected in cases), fid)
            for fen, expected in cases:
                with self.subTest(family=fid, fen=fen):
                    self.assertEqual(named(fid, fen), expected)

    def test_a_bad_fen_is_refused(self):
        for fen in ("8/8/8/8/8/8/8/4K3 w - - 0 1", "4k3/8/8/8/8/8/8/4K3 x - - 0 1"):
            with self.assertRaises(ValueError):
                rel.Position(fen)


class Cells(unittest.TestCase):
    def test_free_cells(self):
        # On one file two pawns cannot share a rank: 12 cells there, not 15.
        want = {"F1": 1, "F2": 57, "F3": 12 + 15 + 15, "F4": 35, "F5": 35, "F6": 38, "F7": 32, "F8": 32,
                "F9": 60, "F10": 24, "F11": 297, "F12": 4 * 12 + 3 * 36 + 15 + 3 * 36, "F13": 128,
                "F14": 128, "F15": 48 + 4 * 64}
        self.assertEqual({fid: len(f.cells) for fid, f in rel.FAMILIES.items()}, want)
        for f in (*rel.FAMILIES.values(), *rel.CONTROLS.values()):
            self.assertEqual(len(set(f.cells)), len(f.cells), f.fid)
        self.assertEqual({fid: f.slots for fid, f in rel.FAMILIES.items() if fid in ("F3", "F10", "F12", "F15")},
                         {"F3": 84, "F10": 44, "F12": 558, "F15": 608})
        self.assertEqual(sum(f.slots for f in rel.FAMILIES.values()), 2919)

    def test_every_pair_cell_is_reachable(self):
        for grid, cells in ((rel.OWN_PAIR, rel.OWN_PAIR_CELLS), (rel.OWN_FILES, rel.OWN_FILES_CELLS),
                            (rel.ENEMY_PAIR, rel.ENEMY_PAIR_CELLS), (rel.ENEMY_FILES, rel.ENEMY_FILES_CELLS)):
            seen = {hit[0] for row in grid for hit in row if hit}
            self.assertEqual(seen, set(range(len(cells))))

    def test_paired_cells_cancel(self):
        # A pair seen from the other side is the same slot with the opposite
        # sign, so the two sides' counts are one count.
        for grid in (rel.ENEMY_PAIR, rel.ENEMY_FILES):
            zero = live = 0
            for a, b in rel.near_pawn_pairs():
                mine, swapped = grid[a][b], grid[b ^ 56][a ^ 56]
                if mine is None:
                    self.assertIsNone(swapped)
                    zero += 1
                else:
                    self.assertEqual(swapped, (mine[0], -mine[1]))
                    live += 1
            self.assertTrue(zero and live)

    def test_the_wider_pair_tables_nest_the_narrow_ones(self):
        for wide, narrow in ((rel.OWN_FILES, rel.OWN_PAIR), (rel.ENEMY_FILES, rel.ENEMY_PAIR)):
            into: dict[int, set] = {}
            for a, b in rel.near_pawn_pairs():
                if wide[a][b]:
                    cell, sign = wide[a][b]
                    hit = narrow[a][b]
                    into.setdefault(cell, set()).add((hit[0], hit[1] * sign) if hit else None)
                else:
                    self.assertIsNone(narrow[a][b])
            self.assertTrue(all(len(target) == 1 for target in into.values()))

    def test_a_nested_family_shares_its_control(self):
        for f in rel.FAMILIES.values():
            self.assertTrue(f.control, f.fid)
            self.assertEqual(len(set(f.control)), len(f.control))
            if f.nests:
                self.assertEqual(rel.FAMILIES[f.nests].placement, f.placement)
                self.assertEqual(rel.FAMILIES[f.nests].control, f.control)

    def test_held_families_are_read_only_by_name(self):
        self.assertEqual({fid for fid, f in rel.FAMILIES.items() if f.held}, {"F13", "F14"})
        self.assertEqual(len(rel.families_read()), 13)
        self.assertEqual(rel.families_read(("F13",)), [f for f in rel.FAMILIES if f != "F14"])
        for wrong in ("F2", "F99"):
            with self.assertRaises(ValueError):
                rel.families_read((wrong,))

    def test_the_copies_are_the_enemy_king_in_the_endgame(self):
        f = rel.FAMILIES["F10"]
        self.assertEqual(sorted((half, f.cells[cell]) for half, cell in f.copies),
                         [("eg", f"rank {r} their K") for r in range(4, 8)])

    def test_a_levelled_run_holds_every_unit_once(self):
        # What the anchor rests on: the cells of a run sum to a quantity that
        # does not depend on where the units stand.
        units = {
            "F4": lambda p, r: len(p.white.ours[rel.P]) - len(p.black.ours[rel.P]),
            "F5": lambda p, r: len(p.white.ours[rel.P]) - len(p.black.ours[rel.P]),
            "F6": lambda p, r: (len(p.white.ours[rel.N + r]) - len(p.black.ours[rel.N + r])) * p.queenless,
            "F7": lambda p, r: len(p.white.ours[rel.N + r]) - len(p.black.ours[rel.N + r]),
            "F8": lambda p, r: len(p.white.ours[rel.N + r]) - len(p.black.ours[rel.N + r]),
            "F9": lambda p, r: 1 if p.white_to_move else -1,
            "F15": lambda p, r: 0,
        }
        self.assertEqual({fid for fid, f in rel.FAMILIES.items() if f.levels}, set(units))
        for fid, unit in units.items():
            f = rel.FAMILIES[fid]
            held = [c for run in f.levels for c in run]
            self.assertEqual(len(set(held)), len(held))
            if fid == "F15":
                self.assertEqual({f.cells[c][0] for c in held}, {"K"})
                self.assertEqual(len(held), 64)
            else:
                self.assertEqual(sorted(held), list(range(len(f.cells))))
            for fen in Symmetry.fens[:100]:
                pos = rel.Position(fen)
                row = f.counts(pos)
                for i, run in enumerate(f.levels):
                    self.assertEqual(sum(row.get(c, 0) for c in run), unit(pos, i), (fid, fen))

    def test_a_cell_both_sides_fill_is_seen(self):
        # a2 b2 against a7 b7: one duo a side, which nets to nothing.
        pos = rel.Position("4k3/pp6/8/8/8/8/PP6/4K3 w - - 0 1")
        f = rel.FAMILIES["F2"]
        self.assertEqual(f.counts(pos), {})
        self.assertEqual({f.cells[c]: n for c, n in f.seen(pos).items()}, {"1 2 2": 0})
        # A piece and its mirror on one side fill nothing.
        f = rel.FAMILIES["F13"]
        self.assertEqual(f.seen(rel.Position("2k5/8/8/8/8/2N2N2/8/6K1 w - - 0 1")), {})


class Symmetry(unittest.TestCase):
    fens = random_fens(300)

    def test_a_colour_mirrored_position_gives_the_negated_row(self):
        for fid in (*rel.FAMILIES, *rel.CONTROLS):
            f, live = rel.family(fid), 0
            for fen in self.fens:
                row = f.counts(rel.Position(fen))
                mirrored = f.counts(rel.Position(chess.Board(fen).mirror().fen()))
                self.assertEqual(mirrored, {cell: -n for cell, n in row.items()}, (fid, fen))
                live += bool(row)
            self.assertGreater(live, 20, fid)

    def test_a_left_right_mirrored_position_gives_the_same_row(self):
        for fid in LEFT_RIGHT:
            f = rel.family(fid)
            for fen in self.fens:
                board = chess.Board(fen)
                flipped = board.transform(chess.flip_horizontal)
                self.assertEqual(f.counts(rel.Position(flipped.fen())), f.counts(rel.Position(fen)), (fid, fen))

    def test_the_piece_square_family_turns_with_the_board(self):
        # The one that must not be symmetric: the test above could not fail otherwise.
        f = rel.family("F15")
        different = 0
        for fen in self.fens:
            flipped = chess.Board(fen).transform(chess.flip_horizontal)
            different += f.counts(rel.Position(flipped.fen())) != f.counts(rel.Position(fen))
        self.assertGreater(different, 20)


class Rows(unittest.TestCase):
    def rows_file(self, directory: Path, fens: list[str]) -> Path:
        path = directory / "rows.csv"
        lines = ["# basilisk-texel-rows-v1 validation", "fen,result,game_id,start_id,ply,phase"]
        lines += [f"{fen},0.5,{i:016x},{i:016x},10,12" for i, fen in enumerate(fens)]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        return path

    def test_counts_follow_the_dumped_lines(self):
        fens = [case[0] for case in BY_HAND["F2"] + BY_HAND["F4"] + BY_HAND["F11"]]
        with tempfile.TemporaryDirectory() as tmp:
            rows = self.rows_file(Path(tmp), fens)
            lines = np.array([3, 5, 6], dtype=np.int32)     # the tuner left line 4 out
            counts = rel.count_rows(rows, lines, ("F2",), jobs=1)["F2"]
            self.assertEqual(len(counts), 3)
            for i, fen in enumerate((fens[0], fens[2], fens[3])):
                part = slice(counts.start[i], counts.start[i + 1])
                got = dict(zip(counts.cell[part].tolist(), counts.count[part].tolist()))
                self.assertEqual(got, rel.family("F2").seen(rel.Position(fen)))
            with self.assertRaises(ValueError):
                rel.count_rows(rows, np.array([3, 999], dtype=np.int32), ("F2",), jobs=1)

    def test_saved_counts_are_refused_for_other_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = self.rows_file(Path(tmp), [PAWNS_OWN, PAWNS_FACING])
            lines = np.array([3, 4], dtype=np.int32)
            meta = rel.identity(rows, lines)
            rel.save_counts(Path(tmp) / "out", "F2", rel.count_rows(rows, lines, ("F2",), jobs=1)["F2"], meta)
            self.assertEqual(len(rel.load_counts(Path(tmp) / "out", "F2", meta)), 2)
            with self.assertRaises(ValueError):
                rel.load_counts(Path(tmp) / "out", "F2", rel.identity(rows, lines[:1]))


@unittest.skipUnless(os.environ.get("BASILISK_TEXEL"), "BASILISK_TEXEL names no traced tuner")
class AgainstTheEngine(unittest.TestCase):
    tuner = Path(os.environ.get("BASILISK_TEXEL", ""))

    def check(self, fens):
        with tempfile.TemporaryDirectory() as tmp:
            rows = Rows().rows_file(Path(tmp), fens)
            text = io.StringIO()
            with contextlib.redirect_stdout(text):
                status = rel.check(self.tuner, rows, 0)
        return status, text.getvalue()

    def test_the_counts_are_the_engines(self):
        status, text = self.check(random_fens(400, seed=11))
        self.assertEqual(status, 0, text)

    def test_a_wrong_count_is_caught(self):
        f = rel.CONTROLS["KING_PROTECTOR"]
        broken = rel.Family(f.fid, f.name, f.cells, rel.count_tempo, f.placement, control=f.control)
        rel.CONTROLS["KING_PROTECTOR"] = broken
        try:
            status, text = self.check(random_fens(100, seed=12))
        finally:
            rel.CONTROLS["KING_PROTECTOR"] = f
        self.assertEqual(status, 1, text)

    def test_the_tail_dump_is_the_row_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            fens = random_fens(400, seed=13)
            rows = Rows().rows_file(Path(tmp), fens)
            tail_path, lines_path = Path(tmp) / "t.bin", Path(tmp) / "l.txt"
            rel.run_tuner(self.tuner, "--dump-tail", str(rows), str(tail_path))
            rel.run_tuner(self.tuner, "--dump-row-lines", str(rows), str(lines_path))
            tail = np.fromfile(tail_path, rel.TAIL)
            lines = np.loadtxt(lines_path, dtype=np.int64)
            with self.assertRaises(RuntimeError):
                rel.run_tuner(self.tuner, "--dump-columns", str(rows), str(tail_path), "NoSuchGroup")
        np.testing.assert_array_equal(tail["line"], lines[:, 0])
        np.testing.assert_array_equal(tail["played"], lines[:, 1])
        np.testing.assert_array_equal(tail["exit"] > 0, lines[:, 2])
        one = tail["exit"] == 1
        self.assertTrue(one.any() and not one.all())
        self.assertTrue((tail["second"][one] == 0).all())
        np.testing.assert_array_equal(tail["second"][~one], tail["first"][~one])
        self.assertTrue((tail["served"] >= 0).all())


if __name__ == "__main__":
    unittest.main()
