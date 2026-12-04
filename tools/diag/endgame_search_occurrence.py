#!/usr/bin/env python3
"""Measure reference-endgame family occurrence inside Basilisk search trees.

Runs every root in a fixed EPD suite independently at fixed depth (or, with
--nodes, at a fixed node budget), with one engine thread per root, then sums
exact tune-build `Diag` counters. External workers only schedule independent
roots, so changing --workers changes wall time but not the deterministic
node/count result.

Counts are also kept by root. A family that is already on the board at a root
is counted in that root's tree by construction, so the report splits every
count by whether the root has more men than the census reads (eight or more)
and gives, for those roots, how many of them meet the family and the largest
share one root holds: a family met in one root's tree is not one met in play.

The 20 family names match the pre-NNUE reference dispatcher used by Rarog's
corresponding instrument. KPK overlaps the KPsK aggregate and KBNK overlaps
KXK; family counts therefore must not be summed as a partition.

Usage:
  python tools/diag/endgame_search_occurrence.py --engine build/tune/basilisk.exe
"""

import argparse
import concurrent.futures
import hashlib
import json
import os
import pathlib
import sys
import time

from run_suite import load_suite, parse_diag, uci_run


REPO = pathlib.Path(__file__).resolve().parents[2]
FAMILIES = [
    "eg_krpkr", "eg_krpkb", "eg_kpsk", "eg_kpk", "eg_krkp",
    "eg_kbpsk", "eg_kpkp", "eg_kqkp", "eg_kbpkb", "eg_kbppkb",
    "eg_krkn", "eg_krkb", "eg_kbpkn", "eg_knnkp", "eg_knnk",
    "eg_kqkr", "eg_kqkrps", "eg_krppkrp", "eg_kxk", "eg_kbnk",
]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def root_fen(line):
    """A suite line as a FEN: an EPD line's operations give way to the counters."""
    fields = line.split()
    if len(fields) >= 6 and fields[4].isdigit() and fields[5].rstrip(";").isdigit():
        return " ".join(fields[:6]).rstrip(";")
    return " ".join(fields[:4]) + " 0 1"


def men(fen):
    return sum(ch.isalpha() for ch in fen.split()[0])


def split_by_root(per_root, families, census_men=7):
    """Each family's count in the trees of roots above the census, and its spread."""
    big = [(fen, row) for fen, row in per_root if men(fen) > census_men]
    out = {}
    for name in families:
        counts = [row.get(name, 0) for _, row in big]
        total = sum(counts)
        out[name] = {
            "count_big_roots": total,
            "big_roots_with": sum(1 for c in counts if c),
            "top_root_share": max(counts) / total if total else 0.0,
        }
    return len(big), out


def search_one(engine, fen, limit, hash_mb, timeout):
    output = uci_run(engine, [
        f"setoption name Hash value {hash_mb}",
        "setoption name Threads value 1",
        "setoption name Diag value true",
        "ucinewgame",
        f"position fen {fen}",
        f"go {limit}",
    ], timeout=timeout)
    counters = parse_diag(output)
    if "eg_classified" not in counters:
        raise RuntimeError(
            "no endgame counters; --engine must name a TUNE build containing "
            "the search-occurrence instrument")
    return counters


def add_counters(total, row):
    for name, value in row.items():
        total[name] = total.get(name, 0) + value


def pct(value, denominator):
    return 100.0 * value / denominator if denominator else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True, type=pathlib.Path,
                    help="Basilisk TUNE executable")
    ap.add_argument("--suite", type=pathlib.Path,
                    default=REPO / "tools" / "diag" / "suite_v2.epd")
    ap.add_argument("--depth", type=int, default=13)
    ap.add_argument("--nodes", type=int, default=None,
                    help="search every root to this node budget instead of --depth")
    ap.add_argument("--hash", type=int, default=16, dest="hash_mb")
    ap.add_argument("--workers", type=int, default=None,
                    help="independent 1-thread engines (default: logical CPUs - 2, capped at 30)")
    ap.add_argument("--timeout", type=int, default=600,
                    help="seconds allowed per root")
    ap.add_argument("--out", type=pathlib.Path, default=None)
    args = ap.parse_args()

    engine = args.engine.resolve()
    suite = args.suite.resolve()
    if not engine.is_file():
        ap.error(f"engine does not exist: {engine}")
    if not suite.is_file():
        ap.error(f"suite does not exist: {suite}")
    if args.depth < 1 or args.hash_mb < 1:
        ap.error("--depth and --hash must be positive")
    if args.nodes is not None and args.nodes < 1:
        ap.error("--nodes must be positive")
    limit = f"nodes {args.nodes}" if args.nodes is not None else f"depth {args.depth}"

    fens = [root_fen(line) for line in load_suite(suite)]
    if not fens:
        ap.error("suite is empty")
    default_workers = max(1, min(30, (os.cpu_count() or 1) - 2))
    workers = args.workers if args.workers is not None else default_workers
    if workers < 1:
        ap.error("--workers must be positive")
    workers = min(workers, len(fens))

    print(f"search-tree census: {len(fens)} roots, {limit}, "
          f"{workers} external workers x Threads=1")
    started = time.monotonic()
    total = {}
    per_root = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(search_one, engine, fen, limit,
                               args.hash_mb, args.timeout) for fen in fens]
        for completed, (fen, future) in enumerate(zip(fens, futures), 1):
            counters = future.result()
            add_counters(total, counters)
            per_root.append((fen, counters))
            if completed % 100 == 0 or completed == len(fens):
                print(f"  {completed}/{len(fens)}")
    big_roots, spread = split_by_root(per_root, FAMILIES + ["eg_classified"])

    nodes = total.get("interior_nodes", 0) + total.get("qs_nodes", 0)
    evals = total.get("eval_calls", 0)
    classified = total.get("eg_classified", 0)
    if nodes <= 0 or evals <= 0:
        sys.exit("invalid diagnostic output: zero nodes or evaluations")

    rows = [{
        "family": name[3:].upper(),
        "counter": name,
        "count": total.get(name, 0),
        "share_upto7_pct": pct(total.get(name, 0), classified),
        "share_eval_pct": pct(total.get(name, 0), evals),
        "share_node_pct": pct(total.get(name, 0), nodes),
        **spread[name],
    } for name in FAMILIES]
    rows.sort(key=lambda row: (-row["count"], row["family"]))

    print(f"\nnodes {nodes:,}; evaluations {evals:,}; <=7-men evaluations "
          f"{classified:,} ({pct(classified, evals):.3f}% eval, "
          f"{pct(classified, nodes):.3f}% node)\n")
    big_evals = sum(row.get("eval_calls", 0) for fen, row in per_root if men(fen) > 7)
    print(f"roots of eight men or more: {big_roots} of {len(fens)}; their evaluations "
          f"{big_evals:,}, of which <=7 men {spread['eg_classified']['count_big_roots']:,} "
          f"({pct(spread['eg_classified']['count_big_roots'], big_evals):.3f}%) "
          f"in {spread['eg_classified']['big_roots_with']} roots\n")
    print(f"{'family':10} {'count':>12} {'<=7 share':>11} {'eval share':>11} {'node share':>11} "
          f"{'8+ roots':>12} {'roots':>6} {'top root':>9}")
    for row in rows:
        print(f"{row['family']:10} {row['count']:12,d} "
              f"{row['share_upto7_pct']:10.3f}% "
              f"{row['share_eval_pct']:10.4f}% "
              f"{row['share_node_pct']:10.4f}% "
              f"{row['count_big_roots']:12,d} {row['big_roots_with']:6d} "
              f"{100.0 * row['top_root_share']:8.1f}%")
    print("\nKPK is included in KPsK; KBNK is included in KXK. "
          "Occurrence screens candidates; it does not establish Elo.")

    report = {
        "schema": "basilisk-endgame-search-occurrence-v1",
        "engine": str(engine),
        "engine_sha256": sha256(engine),
        "suite": str(suite),
        "suite_sha256": sha256(suite),
        "positions": len(fens),
        "depth": None if args.nodes is not None else args.depth,
        "node_budget": args.nodes,
        "roots_of_eight_men_or_more": big_roots,
        "evaluations_big_roots": big_evals,
        "upto7_evaluations_big_roots": spread["eg_classified"]["count_big_roots"],
        "big_roots_with_upto7": spread["eg_classified"]["big_roots_with"],
        "hash_mb": args.hash_mb,
        "engine_threads": 1,
        "external_workers": workers,
        "elapsed_seconds": time.monotonic() - started,
        "nodes": nodes,
        "evaluations": evals,
        "upto7_evaluations": classified,
        "families": rows,
        "counters": total,
        "roots": [{"fen": fen, "men": men(fen), "evaluations": row.get("eval_calls", 0),
                   "upto7": row.get("eg_classified", 0),
                   **{name: row[name] for name in FAMILIES if row.get(name, 0)}}
                  for fen, row in per_root],
        "notes": [
            "KPK overlaps KPsK and KBNK overlaps KXK.",
            "count_big_roots, big_roots_with and top_root_share read only roots of eight men or more.",
            "Tree occurrence is a candidate-priority screen, not an Elo gate.",
        ],
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
