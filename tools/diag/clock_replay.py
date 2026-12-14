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
"""

from __future__ import annotations

import collections
import json
import pathlib
import sys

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


def main(argv: list[str]) -> int:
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
