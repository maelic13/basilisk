#!/usr/bin/env python3
"""Frozen launcher for C.10.12's release licence: the 1.12.0 candidate against 1.11.0.

The registrations are docs/experiments/BAS-S72.md and BAS-M40.md. The candidate
is the release branch's head (`a704122`, bench 3,175,461); the release commit
after it changes only the version's text and the documents. The baseline is the
release tag `v1.11.0` (`f1e31f4`, bench 4,777,412), the build of BAS-P70's pool
nearest the pool's mean speed. Both are final-PGO PEXT release builds by one
Clang 23.1.7, pinned by SHA-256 and by their manifests. Every run uses UHO in
random order, paired colour-reversed, margin 20 ms, no adjudication and no
tablebases.

  --run sprt    BAS-S72: SPRT [0,3] nElo (sprt-default.toml) at 3+0.03 1T,
                Hash 64, cap 1,200 pairs, seed 101201.
  --run ltc     BAS-M40 (a): a 400-game fixed match at 10+0.1 1T, Hash 64,
                seed 101202.
  --run 4t      BAS-M40 (b): a 400-game fixed match at 3+0.03, 4 threads a
                side, Hash 512, sibling-free, seed 101203.

Multi-thread runs are sibling-free through colosseum.ps1's placement rule
(PROCESS *Harness*, BAS-X41). A finished run (result.json) is never extended
or replaced: the launcher exits 2. An interrupted one resumes from its
checkpoint with the same command.

Usage:
  python tools/run_c1012_gates.py --run <sprt|ltc|4t> [--dry-run]
"""

from __future__ import annotations

import argparse
import os
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from run_b66_games import Refused, powershell  # noqa: E402
from run_b111_reads import check_binary, ps  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[1]
ENGINES = REPO / "tools" / "test_engines"
RESULTS = REPO / "tools" / "results"
CAND = {"path": ENGINES / "basilisk-c1012-v1120-pext-pgo.exe", "name": "Basilisk 1.12.0 candidate",
        "sha": "182D2ED2B36331B65FA87B952913DC8E15509B74E1190F002A6E1F168B20B916",
        "bench": 3175461, "revision": "a704122e5ebbf5d5a2bb85fa0835b8968d2ec822"}
BASE = {"path": ENGINES / "basilisk-c9-v1110-pgo2-pext-pgo.exe", "name": "Basilisk 1.11.0",
        "sha": "91D3112C55BFAA967DFD0174C9EB1B5D1F17914F0DCD908455E3AA215F872874",
        "bench": 4777412, "revision": "f1e31f4918f3f44d96003ccdbf89572d8414220d"}
SEEDS = {"sprt": 101201, "ltc": 101202, "4t": 101203}


def manifest_fields(arm: dict) -> dict[str, str]:
    """The arm's manifest, refused unless it names this binary, revision and bench."""
    check_binary(arm["path"], arm["sha"])
    manifest = arm["path"].with_suffix(".manifest.txt")
    fields = {}
    for line in manifest.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    want = {"revision": arm["revision"], "dirty_diff": "clean", "bench": str(arm["bench"]),
            "binary_sha256": arm["sha"]}
    for key, value in want.items():
        if fields.get(key, "").upper() != value.upper():
            raise Refused(f"PROVENANCE MISMATCH - {manifest.name} records {key} {fields.get(key)!r}, not {value!r}.")
    return fields


def command(run: str, dry_run: bool) -> tuple[str, pathlib.Path]:
    run_dir = RESULTS / f"c1012-{run}"
    # Two revisions, which -ExpectRevision cannot name: the manifests are checked above.
    params = {"MarginMs": 20, "Seed": SEEDS[run], "Dir": str(run_dir),
              "EngineA": str(CAND["path"]), "NameA": CAND["name"],
              "EngineB": str(BASE["path"]), "NameB": BASE["name"],
              "ExpectBench": [CAND["bench"], BASE["bench"]], "ExpectSha256": [CAND["sha"], BASE["sha"]]}
    if run == "sprt":
        params |= {"Mode": "sprt", "Bracket": "default", "MaxPairs": 1200, "Hash": 64, "Threads": 1,
                   "BaseMs": 3000, "IncrementMs": 30}
    elif run == "ltc":
        params |= {"Mode": "match", "Games": 400, "Hash": 64, "Threads": 1, "BaseMs": 10000, "IncrementMs": 100,
                   "RunFile": str(REPO / "tools" / "colosseum" / "match-fixed-ltc.toml")}
    else:
        params |= {"Mode": "match", "Games": 400, "Hash": 512, "Threads": 4, "BaseMs": 3000, "IncrementMs": 30,
                   "Placement": "sibling-free"}
    parts = [f"& {ps(REPO / 'tools' / 'colosseum.ps1')}"]
    for key, value in params.items():
        parts.append(f"-{key} {ps(value)}")
    if dry_run:
        parts.append("-DryRun")
    return " ".join(parts) + "; exit $LASTEXITCODE", run_dir


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", required=True, choices=sorted(SEEDS))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        compilers = {manifest_fields(arm).get("compiler") for arm in (CAND, BASE)}
        if len(compilers) != 1:
            raise Refused(f"COMPILER MISMATCH - the arms were built by {sorted(map(str, compilers))}.")
        text, run_dir = command(args.run, args.dry_run)
        if not args.dry_run and (run_dir / "result.json").exists():
            raise Refused(f"STALE RESULT - {run_dir} holds a finished run; it is not extended or replaced.")
    except Refused as refusal:
        print(refusal, file=sys.stderr)
        return 2
    # The wrapper's recount calls a bare `python`: give it the one running this.
    env = os.environ | {"PATH": str(pathlib.Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")}
    return subprocess.run(powershell() + [text], cwd=REPO, env=env).returncode


if __name__ == "__main__":
    sys.exit(main())
