#!/usr/bin/env python3
"""Frozen launcher for PLAN D.1's loss read (BAS-M42): where the head loses, by clock.

Stockfish 19 at 150,000 nodes judges every move of two stored runs of the
frozen head at `3+0.03`, 1T, both clock- and node-annotated:

  frontier  BAS-M36, 3,000 games against Stockfish 16 HCE
  pool      BAS-M38, 1,600 games against the four targets

Then the 200 worst open errors of the head in `frontier` are searched again by
its own binary at 1, 4 and 16 times the nodes the game used. The stages are
loss_by_cell.py's. Judging resumes where it stopped: run the same command again.
About two hours on 15 cores; the host must be free of other engine work.

Usage:
  python tools/run_d1_loss.py [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cohort_read  # noqa: E402

RESULTS = HERE / "results"
JUDGE = (pathlib.Path(r"D:\chess\engines\stockfish\stockfish-19-windows-x86-64-universal.exe"),
         "45BC8E4969147DB9C2EB533810637994619BFF0EACC81CCFD9854394901BCBD0")
HEAD = (HERE / "test_engines" / "basilisk-c9-head-pext-pgo.exe",
        "C3EB2210EF159AB17EB52169EF3DDE9B88437B35F3CBD853162D2B6AABE07729")
SOURCES = {
    "frontier": (RESULTS / "c9-frontier" / "games.pgn",
                 "AF1831D135EA4E4FECE79344F303E4BC766122B731334AFF70A692FDFD2581D3"),
    "pool": (RESULTS / "c9-pool" / "games.pgn",
             "1715FF0C529F705019887F37A41B98B88790C6AD850D5A09F952C8F19BCF757B"),
}
PLAYER = "basilisk-c9-head-pext-pgo"


def stage(name: str, arguments: list[str]) -> None:
    print(f"== {name}", flush=True)
    done = subprocess.run([sys.executable, str(HERE / "diag" / "loss_by_cell.py"), *arguments])
    if done.returncode != 0:
        raise SystemExit(f"stage {name} failed with exit {done.returncode}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="two games a source at 20,000 nodes, into its own folder")
    args = parser.parse_args()
    for path, pinned in (JUDGE, HEAD, *SOURCES.values()):
        if not path.is_file():
            raise SystemExit(f"{path} is missing")
        if cohort_read.sha256(path) != pinned:
            raise SystemExit(f"PROVENANCE MISMATCH - {path} is not {pinned[:12]}")
    foreign, busy = cohort_read.foreign_busy_processes(set()), cohort_read.host_busy_percent()
    if not args.dry_run and (foreign or busy > cohort_read.BUSY_CEILING):
        raise SystemExit(f"HOST NOT IDLE - {busy:.1f}% busy, {', '.join(foreign) or 'no engine process'}")
    out = RESULTS / ("d1-loss-dryrun" if args.dry_run else "d1-loss")
    if args.dry_run and out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    cpus = cohort_read.physical_cpus()[1:]
    nodes, top, first = ("20000", "4", ["--first", "2"]) if args.dry_run else ("150000", "200", [])
    common = ["--judge", str(JUDGE[0]), "--nodes", nodes, "--workers", str(len(cpus)),
              "--cpus", ",".join(map(str, cpus)), "--out", str(out)]
    (out / "host.json").write_text(json.dumps({
        "started_utc": cohort_read.utc(), "busy_percent": busy, "foreign": foreign, "cpus": cpus,
        "judge_nodes": int(nodes), "dry_run": args.dry_run}, indent=1) + "\n", encoding="utf-8")
    for name, (pgn, _) in SOURCES.items():
        stage(f"judge {name}", ["judge", "--pgn", str(pgn), "--source", name, *first, *common])
    stage("research frontier", ["research", "--source", "frontier", "--top", top,
                                "--engine", f"{PLAYER}={HEAD[0]}", *common])
    stage("tables", ["tables", "--out", str(out)])
    print(f"Archive: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
