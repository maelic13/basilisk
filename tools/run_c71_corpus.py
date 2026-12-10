#!/usr/bin/env python3
"""Corpus D for the evaluation's second refit cycle (BAS-O24): corpus C's
recipe with only the engine changed.

  games    one tools/datagen.ps1 run per book slice: 8,000 nodes a move,
           Hash 16, 1T, concurrency 28, no adjudication, the slice's seed
           20261122 + k, one game per opening. A slice whose manifest says
           complete is skipped, so the run resumes after an interruption; a
           partial PGN is refused by the wrapper and is moved aside by hand.
  extract  tools/texel/extract_parallel.py at corpus C's settings and seed,
           into <out>/rows, published once and never over an existing file.

The engine is named by its suffix and checked by SHA-256 and by its
manifest's bench before any game.

Usage:
  python tools/run_c71_corpus.py --stage games|extract|all \\
      --suffix SUFFIX --engine-sha SHA --bench N [--dry-run]
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BOOKS = REPO / "tools" / "texel" / "data" / "corpusA" / "books"
OUT = REPO / "tools" / "texel" / "data" / "corpusD"
SLICES = 10
SEED = 20261122
EXTRACT = ["--target-train", "3770000", "--phase-weights", "1,1,1,1,1",
           "--validation-pct", "5", "--test-pct", "5", "--max-per-phase-per-game", "2",
           "--max-per-game", "0", "--skip-start", "0", "--skip-end", "6",
           "--seed", str(SEED), "--max-reject-pct", "1"]


class Refused(Exception):
    pass


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def fields(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        key, sep, value = line.partition(":")
        if sep:
            out[key.strip()] = value.strip()
    return out


def check_engine(suffix: str, want_sha: str, bench: int) -> Path:
    engine = REPO / "tools" / "test_engines" / f"basilisk-{suffix}-pext-pgo.exe"
    if not engine.exists():
        raise Refused(f"no engine {engine}")
    actual = sha256(engine)
    if actual != want_sha.upper():
        raise Refused(f"engine SHA-256 {actual} is not {want_sha.upper()}")
    manifest = fields(engine.with_suffix(".manifest.txt"))
    if manifest.get("binary_sha256", "").upper() != actual:
        raise Refused("the engine's manifest names another binary")
    if manifest.get("bench") != str(bench) or manifest.get("dirty_diff") != "clean":
        raise Refused(f"manifest bench {manifest.get('bench')} / tree {manifest.get('dirty_diff')}, "
                      f"want {bench} / clean")
    return engine


def powershell() -> str:
    """Windows-only: datagen.ps1 is a PowerShell tool, run under pwsh."""
    exe = shutil.which("pwsh")
    if exe is None:
        raise Refused("pwsh is not on PATH; tools/datagen.ps1 needs it")
    return exe


def games(suffix: str, dry_run: bool) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for k in range(SLICES):
        book = BOOKS / f"slice{k:02d}.epd"
        pgn = OUT / f"corpusD_{k:02d}.pgn"
        manifest = Path(str(pgn) + ".manifest.txt")
        if manifest.exists() and fields(manifest).get("status") == "complete":
            print(f"slice {k}: complete, skipped", flush=True)
            continue
        if not book.exists():
            raise Refused(f"missing {book}")
        rounds = sum(1 for _ in book.open(encoding="utf-8"))
        command = [powershell(), "-NoProfile", "-File", str(REPO / "tools" / "datagen.ps1"),
                   "-Suffix", suffix, "-Rounds", str(rounds), "-Nodes", "8000", "-Hash", "16",
                   "-Concurrency", "28", "-Book", str(book), "-BookFormat", "epd",
                   "-OutputPgn", str(pgn), "-Seed", str(SEED + k), "-Adjudication", "none"]
        print(f"slice {k}: {rounds} rounds, start {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}",
              flush=True)
        if dry_run:
            print("  " + " ".join(command))
            continue
        with open(str(pgn) + ".log", "w", encoding="utf-8") as log:
            code = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, cwd=REPO).returncode
        print(f"slice {k}: exit {code}, end {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
        if code != 0:
            print(f"STOP: slice {k} failed", flush=True)
            return code
        done = fields(manifest)
        if done.get("status") != "complete" or done.get("faults") != "0" \
                or done.get("terminations") != f"normal={rounds}":
            print(f"STOP: slice {k}'s manifest: status {done.get('status')}, faults {done.get('faults')}, "
                  f"terminations {done.get('terminations')}", flush=True)
            return 3
    print("all slices complete", flush=True)
    return 0


def extract(dry_run: bool) -> int:
    pgns = [OUT / f"corpusD_{k:02d}.pgn" for k in range(SLICES)]
    for pgn in pgns:
        if fields(Path(str(pgn) + ".manifest.txt")).get("status") != "complete":
            raise Refused(f"{pgn.name} is not complete")
    rows = OUT / "rows"
    if rows.exists():
        raise Refused(f"{rows} exists; a corpus is published once")
    command = [sys.executable, str(REPO / "tools" / "texel" / "extract_parallel.py"),
               *map(str, pgns), "--out-dir", str(rows), *EXTRACT, "--jobs", "0"]
    if dry_run:
        print(" ".join(command))
        return 0
    return subprocess.run(command, cwd=REPO).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--stage", choices=("games", "extract", "all"), required=True)
    parser.add_argument("--suffix", required=True)
    parser.add_argument("--engine-sha", required=True)
    parser.add_argument("--bench", type=int, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        check_engine(args.suffix, args.engine_sha, args.bench)
        code = 0
        if args.stage in ("games", "all"):
            code = games(args.suffix, args.dry_run)
        if code == 0 and args.stage in ("extract", "all") and not args.dry_run:
            code = extract(False)
        elif code == 0 and args.stage == "extract":
            code = extract(True)
        return code
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
