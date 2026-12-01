#!/usr/bin/env python3
"""Time by phase: where each engine of a Colosseum PGN spends its clock, and what it buys there.

From the PGN's own move comments (`s=<score> d=<depth> t=<ms>ms ... n=<nodes>`);
no engine runs. Each move is charged to the phase of the board it was played
from: the piece-count phase, knights and bishops 1, rooks 2, queens 4, both
sides, capped at 24 (the evaluation's taper). Three bands: 18-24, 10-17 and
0-9. Per engine and band:

- moves, and the share of the engine's whole thinking time spent in the band;
- milliseconds a move, nodes a move and nodes a second (a negative time is
  read as 0, as the harness's own speed figures do);
- mean depth over the moves whose score is not a mate score (`s=#N`).

With two engines, each band also gives the other engine's nodes a second and
nodes a move over the base engine's (`--base`, a name substring, by default
`basilisk`).

Only the official sample counts: a game the harness marks outside it
(`ColosseumSample` other than `official`) is skipped, as the recount skips it.
A move without the comment counts nowhere. An input with no counted move is
refused.

Usage:
  python tools/diag/time_by_phase.py <run-dir | games.pgn> [...] [--base NAME] [--json out.json]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

try:
    import chess
    import chess.pgn
except ImportError:  # pragma: no cover
    sys.exit("python-chess is required: pip install chess")

BANDS = (("18-24", 18, 24), ("10-17", 10, 17), ("0-9", 0, 9))
TOTAL_PHASE = 24
COMMENT = re.compile(r"\bs=(?P<s>\S+)\s+d=(?P<d>\d+)\s+t=(?P<t>-?\d+)ms\b.*?\bn=(?P<n>\d+)\b", re.S)


class Refused(Exception):
    pass


def phase(board: chess.Board) -> int:
    """The piece-count phase of the board, 0 to 24."""
    minors = chess.popcount(board.knights | board.bishops)
    return min(TOTAL_PHASE, minors + 2 * chess.popcount(board.rooks) + 4 * chess.popcount(board.queens))


def band_of(value: int) -> str:
    return next(name for name, low, high in BANDS if low <= value <= high)


def blank() -> dict:
    return {"moves": 0, "ms": 0, "nodes": 0, "depth_sum": 0, "depth_moves": 0}


def tally(handle) -> tuple[dict[str, dict[str, dict]], int]:
    """Per engine, per band, the raw sums; and the games counted."""
    sums: dict[str, dict[str, dict]] = {}
    games = 0
    while (game := chess.pgn.read_game(handle)) is not None:
        if game.headers.get("ColosseumSample", "official") != "official":
            continue
        games += 1
        names = {chess.WHITE: game.headers.get("White", "?"), chess.BLACK: game.headers.get("Black", "?")}
        board = game.board()
        for node in game.mainline():
            match = COMMENT.search(node.comment or "")
            if match:
                cell = sums.setdefault(names[board.turn], {name: blank() for name, _, _ in BANDS})[band_of(phase(board))]
                cell["moves"] += 1
                cell["ms"] += max(0, int(match["t"]))
                cell["nodes"] += int(match["n"])
                if not match["s"].startswith("#"):
                    cell["depth_sum"] += int(match["d"])
                    cell["depth_moves"] += 1
            board.push(node.move)
    return sums, games


def figures(cells: dict[str, dict]) -> dict:
    total_ms = sum(cell["ms"] for cell in cells.values())
    out = {"moves": sum(cell["moves"] for cell in cells.values()), "ms": total_ms, "bands": {}}
    for name, _, _ in BANDS:
        cell = cells[name]
        moves, ms = cell["moves"], cell["ms"]
        out["bands"][name] = {
            "moves": moves,
            "time_share": ms / total_ms if total_ms else None,
            "ms_per_move": ms / moves if moves else None,
            "nodes_per_move": cell["nodes"] / moves if moves else None,
            "nps": cell["nodes"] * 1000 / ms if ms else None,
            "depth": cell["depth_sum"] / cell["depth_moves"] if cell["depth_moves"] else None,
        }
    return out


def ratio(top, bottom):
    return top / bottom if top is not None and bottom else None


def read(source: pathlib.Path, base: str) -> dict:
    pgn = source / "games.pgn" if source.is_dir() else source
    if not pgn.is_file():
        raise Refused(f"{source}: no games.pgn.")
    with pgn.open(encoding="utf-8", errors="replace") as handle:
        sums, games = tally(handle)
    if not sums:
        raise Refused(f"{pgn}: no move carries the harness's comment.")
    engines = {name: figures(cells) for name, cells in sorted(sums.items())}
    report = {"source": str(pgn), "games": games, "engines": engines, "base": None, "ratios": {}}
    if len(engines) == 2:
        bases = [name for name in engines if base.lower() in name.lower()]
        if len(bases) == 1:
            first = bases[0]
            other = next(name for name in engines if name != first)
            report["base"] = first
            report["other"] = other
            for name, _, _ in BANDS:
                a, b = engines[first]["bands"][name], engines[other]["bands"][name]
                report["ratios"][name] = {"nps": ratio(b["nps"], a["nps"]),
                                          "nodes_per_move": ratio(b["nodes_per_move"], a["nodes_per_move"])}
    return report


def fmt(value, spec: str) -> str:
    return "-" if value is None else format(value, spec)


def markdown(report: dict) -> str:
    lines = [f"{report['source']}: {report['games']} games",
             "",
             "| Engine | Phase | Moves | Time share | ms/move | Nodes/move | Nodes/s | Depth |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for engine, data in report["engines"].items():
        for name, _, _ in BANDS:
            row = data["bands"][name]
            lines.append(f"| {engine} | {name} | {row['moves']:,} | {fmt(row['time_share'], '.1%')} | "
                         f"{fmt(row['ms_per_move'], '.1f')} | {fmt(row['nodes_per_move'], ',.0f')} | "
                         f"{fmt(row['nps'] and row['nps'] / 1e6, '.2f') + ('M' if row['nps'] else '')} | {fmt(row['depth'], '.2f')} |")
    if report["ratios"]:
        lines += ["", f"{report['other']} over {report['base']}:", "",
                  "| Phase | Nodes/s | Nodes/move |", "|---|---:|---:|"]
        for name, _, _ in BANDS:
            row = report["ratios"][name]
            lines.append(f"| {name} | {fmt(row['nps'], '.3f')} | {fmt(row['nodes_per_move'], '.3f')} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sources", nargs="+", type=pathlib.Path)
    parser.add_argument("--base", default="basilisk")
    parser.add_argument("--json", type=pathlib.Path)
    args = parser.parse_args(argv)
    reports = []
    try:
        for source in args.sources:
            reports.append(read(source, args.base))
    except Refused as refusal:
        print(f"REFUSED: {refusal}", file=sys.stderr)
        return 1
    if args.json:
        args.json.write_text(json.dumps({"schema": "basilisk-time-by-phase-v1", "reads": reports}, indent=2) + "\n",
                             encoding="utf-8")
    print("\n".join(markdown(report) for report in reports), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
