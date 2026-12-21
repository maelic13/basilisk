#!/usr/bin/env python3
"""One side of a Colosseum PGN replayed at its own clocks, one row per search.

Each game gets one engine process: `ucinewgame`, then for every move the named
side played, `position ... moves ...` and `go` with both clocks as the game sent
them: each move's `c=` where Colosseum 0.6.0 on wrote it, else rebuilt from the
`t=` comments and the header's control (either form; a period control sends
`movestogo` too). `TM_Debug` and `Diag` are on, so a
row holds the budget the engine set, what the search spent and the counters of
the fail-high stop's firing read (the aspiration counters, `fhstop_fired`, the
ply-cap counters, the time manager's effort counters, the longest window's start
and length), and the root's best-move changes over its completed iterations.
It also holds the last iteration's time factors (after 1.12.0),
which `clock_replay.py` reads.
With `--option Threads=4` (options are sent after the replay's own Threads 1) a
row also holds what the pool's choice was made from: `move`, the move played;
`main_move`, `main_depth` and `main_searched`, the main thread's last iteration
and the depth it really searched; `thread_depths`, every thread's completed
depth; and `hashfull`. `smp_read.py result` reads them.
`replay_read.py` turns the rows into the firing read's outputs.

The game is replayed, not played: the engine's own move is thrown away and the
game's next position is searched, so every arm reads the same positions at the
same clocks. Nothing is judged here; a consumer aggregates the rows.

The engine must advertise `Diag`: a Diag or Tune build. Every `--option` is sent
after `uci`, so one binary with `B5FailHighStop` set gives the three arms of a
firing read (a Tune build advertises it; a Diag build does not).

Usage:
  python tools/diag/replay_games.py --engine tune.exe --pgn games.pgn --side basilisk-b47-on \
      --games 300 --out rows.jsonl [--option B5FailHighStop=200]
"""

from __future__ import annotations

import argparse
import dataclasses
import decimal
import json
import pathlib
import re
import subprocess
import sys
import time

try:
    import chess
    import chess.pgn
except ImportError:  # pragma: no cover
    sys.exit("python-chess is required: pip install chess")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from won_battery import completed_iterations, root_changes
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from wdl_fit import material_count

INFO_SCORE = re.compile(r"\bscore (cp|mate) (-?\d+)")
INFO_DEPTH = re.compile(r"^info depth (\d+)\b")
TM_LINE = re.compile(r"soft_ms=(-?\d+) hard_ms=(-?\d+) elapsed_ms=(-?\d+) dispatch_ms=(-?\d+)"
                     r" longest_window_start_ms=(-?\d+) longest_window_ms=(-?\d+)")
# The clock prints its factors after every iteration.
TM_ITERATION = re.compile(r"tm iter .* falling=(\S+) reduction=(\S+) instability=(\S+) effort=(\S+) total_ms=")
KV_TOKEN = re.compile(r"(\w+)=(-?\d+)")
SEARCHED = re.compile(r"tm iter depth=(\d+) searched=(\d+) ")
POOL_DEPTH = re.compile(r"\b(?:main|t\d+)=(\d+)")
HASHFULL = re.compile(r" hashfull (\d+)\b")
TABLE_COUNTERS = ("tt_probes", "tt_hits", "tt_cutoffs", "root_tt_probe_first", "root_tt_mismatch_first",
                  "root_tt_probe_fl", "root_tt_mismatch_fl", "root_tt_probe_fh", "root_tt_mismatch_fh")
COUNTERS = ("asp_windows", "asp_fail_low", "asp_fail_high", "asp_researches", "asp_giveup",
            "asp_nodes_windowed", "asp_nodes_failed", "asp_nodes_giveup",
            "asp_fail_high_research_nodes", "fhstop_fired", "ply_cap_hits", "ply_cap_in_check",
            "qs_ply_cap_hits", "qs_ply_cap_in_check", "root_effort_hi", "root_effort_lo",
            "interior_nodes", "qs_nodes")


# ---- Time controls ------------------------------------------------------------
#
# Colosseum has written two forms of the control. Up to 0.5.0 one TimeControl
# tag named both sides in milliseconds: `white 3000ms+30ms; black 3000ms+30ms`,
# a side being `<base>ms+<inc>ms`, `<base>ms`, `movetime/<ms>ms`, `nodes/<n>` or
# `depth/<d>`. From 0.6.0 the tag is the PGN standard's, in seconds: `3+0.03`,
# `300`, `40/10` (40 moves in 10 s, repeating), `40/10+0.1`, `0.1/move` for a
# fixed time a move and `-` for a side bounded by nodes or depth; sides with
# different controls get WhiteTimeControl and BlackTimeControl instead.

LEGACY_SIDES = re.compile(r"^white (\S+); black (\S+)$")
LEGACY_CLOCK = re.compile(r"^(\d+)ms(?:\+(\d+)ms)?$")
LEGACY_MOVETIME = re.compile(r"^movetime/(\d+)ms$")
LEGACY_NO_CLOCK = re.compile(r"^(?:nodes|depth)/\d+$")
SECONDS = r"\d+(?:\.\d+)?"
STANDARD_CLOCK = re.compile(rf"^(?:(\d+)/)?({SECONDS})(?:\+({SECONDS}))?$")
STANDARD_MOVETIME = re.compile(rf"^({SECONDS})/move$")


@dataclasses.dataclass(frozen=True)
class SideControl:
    """One side's control, in milliseconds.

    `kind` is "clock" (sudden death, increment or moves per period), "movetime"
    (a fixed time a move) or "none" (nodes or depth: no clock at all). On a
    clock `base_ms` is the starting clock, which for a period control is one
    period's time, and `moves` the moves a period holds, None without periods.
    """

    kind: str
    base_ms: int | None = None
    inc_ms: int = 0
    moves: int | None = None
    movetime_ms: int | None = None

    def moves_to_go(self, played: int) -> int | None:
        """The moves to go a side is sent after `played` moves on its clock."""
        return None if self.moves is None else self.moves - played % self.moves

    def credit_after(self, played: int) -> int:
        """What the clock gains once the side has made its `played`-th move:
        the increment, and the next period's time when that move ended one."""
        ends_period = self.moves is not None and played % self.moves == 0
        return self.inc_ms + ((self.base_ms or 0) if ends_period else 0)


def _ms(seconds: str, form: str) -> int:
    """Seconds as whole milliseconds: Colosseum writes them exactly, so a
    fraction of a millisecond means the form is not one it wrote."""
    value = decimal.Decimal(seconds) * 1000
    if value != value.to_integral_value():
        raise ValueError(f"cannot read the time control {form!r}: {seconds} s is not whole milliseconds")
    return int(value)


def _standard_side(text: str) -> SideControl:
    """One side's control in the PGN standard's form (Colosseum 0.6.0 on)."""
    if text == "-":
        return SideControl("none")
    if match := STANDARD_MOVETIME.match(text):
        return SideControl("movetime", movetime_ms=_ms(match.group(1), text))
    match = STANDARD_CLOCK.match(text)
    if match is None:
        raise ValueError(f"cannot read the time control {text!r}")
    moves, base, inc = match.groups()
    if moves is not None and int(moves) <= 0:
        raise ValueError(f"cannot read the time control {text!r}: a period of no moves")
    return SideControl("clock", base_ms=_ms(base, text), inc_ms=_ms(inc, text) if inc else 0,
                       moves=int(moves) if moves is not None else None)


def _legacy_side(text: str, form: str) -> SideControl:
    """One side of the 0.5.0 form."""
    if match := LEGACY_CLOCK.match(text):
        return SideControl("clock", base_ms=int(match.group(1)), inc_ms=int(match.group(2) or 0))
    if match := LEGACY_MOVETIME.match(text):
        return SideControl("movetime", movetime_ms=int(match.group(1)))
    if LEGACY_NO_CLOCK.match(text):
        return SideControl("none")
    raise ValueError(f"cannot read the time control {form!r}")


def control_value(text: str) -> dict[bool, SideControl]:
    """Both sides' controls from one TimeControl value, in either form."""
    text = text.strip()
    if match := LEGACY_SIDES.match(text):
        return {chess.WHITE: _legacy_side(match.group(1), text), chess.BLACK: _legacy_side(match.group(2), text)}
    side = _standard_side(text)
    return {chess.WHITE: side, chess.BLACK: side}


def game_control(headers) -> dict[bool, SideControl]:
    """Both sides' controls from a game's headers: the TimeControl tag in
    either form, or the WhiteTimeControl and BlackTimeControl pair a game of
    unequal controls has instead. Refuses, with ValueError, a game with no
    control, with both forms, or with a value neither form reads (the PGN
    standard's `?`, sandclock `*` and multi-period `:` forms among them)."""
    white, black = headers.get("WhiteTimeControl"), headers.get("BlackTimeControl")
    single = headers.get("TimeControl")
    if white is None and black is None:
        if single is None:
            raise ValueError("cannot read the time control: the game has no TimeControl tag")
        return control_value(single)
    if white is None or black is None or single is not None:
        raise ValueError(f"cannot read the time control: TimeControl {single!r}, "
                         f"WhiteTimeControl {white!r}, BlackTimeControl {black!r}")
    return {chess.WHITE: _standard_side(white.strip()), chess.BLACK: _standard_side(black.strip())}


def parse_control(header: str) -> tuple[dict[bool, int], dict[bool, int]]:
    """Both sides' starting clocks and increments, in milliseconds, from one
    TimeControl value. Its callers rebuild a sudden-death or increment clock,
    so a period control, a fixed time a move or a side with no clock is
    refused rather than read as a clock it is not; `game_control` reads them."""
    controls = control_value(header)
    for side in controls.values():
        if side.kind != "clock" or side.moves is not None:
            raise ValueError(f"cannot read the time control {header!r} as a base and an increment: "
                             "read it with game_control")
    return ({side: control.base_ms for side, control in controls.items()},
            {side: control.inc_ms for side, control in controls.items()})


# ---- Move comments and clocks ---------------------------------------------------
#
# A Colosseum move comment is `{s=<score> d=<depth> t=<ms>ms h=<ms>ms n=<nodes>
# c=<ms>ms}`; 0.5.0 wrote no c=, and a field the writer has no value for is
# left out. A book move is `{book}`. A search that lost on time is written as
# `{forfeit t=... h=...}` before the result, which python-chess joins to the
# last move's comment, so only the text before `forfeit` is that move's own.

FORFEIT = re.compile(r"\bforfeit\b")
MS_FIELDS = ("t", "h", "c")
INT_FIELDS = ("d", "n")


def move_fields(comment: str | None) -> dict:
    """A move comment's own fields: s as written, d and n as integers, t, h
    and c in milliseconds; `book` and `forfeit` (the forfeit's text) when set."""
    text = comment or ""
    own, forfeit = text, None
    if match := FORFEIT.search(text):
        own, forfeit = text[:match.start()], text[match.end():].strip()
    fields: dict = {}
    if own.strip() == "book":
        fields["book"] = True
    for token in own.split():
        key, sep, value = token.partition("=")
        if not sep:
            continue
        if key == "s":
            fields["s"] = value
        elif key in INT_FIELDS and re.fullmatch(r"-?\d+", value):
            fields[key] = int(value)
        elif key in MS_FIELDS and re.fullmatch(r"-?\d+ms", value):
            fields[key] = int(value[:-2])
    if forfeit is not None:
        fields["forfeit"] = forfeit
    return fields


# How far a written c= may stand from the clock rebuilt from the clock before
# the move: c= and t= are both rounded down to the millisecond, so the previous
# c= less t= plus the credit can differ from the next c= by one.
C_TOLERANCE_MS = 1


def trace_clocks(game: chess.pgn.Game, controls: dict[bool, SideControl] | None = None) -> list[dict]:
    """Every mainline move with the mover's clock as it stood before it.

    Per move: `side`, `book`, `spent` (t=, or None), `before` and `after`
    (the mover's clock either side of the move, None for a side with no clock
    or once it is unknown), `movestogo`, `c` (the written clock after the
    move, or None) and `disagreement` (c= less the rebuilt clock, when they
    differ by more than C_TOLERANCE_MS, else None).

    The clock after a move is its c= where the comment has one; otherwise it
    is rebuilt as the harness charged it, max(0, before - t) plus the
    increment and, when the move ended a period, the next period's time. A
    book move is not on the clock: it charges nothing and is not counted
    towards a period. A move with neither t= nor c= leaves its side's clock
    unknown from then on. Each c= is checked against the clock rebuilt from
    the clock before that move, so the check never accumulates rounding.
    """
    controls = controls if controls is not None else game_control(game.headers)
    clock = {side: control.base_ms if control.kind == "clock" else None for side, control in controls.items()}
    played = {chess.WHITE: 0, chess.BLACK: 0}
    board = game.board()
    rows = []
    for node in game.mainline():
        side, control = board.turn, controls[board.turn]
        fields = move_fields(node.comment)
        row = {"side": side, "book": bool(fields.get("book")), "spent": fields.get("t"),
               "before": clock[side], "after": clock[side], "movestogo": None, "c": fields.get("c"),
               "disagreement": None}
        if control.kind == "clock" and not row["book"]:
            row["movestogo"] = control.moves_to_go(played[side])
            played[side] += 1
            rebuilt = None
            if clock[side] is not None and row["spent"] is not None:
                rebuilt = max(0, clock[side] - row["spent"]) + control.credit_after(played[side])
            if row["c"] is not None:
                if rebuilt is not None and abs(row["c"] - rebuilt) > C_TOLERANCE_MS:
                    row["disagreement"] = row["c"] - rebuilt
                clock[side] = row["c"]
            else:
                clock[side] = rebuilt
            row["after"] = clock[side]
        rows.append(row)
        board.push(node.move)
    return rows


def disagreements(trace: list[dict]) -> list[dict]:
    """The moves whose c= disagrees with the rebuilt clock, by ply."""
    return [{"ply": ply, "side": "white" if row["side"] == chess.WHITE else "black", "c": row["c"],
             "rebuilt": row["c"] - row["disagreement"]}
            for ply, row in enumerate(trace) if row["disagreement"] is not None]


def rebuild_clocks(game: chess.pgn.Game) -> list[dict]:
    """Every move with both clocks as they stood when it was searched.

    A move's comment holds what it spent and, from Colosseum 0.6.0, the
    mover's clock after it (c=), which is used where present; otherwise the
    mover's clock falls by what it spent and gains the increment (and the next
    period's time at a period's end), as the harness that wrote the comment
    charged it. A replay sends both clocks, so both sides must be on one. A
    row's `clock_disagreement` is c= less the rebuilt clock where they differ
    by more than a millisecond, else None. A book move's row has `book` set
    and no time; it is not searched.
    """
    controls = game_control(game.headers)
    for side, control in controls.items():
        if control.kind != "clock":
            raise ValueError(f"round {game.headers.get('Round')}: {'white' if side else 'black'} has no clock "
                             "to replay at")
    trace = trace_clocks(game, controls)
    clock = {side: control.base_ms for side, control in controls.items()}
    board = game.board()
    moves: list[str] = []
    rows = []
    for node, step in zip(game.mainline(), trace):
        side = board.turn
        if step["spent"] is None and not step["book"]:
            raise ValueError(f"move {len(moves)} of round {game.headers.get('Round')} has no t=")
        if clock[chess.WHITE] is None or clock[chess.BLACK] is None:
            raise ValueError(f"move {len(moves)} of round {game.headers.get('Round')}: a clock is unknown")
        rows.append({"side": side, "moves": list(moves), "san": board.san(node.move), "spent": step["spent"],
                     "book": step["book"], "material": material_count(board),
                     "wtime": clock[chess.WHITE], "btime": clock[chess.BLACK],
                     "winc": controls[chess.WHITE].inc_ms, "binc": controls[chess.BLACK].inc_ms,
                     "movestogo": step["movestogo"], "clock_disagreement": step["disagreement"]})
        clock[side] = step["after"]
        moves.append(node.move.uci())
        board.push(node.move)
    return rows


def go_command(row: dict) -> str:
    """The `go` a row is searched with: both clocks and increments, and the
    mover's moves to go under a period control, as the harness sent them."""
    command = f"go wtime {row['wtime']} btime {row['btime']} winc {row['winc']} binc {row['binc']}"
    return command + (f" movestogo {row['movestogo']}" if row.get("movestogo") is not None else "")


class Engine:
    def __init__(self, path: pathlib.Path, options: list[str], hash_mb: int) -> None:
        self.proc = subprocess.Popen([str(path)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.send("uci")
        advertised = self.read_until("uciok")
        names = [opt.split("=", 1)[0].lower() for opt in options] + ["diag", "tm_debug"]
        text = "\n".join(advertised).lower()
        for name in names:
            if f"option name {name} " not in text:
                raise SystemExit(f"{path}: the engine does not advertise {name}")
        self.send("setoption name Threads value 1")
        self.send(f"setoption name Hash value {hash_mb}")
        self.send("setoption name Diag value true")
        self.send("setoption name TM_Debug value true")
        for opt in options:
            name, value = opt.split("=", 1)
            self.send(f"setoption name {name} value {value}")

    def send(self, line: str) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()

    def read_until(self, token: str) -> list[str]:
        assert self.proc.stdout is not None
        lines = []
        for line in self.proc.stdout:
            lines.append(line.rstrip())
            if line.startswith(token):
                return lines
        raise SystemExit("the engine closed its output")

    def new_game(self) -> None:
        self.send("ucinewgame")
        self.send("isready")
        self.read_until("readyok")

    def close(self) -> int:
        self.send("quit")
        self.proc.wait(timeout=30)
        return self.proc.returncode


def search_row(engine: Engine, root_fen: str, row: dict) -> dict:
    """One search at the row's clocks. The diagnostic and tm lines print after
    `bestmove` on some paths, so `isready` closes the read."""
    moves = " ".join(row["moves"])
    engine.send(f"position fen {root_fen}" + (f" moves {moves}" if moves else ""))
    began = time.perf_counter()
    engine.send(go_command(row))
    lines = engine.read_until("bestmove")
    wall_ms = (time.perf_counter() - began) * 1000.0
    engine.send("isready")
    lines += engine.read_until("readyok")
    return parse_row(lines, wall_ms)


def parse_row(lines: list[str], wall_ms: float) -> dict:
    """A search's row from its output."""
    completed = completed_iterations(lines)
    out: dict = {"wall_ms": round(wall_ms, 1), "score": None, "depth": 0,
                 "iterations": len(completed), "changes": root_changes(completed)}
    out.update(result_choice(lines))
    counters: dict[str, int] = {}
    tm = None
    for line in lines:
        depth = INFO_DEPTH.match(line)
        if depth:
            out["depth"] = int(depth.group(1))
            score = INFO_SCORE.search(line)
            if score:
                out["score"] = f"{score.group(1)} {score.group(2)}"
        if "tm soft_ms=" in line:
            tm = TM_LINE.search(line)
        elif iteration := TM_ITERATION.search(line):
            out["factors"] = dict(zip(("falling", "reduction", "instability", "effort"),
                                      map(float, iteration.groups())))
        elif "kv " in line:
            for name, value in KV_TOKEN.findall(line):
                counters[name] = int(value)
    if tm is None:
        raise SystemExit(f"no tm line from the engine: {lines[-3:]}")
    optimum, maximum, elapsed, _, window_start, window_len = map(int, tm.groups())
    out.update(optimum=optimum, maximum=maximum, elapsed=elapsed,
               longest_window_start=window_start, longest_window=window_len)
    for name in COUNTERS:
        if name not in counters:
            raise SystemExit(f"counter {name} is missing: the engine needs the Cluster 4 counters")
        out[name] = counters[name]
    out.update({name: counters[name] for name in TABLE_COUNTERS if name in counters})
    return out


def result_choice(lines: list[str]) -> dict:
    """The move played against the main thread's own. The pool prints after the
    main thread's counters, so the main thread's lines end at the first of them."""
    end = next((i for i, line in enumerate(lines) if line.startswith("info string diag ")), len(lines))
    completed = completed_iterations(lines[:end])
    out: dict = {"move": None, "main_move": None, "main_depth": None, "main_searched": None,
                 "thread_depths": [], "hashfull": None}
    if completed:
        out["main_depth"] = max(completed)
        out["main_move"] = completed[out["main_depth"]].split(" pv ")[1].split()[0]
    for line in lines:
        if line.startswith("bestmove "):
            out["move"] = line.split()[1]
        elif (searched := SEARCHED.search(line)) and int(searched.group(1)) == out["main_depth"]:
            out["main_searched"] = int(searched.group(2))
        elif "diag pool depths " in line:
            out["thread_depths"] = [int(d) for d in POOL_DEPTH.findall(line)]
        elif full := HASHFULL.search(line):
            out["hashfull"] = int(full.group(1))
    return out


def replay(args: argparse.Namespace) -> int:
    done = 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.pgn.open(encoding="utf-8", errors="replace") as pgn, \
            args.out.open("w", encoding="utf-8") as sink:
        round_no = 0
        while done < args.games:
            game = chess.pgn.read_game(pgn)
            if game is None:
                break
            round_no += 1
            sides = {chess.WHITE: game.headers["White"], chess.BLACK: game.headers["Black"]}
            if not any(args.side in name for name in sides.values()):
                continue
            rows = rebuild_clocks(game)
            disagree = [(ply, r) for ply, r in enumerate(rows) if r["clock_disagreement"] is not None]
            if disagree:
                ply, first = disagree[0]
                print(f"game {round_no}: {len(disagree)} clocks written as c= differ from the rebuilt clock "
                      f"by more than {C_TOLERANCE_MS} ms; the first at ply {ply}, by {first['clock_disagreement']} ms",
                      flush=True)
            root_fen = game.board().fen()
            engine = Engine(args.engine, args.option, args.hash)
            engine.new_game()
            for row in rows:
                if row["book"] or args.side not in sides[row["side"]]:
                    continue
                searched = search_row(engine, root_fen, row)
                is_white = row["side"] == chess.WHITE
                sink.write(json.dumps({
                    "game": round_no, "ply": len(row["moves"]), "san": row["san"], "material": row["material"],
                    "clock": row["wtime"] if is_white else row["btime"],
                    "increment": row["winc"] if is_white else row["binc"],
                    "game_spent": row["spent"], **searched}) + "\n")
            sink.flush()
            code = engine.close()
            if code != 0:
                print(f"the engine exited {code} on game {round_no}")
                return 1
            done += 1
            print(f"game {round_no} done ({done} of {args.games})", flush=True)
    if done < args.games:
        print(f"only {done} games of {args.games} for side {args.side!r}")
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--engine", required=True, type=pathlib.Path)
    parser.add_argument("--pgn", required=True, type=pathlib.Path)
    parser.add_argument("--side", required=True, help="substring of the replayed side's name")
    parser.add_argument("--games", required=True, type=int)
    parser.add_argument("--out", required=True, type=pathlib.Path)
    parser.add_argument("--hash", type=int, default=64)
    parser.add_argument("--option", action="append", default=[], help="Name=Value, repeatable")
    return replay(parser.parse_args())


if __name__ == "__main__":
    sys.exit(main())
