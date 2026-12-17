#!/usr/bin/env python3
"""How differently two clocks spend the same games' time, from replay_games.py rows.

    python tools/diag/clock_replay.py <reference.jsonl> <other.jsonl> [<other.jsonl> ...]

Every file is a replay of the same games for the same side, so row for row the
position and the clock are equal and only the engine's own spending differs. A
file that holds other searches than the reference is refused.

For each file: the time spent and its ratio to the reference's, over all moves,
by the number of the engine's own move and by the clock left. For a file whose
rows carry the second clock's factors (TmForm 1), the shares of searches that
ended with the score factor at its floor (a level or rising score) and at its
ceiling, and the mean of the factors' product.

The clocks are the games', not the ones the replayed clock would have left, so
this compares single moves. It does not say how a whole game's time would go.

Two reads of the fit's replays (analysis/d1_clock_research_2026-12-14.md, §13.7):

    python tools/diag/clock_replay.py level <reference.jsonl> <mult>=<run.jsonl> ... [--json out.json]
    python tools/diag/clock_replay.py acts --first <seed.jsonl> --second <seed.jsonl> \
        --floor <TmOptMult-50.jsonl> <Name>-=<run.jsonl> <Name>+=<run.jsonl> ... [--json out.json]

`level` finds L, the TmOptMult at which the time spent on own moves 1-20 equals
the reference's, by linear interpolation between the runs' multipliers, rounded
to 5; it stops (exit 1) when L is outside 80 to 150. `acts` reads each run
against the first seed run: it acts when its time over all moves has a 95%
interval, resampled by game, clear of 1, or its mean completed depth differs by
an interval clear of 0. A coordinate acts when either end does. The negative
checks fail (exit 1): the TmOptMult 50 run must spend under 0.75, and the second
seed run must not act against the first.

The score factor's floor and ceiling here are the seeds' 0.576 and 1.728: under
another TmFallMost the shares at a limit are not the factor's. Neither read uses
them.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from clock_census import CLOCK_BANDS, PLY_BANDS, name_in  # noqa: E402

OPENING = "own moves 1-20"
FLOOR, CEILING = 0.576, 1.728


def load(path: pathlib.Path) -> dict[tuple[int, int], dict]:
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        key = (row["game"], row["ply"])
        if key in rows:
            raise ValueError(f"{path}: game {key[0]} ply {key[1]} is there twice")
        rows[key] = row
    if not rows:
        raise ValueError(f"{path}: no rows")
    return rows


def bands(rows: dict[tuple[int, int], dict]) -> dict[tuple[int, int], list[str]]:
    """Each search's bands; the own move's number counts the game's rows."""
    number: collections.Counter = collections.Counter()
    out = {}
    for key in sorted(rows):
        number[key[0]] += 1
        own = number[key[0]]
        out[key] = ["all", f"own moves {name_in(PLY_BANDS, own)}", f"clock {name_in(CLOCK_BANDS, rows[key]['clock'])}"]
        if own <= 20:
            out[key].append(OPENING)
    return out


def compare(reference: dict, other: dict) -> dict:
    if reference.keys() != other.keys():
        raise ValueError("the files hold different searches")
    if any(reference[k]["clock"] != other[k]["clock"] for k in reference):
        raise ValueError("the files were replayed at different clocks")
    spent: dict[str, list[float]] = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for key, names in bands(reference).items():
        for name in names:
            cell = spent[name]
            cell[0] += 1
            cell[1] += reference[key]["elapsed"]
            cell[2] += other[key]["elapsed"]
    report: dict = {"spent": {name: {"searches": n, "reference_ms": a / n, "ms": b / n, "ratio": b / max(a, 1e-9)}
                              for name, (n, a, b) in spent.items()}}
    factors = [row["factors"] for row in other.values() if row.get("factors")]
    if factors:
        product = [f["falling"] * f["reduction"] * f["instability"] * f["effort"] for f in factors]
        report["factors"] = {"searches": len(factors),
                             "score_at_floor": sum(f["falling"] <= FLOOR + 5e-4 for f in factors) / len(factors),
                             "score_at_ceiling": sum(f["falling"] >= CEILING - 5e-4 for f in factors) / len(factors),
                             "mean_product": sum(product) / len(product)}
    return report


def show(name: str, report: dict) -> None:
    print(f"\n{name}\n\n| Searches | Count | Reference ms | ms | Ratio |\n|---|---:|---:|---:|---:|")
    order = ["all", OPENING] + [f"own moves {n}" for n, _, _ in PLY_BANDS] + [f"clock {n}" for n, _, _ in CLOCK_BANDS]
    for band in order:
        if band in report["spent"]:
            r = report["spent"][band]
            print(f"| {band} | {r['searches']:,} | {r['reference_ms']:.1f} | {r['ms']:.1f} | {r['ratio']:.3f} |")
    if "factors" in report:
        f = report["factors"]
        print(f"\nscore factor at its floor {f['score_at_floor']:.1%}, at its ceiling {f['score_at_ceiling']:.1%}; "
              f"mean product {f['mean_product']:.3f}")


REPS, SEED = 1000, 1
LEVEL_RANGE = (80, 150)
FLOOR_RUN_LIMIT = 0.75


def per_game(reference: dict, other: dict, band: str = "all") -> dict[int, list[float]]:
    """Each game's time in the band: the reference's and the other's."""
    if reference.keys() != other.keys():
        raise ValueError("the files hold different searches")
    out: dict[int, list[float]] = collections.defaultdict(lambda: [0.0, 0.0])
    for key, names in bands(reference).items():
        if band in names:
            out[key[0]][0] += reference[key]["elapsed"]
            out[key[0]][1] += other[key]["elapsed"]
    return out


def ratio_interval(reference: dict, other: dict, band: str = "all", reps: int = REPS, seed: int = SEED):
    """The other's time over the reference's in the band, with a 95% interval resampled by game."""
    games = np.array(list(per_game(reference, other, band).values()))
    ratio = games[:, 1].sum() / max(games[:, 0].sum(), 1e-9)
    rng = np.random.default_rng(seed)
    draws = games[rng.integers(0, len(games), (reps, len(games)))]
    ratios = draws[:, :, 1].sum(axis=1) / np.maximum(draws[:, :, 0].sum(axis=1), 1e-9)
    return float(ratio), float(np.percentile(ratios, 2.5)), float(np.percentile(ratios, 97.5))


def depth_difference(reference: dict, other: dict, reps: int = REPS, seed: int = SEED):
    """The other's mean completed depth less the reference's, on the searches both completed,
    with a 95% interval resampled by game."""
    if reference.keys() != other.keys():
        raise ValueError("the files hold different searches")
    games: dict[int, list[float]] = collections.defaultdict(lambda: [0.0, 0.0])
    for key in reference:
        a, b = reference[key].get("depth"), other[key].get("depth")
        if a is not None and b is not None:
            games[key[0]][0] += b - a
            games[key[0]][1] += 1
    cells = np.array(list(games.values()))
    if not len(cells) or cells[:, 1].sum() == 0:
        raise ValueError("no search has a completed depth in both files")
    mean = cells[:, 0].sum() / cells[:, 1].sum()
    rng = np.random.default_rng(seed)
    draws = cells[rng.integers(0, len(cells), (reps, len(cells)))]
    means = draws[:, :, 0].sum(axis=1) / np.maximum(draws[:, :, 1].sum(axis=1), 1)
    return float(mean), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def level(reference: dict, runs: list[tuple[int, dict]]) -> dict:
    """L: the multiplier at which own moves 1-20 cost what the reference's did."""
    points = sorted((mult, ratio_interval(reference, rows, OPENING)[0]) for mult, rows in runs)
    if len(points) < 2 or len({m for m, _ in points}) != len(points):
        raise ValueError("level needs two runs or more at different multipliers")
    segment, extrapolated = None, False
    for (m0, r0), (m1, r1) in zip(points, points[1:]):
        if (r0 - 1.0) * (r1 - 1.0) <= 0 and r1 != r0:
            segment = ((m0, r0), (m1, r1))
            break
    if segment is None:
        extrapolated = True
        segment = (points[0], points[1]) if points[0][1] > 1.0 else (points[-2], points[-1])
    (m0, r0), (m1, r1) = segment
    if r1 == r0:
        raise ValueError("the runs spend alike: no slope to interpolate")
    raw = m0 + (1.0 - r0) * (m1 - m0) / (r1 - r0)
    rounded = int(5 * round(raw / 5))
    monotone = all(b[1] > a[1] for a, b in zip(points, points[1:]))
    stop = not LEVEL_RANGE[0] <= rounded <= LEVEL_RANGE[1]
    return {"points": [{"mult": m, "ratio_1_20": r} for m, r in points], "raw": raw, "L": rounded,
            "extrapolated": extrapolated, "monotone": monotone, "stop": stop}


def acts(first: dict, second: dict, floor: dict, runs: list[tuple[str, dict]]) -> dict:
    """Which runs act against the first seed run, and the two negative checks."""
    def read(rows: dict) -> dict:
        ratio, lo, hi = ratio_interval(first, rows)
        depth, dlo, dhi = depth_difference(first, rows)
        return {"ratio": ratio, "ratio_95": [lo, hi], "depth": depth, "depth_95": [dlo, dhi],
                "acts": not lo <= 1.0 <= hi or not dlo <= 0.0 <= dhi}
    out = {"runs": {label: read(rows) for label, rows in runs}}
    coordinates: dict[str, bool] = {}
    for label, row in out["runs"].items():
        name = label.rstrip("+-")
        coordinates[name] = coordinates.get(name, False) or row["acts"]
    out["coordinates"] = coordinates
    out["second_seed"] = read(second)
    out["floor_run"] = read(floor)
    out["checks"] = {"floor_under_0.75": out["floor_run"]["ratio"] < FLOOR_RUN_LIMIT,
                     "second_seed_quiet": not out["second_seed"]["acts"]}
    return out


def fit_reads(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="clock_replay.py")
    sub = parser.add_subparsers(dest="mode", required=True)
    lv = sub.add_parser("level")
    lv.add_argument("reference", type=pathlib.Path)
    lv.add_argument("runs", nargs="+", help="<TmOptMult>=<rows.jsonl>")
    lv.add_argument("--json", type=pathlib.Path)
    ac = sub.add_parser("acts")
    ac.add_argument("--first", type=pathlib.Path, required=True)
    ac.add_argument("--second", type=pathlib.Path, required=True)
    ac.add_argument("--floor", type=pathlib.Path, required=True, help="the TmOptMult 50 run")
    ac.add_argument("runs", nargs="+", help="<Name>-=<rows.jsonl> or <Name>+=<rows.jsonl>")
    ac.add_argument("--json", type=pathlib.Path)
    args = parser.parse_args(argv)
    pairs = []
    for item in args.runs:
        label, _, path = item.partition("=")
        if not path:
            print(f"clock_replay: {item!r} is not <label>=<file>", file=sys.stderr)
            return 2
        pairs.append((label, pathlib.Path(path)))
    try:
        if args.mode == "level":
            report = level(load(args.reference), [(int(label), load(path)) for label, path in pairs])
            for p in report["points"]:
                print(f"TmOptMult {p['mult']}: own moves 1-20 spend {p['ratio_1_20']:.3f} of the reference's")
            print(f"L {report['L']} (interpolated {report['raw']:.1f}"
                  + (", extrapolated" if report["extrapolated"] else "")
                  + ("" if report["monotone"] else ", NOT monotone") + ")")
            if report["stop"]:
                print(f"STOP: L outside {LEVEL_RANGE[0]} to {LEVEL_RANGE[1]}")
            status = 1 if report["stop"] else 0
        else:
            if any(not label.endswith(("+", "-")) for label, _ in pairs):
                print("clock_replay: an acts run is labelled <Name>- or <Name>+", file=sys.stderr)
                return 2
            report = acts(load(args.first), load(args.second), load(args.floor),
                          [(label, load(path)) for label, path in pairs])
            print("| Run | Time over the first seed run [95%] | Depth difference [95%] | Acts |\n|---|---|---|---|")
            for label, r in [*report["runs"].items(), ("second seed run", report["second_seed"]),
                             ("TmOptMult 50", report["floor_run"])]:
                print(f"| {label} | {r['ratio']:.3f} [{r['ratio_95'][0]:.3f}, {r['ratio_95'][1]:.3f}] "
                      f"| {r['depth']:+.3f} [{r['depth_95'][0]:+.3f}, {r['depth_95'][1]:+.3f}] "
                      f"| {'yes' if r['acts'] else 'no'} |")
            quiet = [name for name, live in report["coordinates"].items() if not live]
            print("acts: " + ", ".join(n for n, live in report["coordinates"].items() if live))
            print("does not act at either end: " + (", ".join(quiet) if quiet else "none"))
            for check, held in report["checks"].items():
                print(f"check {check}: {'held' if held else 'FAILED'}")
            status = 0 if all(report["checks"].values()) else 1
    except (OSError, ValueError, KeyError) as error:
        print(f"clock_replay: {error}", file=sys.stderr)
        return 2
    if args.json:
        args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return status


def main(argv: list[str]) -> int:
    if argv and argv[0] in ("level", "acts"):
        return fit_reads(argv)
    if len(argv) < 2:
        print(__doc__.split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    try:
        reference = load(pathlib.Path(argv[0]))
        for path in argv[1:]:
            show(path, compare(reference, load(pathlib.Path(path))))
    except (OSError, ValueError, KeyError) as error:
        print(f"clock_replay: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
