#!/usr/bin/env python3
"""Where the moves of a Colosseum PGN fall against Basilisk's own time budget.

    python tools/diag/clock_census.py read <run-dir | games.pgn> [--engine NAME] [--json out.json]
    python tools/diag/clock_census.py check <engine.exe> [--second-form]

No engine runs for `read`. A PGN holds what each move spent and the control; the
optimum and the maximum follow from them, because the budget reads only the
clock, the increment, the overhead, the game's ply and the moves to the control
(`Searcher::compute_time_limit`, src/search_worker.cpp). `budget` is that
function again, at one thread and the shipped multipliers; `check` proves it
against the engine's own `TM_Debug` line on a grid of clocks and plies, and a
read is worth nothing for an engine that fails it. `budget_second` is the clock's
second form (TmForm 1, src/root_clock.h), for an engine named by `--second-form`.

Per engine whose name holds `--engine` (default `basilisk`):

- the share of its thinking time spent past the optimum, the share of its moves
  at three times the optimum or more, at 0.95 of the maximum or more, and the
  mean of time over optimum; overall, by the ply of its own move, by the clock
  left, and by its own score (`pgn_time_census.band`, internal units).

For every engine: the share of the base clock spent after its first 10, 20, 30
and 40 moves, of the games that reach them, each increment counted as it came;
and the mean time a move below one second of clock.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import pathlib
import re
import subprocess
import sys

import chess
import chess.pgn

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pgn_time_census import COMMENT, band  # noqa: E402
from replay_games import parse_control  # noqa: E402
from score_unit import SOURCE, WinRateScale  # noqa: E402
from wdl_fit import material_count  # noqa: E402

OVERHEAD = 10
OPT_MULT, BEHIND = 113, 91  # the engine's TmOptMult and TmBehind
FAR, AT_MAX = 3.0, 0.95
MARKS = (10, 20, 30, 40)
PLY_BANDS = (("1-10", 1, 10), ("11-20", 11, 20), ("21-40", 21, 40), ("41-60", 41, 60), ("61+", 61, 10**9))
CLOCK_BANDS = (("2 s and more", 2000, 10**9), ("1-2 s", 1000, 1999), ("0.5-1 s", 500, 999), ("under 0.5 s", -10**9, 499))
TM = re.compile(r"tm soft_ms=(-?\d+) hard_ms=(-?\d+)")


def budget(time: float, inc: float, ply: int, overhead: float = OVERHEAD, movestogo: int = 0) -> tuple[float, float]:
    """The optimum and the maximum in milliseconds, at one thread."""
    time = max(0.0, time)
    mtg = min(movestogo, 50) if movestogo > 0 else 50
    left = max(1.0, time + inc * (mtg - 1) - overhead * (2 + mtg))
    if movestogo > 0:
        opt_scale = min((0.88 + ply / 116.4) / mtg, 0.88 * time / left)
        max_scale = 1.3 + 0.11 * mtg
    else:
        log_t = math.log10(max(left / 1000.0, 1e-9))
        opt_const = min(0.0029869 + 0.00033554 * log_t, 0.004905)
        opt_scale = min(0.012112 + (max(ply + 3.22713, 0.0) ** 0.46866) * opt_const, 0.19404 * time / left)
        max_scale = min(6.873, max(3.3744 + 3.0608 * log_t, 3.1441) + ply / 12.352)
    optimum = max(opt_scale * left, 1.0)
    maximum = max(min(0.8097 * time - overhead, max_scale * optimum), optimum)
    maximum = min(maximum, max(time - 2.0 * overhead, 1.0))
    return min(optimum, maximum), maximum


def control_scale(left: float) -> float:
    return 0.3272 * math.log10(left) - 0.4141


def budget_second(time: float, other: float, inc: float, ply: int, scale: float | None = None,
                  overhead: float = OVERHEAD, behind: int = BEHIND, mult: int = OPT_MULT) -> tuple[float, float, float | None]:
    """TmForm 1's optimum and maximum without moves to a control (src/root_clock.h),
    and the scale the game keeps: `scale` is the one its first clock set."""
    time = max(0.0, time)
    horizon = int(time * 0.05) if time < 1000 else 50
    left = max(1.0, time + inc * (horizon - 1) - overhead * (2 + horizon))
    if scale is None:
        scale = control_scale(left)
    log_t = math.log10(max(1.0, time) / 1000.0)
    share = min(0.012112 + (ply + 3.22713) ** 0.46866 * min(0.0029869 + 0.00033554 * log_t, 0.004905), 0.19404 * time / left)
    share *= scale * (1.0 + behind / 100.0 * min(0.0, (time - other) / (1.0 + time + other)))
    optimum = max(share * left, 1.0)
    multiple = min(6.873, max(3.3744 + 3.0608 * log_t, 3.1441) + ply / 12.352)
    maximum = max(min(0.8097 * time - overhead, multiple * optimum), optimum)
    maximum = min(maximum, max(time - 2.0 * overhead, 1.0))
    optimum *= mult / 100.0
    # The engine sets the scale again while it is negative, on a clock of a few milliseconds.
    return min(optimum, maximum), maximum, scale if scale >= 0.0 else None


class Cell:
    def __init__(self) -> None:
        self.moves = self.far = self.at_max = 0
        self.spent = self.past = self.ratio = 0.0

    def add(self, spent: float, optimum: float, maximum: float) -> None:
        self.moves += 1
        self.spent += spent
        self.past += max(0.0, spent - optimum)
        self.ratio += spent / optimum
        self.far += spent >= FAR * optimum
        self.at_max += spent >= AT_MAX * maximum

    def row(self) -> dict:
        return {"moves": self.moves, "ms_per_move": self.spent / self.moves, "time_past_optimum": self.past / max(self.spent, 1e-9),
                "moves_at_3x": self.far / self.moves, "moves_at_maximum": self.at_max / self.moves,
                "mean_ratio": self.ratio / self.moves}


def name_in(bands, value: float) -> str:
    return next(name for name, low, high in bands if low <= value <= high)


def read(handle, wanted: str, scales: dict[str, WinRateScale], overhead: float = OVERHEAD, second: str = "") -> dict:
    """`second` is a substring of the names that played TmForm 1; empty for none."""
    cells: dict[str, dict[tuple[str, str], Cell]] = collections.defaultdict(lambda: collections.defaultdict(Cell))
    marks: dict[str, dict[int, list[float]]] = collections.defaultdict(lambda: {m: [] for m in MARKS})
    low: dict[str, list[float]] = collections.defaultdict(lambda: [0, 0.0])
    games = 0
    while (game := chess.pgn.read_game(handle)) is not None:
        if game.headers.get("ColosseumSample", "official") != "official":
            continue
        games += 1
        names = {chess.WHITE: game.headers["White"], chess.BLACK: game.headers["Black"]}
        clock, increment = parse_control(game.headers["TimeControl"])
        base, played, used = dict(clock), collections.Counter(), collections.Counter()
        kept: dict[bool, float | None] = {chess.WHITE: None, chess.BLACK: None}
        board = game.board()
        for node in game.mainline():
            side, name = board.turn, names[board.turn]
            match = COMMENT.search(node.comment or "")
            if match is None:
                break  # without its time every later clock is unknown
            spent, before = int(match.group(3)), clock[side]
            played[side] += 1
            used[side] += spent
            if played[side] in MARKS:
                marks[name][played[side]].append(used[side] / base[side])
            if before < 1000:
                low[name][0] += 1
                low[name][1] += spent
            if wanted in name:
                if second and second in name:
                    optimum, maximum, kept[side] = budget_second(before, clock[not side], increment[side], board.ply(),
                                                                 kept[side], overhead)
                else:
                    optimum, maximum = budget(before, increment[side], board.ply(), overhead)
                text = match.group(1)
                if re.fullmatch(r"-?\d+", text):
                    score = int(text)
                    if name in scales:
                        score = scales[name].internal(score, material_count(board))
                    by_score = band(score)
                else:
                    by_score = "mate"
                for key in (("all", "all"), ("own move", name_in(PLY_BANDS, played[side])),
                            ("clock left", name_in(CLOCK_BANDS, before)), ("own score", by_score)):
                    cells[name][key].add(spent, optimum, maximum)
            clock[side] = before - spent + increment[side]
            board.push(node.move)
    if not cells:
        raise ValueError(f"no timed move of an engine named {wanted!r}")
    if second and not any(second in name for name in cells):
        raise ValueError(f"no engine named {second!r} for the second form: {', '.join(sorted(cells))}")
    return {"schema": "basilisk-clock-census-v1", "games": games, "overhead_ms": overhead,
            "engines": {name: {f"{kind}: {label}": cell.row() for (kind, label), cell in rows.items()}
                        for name, rows in sorted(cells.items())},
            "base_spent_after": {name: {m: {"games": len(v), "share": sum(v) / len(v)} for m, v in rows.items() if v}
                                 for name, rows in sorted(marks.items())},
            "below_one_second": {name: {"moves": n, "ms_per_move": ms / n} for name, (n, ms) in sorted(low.items()) if n}}


def show(report: dict) -> None:
    order = ["all: all"] + [f"own move: {n}" for n, _, _ in PLY_BANDS] + [f"clock left: {n}" for n, _, _ in CLOCK_BANDS] \
        + [f"own score: {n}" for n in ("won", "even", "lost", "mate")]
    for name, rows in report["engines"].items():
        print(f"{name}: {report['games']} games\n\n| Moves | Count | ms a move | Time past optimum | Moves at 3x | At maximum | Mean time / optimum |")
        print("|---|---:|---:|---:|---:|---:|---:|")
        for key in order:
            if key in rows:
                r = rows[key]
                print(f"| {key.removesuffix(': all')} | {r['moves']:,} | {r['ms_per_move']:.1f} | {r['time_past_optimum']:.1%} | "
                      f"{r['moves_at_3x']:.2%} | {r['moves_at_maximum']:.2%} | {r['mean_ratio']:.3f} |")
        print()
    print("Share of the base clock spent after the engine's first moves:\n")
    print("| Engine | " + " | ".join(map(str, MARKS)) + " | ms a move under 1 s |\n|---|" + "---:|" * (len(MARKS) + 1))
    for name, rows in report["base_spent_after"].items():
        slow = report["below_one_second"].get(name)
        print(f"| {name} | " + " | ".join(f"{rows[m]['share']:.3f}" if m in rows else "-" for m in MARKS)
              + f" | {slow['ms_per_move']:.1f} |" if slow else f"| {name} | no move under 1 s |")


def until(engine: subprocess.Popen, prefix: str) -> list[str]:
    lines = []
    engine.stdin.flush()
    for line in engine.stdout:
        lines.append(line)
        if line.startswith(prefix):
            return lines
    raise ValueError(f"the engine closed its output before {prefix}")


def check_second(exe: pathlib.Path) -> list[str]:
    """The points where an engine's TmForm 1 budget is not `budget_second`'s: two
    moves of one game at each point, the second on a shorter clock."""
    grid = [(time, other, inc, ply) for time in (180000, 10000, 3000, 1500, 999, 600, 250, 100, 30, 5)
            for other in (0.5, 1.0, 3.0) for inc in (0, 30, 2000) for ply in (2, 61, 140)]
    with subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1) as engine:
        engine.stdin.write("uci\n")
        if not any("option name TmForm " in line for line in until(engine, "uciok")):
            engine.kill()
            raise ValueError("the engine has no TmForm option: check the second form on a Tune build")
        engine.stdin.write("setoption name TM_Debug value true\nsetoption name TmForm value 1\n"
                           f"setoption name Move Overhead value {OVERHEAD}\n")
        wrong, asked = [], 0
        for time, ratio, inc, ply in grid:
            engine.stdin.write("ucinewgame\n")
            scale = None
            for move, own in enumerate((time, max(1, time // 2))):
                other, at = int(own * ratio), ply + 2 * move
                side, clocks = ("w", (own, other)) if at % 2 == 0 else ("b", (other, own))
                engine.stdin.write(f"position fen 4k3/4p3/8/8/8/8/4P3/4K3 {side} - - 0 {at // 2 + 1}\n"
                                   f"go wtime {clocks[0]} btime {clocks[1]} winc {inc} binc {inc} depth 1\n")
                lines = until(engine, "bestmove")
                engine.stdin.write("isready\n")  # the budget's line can follow bestmove
                lines += until(engine, "readyok")
                found = next((m for m in map(TM.search, lines) if m), None)
                if found is None:
                    raise ValueError("no TM_Debug line: the engine does not print its budget")
                optimum, maximum, scale = budget_second(own, other, inc, at, scale)
                asked += 1
                if abs(int(found.group(1)) - optimum) > 1.0 or abs(int(found.group(2)) - maximum) > 1.0:
                    wrong.append(f"{own}/{other}+{inc} ply {at} move {move + 1}: engine {found.groups()}, "
                                 f"here {optimum:.1f} {maximum:.1f}")
        engine.stdin.write("quit\n")
        engine.stdin.flush()
    print(f"{asked - len(wrong)} of {asked} budgets of the second form agree")
    return wrong


def check(exe: pathlib.Path) -> list[str]:
    """The grid points where the engine's own budget is not `budget`'s."""
    grid = [(time, inc, ply) for time in (3000, 2000, 1000, 600, 250, 100, 30, 10000, 180000)
            for inc in (0, 30, 100, 2000) for ply in (2, 17, 60, 141)]
    script = ["uci", "setoption name TM_Debug value true", f"setoption name Move Overhead value {OVERHEAD}", "isready"]
    with subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1) as engine:
        engine.stdin.write("\n".join(script) + "\n")
        until(engine, "readyok")
        wrong = []
        for time, inc, ply in grid:
            side = "w" if ply % 2 == 0 else "b"
            engine.stdin.write(f"position fen 4k3/4p3/8/8/8/8/4P3/4K3 {side} - - 0 {ply // 2 + 1}\n"
                               f"go wtime {time} btime {time} winc {inc} binc {inc} depth 1\n")
            lines = until(engine, "bestmove")
            engine.stdin.write("isready\n")  # the budget's line can follow bestmove
            lines += until(engine, "readyok")
            found = next((m for m in map(TM.search, lines) if m), None)
            if found is None:
                raise ValueError("no TM_Debug line: the engine does not print its budget")
            ours = budget(time, inc, ply)
            if any(abs(int(theirs) - mine) > 1.0 for theirs, mine in zip(found.groups(), ours)):
                wrong.append(f"{time}+{inc} ply {ply}: engine {found.groups()}, here {ours[0]:.1f} {ours[1]:.1f}")
        engine.stdin.write("quit\n")
        engine.stdin.flush()
    print(f"{len(grid) - len(wrong)} of {len(grid)} budgets agree")
    return wrong


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    reading = sub.add_parser("read")
    reading.add_argument("source", type=pathlib.Path)
    reading.add_argument("--engine", default="basilisk", help="a substring of the budgeted engine's name")
    reading.add_argument("--overhead", type=float, default=OVERHEAD, help="the Move Overhead it played with")
    reading.add_argument("--win-rate", action="append", default=[], metavar="ENGINE",
                         help="an engine that printed the win-rate scale (Basilisk 1.12.0 on), by its PGN name")
    reading.add_argument("--win-rate-source", type=pathlib.Path, default=SOURCE)
    reading.add_argument("--json", type=pathlib.Path)
    reading.add_argument("--second-form", default="", metavar="ENGINE", help="a substring of the engine that played TmForm 1")
    checking = sub.add_parser("check")
    checking.add_argument("engine", type=pathlib.Path)
    checking.add_argument("--second-form", action="store_true", help="check TmForm 1, on a Tune build")
    args = parser.parse_args(argv)
    try:
        if args.mode == "check":
            wrong = check_second(args.engine) if args.second_form else check(args.engine)
            print("\n".join(wrong), end="\n" if wrong else "")
            return 1 if wrong else 0
        pgn = args.source / "games.pgn" if args.source.is_dir() else args.source
        with pgn.open(encoding="utf-8", errors="replace") as handle:
            report = read(handle, args.engine, {n: WinRateScale(args.win_rate_source) for n in args.win_rate}, args.overhead,
                          args.second_form)
    except (OSError, ValueError) as error:
        print(f"clock_census: {error}", file=sys.stderr)
        return 2
    show(report)
    if args.json:
        args.json.write_text(json.dumps({"source": str(pgn), **report}, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
