#!/usr/bin/env python3
"""C.5.1.1's results table from its game reads (BAS-O21, BAS-M31, BAS-O22, BAS-O23, BAS-E68).

For each finished read under tools/results/c511-<read>/ it recounts the PGN
and refuses the read when the recount disagrees with the run's own record or
holds other than 3,000 games in full pairs (c210_table.py's checks). It
reports the first arm's Elo with a 95% interval (BAS-O08's method), the
pentanomial, the first arm's wins, draws and losses, each arm's nodes a
second and nodes a move, and:

- the draws with a bare-king win on the board by the arm that held it, and
  the Elo with those draws rescored as wins for that arm (the oracle clamps
  Basilisk's known-win scores, so its search does not finish them);
- the games lost on time, from the run's own record;
- two flags: for the reads that equalise nodes, the arms' nodes a move
  further apart than the registered tolerance (3% on the node clock, 7% at
  the time odds); and an arm outside 20% to 80% of the points.

  e0        BAS-O21: the donor's evaluation minus the head's, equal time
  e0n       BAS-O21: the same on a node clock
  frontier  BAS-M31: the head minus Stockfish 16 HCE, equal time
  odds      BAS-M31: the same with Stockfish's clock divided by 1.388
  m127n, m7n, m8n, m48n, m64n
            BAS-O22: e0n with one family cluster off in both evaluations
  m32n, m16n
            BAS-O23: the same with the passers alone and pawn structure alone
  tkp, tp, tk
            BAS-E68: the head with the king's and the passers' slots at the
            seed's values, both and each alone, minus the head, in
            Basilisk's own search

Two differences follow, each with its reads' half-widths added in
quadrature: e0 less e0n, and odds less frontier with its share of the
frontier deficit, and the joint arm less each single one. Then, for each masked read, the meter M = e0n less the
read, as played and with the clamped draws rescored: the part of e0n's lead
that goes when the cluster is off on both sides. The registered rules are
applied in the packet
(analysis/c511_residual_2026-11-27.md), not here.

Writes c511-table.json and c511-table.md under the results directory. Exit 1
when any finished read is refused; reads not yet played are listed as
missing.

Usage:
  python tools/diag/c511_table.py [--results tools/results]
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import c210_table as base  # noqa: E402
import colosseum_recount  # noqa: E402

try:
    import chess.pgn
except ImportError:  # pragma: no cover
    sys.exit("python-chess is required: pip install chess")

REPO = pathlib.Path(__file__).resolve().parents[2]
CLUSTERS = {"m127n": 127, "m7n": 7, "m8n": 8, "m48n": 48, "m64n": 64}
SINGLES = {"m32n": 32, "m16n": 16}
MASKS = {**CLUSTERS, **SINGLES}
ARMS = ["tkp", "tp", "tk"]
ORDER = ["e0", "e0n", "frontier", "odds", *MASKS, *ARMS]
ENTRY = {"e0": "BAS-O21", "e0n": "BAS-O21", "frontier": "BAS-M31", "odds": "BAS-M31",
         **{read: "BAS-O22" for read in CLUSTERS}, **{read: "BAS-O23" for read in SINGLES},
         **{read: "BAS-E68" for read in ARMS}}
# The registered tolerance on the arms' nodes a move, where a read equalises them.
NODE_TOLERANCE = {"e0n": 1.03, "odds": 1.07, **{read: 1.03 for read in MASKS}}
DIFFERENCES = [("e0 less e0n", "e0", "e0n"), ("odds less frontier", "odds", "frontier"),
               ("tkp less tp", "tkp", "tp"), ("tkp less tk", "tkp", "tk")]


def rescored(pgn: pathlib.Path, first_arm: str) -> dict:
    """The pentanomial with drawn bare-king wins counted as wins for the arm that held them."""
    pairs: dict[str, list[float]] = collections.defaultdict(list)
    with pgn.open(encoding="utf-8", errors="replace") as stream:
        while (game := chess.pgn.read_game(stream)) is not None:
            headers = game.headers
            if headers.get("ColosseumSample", "official") != "official":
                continue
            result = headers.get("Result")
            if result not in ("1-0", "0-1", "1/2-1/2"):
                raise base.Refused(f"{pgn.parent.name}: game {headers.get('GameNumber', '?')} has the result {result!r}.")
            white = {"1-0": 1.0, "0-1": 0.0, "1/2-1/2": 0.5}[result]
            if result == "1/2-1/2":
                strong = base.bare_king_win(game.end().board())
                if strong is not None:
                    white = 1.0 if strong == chess.WHITE else 0.0
            pairs[headers.get("PairNumber", "?")].append(white if headers.get("White") == first_arm else 1.0 - white)
    counts = [0, 0, 0, 0, 0]
    for number, points in pairs.items():
        if len(points) != 2:
            raise base.Refused(f"{pgn.parent.name}: pair {number} holds {len(points)} games.")
        counts[int(round(2 * sum(points)))] += 1
    return {"rescored_pentanomial": counts, "rescored": base.interval(counts)}


def time_losses(directory: pathlib.Path) -> dict[str, int]:
    """Games lost on time by engine, as the runner recorded them; a record without the count is refused."""
    record = json.loads((directory / "run-record.json").read_text(encoding="utf-8"))
    rows = ((record.get("results") or {}).get("faults") or {}).get("time_losses")
    if not isinstance(rows, list) or len(rows) != 2:
        raise base.Refused(f"{directory.name}: the run's record does not count time losses for two engines.")
    return {row["engine"]: int(row["games"]) for row in rows}


def read_one(directory: pathlib.Path, read: str) -> dict:
    counted = colosseum_recount.recount(directory)
    base.check_record(directory, counted)
    stats = base.pgn_stats(directory / "games.pgn")
    row = {"read": read, "entry": ENTRY[read], "first_arm": counted["engine_a"],
           "pentanomial": counted["pentanomial"], "wdl": counted["wdl"], "faults": counted["faults"],
           **base.interval(counted["pentanomial"]), **stats,
           **rescored(directory / "games.pgn", counted["engine_a"]), "lost_on_time": time_losses(directory)}
    per_move = [s["nodes_per_move"] for s in stats["speed"].values() if s["nodes_per_move"]]
    row["node_ratio"] = max(per_move) / min(per_move) if len(per_move) == 2 else None
    row["nodes_apart"] = bool(read in NODE_TOLERANCE and row["node_ratio"]
                              and row["node_ratio"] > NODE_TOLERANCE[read])
    row["saturated"] = not 0.2 <= row["score"] <= 0.8
    return row


def difference(first: dict, second: dict) -> dict:
    return {"elo": first["elo"] - second["elo"],
            "error": math.hypot(base.half_width(first), base.half_width(second))}


def build(results: pathlib.Path) -> tuple[dict, list[str]]:
    rows, refused, missing = {}, [], []
    for read in ORDER:
        directory = results / f"c511-{read}"
        if not (directory / "result.json").exists():
            missing.append(read)
            continue
        try:
            rows[read] = read_one(directory, read)
        except base.Refused as refusal:
            refused.append(str(refusal))
    differences = {}
    for name, first, second in DIFFERENCES:
        if first in rows and second in rows:
            differences[name] = difference(rows[first], rows[second])
    if "odds less frontier" in differences and rows["frontier"]["elo"] < 0:
        differences["odds less frontier"]["share_of_deficit"] = (differences["odds less frontier"]["elo"]
                                                                 / -rows["frontier"]["elo"])
    meters = {}
    if "e0n" in rows:
        for read, mask in MASKS.items():
            if read in rows:
                meters[read] = {"mask": mask, "played": difference(rows["e0n"], rows[read]),
                                "rescored": difference(rows["e0n"]["rescored"], rows[read]["rescored"])}
    return {"schema": "basilisk-c511-table-v2", "rows": rows, "differences": differences, "meters": meters,
            "missing": missing, "refused": refused}, refused


def markdown(table: dict) -> str:
    lines = ["| Read | Entry | First arm | Elo [95%] | Rescored Elo [95%] | Pentanomial | W-D-L | Nodes/s by arm | "
             "Nodes/move by arm | Clamped draws | Time losses | Flags |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for read in ORDER:
        row = table["rows"].get(read)
        if row is None:
            continue
        again = row["rescored"]
        speed = "; ".join(f"{arm} {s['nps'] / 1e6:.2f}M" for arm, s in row["speed"].items() if s["nps"])
        per_move = "; ".join(f"{arm} {s['nodes_per_move']:,.0f}" for arm, s in row["speed"].items()
                             if s["nodes_per_move"])
        if row["node_ratio"]:
            per_move += f" (ratio {row['node_ratio']:.3f})"
        clamped = "; ".join(f"{arm} {n}" for arm, n in row["clamped_draws"].items()) or "0"
        on_time = "; ".join(f"{arm} {n}" for arm, n in row["lost_on_time"].items() if n) or "0"
        flags = ", ".join(flag for flag, on in (("nodes a move apart", row["nodes_apart"]),
                                                ("saturated", row["saturated"])) if on) or "-"
        lines.append(f"| {read} | {row['entry']} | {row['first_arm']} | "
                     f"{row['elo']:+.1f} [{row['low']:+.1f}, {row['high']:+.1f}] | "
                     f"{again['elo']:+.1f} [{again['low']:+.1f}, {again['high']:+.1f}] | {row['pentanomial']} | "
                     f"{'-'.join(map(str, row['wdl']))} | {speed} | {per_move} | {clamped} | {on_time} | {flags} |")
    for name, value in table["differences"].items():
        share = f"; {value['share_of_deficit']:.2f} of the frontier deficit" if "share_of_deficit" in value else ""
        lines.append(f"\n{name}: {value['elo']:+.1f} ± {value['error']:.1f}{share}")
    for read, meter in table["meters"].items():
        played, again = meter["played"], meter["rescored"]
        lines.append(f"\nM({meter['mask']}), e0n less {read}: {played['elo']:+.1f} ± {played['error']:.1f}; "
                     f"rescored {again['elo']:+.1f} ± {again['error']:.1f}")
    if table["missing"]:
        lines.append(f"\nNot yet played: {', '.join(table['missing'])}.")
    for refusal in table["refused"]:
        lines.append(f"\nREFUSED: {refusal}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--results", type=pathlib.Path, default=REPO / "tools" / "results")
    args = parser.parse_args(argv)
    table, refused = build(args.results)
    (args.results / "c511-table.json").write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    text = markdown(table)
    (args.results / "c511-table.md").write_text(text, encoding="utf-8")
    print(text, end="")
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
