#!/usr/bin/env python3
"""Nodes per search under the gate's real clock, and the budget bracket it sets.

Every fixed-node screen claims that its budget stands in for what the engine
really searches in a gate. This measures that claim from games played at the
gate's conditions, with the engine's own time manager reading genuine
`wtime/btime/winc/binc` (a fixed `movetime` would run another code path).

The play is the runner's. Colosseum plays the games through the project's
wrapper, `tools/colosseum.ps1`, under the gate's committed conditions (UHO
book starts, two engine processes per game so neither side reads the other's
table, one thread, Hash 64, the gate's concurrency so the host carries the
gate's load, a time forfeit scored as a fault rather than hidden). This tool
only reads the run directory it leaves: `games.jsonl` indexes every committed
game and its byte range in `games.pgn`, and each engine move's comment
`{s=.. d=.. t=..ms h=..ms n=<nodes> c=..ms}` carries the last node count that
search reported. Book moves carry `{book}` and are not searches. Each game is
replayed with python-chess from its `FEN` tag to count the men on the board
before every move.

Which engine's moves are read is named by `--engine-label` (the PGN's
White/Black name, the run's label) or by `--side` (the side id the journal
records for White and Black: `a` and `b` in a match or a calibration). A
side id tells the two arms apart when they share a name; `--side a --side b`
reads both arms of a one-binary calibration.

Splits are descriptive: by ply from the game's start position (the tree
narrows as the game simplifies) and by men on the board. The endgame truth
cohort is three to six men, so the bracket is read from the moves made with
at most six men on the board when there are at least MIN_ENDGAME_MOVES of
them, and from all moves otherwise (`bracket_from`; registered in BAS-D23
before the first read).

The read refuses a directory that is not an intact Colosseum run, more moves
without `n=` than `--max-missing-share`, a read that spans two time controls,
and, given `--expect-control`, any other control than the one named.

This is a run-condition layer, not a measurement of play.

Example (one release binary on both arms, the gate's conditions on a 16-core
host, then the read of both arms):

  pwsh tools/colosseum.ps1 -Mode calibrate -EngineA <release.exe> \\
      -EngineB <release.exe> -ExpectBench <bench>,<bench> -Games 150 \\
      -Concurrency 15 -Dir tools/results/<dir>/nodes
  python tools/diag/nodes_per_move.py --run tools/results/<dir>/nodes \\
      --side a --side b --expect-control 3+0.03 \\
      --output tools/results/<dir>/nodes_per_move.json
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import statistics
import sys
from pathlib import Path

import chess
import chess.pgn

ENDGAME_MEN = 6
MIN_ENDGAME_MOVES = 300
DEFAULT_MAX_MISSING_SHARE = 0.01
PLY_BANDS = [("opening", 0, 30), ("middlegame", 30, 80), ("endgame", 80, 10**9)]
MEN_BANDS = [("men_3_6", 3, 6), ("men_7_12", 7, 12), ("men_13_32", 13, 32)]
RUN_FILES = ("games.pgn", "games.jsonl", "resolved-config.json", "run-record.json")


class RunError(ValueError):
    """A run directory, or a read of it, that the bracket must not be set from."""


def parse_tc(spec: str) -> tuple[float, float]:
    """`3+0.03` -> (3.0, 0.03) seconds."""
    if "+" not in spec:
        raise ValueError(f"time control must look like 3+0.03, got {spec!r}")
    base, inc = spec.split("+", 1)
    base_s, inc_s = float(base), float(inc)
    if base_s <= 0 or inc_s < 0:
        raise ValueError(f"time control must be positive, got {spec!r}")
    return base_s, inc_s


def control_name(base_ms: int, inc_ms: int) -> str:
    """The PGN standard's seconds form: (3000, 30) -> `3+0.03`."""
    return f"{base_ms / 1000:g}+{inc_ms / 1000:g}"


def expected_control(spec: str) -> str:
    """`--expect-control` in the canonical form controls are compared in."""
    base, inc = parse_tc(spec)
    return control_name(round(base * 1000), round(inc * 1000))


STANDARD_CONTROL = re.compile(r"^(\d+(?:\.\d+)?)\+(\d+(?:\.\d+)?)$")
MS_CONTROL = re.compile(r"^(\d+)ms\+(\d+)ms$")


def side_controls(headers) -> dict[bool, str | None]:
    """Each colour's control, canonical for base+increment, raw otherwise.

    Three writer forms exist: the standard `TimeControl "3+0.03"`, the
    standard pair `WhiteTimeControl`/`BlackTimeControl` when the sides differ,
    and the older runner's `TimeControl "white 3000ms+30ms; black 3000ms+30ms"`.
    A form this does not recognise (cyclic, per-move, `-`) is kept verbatim, so
    it can only match an expected control by being exactly that control.
    """
    def canonical(value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        match = STANDARD_CONTROL.match(value)
        if match:
            return control_name(round(float(match[1]) * 1000), round(float(match[2]) * 1000))
        match = MS_CONTROL.match(value)
        if match:
            return control_name(int(match[1]), int(match[2]))
        return value

    joint = headers.get("TimeControl")
    if joint is not None and joint.lstrip().startswith("white "):
        parts = dict(part.strip().split(" ", 1) for part in joint.split(";") if " " in part.strip())
        return {chess.WHITE: canonical(parts.get("white")), chess.BLACK: canonical(parts.get("black"))}
    if joint is not None:
        return {chess.WHITE: canonical(joint), chess.BLACK: canonical(joint)}
    return {chess.WHITE: canonical(headers.get("WhiteTimeControl")),
            chess.BLACK: canonical(headers.get("BlackTimeControl"))}


def move_nodes(comment: str) -> tuple[str, int | None]:
    """A move comment's kind (`book` or `engine`) and its `n=` value, if any.

    The writer puts a lost-on-time search's `{forfeit ...}` comment after the
    last move's own one, and python-chess joins the two, so only the part
    before `forfeit` belongs to the move: the forfeited search played no move
    and is not a sample.
    """
    tokens = comment.split()
    if "forfeit" in tokens:
        tokens = tokens[:tokens.index("forfeit")]
    if tokens == ["book"]:
        return "book", None
    nodes = None
    for token in tokens:
        key, sep, value = token.partition("=")
        if sep and key == "n":
            if not value.isdigit():
                raise RunError(f"malformed node count {token!r} in comment {comment!r}")
            nodes = int(value)
    return "engine", nodes


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RunError(f"{path}: not readable JSON ({exc})") from exc
    if not isinstance(data, dict):
        raise RunError(f"{path}: not a JSON object")
    return data


def run_identity(run: Path) -> dict:
    """The run's provenance, refusing anything but an intact Colosseum run.

    The runner hashes `resolved-config.json` into `run-record.json`; a record
    whose hash the file no longer matches is a run someone has edited.
    """
    if not run.is_dir():
        raise RunError(f"{run}: not a directory")
    missing = [name for name in RUN_FILES if not (run / name).is_file()]
    if missing:
        raise RunError(f"{run}: not a Colosseum run directory (missing {', '.join(missing)})")
    record = load_json(run / "run-record.json")
    version = record.get("product_version")
    if not isinstance(version, str) or not version:
        raise RunError(f"{run}: run-record.json names no runner version")
    config_sha = sha256_file(run / "resolved-config.json")
    recorded = record.get("config_sha256")
    if recorded is not None and recorded != config_sha:
        raise RunError(f"{run}: resolved-config.json hashes to {config_sha}, "
                       f"but run-record.json records {recorded}")
    config = load_json(run / "resolved-config.json")
    engines = {}
    for side in ("a", "b"):
        engine = config.get(f"engine_{side}")
        if isinstance(engine, dict):
            engines[side] = {"executable": engine.get("executable"), "label": engine.get("label"),
                             "options": {k: v.get("value") if isinstance(v, dict) else v
                                         for k, v in (engine.get("options") or {}).items()}}
    execution = config.get("execution") if isinstance(config.get("execution"), dict) else {}
    return {
        "path": str(run.resolve()),
        "config_sha256": config_sha,
        "runner_version": version,
        "command": record.get("command"),
        "status": record.get("status"),
        "pgn_annotation_writer": (record.get("workflow") or {}).get("pgn_annotation_writer"),
        "concurrency": execution.get("concurrency"),
        "engine_processes": config.get("engine_processes"),
        "engines": engines,
    }


def journal_games(run: Path):
    """(journal record, PGN text) for every committed game, in journal order.

    The journal is the index: a game's moves are written before its journal
    line, so PGN text with no line is an uncommitted game and is not read,
    and each slice is checked against the hash its line recorded.
    """
    pgn = (run / "games.pgn").read_bytes()
    with (run / "games.jsonl").open("r", encoding="utf-8") as journal:
        for number, line in enumerate(journal, 1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                game, where = entry["game"], entry["pgn"]
                offset, length = int(where["offset"]), int(where["length"])
            except (ValueError, KeyError, TypeError) as exc:
                raise RunError(f"{run / 'games.jsonl'} line {number}: not a game record ({exc})") from exc
            text = pgn[offset:offset + length]
            if len(text) != length:
                raise RunError(f"{run} journal line {number}: games.pgn ends before its moves")
            if "sha256" in where and hashlib.sha256(text).hexdigest() != where["sha256"]:
                raise RunError(f"{run} journal line {number}: games.pgn bytes do not match the journal")
            yield game, text.decode("utf-8")


def read_run(run: Path, labels: set[str], sides: set[str]) -> dict:
    """The selected engine's searches in one run, with what was skipped."""
    identity = run_identity(run)
    samples: list[dict] = []
    endings: dict[str, int] = {}
    controls: dict[str, int] = {}
    classes: dict[str, int] = {}
    matched: set[str] = set()
    counts = {"games_in_journal": 0, "games_read": 0, "moves_read": 0, "book_moves": 0,
              "moves_without_nodes": 0}
    for record, text in journal_games(run):
        counts["games_in_journal"] += 1
        game = chess.pgn.read_game(io.StringIO(text))
        if game is None or game.errors:
            raise RunError(f"{run}: game {record.get('number')} does not parse "
                           f"({game.errors[0] if game is not None else 'empty'})")
        names = {chess.WHITE: game.headers.get("White"), chess.BLACK: game.headers.get("Black")}
        ids = {chess.WHITE: record.get("white"), chess.BLACK: record.get("black")}
        if labels and names[chess.WHITE] == names[chess.BLACK] and names[chess.WHITE] in labels:
            raise RunError(f"{run}: both sides of game {record.get('number')} are named "
                           f"{names[chess.WHITE]!r}; name the arm with --side")
        movers = {colour for colour in (chess.WHITE, chess.BLACK)
                  if names[colour] in labels or ids[colour] in sides}
        if not movers:
            continue
        matched.update(names[c] for c in movers if names[c] in labels)
        matched.update(ids[c] for c in movers if ids[c] in sides)
        counts["games_read"] += 1
        termination = str(record.get("termination", game.headers.get("Termination", "unknown")))
        endings[termination] = endings.get(termination, 0) + 1
        sample_class = str(record.get("sample", "unknown"))
        if record.get("scorable") is False:
            sample_class += " (unscorable)"
        classes[sample_class] = classes.get(sample_class, 0) + 1
        per_side = side_controls(game.headers)
        for colour in movers:
            control = per_side[colour] or "absent"
            controls[control] = controls.get(control, 0) + 1
        board = game.board()
        for ply, node in enumerate(game.mainline()):
            if board.turn in movers:
                kind, nodes = move_nodes(node.comment)
                if kind == "book":
                    counts["book_moves"] += 1
                elif nodes is None:
                    counts["moves_without_nodes"] += 1
                else:
                    counts["moves_read"] += 1
                    samples.append({"ply": ply, "men": chess.popcount(board.occupied), "nodes": nodes})
            board.push(node.move)
    if counts["games_read"] == 0:
        raise RunError(f"{run}: no game has the selected engine "
                       f"(labels {sorted(labels)}, sides {sorted(sides)})")
    identity.update(counts)
    identity.update({"samples_by_class": classes, "time_controls": controls})
    return {"identity": identity, "samples": samples, "endings": endings, "matched": matched}


def quantiles(values: list[int]) -> dict:
    ordered = sorted(values)
    n = len(ordered)

    def at(q: float) -> int:
        return ordered[min(n - 1, max(0, int(round(q * (n - 1)))))]

    return {
        "n": n,
        "min": ordered[0],
        "p25": at(0.25),
        "median": int(statistics.median(ordered)),
        "p75": at(0.75),
        "p90": at(0.90),
        "max": ordered[-1],
        "mean": int(statistics.fmean(ordered)),
    }


def round_sig(value: float, digits: int = 2) -> int:
    """Round to `digits` significant figures: 137,412 -> 140,000."""
    if value <= 0:
        raise ValueError("a budget must be positive")
    magnitude = len(str(int(value))) - digits
    step = 10 ** max(0, magnitude)
    return int(round(value / step) * step)


def bracket_from(samples: list[dict]) -> dict:
    """The registered rule: three budgets M/3, M and 3M, two significant figures.

    M is the median nodes per search over moves made with at most ENDGAME_MEN
    men on the board when there are at least MIN_ENDGAME_MOVES of them, and the
    median over every move otherwise.
    """
    endgame = [s["nodes"] for s in samples if s["men"] <= ENDGAME_MEN]
    if len(endgame) >= MIN_ENDGAME_MOVES:
        source, values = f"moves with at most {ENDGAME_MEN} men", endgame
    else:
        source, values = "every move (too few endgame moves)", [s["nodes"] for s in samples]
    median = statistics.median(values)
    return {
        "source": source,
        "moves": len(values),
        "median": int(median),
        "budgets": [round_sig(median / 3), round_sig(median), round_sig(median * 3)],
    }


def build_report(runs: list[Path], labels: set[str], sides: set[str],
                 expect: str | None, max_missing_share: float) -> dict:
    """Read every run and apply the refusals; the report, or RunError."""
    reads = [read_run(run, labels, sides) for run in runs]
    samples = [s for r in reads for s in r["samples"]]
    unmatched = (labels | sides) - set().union(*(r["matched"] for r in reads))
    if unmatched:
        raise RunError(f"no game has {', '.join(sorted(unmatched))}: a misnamed engine or side")
    endings: dict[str, int] = {}
    controls: dict[str, int] = {}
    for r in reads:
        for key, value in r["endings"].items():
            endings[key] = endings.get(key, 0) + value
        for key, value in r["identity"]["time_controls"].items():
            controls[key] = controls.get(key, 0) + value
    if expect is not None and set(controls) != {expect}:
        raise RunError(f"expected time control {expect}, but the selected engine played "
                       + ", ".join(f"{k} ({v} game sides)" for k, v in sorted(controls.items())))
    if len(controls) != 1:
        raise RunError("the read spans more than one time control: "
                       + ", ".join(f"{k} ({v} game sides)" for k, v in sorted(controls.items())))
    missing = sum(r["identity"]["moves_without_nodes"] for r in reads)
    engine_moves = missing + len(samples)
    if engine_moves == 0 or not samples:
        raise RunError("no engine move carries a node count")
    if missing / engine_moves > max_missing_share:
        raise RunError(f"{missing} of {engine_moves} engine moves carry no n= "
                       f"({missing / engine_moves:.2%}), above the allowed {max_missing_share:.2%}")
    report = {
        "schema": "basilisk-nodes-per-move-v2",
        "layer": "run_condition",
        "layer_note": "not a measurement of play: it sizes the node budgets a "
                      "fixed-node screen must justify itself against",
        "source": "colosseum run directories; the play is the runner's",
        "runs": [r["identity"] for r in reads],
        "selection": {"engine_labels": sorted(labels), "sides": sorted(sides)},
        "time_control": next(iter(controls)),
        "expected_control": expect,
        "games": sum(r["identity"]["games_read"] for r in reads),
        "moves_read": len(samples),
        "moves_without_nodes": missing,
        "max_missing_share": max_missing_share,
        "endings": endings,
        "overall": quantiles([s["nodes"] for s in samples]),
        "by_ply": {},
        "by_men": {},
        "bracket": bracket_from(samples),
    }
    for name, low, high in PLY_BANDS:
        band = [s["nodes"] for s in samples if low <= s["ply"] < high]
        if band:
            report["by_ply"][name] = quantiles(band)
    for name, low, high in MEN_BANDS:
        band = [s["nodes"] for s in samples if low <= s["men"] <= high]
        if band:
            report["by_men"][name] = quantiles(band)
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, type=Path, action="append",
                    help="a Colosseum run directory; repeat to pool runs")
    ap.add_argument("--engine-label", action="append", default=[],
                    help="read the moves of the engine with this PGN name; repeatable")
    ap.add_argument("--side", action="append", default=[],
                    help="read the moves of this journal side id (a or b in a match); repeatable")
    ap.add_argument("--expect-control", help="refuse any other time control, e.g. 3+0.03")
    ap.add_argument("--max-missing-share", type=float, default=DEFAULT_MAX_MISSING_SHARE,
                    help="refuse when more than this share of engine moves has no n= "
                         f"(default {DEFAULT_MAX_MISSING_SHARE})")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args(argv)

    if bool(args.engine_label) == bool(args.side):
        ap.error("name the engine by exactly one of --engine-label or --side")
    if not 0 <= args.max_missing_share < 1:
        ap.error("--max-missing-share must be in [0, 1)")
    expect = None
    if args.expect_control is not None:
        try:
            expect = expected_control(args.expect_control)
        except ValueError as exc:
            ap.error(str(exc))
    try:
        report = build_report(args.run, set(args.engine_label), set(args.side), expect,
                              args.max_missing_share)
    except RunError as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2

    rendered = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Report: {args.output.resolve()}")
    o = report["overall"]
    print(f"\nnodes per search at {report['time_control']}, {o['n']} moves over "
          f"{report['games']} games from {len(report['runs'])} run(s): median {o['median']:,}, "
          f"p25 {o['p25']:,}, p75 {o['p75']:,}; {report['moves_without_nodes']} moves without n=")
    for name, q in report["by_men"].items():
        print(f"  {name:<10} median {q['median']:,} over {q['n']} moves")
    print(f"  endings {report['endings']}")
    b = report["bracket"]
    print(f"bracket from {b['source']} (median {b['median']:,} over {b['moves']} moves): "
          + ", ".join(f"{x:,}" for x in b["budgets"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
