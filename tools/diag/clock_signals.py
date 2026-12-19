#!/usr/bin/env python3
"""The clock's signals, recorded from self-play and converted between engines.

Two of the clock's factors read the engine's own search: the falling
factor weighs score drops, and the settled factor counts iterations since the
best move last changed. Their constants were set on the donor's scores and
depths. `record` plays an engine against itself and keeps every search's
completed iterations; `read` compares two such recordings, the donor's and
Basilisk's, and says where each factor would sit for Basilisk at the donor's
operating point (analysis/d1_clock_research_2026-12-14.md, §13.6).

`record`: game i starts from line `--first-line` + i of the book. One process a
side, Threads 1, Hash 64, `ucinewgame` first, then for each move
`position fen <opening> moves ...` and `go wtime btime winc binc`. The opening's
move counters reach the engine, as Colosseum CLI 0.6.0 sends them. The tool
keeps the clocks: a move is charged the wall time from `go` sent to `bestmove`
read, then gains the increment. A game ends by the rules (claims included), at
`--max-plies` plies, or on a clock below zero, which is written as a time loss.
It sets no option an engine might lack, so the donor's release binary is read
like Basilisk's; `--option TM_Debug=true` on a Basilisk Tune build adds the
falling factor it printed, which `read` checks its stand-in against.

`read`: printed scores become internal units by each engine's own win-rate
scale, Basilisk's from src/win_rate.cpp and the donor's from the polynomial in
its own source file, read at run time and never copied here. Rules F and S and
their stops are the packet's as amended (§13.16); they decide seeds and nothing
else. Both recordings of a pairing are at one control, and a second pairing at
another control is the cross-check. Basilisk's weighted drop is taken from the
factor it printed: exact between the factor's limits, and outside them
recovered from an earlier iteration whose factor was between them. The previous
final score stands in for the last move's average on the donor's side only, and
the rule is read a second way, with the stand-in on both sides, to bound it.

Exit status: 0 a verdict, 1 a stop for research, 2 bad input or a failed run.

Usage:
  python tools/diag/clock_signals.py record --engine sf19.exe --base-ms 10000 --inc-ms 100 \
      --games 120 --workers 8 --out donor.jsonl
  python tools/diag/clock_signals.py record --engine tune.exe --base-ms 3000 --inc-ms 30 \
      --games 300 --workers 8 --out own.jsonl --option TM_Debug=true \
      --option TmFallAverage=511 --option TmFallScore=244 --option TmFallBase=1148
  (`read` turns the printed factor back at those three values, not the engine's own)
  python tools/diag/clock_signals.py read donor-3s.jsonl own-3s.jsonl --cross-donor donor-10s.jsonl \
      --cross-own own-10s.jsonl --donor-source sf19_uci.cpp [--json out.json]
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import threading
import time

import numpy as np

try:
    import chess
except ImportError:  # pragma: no cover
    sys.exit("python-chess is required: use the repository's .venv")

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools"))
import score_unit  # noqa: E402
import wdl_fit  # noqa: E402
from won_battery import completed_iterations  # noqa: E402

BOOK = REPO / "tools" / "books" / "UHO_Lichess_4852_v1.epd"
SCORE = re.compile(r"\bscore (cp|mate) (-?\d+)")
TIME = re.compile(r"\btime (\d+)")
TM_FALLING = re.compile(r"^info string tm iter depth=(\d+) .*\bfalling=([0-9.]+)")

# The falling factor: (11.48 + U) / 100 between 0.576 and 1.728, so U leaves
# the floor at 46.12 and meets the ceiling at 161.32. U is the weighted drop.
FLOOR_U, CEILING_U = 46.12, 161.32
BASE_U = 11.48
PRINTED_FLOOR, PRINTED_CEILING = 0.5765, 1.7275  # a printed factor at or beyond these is at a limit
DONOR_WEIGHTS = (2.30, 1.10)  # the donor's, on its own internal units
OWN_SEEDS = {"TmFallAverage": 511, "TmFallScore": 244, "TmFallBase": 1148,
             "TmSettleFrom": 496, "TmSettleTo": 1879}
# A step of the tune's surface, a sixteenth of each range: what a seed may be off by.
STEPS = {"TmFallAverage": 1500 / 16, "TmFallScore": 800 / 16, "TmFallBase": 9000 / 16}
APART_MAX = 2.0        # steps between the two readings, and between the two controls
RECOVERY_MEDIAN = 3.0  # the recovered drop less the exact one: its median's size
RECOVERY_P90 = 23.0    # and the 90th percentile of its size
LEFT_OUT_MAX = 0.05
POPULATION_MIN = 2000
MIN_ITERATIONS = 5
PRINTED_LIMIT = 200


class Refused(Exception):
    """Bad input: nothing is decided."""


# ---- record -----------------------------------------------------------------

def engine_argv(path: str) -> list[str]:
    return [sys.executable, path] if path.endswith(".py") else [path]


class Engine:
    def __init__(self, path: str, options: list[tuple[str, str]]) -> None:
        self.proc = subprocess.Popen(engine_argv(path), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.send("uci")
        self.until("uciok")
        for name, value in [("Threads", "1"), ("Hash", "64"), *options]:
            self.send(f"setoption name {name} value {value}")
        self.ready()

    def send(self, line: str) -> None:
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()

    def until(self, prefix: str) -> list[str]:
        lines = []
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError(f"the engine closed its output before {prefix}")
            line = line.rstrip("\r\n")
            lines.append(line)
            if line.startswith(prefix):
                return lines

    def ready(self) -> None:
        self.send("isready")
        self.until("readyok")

    def close(self) -> None:
        try:
            self.send("quit")
            self.proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            self.proc.kill()
            self.proc.wait()
        for stream in (self.proc.stdin, self.proc.stdout):
            try:
                stream.close()
            except OSError:
                pass


def parse_search(lines: list[str]) -> dict:
    """The completed iterations of one search, by depth, and the falling factors it printed."""
    completed = completed_iterations(lines)
    iterations = []
    for depth in sorted(completed):
        line = completed[depth]
        kind, value = SCORE.search(line).groups()
        spent = TIME.search(line)
        iterations.append([depth, int(spent.group(1)) if spent else None, kind, int(value),
                           line.split(" pv ")[1].split()[0]])
    falling = [[int(m.group(1)), float(m.group(2))] for m in map(TM_FALLING.match, lines) if m]
    return {"iterations": iterations, "tm_falling": falling}


def opening_lines(book: pathlib.Path, first: int, count: int) -> list[str]:
    out = []
    with book.open(encoding="utf-8") as handle:
        for index, line in enumerate(handle):
            if index >= first + count:
                break
            if index >= first:
                out.append(line.strip())
    if len(out) < count:
        raise Refused(f"{book} has {first + len(out)} lines, {first + count} are needed")
    return out


def opening_board(line: str) -> chess.Board:
    fields = line.split()
    if len(fields) >= 6 and fields[4].isdigit() and fields[5].isdigit():
        return chess.Board(" ".join(fields[:6]))
    board, _ = chess.Board.from_epd(line)
    return board


def play_game(game: int, opening: str, args, write) -> None:
    sides = [Engine(args.engine, args.option), Engine(args.engine, args.option)]
    try:
        for side in sides:
            side.send("ucinewgame")
            side.ready()
        board = opening_board(opening)
        fen = board.fen()
        moves: list[str] = []
        clocks = {chess.WHITE: float(args.base_ms), chess.BLACK: float(args.base_ms)}
        own_moves = {chess.WHITE: 0, chess.BLACK: 0}
        result, reason = "*", "plies"
        for _ in range(args.max_plies):
            if board.is_game_over(claim_draw=True):
                outcome = board.outcome(claim_draw=True)
                result, reason = outcome.result(), outcome.termination.name.lower()
                break
            mover = board.turn
            engine = sides[0] if mover == chess.WHITE else sides[1]
            own_moves[mover] += 1
            before = dict(clocks)
            engine.send(f"position fen {fen}" + (" moves " + " ".join(moves) if moves else ""))
            white, black = (max(0, int(clocks[c])) for c in (chess.WHITE, chess.BLACK))
            began = time.perf_counter()
            engine.send(f"go wtime {white} btime {black} winc {args.inc_ms} binc {args.inc_ms}")
            lines = engine.until("bestmove")
            wall = (time.perf_counter() - began) * 1000.0
            clocks[mover] -= wall
            loss = clocks[mover] < 0
            if not loss:
                clocks[mover] += args.inc_ms
            row = {"kind": "search", "game": game, "ply": board.ply(), "side": "w" if mover else "b",
                   "move": own_moves[mover], "material": wdl_fit.material_count(board),
                   "own_ms": round(before[mover], 1), "other_ms": round(before[not mover], 1),
                   "wall_ms": round(wall, 2), "time_loss": loss, **parse_search(lines)}
            write(row)
            if loss:
                result, reason = ("0-1" if mover else "1-0"), "time_loss"
                break
            move = lines[-1].split()[1]
            board.push_uci(move)
            moves.append(move)
        write({"kind": "game", "game": game, "result": result, "reason": reason, "plies": len(moves)})
    finally:
        for side in sides:
            side.close()


def record(args) -> int:
    path = pathlib.Path(args.engine).resolve()
    if not path.exists():
        raise Refused(f"no engine at {path}")
    args.engine = str(path)  # a relative path does not always start a process on Windows
    args.option = [tuple(o.split("=", 1)) for o in args.option]
    if any(len(o) != 2 for o in args.option):
        raise Refused("an option is Name=Value")
    openings = opening_lines(args.book, args.first_line, args.games)
    out = pathlib.Path(args.out)
    if out.exists():
        raise Refused(f"{out} exists: a recording is never appended to")
    lock = threading.Lock()
    with out.open("w", encoding="utf-8", newline="\n") as handle:
        def write(row: dict) -> None:
            with lock:
                handle.write(json.dumps(row) + "\n")
                handle.flush()
        write({"kind": "header", "engine": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
               "base_ms": args.base_ms, "inc_ms": args.inc_ms, "games": args.games,
               "book": str(args.book), "first_line": args.first_line, "max_plies": args.max_plies,
               "options": dict(args.option), "started": time.strftime("%Y-%m-%dT%H:%M:%S")})
        failed = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(play_game, i, openings[i], args, write) for i in range(args.games)]
            for future in concurrent.futures.as_completed(futures):
                try:
                    future.result()
                except Exception as error:  # noqa: BLE001
                    failed += 1
                    print(f"a game failed: {error}", file=sys.stderr)
    rows = load(out)
    games = [r for r in rows if r["kind"] == "game"]
    losses = sum(r["reason"] == "time_loss" for r in games)
    print(f"{out}: {len(games)} games, {sum(r['kind'] == 'search' for r in rows)} searches, "
          f"{losses} time losses, {failed} failed")
    return 2 if failed else 0


# ---- read -------------------------------------------------------------------

def load(path: pathlib.Path) -> list[dict]:
    rows = [json.loads(line) for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines() if line]
    if not rows or rows[0].get("kind") != "header":
        raise Refused(f"{path}: not a recording (no header)")
    return rows


class DonorScale:
    """The donor's win-rate scale, from the polynomial in its own source file."""

    PATTERN = re.compile(r"\bas\[\]\s*=\s*\{([^}]*)\}")

    def __init__(self, source: pathlib.Path) -> None:
        match = self.PATTERN.search(pathlib.Path(source).read_text(encoding="utf-8"))
        if not match:
            raise Refused(f"{source} defines no `as[]`")
        self.coefficients = [float(v) for v in match.group(1).split(",") if v.strip()]
        if len(self.coefficients) != 4:
            raise Refused(f"{source}: `as[]` has {len(self.coefficients)} coefficients, not 4")

    def a(self, material: int) -> float:
        return float(np.polyval(self.coefficients, min(max(material, 17), 78) / 58.0))

    def internal(self, printed: int, material: int) -> float:
        return printed * self.a(material) / 100.0


class OwnScale:
    def __init__(self, source: pathlib.Path) -> None:
        self.scale = score_unit.WinRateScale(source)

    def internal(self, printed: int, material: int) -> float:
        return float(self.scale.internal(printed, material))


def searches(rows: list[dict]) -> list[list[dict]]:
    """Each side's searches of each game, in order."""
    by_side: dict[tuple[int, str], list[dict]] = {}
    for row in rows:
        if row["kind"] == "search" and not row["time_loss"]:
            by_side.setdefault((row["game"], row["side"]), []).append(row)
    return [sorted(v, key=lambda r: r["ply"]) for _, v in sorted(by_side.items())]


def final(row: dict) -> tuple[str, int] | None:
    return (row["iterations"][-1][2], row["iterations"][-1][3]) if row["iterations"] else None


def own_drop(previous: dict, row: dict, scale, weights: tuple[float, float], stand_in: float) -> dict | None:
    """Basilisk's weighted drop at its last completed iteration, from the factor it printed.

    Between the limits the drop is 100 f - 11.48. Outside them it is carried from the
    latest earlier iteration i whose factor was between them: the factor's formula at
    i and at the last iteration n differs by (w1 + w2)(s_i - s_n) + w2 (fb_n - fb_i),
    fb being the score four iterations back, and the unknown average cancels. With no
    such iteration the stand-in's drop is used. A value on the wrong side of the limit
    the engine printed is set to that limit. None: the lines do not match the iterations.
    """
    its, printed = row["iterations"], row["tm_falling"]
    if [it[0] for it in its] != [p[0] for p in printed]:
        return None
    factor = [p[1] for p in printed]
    n = len(its) - 1
    last = scale.internal(final(previous)[1], previous["material"])
    score = [scale.internal(it[3], row["material"]) if it[2] == "cp" else None for it in its]

    def four_back(j: int) -> float | None:
        return score[j - 4] if j >= 4 else last

    def carried() -> float | None:
        for i in range(n - 1, -1, -1):
            if PRINTED_FLOOR < factor[i] < PRINTED_CEILING and score[i] is not None and four_back(i) is not None:
                return (100.0 * factor[i] - BASE_U + (weights[0] + weights[1]) * (score[i] - score[n])
                        + weights[1] * (four_back(n) - four_back(i)))
        return None

    state = state_printed(factor[n])
    recovered = carried()
    if state == "between":
        exact = 100.0 * factor[n] - BASE_U
        return {"u_own": exact, "source": "exact", "state": state,
                "recovery_error": None if recovered is None else recovered - exact}
    value, source = (recovered, "recovered") if recovered is not None else (stand_in, "stand-in")
    value = min(value, FLOOR_U) if state == "floor" else max(value, CEILING_U)
    return {"u_own": value, "source": source, "state": state, "recovery_error": None}


def falling_population(rows: list[dict], scale, weights: tuple[float, float], own_factor: bool = False,
                       left_out: list | None = None) -> list[dict]:
    """Searches with a previous own search, five completed iterations, a final score that
    is no mate and inside the printed limit, and a previous final score that is no mate.
    With `own_factor`, each also carries Basilisk's drop from its printed factor, and a
    search whose `tm iter` lines do not match its iterations is left out and counted."""
    out = []
    for line in searches(rows):
        for previous, row in zip(line, line[1:]):
            its = row["iterations"]
            if len(its) < MIN_ITERATIONS or final(row)[0] != "cp" or abs(final(row)[1]) > PRINTED_LIMIT:
                continue
            last = final(previous)
            if last is None or last[0] != "cp":
                continue
            earlier = its[-5]
            if earlier[2] != "cp":
                continue
            now = scale.internal(its[-1][3], row["material"])
            d1 = scale.internal(last[1], previous["material"]) - now
            d2 = scale.internal(earlier[3], row["material"]) - now
            printed = row["tm_falling"][-1][1] if row["tm_falling"] else None
            entry = {"game": row["game"], "d1": d1, "d2": d2, "u": weights[0] * d1 + weights[1] * d2,
                     "printed_falling": printed}
            if own_factor:
                own = own_drop(previous, row, scale, weights, entry["u"])
                if own is None:
                    if left_out is not None:
                        left_out.append(row["game"])
                    continue
                entry.update(own)
            out.append(entry)
    return out


def settled_k(row: dict) -> int:
    """The last completed depth less the depth at which the first move last changed;
    the first iteration counts as a change."""
    its = row["iterations"]
    changed_at = its[0][0]
    for before, now in zip(its, its[1:]):
        if now[4] != before[4]:
            changed_at = now[0]
    return its[-1][0] - changed_at


def instability_stand_in(row: dict) -> float:
    changes = 0.0
    for before, now in zip(row["iterations"], row["iterations"][1:]):
        changes = changes / 2.0 + (now[4] != before[4])
    return changes


def settled_population(rows: list[dict]) -> list[dict]:
    return [{"game": r["game"], "k": settled_k(r), "depth": r["iterations"][-1][0],
             "changes": instability_stand_in(r)}
            for line in searches(rows) for r in line
            if len(r["iterations"]) >= MIN_ITERATIONS and final(r)[0] == "cp"]


def shares(u: np.ndarray) -> tuple[float, float]:
    return float(np.mean(u < FLOOR_U)), float(np.mean(u >= CEILING_U))


def conversion(q_lo: float, q_hi: float, own_u) -> dict:
    """The weights' factor c and the base b that put Basilisk's drops at the donor's two shares."""
    t_lo, t_hi = (float(np.quantile(own_u, q)) for q in (q_lo, 1.0 - q_hi))
    c = 115.2 / (t_hi - t_lo) if t_hi > t_lo else float("inf")
    return {"t_lo": t_lo, "t_hi": t_hi, "c": c, "b": 57.6 - c * t_lo}


def seeds_of(c: float, b: float) -> dict:
    """The three seeds, unrounded."""
    return {"TmFallAverage": 511 * c, "TmFallScore": 244 * c, "TmFallBase": 100 * b}


def steps_apart(first: dict, second: dict) -> float:
    return max(abs(first[k] - second[k]) / STEPS[k] for k in STEPS)


def too_far(steps: float) -> bool:
    """More than two steps: the mean of two readings could be over a step from the truth."""
    return steps > APART_MAX


def two_readings(donor_u, own_true, own_stand_in) -> dict:
    """Reading A, Basilisk's drops from its own factor, and reading B, by the stand-in; and their mean."""
    q_lo, q_hi = shares(donor_u)
    a, b = conversion(q_lo, q_hi, own_true), conversion(q_lo, q_hi, own_stand_in)
    return {"q_lo": q_lo, "q_hi": q_hi, "a": a, "b": b,
            "c": (a["c"] + b["c"]) / 2.0, "base": (a["b"] + b["b"]) / 2.0}


def by_game(population: list[dict]) -> list[np.ndarray]:
    games: dict[int, list[int]] = {}
    for index, p in enumerate(population):
        games.setdefault(p["game"], []).append(index)
    return [np.asarray(v) for v in games.values()]


def mean_interval(donor: list[dict], own: list[dict], reps: int = 1000, seed: int = 1) -> dict | None:
    """The 95% intervals of the mean's c and b, both recordings resampled by game."""
    rng = np.random.default_rng(seed)
    donor_u = np.asarray([p["u"] for p in donor])
    own_true, own_stand_in = (np.asarray([p[k] for p in own]) for k in ("u_own", "u"))
    dg, og = by_game(donor), by_game(own)
    values = []
    for _ in range(reps):
        d = np.concatenate([dg[i] for i in rng.integers(0, len(dg), len(dg))])
        o = np.concatenate([og[i] for i in rng.integers(0, len(og), len(og))])
        r = two_readings(donor_u[d], own_true[o], own_stand_in[o])
        if np.isfinite(r["c"]):
            values.append((r["c"], r["base"]))
    if not values:
        return None
    c, b = np.asarray(values).T
    return {"c": [float(np.percentile(c, 2.5)), float(np.percentile(c, 97.5))],
            "b": [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]}


def rule_f(donor: list[dict], own: list[dict], left_out: int = 0, reps: int = 1000) -> dict:
    """Rule F as amended: keep the seeds, or move the weights and the base so that
    Basilisk's own drops leave the floor and meet the ceiling at the donor's shares.
    `own` is a population taken with `own_factor`."""
    out = {"populations": [len(donor), len(own)], "left_out": left_out, "stops": []}
    if min(len(donor), len(own)) < POPULATION_MIN:
        out["stops"].append(f"a population under {POPULATION_MIN}: {len(donor)} and {len(own)}")
        return out
    donor_u = np.asarray([p["u"] for p in donor])
    own_true, own_stand_in = (np.asarray([p[k] for p in own]) for k in ("u_own", "u"))
    states = [p["state"] for p in own]
    own_lo, own_hi = states.count("floor") / len(own), states.count("ceiling") / len(own)
    r = two_readings(donor_u, own_true, own_stand_in)
    q_lo, q_hi = r["q_lo"], r["q_hi"]
    keep = q_hi > 0 and 0.75 <= own_hi / q_hi <= 1.33 and abs(own_lo - q_lo) <= 0.05
    errors = np.asarray([p["recovery_error"] for p in own if p["recovery_error"] is not None])
    sources = [p["source"] for p in own]
    out.update({
        "donor_under_onset": q_lo, "donor_top": q_hi, "own_printed_floor": own_lo, "own_printed_top": own_hi,
        "own_stand_in_under_onset": float(np.mean(own_stand_in < FLOOR_U)),
        "own_stand_in_top": float(np.mean(own_stand_in >= CEILING_U)),
        "keep": keep, "reading_a": r["a"], "reading_b": r["b"], "c": r["c"], "b": r["base"],
        "sources": {k: sources.count(k) / len(own) for k in ("exact", "recovered", "stand-in")},
        "recovery": {"searches": len(errors),
                     "median": float(np.median(errors)) if len(errors) else None,
                     "p90_size": float(np.percentile(np.abs(errors), 90)) if len(errors) else None},
    })
    total = len(own) + left_out
    if left_out / total > LEFT_OUT_MAX:
        out["stops"].append(f"{left_out} of {total} searches left out for unmatched lines, over {LEFT_OUT_MAX:.0%}")
    if not len(errors):
        out["stops"].append("the recovery has no search to be checked on")
    elif abs(out["recovery"]["median"]) > RECOVERY_MEDIAN or out["recovery"]["p90_size"] > RECOVERY_P90:
        out["stops"].append(f"the recovery misses: median {out['recovery']['median']:.2f}, 90th percentile "
                            f"of its size {out['recovery']['p90_size']:.2f}")
    if not all(np.isfinite(r[k]["c"]) for k in ("a", "b")):
        out["stops"].append("Basilisk's population has no width between the donor's shares")
        out["seeds"] = None
        return out
    first, second = seeds_of(r["a"]["c"], r["a"]["b"]), seeds_of(r["b"]["c"], r["b"]["b"])
    out["unrounded"] = seeds_of(r["c"], r["base"])
    out["readings_apart"] = steps_apart(first, second)
    out["interval"] = mean_interval(donor, own, reps)
    # Reported: the unrecovered searches placed beyond every quantile, the stand-in's
    # own error in seeds, and the ratio by the in-search drop alone.
    beyond = np.where(np.asarray(sources) == "stand-in",
                      np.where(np.asarray(states) == "floor", -1e9, 1e9), own_true)
    spread = lambda values: float(np.quantile(values, 0.94) - np.quantile(values, 0.75))  # noqa: E731
    out["reported"] = {
        "reading_a_unrecovered_beyond": conversion(q_lo, q_hi, beyond),
        "stand_in_on_itself": conversion(own_lo, own_hi, own_stand_in),
        "agreement": agreement(own),
        "d2_ratio": spread([DONOR_WEIGHTS[1] * p["d2"] for p in donor])
                    / spread([OWN_SEEDS["TmFallScore"] / 100.0 * p["d2"] for p in own]),
    }
    if not keep:
        if not 0.3 <= r["c"] <= 1.5:
            out["stops"].append(f"c {r['c']:.3f} outside 0.3 to 1.5")
        if not -25.0 <= r["base"] <= 30.0:
            out["stops"].append(f"b {r['base']:.2f} outside -25 to 30")
        if too_far(out["readings_apart"]):
            out["stops"].append(f"the two readings are {out['readings_apart']:.2f} steps apart, over {APART_MAX:g}")
        if out["interval"] is None or out["interval"]["c"][0] <= 1.0 <= out["interval"]["c"][1]:
            out["stops"].append("the conversion is not told from none: the interval of c contains 1")
    out["seeds"] = ({k: OWN_SEEDS[k] for k in STEPS} if keep else
                    {k: round(v) for k, v in out["unrounded"].items()})
    return out


def cross_stops(f: dict, cross_f: dict, s: dict, cross_s: dict) -> list[str]:
    """The cross-check: the other control must give the same verdicts and, where rule F
    moves, seeds within two steps."""
    stops = []
    if s["keep"] != cross_s["keep"]:
        stops.append("rule S keeps at one control and moves at the other")
    if "keep" not in f or "keep" not in cross_f:
        return stops
    if f["keep"] != cross_f["keep"]:
        stops.append("rule F keeps at one control and moves at the other")
    elif not f["keep"] and f.get("unrounded") and cross_f.get("unrounded"):
        apart = steps_apart(f["unrounded"], cross_f["unrounded"])
        if too_far(apart):
            stops.append(f"the two controls' seeds are {apart:.2f} steps apart, over {APART_MAX:g}")
    return stops


def rule_s(donor_k, own_k) -> dict:
    rho = float(np.mean(own_k)) / float(np.mean(donor_k))
    keep = 0.9 <= rho <= 1.1
    out = {"donor_mean_k": float(np.mean(donor_k)), "own_mean_k": float(np.mean(own_k)), "rho": rho,
           "keep": keep, "stops": []}
    if not 0.6 <= rho <= 1.2:
        out["stops"].append(f"rho {rho:.3f} outside 0.6 to 1.2")
    out["seeds"] = ({"TmSettleFrom": 496, "TmSettleTo": 1879} if keep else
                    {"TmSettleFrom": round(496 * rho), "TmSettleTo": round(1879 * rho)})
    return out


def state_by_u(u: float) -> str:
    return "floor" if u <= FLOOR_U else "ceiling" if u >= CEILING_U else "between"


def state_printed(falling: float) -> str:
    return "floor" if falling <= 0.5765 else "ceiling" if falling >= 1.7275 else "between"


def agreement(population: list[dict]) -> float | None:
    printed = [p for p in population if p["printed_falling"] is not None]
    if not printed:
        return None
    return float(np.mean([state_by_u(p["u"]) == state_printed(p["printed_falling"]) for p in printed]))


def control(rows: list[dict]) -> tuple[int, int]:
    return rows[0]["base_ms"], rows[0]["inc_ms"]


def pairing(donor_path, own_path, donor_scale, own_scale, reps: int) -> dict:
    """Both rules on one pairing, the two recordings at one control."""
    donor_rows, own_rows = load(donor_path), load(own_path)
    if control(donor_rows) != control(own_rows):
        raise Refused(f"{donor_path} is at {control(donor_rows)} and {own_path} at {control(own_rows)}: "
                      "both recordings of a pairing are at one control")
    own_weights = (OWN_SEEDS["TmFallAverage"] / 100.0, OWN_SEEDS["TmFallScore"] / 100.0)
    donor_fall = falling_population(donor_rows, donor_scale, DONOR_WEIGHTS)
    if not any(r["kind"] == "search" and r["tm_falling"] for r in own_rows):
        raise Refused(f"{own_path} has no `tm iter` lines: record it with TM_Debug=true")
    left_out: list = []
    own_fall = falling_population(own_rows, own_scale, own_weights, own_factor=True, left_out=left_out)
    donor_set, own_set = settled_population(donor_rows), settled_population(own_rows)
    return {
        "control": list(control(donor_rows)),
        "donor": {k: donor_rows[0][k] for k in ("engine", "sha256", "games")},
        "own": {k: own_rows[0][k] for k in ("engine", "sha256", "games", "options")},
        "falling": rule_f(donor_fall, own_fall, len(left_out), reps),
        "settled": rule_s([p["k"] for p in donor_set], [p["k"] for p in own_set]),
        "reported": {
            "median_depth": [float(np.median([p["depth"] for p in donor_set])),
                             float(np.median([p["depth"] for p in own_set]))],
            "mean_changes_stand_in": [float(np.mean([p["changes"] for p in donor_set])),
                                      float(np.mean([p["changes"] for p in own_set]))],
            "time_losses": [sum(r.get("reason") == "time_loss" for r in rows if r["kind"] == "game")
                            for rows in (donor_rows, own_rows)],
        },
    }


def read(args) -> tuple[dict, int]:
    donor_scale, own_scale = DonorScale(args.donor_source), OwnScale(args.own_source)
    check = donor_scale.internal(100, 58)
    if abs(check - sum(donor_scale.coefficients)) > 0.5:
        raise Refused(f"the donor's printed 100 at material 58 is {check:.2f}, not the coefficients' sum")
    if (args.cross_donor is None) != (args.cross_own is None):
        raise Refused("the cross-check is a pair: --cross-donor and --cross-own")
    report = {"donor_scale_at_58": check,
              "deciding": pairing(args.donor, args.own, donor_scale, own_scale, args.reps)}
    deciding = report["deciding"]
    stops = [f"deciding: {s}" for s in deciding["falling"]["stops"] + deciding["settled"]["stops"]]
    if args.cross_donor is None:
        stops.append("no cross-check pair: nothing is decided at one control")
    else:
        cross = report["cross"] = pairing(args.cross_donor, args.cross_own, donor_scale, own_scale, args.reps)
        if cross["control"] == deciding["control"]:
            raise Refused("the cross-check is at the deciding pairing's control")
        stops += [f"cross-check: {s}" for s in cross["falling"]["stops"] + cross["settled"]["stops"]]
        stops += cross_stops(deciding["falling"], cross["falling"], deciding["settled"], cross["settled"])
    report["stops"] = stops
    report["verdict"] = "stop" if stops else "seeds"
    report["seeds"] = None if stops else {**deciding["falling"]["seeds"], **deciding["settled"]["seeds"]}
    return report, 1 if stops else 0


def show_pairing(name: str, p: dict) -> None:
    f, s, r = p["falling"], p["settled"], p["reported"]
    print(f"{name}: both at {p['control'][0]}+{p['control'][1]} ms")
    print(f"  falling: populations {f['populations'][0]} and {f['populations'][1]}, {f['left_out']} left out")
    if "keep" in f:
        print(f"    the donor under the onset {f['donor_under_onset']:.3f}, at the top {f['donor_top']:.3f}; "
              f"Basilisk printed {f['own_printed_floor']:.3f} and {f['own_printed_top']:.3f}, "
              f"by the stand-in {f['own_stand_in_under_onset']:.3f} and {f['own_stand_in_top']:.3f}")
        src, rec = f["sources"], f["recovery"]
        print(f"    Basilisk's drops: exact {src['exact']:.1%}, recovered {src['recovered']:.1%}, "
              f"stand-in {src['stand-in']:.1%}; the recovery on {rec['searches']} searches: median "
              f"{rec['median']:+.2f}, 90th percentile of its size {rec['p90_size']:.2f}")
        for key, label in (("reading_a", "A, its own factor"), ("reading_b", "B, the stand-in")):
            print(f"    reading {label}: c {f[key]['c']:.3f}, b {f[key]['b']:.2f} "
                  f"(t {f[key]['t_lo']:.1f} to {f[key]['t_hi']:.1f})")
    if f.get("seeds") is not None:
        interval, rep = f["interval"], f["reported"]
        print(f"    the mean: c {f['c']:.3f}" + (f" [{interval['c'][0]:.3f}, {interval['c'][1]:.3f}]" if interval else "")
              + f", b {f['b']:.2f}" + (f" [{interval['b'][0]:.2f}, {interval['b'][1]:.2f}]" if interval else "")
              + f"; the readings {f['readings_apart']:.2f} steps apart; "
              + ("the seeds stay" if f["keep"] else f"seeds {f['seeds']}"))
        print(f"    reported: A with the unrecovered beyond every quantile c "
              f"{rep['reading_a_unrecovered_beyond']['c']:.3f}, b {rep['reading_a_unrecovered_beyond']['b']:.2f}; "
              f"the stand-in on itself c {rep['stand_in_on_itself']['c']:.3f}, b "
              f"{rep['stand_in_on_itself']['b']:.2f}; agreement {rep['agreement']:.1%}; by d2 alone "
              f"{rep['d2_ratio']:.3f}")
    print(f"  settled: mean k {s['donor_mean_k']:.2f} and {s['own_mean_k']:.2f}, rho {s['rho']:.3f}; "
          + ("the seeds stay" if s["keep"] else f"seeds {s['seeds']}"))
    print(f"  reported: median depth {r['median_depth']}, changes stand-in {r['mean_changes_stand_in']}, "
          f"time losses {r['time_losses']}")


def show(report: dict) -> None:
    print(f"the donor's printed 100 at material 58 is {report['donor_scale_at_58']:.2f} internal")
    show_pairing("deciding", report["deciding"])
    if "cross" in report:
        show_pairing("cross-check", report["cross"])
    for stop in report["stops"]:
        print(f"STOP: {stop}")
    print(f"verdict: {report['verdict']}" + (f" {report['seeds']}" if report["seeds"] else ""))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    rec = sub.add_parser("record")
    rec.add_argument("--engine", required=True)
    rec.add_argument("--base-ms", type=int, required=True)
    rec.add_argument("--inc-ms", type=int, required=True)
    rec.add_argument("--games", type=int, required=True)
    rec.add_argument("--workers", type=int, default=1)
    rec.add_argument("--out", required=True)
    rec.add_argument("--option", action="append", default=[], metavar="Name=Value")
    rec.add_argument("--book", type=pathlib.Path, default=BOOK)
    rec.add_argument("--first-line", type=int, default=0)
    rec.add_argument("--max-plies", type=int, default=300)
    rd = sub.add_parser("read")
    rd.add_argument("donor", type=pathlib.Path)
    rd.add_argument("own", type=pathlib.Path)
    rd.add_argument("--donor-source", type=pathlib.Path, required=True,
                    help="the donor's source file holding its win-rate polynomial `as[]`")
    rd.add_argument("--own-source", type=pathlib.Path, default=score_unit.SOURCE)
    rd.add_argument("--cross-donor", type=pathlib.Path, help="the donor at the other control")
    rd.add_argument("--cross-own", type=pathlib.Path, help="Basilisk at the other control")
    rd.add_argument("--reps", type=int, default=1000, help="resamples by game for the interval")
    rd.add_argument("--json", type=pathlib.Path)
    args = parser.parse_args(argv)
    try:
        if args.mode == "record":
            return record(args)
        report, status = read(args)
    except (Refused, wdl_fit.Refused, OSError, ValueError, KeyError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    show(report)
    if args.json:
        args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return status


if __name__ == "__main__":
    sys.exit(main())
