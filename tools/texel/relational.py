#!/usr/bin/env python3
"""Relational families: cell counts from a FEN, for the static screen.

A family is a table indexed by a relation between two things on the board (two
pawns, a pawn and a king, a piece and its king's wing). This module counts, for
one position, how often each of a family's cells occurs: White's count less
Black's. The engine has none of these terms; tools/texel/relational_screen.py
asks whether it should.

Each family is an entry of ``FAMILIES``: its cells, how they are counted, where
in the evaluation the term would stand (its placement), its estimated cost and
its line, the existing slots that control it and the family it nests. The cells are
enumerated from the definition over the whole board, never from a written
count, so ``cells`` prints what the definition says:

    python tools/texel/relational.py cells
    python tools/texel/relational.py check --tuner EXE --rows rows.csv
    python tools/texel/relational.py extract --rows rows.csv --tail rows.tail --out DIR

``check`` compares this module with the engine where the engine counts the same
thing: two existing groups (``CONTROLS``), the mobility counts without queens
and the passers' ranks, against the tuner's own coefficients on every row of a
file. Exit status 1 is a difference, 2 a harness error.

``CONTROLS`` are existing terms written the way a family is. The screen's
method gates offer them as if they were new, to show that a known term is found
at its size.

Every side is counted in its own view: its squares with rank 1 at home, its
pawns moving up. A colour-mirrored position therefore gives the negated counts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing
import os
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from itertools import islice
from pathlib import Path

import chess
import numpy as np

# The tuner's --dump-tail and --dump-columns records (tools/texel/tuner.cpp).
TAIL = np.dtype([("line", "<i4"), ("played", "<i4"), ("exit", "<i4"), ("ph", "<i4"),
                 ("first", "<f8", (2,)), ("second", "<f8", (2,)), ("served", "<f8")])
COLUMN = np.dtype([("row", "<u4"), ("slot", "<u4"), ("value", "<f4")])

P, N, B, R, Q, K = range(6)
LETTERS = "PNBRQK"
ALL64 = (1 << 64) - 1
FILE_A = 0x0101010101010101
NOT_A, NOT_H = ~FILE_A & ALL64, ~(FILE_A << 7) & ALL64
LOW_RANKS = 0xFF00 | 0xFF0000          # ranks 2 and 3 in the side's own view

PAWN_SQUARES = range(8, 56)


def file_of(s: int) -> int:
    return s & 7


def rank_of(s: int) -> int:
    """1 to 8, in the view the square is given in."""
    return (s >> 3) + 1


# ---------------------------------------------------------------------------
# The position
# ---------------------------------------------------------------------------
class Side:
    """One side's view: ours and theirs by piece type, as squares and boards."""
    __slots__ = ("sign", "to_move", "ours", "theirs", "our_king", "their_king", "_passers")

    def __init__(self, sign, to_move, ours, theirs):
        self.sign, self.to_move, self.ours, self.theirs = sign, to_move, ours, theirs
        self.our_king, self.their_king = ours[K][0], theirs[K][0]
        self._passers = None

    def passers(self) -> list[int]:
        if self._passers is None:
            self._passers = passed_pawns(bits(self.ours[P]), bits(self.theirs[P]), self.ours[P])
        return self._passers


class Position:
    __slots__ = ("white", "black", "white_to_move", "queenless")

    def __init__(self, fen: str):
        board, turn = fen.split(" ", 2)[:2]
        white: list[list[int]] = [[] for _ in range(6)]
        black: list[list[int]] = [[] for _ in range(6)]
        square = 56
        for ch in board:
            if ch == "/":
                square -= 16
            elif ch in "12345678":
                square += int(ch)
            else:
                i = LETTERS.find(ch)
                if i >= 0:
                    white[i].append(square)
                else:
                    black[LETTERS.index(ch.upper())].append(square)
                square += 1
        if len(white[K]) != 1 or len(black[K]) != 1 or turn not in ("w", "b"):
            raise ValueError(f"not a position: {fen}")
        self.white_to_move = turn == "w"
        self.queenless = not white[Q] and not black[Q]
        flip = [[[s ^ 56 for s in squares] for squares in side] for side in (white, black)]
        self.white = Side(1, self.white_to_move, white, black)
        self.black = Side(-1, not self.white_to_move, flip[1], flip[0])

    def sides(self) -> tuple[Side, Side]:
        return self.white, self.black


def bits(squares) -> int:
    out = 0
    for s in squares:
        out |= 1 << s
    return out


def pawn_attacks(pawns: int) -> int:
    return ((pawns & NOT_A) << 7 | (pawns & NOT_H) << 9) & ALL64


def down_attacks(pawns: int) -> int:
    """Their pawns' attacks in our view."""
    return (pawns & NOT_A) >> 9 | (pawns & NOT_H) >> 7


def _forward_ranks(s: int) -> int:
    return ALL64 << (8 * (s >> 3) + 8) & ALL64


def _adjacent(s: int) -> int:
    f = FILE_A << (s & 7)
    return (f & NOT_A) >> 1 | (f & NOT_H) << 1 & ALL64


FORWARD = [_forward_ranks(s) for s in range(64)]
ADJACENT = [_adjacent(s) for s in range(64)]
FORWARD_FILE = [FORWARD[s] & FILE_A << (s & 7) for s in range(64)]
PASSED_SPAN = [FORWARD[s] & (ADJACENT[s] | FILE_A << (s & 7)) for s in range(64)]
PAWN_ATTACK = [pawn_attacks(1 << s) for s in range(64)]
RANK = [0xFF << (8 * (s >> 3)) for s in range(64)]


def passed_pawns(ours: int, theirs: int, squares) -> list[int]:
    """Our passers as the engine's pawn family finds them, in our view."""
    their_double = (theirs & NOT_A) >> 9 & (theirs & NOT_H) >> 7
    out = []
    for s in squares:
        up = s + 8
        blocked = theirs & 1 << up
        stoppers = theirs & PASSED_SPAN[s]
        lever = theirs & PAWN_ATTACK[s]
        lever_push = theirs & PAWN_ATTACK[up]
        neighbours = ours & ADJACENT[s]
        phalanx = neighbours & RANK[s]
        support = neighbours & RANK[s - 8]
        passed = (stoppers == lever
                  or (not stoppers ^ lever_push and phalanx.bit_count() >= lever_push.bit_count())
                  or (stoppers == blocked and s >= 32
                      and bool(support << 8 & ~(theirs | their_double))))
        if passed and not FORWARD_FILE[s] & ours:
            out.append(s)
    return out


# ---------------------------------------------------------------------------
# Cells
# ---------------------------------------------------------------------------
def orbit_table(pairs, images) -> tuple[list[str], dict[tuple[int, int], tuple[int, int]]]:
    """The free cells of a symmetric relation, and each pair's cell and sign.

    ``images(a, b)`` yields a pair's equivalent keys with a sign. The cell is
    the smallest key of the orbit. A key that is its own image with the
    opposite sign is identically zero, and has no cell.
    """
    chosen: dict[tuple[int, int], tuple] = {}
    for pair in pairs:
        signs: dict[tuple, set[int]] = {}
        for key, sign in images(*pair):
            signs.setdefault(key, set()).add(sign)
        key = min(signs)
        if len(signs[key]) == 1:
            chosen[pair] = (key, next(iter(signs[key])))
    keys = sorted({key for key, _ in chosen.values()})
    index = {key: i for i, key in enumerate(keys)}
    return ([" ".join(map(str, key)) for key in keys],
            {pair: (index[key], sign) for pair, (key, sign) in chosen.items()})


def as_grid(table) -> list[list[tuple[int, int] | None]]:
    grid: list[list[tuple[int, int] | None]] = [[None] * 64 for _ in range(64)]
    for (a, b), value in table.items():
        grid[a][b] = value
    return grid


def near_pawn_pairs() -> Iterator[tuple[int, int]]:
    for a in PAWN_SQUARES:
        for b in PAWN_SQUARES:
            if a != b and abs(file_of(a) - file_of(b)) <= 2:
                yield a, b


def _own_pair(a, b):
    """F2: two own pawns by file distance and both ranks, the pair unordered."""
    d = abs(file_of(a) - file_of(b))
    lo, hi = sorted((rank_of(a), rank_of(b)))
    yield (d, lo, hi), 1


def _own_pair_files(a, b):
    """F11: F2 with the files kept; a pair and its left-right mirror are one."""
    for x, y in ((a, b), (a ^ 7, b ^ 7)):
        first, second = sorted(((file_of(x), rank_of(x)), (file_of(y), rank_of(y))))
        yield first + second, 1


def _enemy_pair(a, b):
    """F3: our pawn a and theirs b, both in our view, and the same pair from
    the other side with the opposite sign."""
    d, r, q = abs(file_of(a) - file_of(b)), rank_of(a), rank_of(b)
    yield (d, r, q), 1
    yield (d, 9 - q, 9 - r), -1


def _enemy_pair_files(a, b):
    """F12: F3 with the files kept, under the mirror and the side swap."""
    for x, y in ((a, b), (a ^ 7, b ^ 7)):
        yield (file_of(x), rank_of(x), file_of(y), rank_of(y)), 1
        yield (file_of(y), 9 - rank_of(y), file_of(x), 9 - rank_of(x)), -1


OWN_PAIR_CELLS, _t = orbit_table(near_pawn_pairs(), _own_pair)
OWN_PAIR = as_grid(_t)
OWN_FILES_CELLS, _t = orbit_table(near_pawn_pairs(), _own_pair_files)
OWN_FILES = as_grid(_t)
ENEMY_PAIR_CELLS, _t = orbit_table(near_pawn_pairs(), _enemy_pair)
ENEMY_PAIR = as_grid(_t)
ENEMY_FILES_CELLS, _t = orbit_table(near_pawn_pairs(), _enemy_pair_files)
ENEMY_FILES = as_grid(_t)

KING_PAWN_CELLS = [f"file {f}{'+' if f == 4 else ''} rank {r:+d}" for f in range(5) for r in range(-2, 5)]
KING_PAWN = [[min(abs(file_of(k) - file_of(p)), 4) * 7 + min(max(rank_of(p) - rank_of(k), -2), 4) + 2
              for p in range(64)] for k in range(64)]

PIECES = (N, B, R, Q)
PIECE_FILE_CELLS = [f"{LETTERS[pt]} {d}" for pt in PIECES for d in range(8)]
MOB_SIZE = {N: 9, B: 14, R: 15}
MOB_BASE = {N: 0, B: 9, R: 23}
MOBILITY_CELLS = [f"{LETTERS[pt]} {m}" for pt in (N, B, R) for m in range(MOB_SIZE[pt])]

_KINGS = sorted({(abs(file_of(a) - file_of(b)), abs(rank_of(a) - rank_of(b)))
                 for a in range(64) for b in range(64)
                 if max(abs(file_of(a) - file_of(b)), abs(rank_of(a) - rank_of(b))) >= 2})
OPPOSITION_CELLS = [f"files {f} ranks {r}" for f, r in _KINGS]
_KINGS_INDEX = {key: i for i, key in enumerate(_KINGS)}

BLOCKERS = ("their N", "their B", "their R", "their Q", "their K", "ours")
BLOCKER_CELLS = [f"rank {r} {who}" for r in range(4, 8) for who in BLOCKERS]

WING_CELLS = [f"{LETTERS[pt]} {chess.square_name(s)}" for pt in PIECES for s in range(64) if file_of(s) >= 4]
_WING_INDEX = {s: i for i, s in enumerate(s for s in range(64) if file_of(s) >= 4)}


def _wing(king: int) -> list[tuple[int, int] | None]:
    """A square's cell and sign for a king: files turned so that the king's
    wing is the kingside, and the half away from it the mirror's negative."""
    f = file_of(king)
    if f in (3, 4):
        return [None] * 64
    out: list[tuple[int, int] | None] = []
    for s in range(64):
        t = s ^ 7 if f < 3 else s
        out.append((_WING_INDEX[t], 1) if file_of(t) >= 4 else (_WING_INDEX[t ^ 7], -1))
    return out


WING = [_wing(k) for k in range(64)]

_PSQT_PIECES = (P, N, B, R, K)
_PSQT_KEYS = [(pt, s) for pt in _PSQT_PIECES for s in (PAWN_SQUARES if pt == P else range(64))]
PSQT_CELLS = [f"{LETTERS[pt]} {chess.square_name(s)}" for pt, s in _PSQT_KEYS]
_PSQT_INDEX = {key: i for i, key in enumerate(_PSQT_KEYS)}

CONNECTED_CELLS = [f"rank {r} phalanx {ph} opposed {op} support {sup}"
                   for r in range(2, 8) for ph in (0, 1) for op in (0, 1) for sup in range(3)]


# ---------------------------------------------------------------------------
# Counting: each function adds (cell, count, side) triples. The count is signed,
# White less Black; the side is 1 for White's and -1 for Black's, and only tells
# a cell that both sides fill from one that neither does.
# ---------------------------------------------------------------------------
Add = Callable[[int, int, int], None]


def count_tempo(pos: Position, add: Add) -> None:
    sign = 1 if pos.white_to_move else -1
    add(0, sign, sign)


def _count_own_pairs(grid):
    def count(pos: Position, add: Add) -> None:
        for side in pos.sides():
            pawns, sign = side.ours[P], side.sign
            for i, a in enumerate(pawns):
                row = grid[a]
                for b in pawns[i + 1:]:
                    hit = row[b]
                    if hit:
                        add(hit[0], sign, sign)
    return count


def _count_enemy_pairs(grid):
    # One pass in White's view: Black's is the same pair with the opposite sign,
    # which is the same slot.
    def count(pos: Position, add: Add) -> None:
        theirs = pos.white.theirs[P]
        for a in pos.white.ours[P]:
            row = grid[a]
            for b in theirs:
                hit = row[b]
                if hit:
                    add(*hit, hit[1])
    return count


def count_king_pawn_own(pos: Position, add: Add) -> None:
    for side in pos.sides():
        row = KING_PAWN[side.our_king]
        for p in side.ours[P]:
            add(row[p], side.sign, side.sign)


def count_king_pawn_enemy(pos: Position, add: Add) -> None:
    for side in pos.sides():
        row = KING_PAWN[side.their_king]
        for p in side.ours[P]:
            add(row[p], side.sign, side.sign)


def _diagonal(s: int, occ: int) -> int:
    return chess.BB_DIAG_ATTACKS[s][chess.BB_DIAG_MASKS[s] & occ]


def _straight(s: int, occ: int) -> int:
    return (chess.BB_RANK_ATTACKS[s][chess.BB_RANK_MASKS[s] & occ]
            | chess.BB_FILE_ATTACKS[s][chess.BB_FILE_MASKS[s] & occ])


def mobility(side: Side) -> Iterator[tuple[int, int]]:
    """Each knight's, bishop's and rook's mobility as the engine counts it, for
    a board with no queen."""
    ours, theirs, king = side.ours, side.theirs, side.our_king
    our_pawns = bits(ours[P])
    occupied = bits(s for squares in (*ours, *theirs) for s in squares)
    # What alone stands between our king and an aligned slider of theirs.
    snipers = (_diagonal(king, 0) & bits(theirs[B])) | (_straight(king, 0) & bits(theirs[R]))
    screen = occupied ^ snipers
    blockers = 0
    for s in chess.scan_forward(snipers):
        between = chess.between(king, s) & screen
        if between.bit_count() == 1:
            blockers |= between
    immobile = our_pawns & (occupied >> 8 | LOW_RANKS)
    area = ~(immobile | 1 << king | blockers | down_attacks(bits(theirs[P]))) & ALL64
    our_rooks = bits(ours[R])
    for pt in (N, B, R):
        for s in ours[pt]:
            att = (chess.BB_KNIGHT_ATTACKS[s] if pt == N else
                   _diagonal(s, occupied) if pt == B else _straight(s, occupied ^ our_rooks))
            if blockers >> s & 1:
                att &= chess.BB_RAYS[king][s]
            yield pt, (att & area).bit_count()


def count_mobility_queenless(pos: Position, add: Add) -> None:
    if pos.queenless:
        for side in pos.sides():
            for pt, m in mobility(side):
                add(MOB_BASE[pt] + m, side.sign, side.sign)


def count_piece_king_own(pos: Position, add: Add) -> None:
    for side in pos.sides():
        f = file_of(side.our_king)
        for i, pt in enumerate(PIECES):
            for s in side.ours[pt]:
                add(8 * i + abs(file_of(s) - f), side.sign, side.sign)


def count_piece_king_enemy(pos: Position, add: Add) -> None:
    for side in pos.sides():
        f = file_of(side.their_king)
        for i, pt in enumerate(PIECES):
            for s in side.ours[pt]:
                add(8 * i + abs(file_of(s) - f), side.sign, side.sign)


def count_opposition(pos: Position, add: Add) -> None:
    a, b = pos.white.our_king, pos.white.their_king
    cell = _KINGS_INDEX[abs(file_of(a) - file_of(b)), abs(rank_of(a) - rank_of(b))]
    sign = 1 if pos.white_to_move else -1
    add(cell, sign, sign)


def count_passer_blocker(pos: Position, add: Add) -> None:
    # A passer behind an enemy pawn has no cell, so the engine's test of such a
    # candidate's helpers is not needed here.
    for side in pos.sides():
        for s in side.passers():
            if s < 24:
                continue
            up = s + 8
            who = None
            for i, pt in enumerate((N, B, R, Q, K)):
                if up in side.theirs[pt]:
                    who = i
                    break
            else:
                if any(up in side.ours[pt] for pt in (N, B, R, Q, K)):
                    who = 5
            if who is not None:
                add((rank_of(s) - 4) * 6 + who, side.sign, side.sign)


def _count_wing(enemy: bool):
    def count(pos: Position, add: Add) -> None:
        for side in pos.sides():
            row = WING[side.their_king if enemy else side.our_king]
            if row[0] is None:
                continue
            for i, pt in enumerate(PIECES):
                for s in side.ours[pt]:
                    cell, sign = row[s]
                    add(32 * i + cell, sign * side.sign, side.sign)
    return count


def count_psqt_queenless(pos: Position, add: Add) -> None:
    if pos.queenless:
        for side in pos.sides():
            for pt in _PSQT_PIECES:
                for s in side.ours[pt]:
                    add(_PSQT_INDEX[pt, s], side.sign, side.sign)


def count_king_protector(pos: Position, add: Add) -> None:
    for side in pos.sides():
        for i, pt in enumerate((N, B)):
            for s in side.ours[pt]:
                add(i, -side.sign * chess.square_distance(side.our_king, s), side.sign)


def count_connected(pos: Position, add: Add) -> None:
    for side in pos.sides():
        ours, theirs = bits(side.ours[P]), bits(side.theirs[P])
        for s in side.ours[P]:
            neighbours = ours & ADJACENT[s]
            phalanx = bool(neighbours & RANK[s])
            support = (neighbours & RANK[s - 8]).bit_count()
            if phalanx or support:
                opposed = bool(theirs & FORWARD_FILE[s])
                add((((s >> 3) - 1) * 4 + phalanx * 2 + opposed) * 3 + support, side.sign, side.sign)


# ---------------------------------------------------------------------------
# The registry
# ---------------------------------------------------------------------------
MG, EG = "mg", "eg"
BOTH = (MG, EG)


@dataclass(frozen=True)
class Family:
    """One table. ``placement`` names the tail weight its counts take
    (``tail_weights`` in relational_screen.py): ``first`` before the first lazy
    exit, ``second`` between the two, ``served`` where the tempo enters, and
    ``served_phase``, the same times (ph - 64) / 64. A served family has one
    value a cell, the others one for each of ``halves``.

    ``control`` is the existing groups that hold part of what the table would
    say: the screen frees them with and without the family. ``levels`` are runs
    of cells of which every counted unit fills exactly one; each is fitted with
    its count-weighted sum at zero, so it cannot carry a piece's value or a
    tempo. ``copies`` are (half, cell) pairs that repeat an existing slot and
    are not fitted. A ``held`` family is built and tested but read only when it
    is named: it waits for a ruling on whether the form is allowed."""
    fid: str
    name: str
    cells: list[str]
    count: Callable[[Position, Add], None]
    placement: str
    halves: tuple[str, ...] = BOTH
    cost_ns: float = 0.0
    line: float = 2.0e-5
    control: tuple[str, ...] = ()
    nests: str | None = None
    levels: tuple[range, ...] = ()
    copies: frozenset[tuple[str, int]] = frozenset()
    held: bool = False

    @property
    def slots(self) -> int:
        return len(self.cells) * len(self.halves) - len(self.copies)

    def seen(self, pos: Position) -> dict[int, int]:
        """White's count less Black's of every cell that either side fills."""
        net: dict[int, int] = {}
        sided: dict[tuple[int, int], int] = {}

        def add(cell: int, n: int, side: int) -> None:
            net[cell] = net.get(cell, 0) + n
            sided[cell, side] = sided.get((cell, side), 0) + n
        self.count(pos, add)
        return {cell: n for cell, n in net.items()
                if n or sided.get((cell, 1), 0) or sided.get((cell, -1), 0)}

    def counts(self, pos: Position) -> dict[int, int]:
        return {cell: n for cell, n in self.seen(pos).items() if n}


def pair(*names: str) -> tuple[str, ...]:
    return tuple(f"{name}{half}" for name in names for half in ("Mg", "Eg"))


def pst(*pieces: str) -> tuple[str, ...]:
    return tuple(f"Pst{half}{piece}" for piece in pieces for half in ("Mg", "Eg"))


FOUR = ("Knight", "Bishop", "Rook", "Queen")
OWN_PAIR_CONTROL = (*pair("Connected", "Isolated", "Backward", "Doubled", "WeakUnopposed", "WeakLever"),
                    *pst("Pawn"))
ENEMY_PAIR_CONTROL = (*pair("BlockedPawn", "WeakLever", "WeakUnopposed", "Backward", "Doubled", "Connected"),
                      "UnblockedStorm", *pair("BlockedStorm", "PassedRank", "PassedFile"), *pst("Pawn"))
OWN_KING_CONTROL = (*pair("KingProtector", "TrappedRook"), *pst(*FOUR, "King"))
ENEMY_KING_CONTROL = (*pair("RookOnKingRing", "BishopOnKingRing", "FlankAttacks"), *pst(*FOUR, "King"))
BY_PIECE = tuple(range(8 * i, 8 * i + 8) for i in range(4))

FAMILIES: dict[str, Family] = {f.fid: f for f in (
    Family("F1", "TEMPO_NPM", ["phase slope"], count_tempo, "served_phase", ("served",), 0.2,
           control=("Tempo",)),
    Family("F2", "PAWN_PAIR_OWN", OWN_PAIR_CELLS, _count_own_pairs(OWN_PAIR), "first", BOTH, 1.3,
           control=OWN_PAIR_CONTROL),
    Family("F3", "PAWN_PAIR_ENEMY", ENEMY_PAIR_CELLS, _count_enemy_pairs(ENEMY_PAIR), "first", BOTH, 1.3,
           control=ENEMY_PAIR_CONTROL),
    Family("F4", "KING_PAWN_OWN", KING_PAWN_CELLS, count_king_pawn_own, "second", BOTH, 2.25, 4.0e-5,
           control=("ShelterStrength", "KingPawnDistanceEg", *pair("PawnlessFlank"),
                    "PassedOurKingEg", "PassedOurKingNextEg", *pst("Pawn", "King")),
           levels=(range(35),)),
    Family("F5", "KING_PAWN_ENEMY", KING_PAWN_CELLS, count_king_pawn_enemy, "second", BOTH, 2.25, 4.0e-5,
           control=("UnblockedStorm", *pair("BlockedStorm"), "PassedTheirKingEg", *pair("PawnlessFlank"),
                    *pst("Pawn", "King")),
           levels=(range(35),)),
    # The correction stands beside the mobility sum and never enters what king
    # danger reads, so its weight is the plain one.
    Family("F6", "MOBILITY_QUEENLESS", MOBILITY_CELLS, count_mobility_queenless, "second", BOTH, 0.0,
           control=pair("MobN", "MobB", "MobR"),
           levels=tuple(range(MOB_BASE[pt], MOB_BASE[pt] + MOB_SIZE[pt]) for pt in (N, B, R))),
    Family("F7", "PIECE_KING_OWN", PIECE_FILE_CELLS, count_piece_king_own, "second", BOTH, 1.9, 4.0e-5,
           control=OWN_KING_CONTROL, levels=BY_PIECE),
    Family("F8", "PIECE_KING_ENEMY", PIECE_FILE_CELLS, count_piece_king_enemy, "second", BOTH, 1.9, 4.0e-5,
           control=ENEMY_KING_CONTROL, levels=BY_PIECE),
    Family("F9", "OPPOSITION", OPPOSITION_CELLS, count_opposition, "first", (EG,), 0.3,
           control=("Tempo", "PstEgKing", "KingPawnDistanceEg"), levels=(range(60),)),
    # Their king on the block square is the passer's distance 0 to it, which
    # PassedTheirKingEg already prices in the endgame.
    Family("F10", "PASSER_BLOCKER", BLOCKER_CELLS, count_passer_blocker, "second", BOTH, 0.4,
           control=(*pair("PassedPath", "PassedRank"), "PassedTheirKingEg", "PassedOurKingEg"),
           copies=frozenset((EG, 6 * r + 4) for r in range(4))),
    Family("F11", "PAWN_PAIR_OWN_FILES", OWN_FILES_CELLS, _count_own_pairs(OWN_FILES), "first", BOTH, 1.3,
           control=OWN_PAIR_CONTROL, nests="F2"),
    Family("F12", "PAWN_PAIR_ENEMY_FILES", ENEMY_FILES_CELLS, _count_enemy_pairs(ENEMY_FILES), "first", BOTH, 1.3,
           control=ENEMY_PAIR_CONTROL, nests="F3"),
    Family("F13", "PIECE_WING_OWN", WING_CELLS, _count_wing(False), "second", BOTH, 1.9, 4.0e-5,
           control=OWN_KING_CONTROL, held=True),
    Family("F14", "PIECE_WING_ENEMY", WING_CELLS, _count_wing(True), "second", BOTH, 1.9, 4.0e-5,
           control=ENEMY_KING_CONTROL, held=True),
    # The king's level scores nothing, since the two kings cancel. The other
    # pieces keep theirs: what a piece is worth without queens is part of the form.
    Family("F15", "PSQT_QUEENLESS", PSQT_CELLS, count_psqt_queenless, "second", BOTH, 2.0, 4.0e-5,
           control=(*pst("Pawn", "Knight", "Bishop", "Rook", "King"), "KingPawnDistanceEg", "ShelterStrength"),
           levels=(range(_PSQT_INDEX[K, 0], _PSQT_INDEX[K, 0] + 64),)),
)}

# Existing terms, for the method gates and ``check``: ``control`` names the
# term's own groups, in the order of the cells within each half.
CONTROLS: dict[str, Family] = {f.fid: f for f in (
    Family("KING_PROTECTOR", "KING_PROTECTOR", ["N", "B"], count_king_protector, "second",
           control=pair("KingProtector")),
    Family("CONNECTED", "CONNECTED", CONNECTED_CELLS, count_connected, "first",
           control=pair("Connected")),
    Family("TEMPO", "TEMPO", ["side to move"], count_tempo, "served", ("served",),
           control=("Tempo",)),
)}


def families_read(with_held: tuple[str, ...] = ()) -> list[str]:
    """The families a read takes: every one that is not held, and the held ones
    named."""
    for fid in with_held:
        if fid not in FAMILIES or not FAMILIES[fid].held:
            raise ValueError(f"{fid} is not a held family")
    return [fid for fid, f in FAMILIES.items() if not f.held or fid in with_held]


def family(fid: str) -> Family:
    found = FAMILIES.get(fid) or CONTROLS.get(fid)
    if found is None:
        raise KeyError(f"no family {fid!r}")
    return found


# ---------------------------------------------------------------------------
# Counts over a rows file
# ---------------------------------------------------------------------------
@dataclass
class Counts:
    """A family's counts over the used rows, sparse: row i's cells are
    ``cell[start[i]:start[i + 1]]``, every one either side fills, with the net
    count, which may be zero."""
    start: np.ndarray
    cell: np.ndarray
    count: np.ndarray
    meta: dict = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.start) - 1


def count_chunk(task: tuple[tuple[str, ...], list[str]]):
    fids, fens = task
    chosen = [family(fid) for fid in fids]
    sizes: list[list[int]] = [[] for _ in chosen]
    cells: list[list[int]] = [[] for _ in chosen]
    counts: list[list[int]] = [[] for _ in chosen]
    for fen in fens:
        pos = Position(fen)
        for i, f in enumerate(chosen):
            row = f.seen(pos)
            sizes[i].append(len(row))
            for cell in sorted(row):
                cells[i].append(cell)
                counts[i].append(row[cell])
    return [(np.array(s, np.uint16), np.array(c, np.uint16), np.array(n, np.int16))
            for s, c, n in zip(sizes, cells, counts)]


def used_fens(rows: Path, lines: np.ndarray) -> Iterator[str]:
    """The FENs of the rows the tuner's model uses, in the dump's order."""
    wanted = iter(lines.tolist())
    want = next(wanted, None)
    with rows.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            if want is None:
                return
            if number == want:
                yield line.split(",", 1)[0]
                want = next(wanted, None)
    if want is not None:
        raise ValueError(f"{rows} has no line {want}")


def workers() -> int:
    return max(1, (os.cpu_count() or 2) - 2)


def chunks(items: Iterator[str], size: int) -> Iterator[list[str]]:
    while block := list(islice(items, size)):
        yield block


def count_rows(rows: Path, lines: np.ndarray, fids: tuple[str, ...], jobs: int | None = None,
               chunk: int = 20000) -> dict[str, Counts]:
    parts: list[list] = [[] for _ in fids]
    tasks = ((fids, block) for block in chunks(used_fens(rows, lines), chunk))
    jobs = jobs or workers()
    if jobs == 1 or len(lines) <= chunk:
        results = map(count_chunk, tasks)
        for result in results:
            for part, piece in zip(parts, result):
                part.append(piece)
    else:
        with multiprocessing.Pool(jobs) as pool:
            for result in pool.imap(count_chunk, tasks):
                for part, piece in zip(parts, result):
                    part.append(piece)
    out = {}
    for fid, part in zip(fids, parts):
        sizes = np.concatenate([p[0] for p in part]) if part else np.empty(0, np.uint16)
        if len(sizes) != len(lines):
            raise ValueError(f"{rows}: counted {len(sizes)} rows, the dump has {len(lines)}")
        out[fid] = Counts(np.concatenate([[0], np.cumsum(sizes, dtype=np.int64)]),
                          np.concatenate([p[1] for p in part]),
                          np.concatenate([p[2] for p in part]))
    return out


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def save_counts(out: Path, fid: str, counts: Counts, meta: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / f"{fid}.start.npy", counts.start)
    np.save(out / f"{fid}.cell.npy", counts.cell)
    np.save(out / f"{fid}.count.npy", counts.count)
    (out / f"{fid}.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")


def load_counts(out: Path, fid: str, expect: dict | None = None) -> Counts:
    """A saved family, refused when it was counted from other rows, other lines
    or another version of this module."""
    meta = json.loads((out / f"{fid}.json").read_text(encoding="utf-8"))
    for key, value in (expect or {}).items():
        if meta.get(key) != value:
            raise ValueError(f"{out / fid}: counted with {key} {meta.get(key)}, not {value}")
    return Counts(*(np.load(out / f"{fid}.{part}.npy") for part in ("start", "cell", "count")), meta=meta)


def identity(rows: Path, lines: np.ndarray) -> dict:
    return {"rows_sha256": sha256_file(rows),
            "lines_sha256": hashlib.sha256(np.ascontiguousarray(lines, "<i4").tobytes()).hexdigest().upper(),
            "module_sha256": sha256_file(Path(__file__).resolve())}


# ---------------------------------------------------------------------------
# The check against the engine's own counts
# ---------------------------------------------------------------------------
def run_tuner(tuner: Path, *args: str) -> str:
    done = subprocess.run([str(tuner), *args], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"{tuner.name} {' '.join(args[:1])} exited {done.returncode}: {done.stderr.strip()[-400:]}")
    return done.stdout


def slot_table(tuner: Path, *init: str) -> list[tuple[str, int, int]]:
    """Every slot in order: its group, its index within it and its value."""
    lines = run_tuner(tuner, *init, "--list-params").split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith("index\t"))
    out = []
    for line in lines[start + 1:]:
        if line.strip():
            _, group, sub, value = line.split("\t")
            out.append((group, int(sub), int(value)))
    return out


def check(tuner: Path, rows: Path, limit: int) -> int:
    """This module's counts against the tuner's trace, row by row."""
    extra = ("--max-positions", str(limit)) if limit else ()
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        tail_path, column_path = Path(tmp) / "rows.tail", Path(tmp) / "rows.columns"
        run_tuner(tuner, "--dump-tail", str(rows), str(tail_path), *extra)
        tail = np.fromfile(tail_path, TAIL)
        slots = slot_table(tuner)
        base = {}
        for i, (group, sub, _) in enumerate(slots):
            if sub == 0:
                base[group] = i
        groups = (*CONTROLS["KING_PROTECTOR"].control, *CONTROLS["CONNECTED"].control, "Tempo",
                  *FAMILIES["F6"].control, *pair("PassedRank"), "PassedTheirKingEg")
        run_tuner(tuner, "--dump-columns", str(rows), str(column_path), ",".join(groups), *extra)
        columns = np.fromfile(column_path, COLUMN)
    n = len(tail)
    fens = list(used_fens(rows, tail["line"]))
    positions = [Position(fen) for fen in fens]
    queenless = np.array([p.queenless for p in positions])

    def engine(names: tuple[str, ...]) -> np.ndarray:
        """The coefficients of the named groups, one row a position."""
        out, offset = [], 0
        for name in names:
            size = sum(1 for group, _, _ in slots if group == name)
            block = np.zeros((n, size))
            hit = (columns["slot"] >= base[name]) & (columns["slot"] < base[name] + size)
            block[columns["row"][hit], columns["slot"][hit] - base[name]] = columns["value"][hit]
            out.append(block)
            offset += size
        return np.hstack(out)

    def ours(f: Family) -> np.ndarray:
        dense = np.zeros((n, len(f.cells)))
        for i, pos in enumerate(positions):
            for cell, count in f.counts(pos).items():
                dense[i, cell] = count
        return dense

    def compare(what: str, mine: np.ndarray, theirs: np.ndarray, mask: np.ndarray) -> None:
        nonlocal bad
        wrong = (np.abs(mine - theirs) > 1e-5).any(axis=1) & mask
        live = (theirs != 0).any(axis=1) & mask
        print(f"{what:34} {int(mask.sum()):8d} rows, {int(live.sum()):8d} with a count: "
              f"{int(wrong.sum())} differ")
        if not live.any():
            print("  no row counts anything: nothing was checked")
            bad += 1
        for i in np.flatnonzero(wrong)[:3]:
            print("  " + fens[i])
        bad += int(wrong.sum())

    everything = np.ones(n, bool)
    for fid in ("KING_PROTECTOR", "CONNECTED"):
        f = CONTROLS[fid]
        count, weight = ours(f), tail[f.placement]
        compare(f"{fid}", np.hstack([count * weight[:, h:h + 1] for h in (0, 1)]),
                engine(f.control), everything)
    compare("TEMPO", ours(CONTROLS["TEMPO"]) * tail["served"][:, None], engine(("Tempo",)), everything)
    f = FAMILIES["F6"]
    count, weight = ours(f), tail["second"]
    theirs = engine(f.control)
    mg = [0, 18, 46]     # the N, B and R middlegame tables within N Mg, N Eg, B Mg, B Eg, R Mg, R Eg
    size = [MOB_SIZE[pt] for pt in (N, B, R)]
    order = [j for m, s in zip(mg, size) for j in range(m, m + s)] + \
            [j for m, s in zip(mg, size) for j in range(m + s, m + 2 * s)]
    compare("F6, mobility without queens", np.hstack([count * weight[:, h:h + 1] for h in (0, 1)]),
            theirs[:, order], queenless)
    # The passers by rank, on rows where no passer stands behind an enemy pawn:
    # there the engine also asks whether a helper can lever.
    ranks = np.zeros((n, 8))
    clean = np.ones(n, bool)
    for i, pos in enumerate(positions):
        for side in pos.sides():
            for s in side.passers():
                ranks[i, s >> 3] += side.sign
                clean[i] &= s + 8 not in side.theirs[P]
    compare("passers by rank", np.hstack([ranks * weight[:, h:h + 1] for h in (0, 1)]),
            engine(pair("PassedRank")), clean)
    # F10's copies: their king on the block square is the existing distance 0.
    f = FAMILIES["F10"]
    copied = [cell for _, cell in sorted(f.copies)]
    compare("F10's copies of PassedTheirKingEg", ours(f)[:, copied] * weight[:, 1:2],
            engine(("PassedTheirKingEg",))[:, [6 * r for r in range(4)]], everything)
    print("PASS" if not bad else "FAIL: the counts are not the engine's")
    return 1 if bad else 0


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def print_cells() -> None:
    print(f"{'id':4} {'family':22} {'cells':>6} {'slots':>6}  {'placement':13} {'ns':>4} {'line':>7}  nests")
    for f in FAMILIES.values():
        print(f"{f.fid:4} {f.name:22} {len(f.cells):6d} {f.slots:6d}  {f.placement:13} "
              f"{f.cost_ns:4.2f} {f.line:7.1e}  {f.nests or ''}{'(held)' if f.held else ''}")
    print(f"{'':4} {'total':22} {sum(len(f.cells) for f in FAMILIES.values()):6d} "
          f"{sum(f.slots for f in FAMILIES.values()):6d}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("cells", help="every family's free cells, by enumeration")
    one = sub.add_parser("check", help="the counts against the engine's own, on a rows file")
    one.add_argument("--tuner", type=Path, required=True)
    one.add_argument("--rows", type=Path, required=True)
    one.add_argument("--max-positions", type=int, default=0)
    two = sub.add_parser("extract", help="count families over a rows file")
    two.add_argument("--rows", type=Path, required=True)
    two.add_argument("--tail", type=Path, required=True, help="the tuner's --dump-tail of the rows")
    two.add_argument("--out", type=Path, required=True)
    two.add_argument("--families", default=",".join(FAMILIES))
    two.add_argument("--jobs", type=int)
    args = parser.parse_args(argv)
    if args.command == "cells":
        print_cells()
        return 0
    try:
        if args.command == "check":
            return check(args.tuner, args.rows, args.max_positions)
        fids = tuple(args.families.split(","))
        for fid in fids:
            family(fid)
        lines = np.fromfile(args.tail, TAIL)["line"]
        meta = identity(args.rows, lines)
        for fid, counts in count_rows(args.rows, lines, fids, args.jobs).items():
            save_counts(args.out, fid, counts, meta)
            print(f"{fid:14} {len(counts):9d} rows, {len(counts.cell):10d} counts")
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
