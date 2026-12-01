#!/usr/bin/env python3
"""Frozen launcher for C.4.4's games: the speed pass's gate, the frontier pair at both clocks, and time by phase.

The registrations are docs/experiments/BAS-P68.md, BAS-M32.md, BAS-M33.md and
BAS-M34.md. Both Basilisk arms are clean final-PGO PEXT release builds by
tools/build_test.ps1 with one compiler, pinned by SHA-256 and their manifests:
the pass at b2584a7 (its src/ is 8a4f5f6's, E1 and E2 kept) and the head the
pass started from, master's b5b8817 (BAS-M31's binary). They search the same
tree: both read `bench 13` 3,525,148.

  sprt        BAS-P68: SPRT [0,3] nElo (sprt-default.toml), the pass against
              the head, 3+0.03 1T, Hash 64, margin 20 ms, paired reversed UHO
              in random order, no adjudication, no tablebases, cap 12,000
              pairs, seed 440001 (c44-sprt/)
  frontier    BAS-M32: the pass against Stockfish 16 HCE (`Use NNUE=false`),
              a 3,000-game fixed match at 3+0.03, concurrency 14, seed 511002:
              BAS-M31's `frontier` openings in the same order (c44-frontier/)
  frontier10  BAS-M33: the same pair, seed and openings at 10+0.1
              (match-fixed-ltc.toml), 3,000 games (c44-frontier10/)
  census      BAS-M34: tools/diag/time_by_phase.py on both pairs' games, zero
              games (c44-census.json and c44-census.md)

  all: sprt, frontier, frontier10, census. The frontier legs run only after an
  accepted gate (the cluster shape's stage 7): they refuse unless c44-sprt's
  result is H1. A finished leg is skipped when running all; naming one refuses
  to overwrite or extend it. An interrupted SPRT or match resumes from its
  checkpoint with the same command. The first failure stops the run.

After a dry run the launcher refuses a launch record whose clocks are not the
leg's. --smoke plays eight games of a frontier leg under other names into
c44-smoke-<leg>, read for its exit and its time losses only; it needs no gate.

Usage:
  python tools/run_c44_reads.py --run <sprt|frontier|frontier10|census|all> [--dry-run | --smoke]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from run_b111_reads import check_binary, ps  # noqa: E402
from run_b66_games import Refused, powershell  # noqa: E402
from run_c34_reads import manifest_fields  # noqa: E402
from run_c511_reads import clocks_in  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[1]
ENGINES = REPO / "tools" / "test_engines"
RESULTS = REPO / "tools" / "results"

PASS = {"name": "Basilisk C.4 pass", "path": ENGINES / "basilisk-c44-pass-pext-pgo.exe",
        "sha": "40E1E6F6C46768232466E7BED067F51EBDEB3AC35339D4056727E25290F4249C", "bench": 3525148,
        "revision": "b2584a7eacc0e0e6545c267fbcd3dac3373ba8ec"}
BASE = {"name": "Basilisk head", "path": ENGINES / "basilisk-c511-head-pext-pgo.exe",
        "sha": "31E63F9A59A2FA2ED3E9235E4123B7609C6198CBE6CE5E0320EF995E240EE989", "bench": 3525148,
        "revision": "b5b8817a5e44bfb402bda253c8936c3668daf719"}
# BAS-M18's Stockfish 16 classical build, every frontier pair's second arm.
SF16 = {"name": "Stockfish 16 HCE", "path": pathlib.Path(r"D:\chess\engines\stockfish-16-x64-bmi2-classical-pgo.exe"),
        "sha": "041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442"}

SPRT_SEED = 440001
FRONTIER_SEED = 511002
MAX_PAIRS = 12000
GAMES = 3000
SMOKE_GAMES = 8
CLOCKS = {"sprt": (3000, 30), "frontier": (3000, 30), "frontier10": (10000, 100)}
LTC_RUN_FILE = REPO / "tools" / "colosseum" / "match-fixed-ltc.toml"
ORDER = ["sprt", "frontier", "frontier10", "census"]
GAMES_LEGS = ["sprt", "frontier", "frontier10"]


def run_dir(leg: str, smoke: bool = False) -> pathlib.Path:
    return RESULTS / (f"c44-smoke-{leg}" if smoke else f"c44-{leg}")


def label(name: str, smoke: bool) -> str:
    return name + (" smoke" if smoke else "")


def check_build(build: dict) -> str:
    """A Basilisk arm: its hash, and a manifest naming its revision, a clean tree, Release and its bench."""
    check_binary(build["path"], build["sha"])
    fields = manifest_fields(build["path"])
    want = {"revision": build["revision"], "dirty_diff": "clean", "bench": str(build["bench"]),
            "binary_sha256": build["sha"], "flavor": "pext-pgo-release", "arm_option": "none"}
    name = build["path"].with_suffix(".manifest.txt").name
    for key, value in want.items():
        if fields.get(key, "").upper() != value.upper():
            raise Refused(f"PROVENANCE MISMATCH - {name} records {key} {fields.get(key)!r}, not {value!r}.")
    if not fields.get("compiler"):
        raise Refused(f"PROVENANCE MISMATCH - {name} records no compiler.")
    return fields["compiler"]


def check_arms() -> None:
    compilers = {check_build(PASS), check_build(BASE)}
    if len(compilers) != 1:
        raise Refused(f"COMPILER MISMATCH - the arms were built with {sorted(compilers)}.")
    check_binary(SF16["path"], SF16["sha"])
    print(f"Arms pinned: the pass {PASS['revision'][:10]} and the head {BASE['revision'][:10]}, clean, "
          f"bench {PASS['bench']}, one compiler; Stockfish 16 pinned.")


def gate_status() -> str | None:
    result = run_dir("sprt") / "result.json"
    if not result.is_file():
        return None
    return json.loads(result.read_text(encoding="utf-8-sig")).get("status")


def require_gate() -> None:
    status = gate_status()
    if status != "h1":
        raise Refused(f"NO ACCEPTED GATE - c44-sprt's result is {status!r}, not 'h1': the frontier pair follows "
                      f"only an accepted gate.")


def params(leg: str, smoke: bool) -> dict:
    base_ms, inc_ms = CLOCKS[leg]
    common = {"Hash": 64, "Threads": 1, "MarginMs": 20, "Dir": str(run_dir(leg, smoke)),
              "BaseMs": base_ms, "IncrementMs": inc_ms}
    if leg == "sprt":
        return {**common, "Mode": "sprt", "Bracket": "default", "MaxPairs": MAX_PAIRS, "Seed": SPRT_SEED,
                "EngineA": str(PASS["path"]), "NameA": PASS["name"],
                "EngineB": str(BASE["path"]), "NameB": BASE["name"],
                "ExpectBench": [PASS["bench"], BASE["bench"]], "ExpectSha256": [PASS["sha"], BASE["sha"]]}
    out = {**common, "Mode": "match", "Games": SMOKE_GAMES if smoke else GAMES, "Seed": FRONTIER_SEED,
           "Concurrency": 4 if smoke else 14, "ExpectRevision": PASS["revision"],
           "EngineA": str(PASS["path"]), "NameA": label(PASS["name"], smoke),
           "EngineB": str(SF16["path"]), "NameB": label(SF16["name"], smoke), "OptionsB": ["Use NNUE=false"],
           "ExpectBench": [PASS["bench"], -1], "ExpectSha256": [PASS["sha"], SF16["sha"]]}
    if leg == "frontier10":
        out["RunFile"] = str(LTC_RUN_FILE)
    return out


def command(leg: str, dry_run: bool, smoke: bool) -> str:
    values = params(leg, smoke)
    parts = [f"& {ps(REPO / 'tools' / 'colosseum.ps1')}"]
    parts += [f"-{key} {ps(value)}" for key, value in values.items()]
    if values["Mode"] == "match":
        parts.append("-ExternalB")
    if dry_run:
        parts.append("-DryRun")
    return " ".join(parts) + "; exit $LASTEXITCODE"


def check_launch_record(leg: str, smoke: bool) -> None:
    """Every clock the dry run resolved must be the leg's."""
    name = run_dir(leg, smoke).name
    found = sorted(RESULTS.glob(f"colosseum_*_{name}_*.dry-run.json"), key=lambda p: p.stat().st_mtime)
    if not found:
        raise Refused(f"NO LAUNCH RECORD - colosseum wrote no dry-run record for {name} in {RESULTS}.")
    resolved = json.loads(found[-1].read_text(encoding="utf-8-sig"))["resolved_configuration"]
    clocks = clocks_in(resolved)
    if not clocks or any(clock != CLOCKS[leg] for clock in clocks.values()):
        raise Refused(f"LAUNCH RECORD - {found[-1].name} resolves the clocks {clocks}, not {CLOCKS[leg]}.")
    print(f"Launch record {found[-1].name}: every clock is {CLOCKS[leg]}.")


def play(leg: str, dry_run: bool, smoke: bool) -> int:
    if (run_dir(leg, smoke) / "result.json").exists():
        if dry_run:
            print(f"{leg}: finished; nothing to dry-run.")
            return 0
        raise Refused(f"STALE RESULT - {run_dir(leg, smoke)} holds a finished read; it is not extended or replaced.")
    check_arms()
    if leg != "sprt" and not (dry_run or smoke):
        require_gate()
    status = subprocess.run(powershell() + [command(leg, dry_run, smoke)], cwd=REPO).returncode
    if status == 0 and dry_run:
        check_launch_record(leg, smoke)
    return status


def census(dry_run: bool) -> int:
    sources = [run_dir("frontier"), run_dir("frontier10")]
    step = [sys.executable, str(REPO / "tools" / "diag" / "time_by_phase.py"), *map(str, sources),
            "--json", str(RESULTS / "c44-census.json")]
    if dry_run:
        print(" ".join(step))
        return 0
    for source in sources:
        if not (source / "result.json").is_file():
            raise Refused(f"NOT YET PLAYED - {source.name} holds no finished result.")
    done = subprocess.run(step, cwd=REPO, capture_output=True, text=True)
    sys.stderr.write(done.stderr)
    if done.returncode == 0:
        (RESULTS / "c44-census.md").write_text(done.stdout, encoding="utf-8")
        print(done.stdout, end="")
    return done.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", required=True, choices=ORDER + ["all"])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    legs = ORDER if args.run == "all" else [args.run]
    if args.smoke and any(leg not in ("frontier", "frontier10") for leg in legs):
        print("--smoke plays the frontier legs only.", file=sys.stderr)
        return 2
    try:
        for leg in legs:
            finished = (RESULTS / "c44-census.json").is_file() if leg == "census" else \
                (run_dir(leg, args.smoke) / "result.json").is_file()
            if len(legs) > 1 and finished and not args.dry_run:
                print(f"{leg}: finished; skipped.")
                continue
            print(f"== {leg}{' (smoke)' if args.smoke else ''}")
            status = census(args.dry_run) if leg == "census" else play(leg, args.dry_run, args.smoke)
            if status != 0:
                print(f"{leg} stopped with exit {status}; the run stops here.", file=sys.stderr)
                return status
    except Refused as refusal:
        print(refusal, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
