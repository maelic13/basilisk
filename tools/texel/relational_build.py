#!/usr/bin/env python3
"""The engine's relational tables against the static screen that chose them.

The screen counted every cell in Python (relational.py) and fitted a value to
each count times a tail weight. The engine counts the same cells itself
(src/eval_rb_relational.h, EVAL_RELATIONAL). This tool compares the two on the
screen's own prepared rows: each row's tail record, and each slot's coefficient
in the traced tuner with the count the screen saved times its weight. Both are
compared exactly; one difference fails.

    python tools/texel/relational_build.py check --tuner EXE --work DIR [--split validation]
    python tools/texel/relational_build.py check --tuner EXE --work DIR --known-bad

``EXE`` is a basilisk-texel built with EVAL_RELATIONAL=ON and the tables at 0,
where the evaluation is the one the screen read. ``DIR`` is the screen's work
directory. ``--known-bad`` reads the own-pawn pairs one file over and must
fail. Exit status: 0 no difference, 1 a difference, 2 a harness error.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import relational as rel  # noqa: E402

# Each family the engine holds, by its table's name: a group a half, the
# family's cells in order.
TABLES = {"F6": "MobQueenless", "F10": "PasserBlocker", "F11": "PawnPairOwn", "F12": "PawnPairEnemy",
          "F15": "PstQueenless"}
HALVES = ("Mg", "Eg")


def one_file_over() -> rel.Family:
    """F11 with its second pawn read on the file beside it: a wrong build."""
    grid = [[rel.OWN_FILES[a][b + 1 if b % 8 < 7 else b - 1] for b in range(64)] for a in range(64)]
    return replace(rel.FAMILIES["F11"], count=rel._count_own_pairs(grid))


def engine_columns(tuner: Path, rows: Path, scratch: Path) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """The tail records and, by group, the (row, cell, coefficient) records."""
    tail_path, column_path = scratch / "rows.tail", scratch / "rows.columns"
    slots = rel.slot_table(tuner)
    base = {group: i for i, (group, sub, _) in enumerate(slots) if sub == 0}
    groups = [name + half for name in TABLES.values() for half in HALVES]
    missing = [g for g in groups if g not in base]
    if missing:
        raise ValueError(f"{tuner} was not built with EVAL_RELATIONAL=ON: it has no {missing[0]}")
    rel.run_tuner(tuner, "--dump-tail", str(rows), str(tail_path))
    rel.run_tuner(tuner, "--dump-columns", str(rows), str(column_path), ",".join(groups))
    tail, columns = np.fromfile(tail_path, rel.TAIL), np.fromfile(column_path, rel.COLUMN)
    out = {}
    for fid, name in TABLES.items():
        cells = len(rel.FAMILIES[fid].cells)
        for half in HALVES:
            first = base[name + half]
            size = sum(1 for group, _, _ in slots if group == name + half)
            if size != cells:
                raise ValueError(f"{name + half} has {size} slots for {cells} cells")
            part = columns[(columns["slot"] >= first) & (columns["slot"] < first + size)].copy()
            part["slot"] -= first
            out[name + half] = part
    return tail, out


def screen_columns(f: rel.Family, counts: rel.Counts, tail: np.ndarray) -> list[np.ndarray]:
    """The same records from the screen's counts, one array a half."""
    row = np.repeat(np.arange(len(counts), dtype=np.uint32), np.diff(counts.start))
    out = []
    for h in range(2):
        value = (counts.count * tail[f.placement][row, h]).astype(np.float32)
        keep = value != 0
        part = np.empty(int(keep.sum()), rel.COLUMN)
        part["row"], part["slot"], part["value"] = row[keep], counts.cell[keep], value[keep]
        out.append(part)
    return out


def compare(tuner: Path, rows: Path, counts: dict[str, rel.Counts], tail: np.ndarray,
            families: dict[str, rel.Family] | None = None) -> int:
    """The number of differing tables and tails on one rows file."""
    families = families or {fid: rel.FAMILIES[fid] for fid in TABLES}
    with tempfile.TemporaryDirectory() as tmp:
        own_tail, engine = engine_columns(tuner, rows, Path(tmp))
    if not np.array_equal(own_tail, tail):
        print("  the tail records differ: this is not the evaluation the screen read")
        return 1
    bad = 0
    for fid, f in families.items():
        for half, want in zip(HALVES, screen_columns(f, counts[fid], tail)):
            have = engine[TABLES[fid] + half]
            order = [np.lexsort((part["slot"], part["row"])) for part in (want, have)]
            same = len(want) == len(have) and np.array_equal(want[order[0]], have[order[1]])
            live = len(np.unique(have["slot"])) if len(have) else 0
            print(f"  {TABLES[fid] + half:16} {len(have):9d} coefficients in {live:3d} cells, "
                  f"the screen's {len(want):9d}: {'equal' if same else 'DIFFERENT'}")
            bad += not same
            if not len(have):
                print("    nothing was counted: nothing was checked")
                bad += 1
    return bad


def cmd_check(args) -> int:
    import relational_screen as screen
    work = screen.Work(args.work)
    moved = [f"{g}[{s}]" for g, s, v in rel.slot_table(args.tuner) if v and g[:-2] in TABLES.values()]
    if moved:
        raise ValueError(f"{len(moved)} relational slots are not 0, e.g. {moved[0]}")
    bad = 0
    for corpus in work.meta["corpora"]:
        rows = work.rows_file(corpus, args.split)
        base = work.name(corpus, args.split)
        tail = np.fromfile(f"{base}.tail", rel.TAIL)
        expect = rel.identity(rows, tail["line"])
        counts = {fid: rel.load_counts(Path(f"{base}.counts"), fid, expect) for fid in TABLES}
        print(f"{corpus} {args.split}: {len(tail)} used rows")
        families = {fid: rel.FAMILIES[fid] for fid in TABLES}
        if args.known_bad:
            families = {"F11": one_file_over()}
            counts = {"F11": count_with(families["F11"], rows, tail["line"])}
        bad += compare(args.tuner, rows, counts, tail, families)
    print("PASS: the engine counts what the screen counted" if not bad else "FAIL")
    return 1 if bad else 0


def count_with(f: rel.Family, rows: Path, lines: np.ndarray) -> rel.Counts:
    """A family's counts by its own function, in this process."""
    start, cells, counts = [0], [], []
    for fen in rel.used_fens(rows, lines):
        seen = f.seen(rel.Position(fen))
        cells += sorted(seen)
        counts += [seen[cell] for cell in sorted(seen)]
        start.append(len(cells))
    return rel.Counts(np.array(start, np.int64), np.array(cells, np.uint16), np.array(counts, np.int16))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("check", help="the engine's columns against the screen's counts")
    one.add_argument("--tuner", type=Path, required=True)
    one.add_argument("--work", type=Path, required=True)
    one.add_argument("--split", choices=("validation", "train"), default="validation")
    one.add_argument("--known-bad", action="store_true")
    args = parser.parse_args(argv)
    try:
        return cmd_check(args)
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
