#!/usr/bin/env python3
"""Frozen launcher for D.1's first games (BAS-S73): the second clock against the head's.

One Tune build plays both sides. Arm A sets TmForm=1, arm B the defaults, so a
positive result favours the second clock and nothing else differs. 2,000 games
(1,000 paired UHO openings) at 3+0.03, one thread, Hash 64, margin 20 ms, no
adjudication, no tablebases, on the Colosseum match-fixed policy.

The binary is pinned by SHA-256 and by its manifest. A finished run
(result.json) is never extended or replaced: the launcher exits 2. An
interrupted one resumes from its checkpoint with the same command.

Usage:
  python tools/run_d1_form.py [--dry-run]
"""

from __future__ import annotations

import argparse
import os
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from run_b66_games import Refused, powershell  # noqa: E402
from run_b111_reads import ps  # noqa: E402
from run_c1012_gates import manifest_fields  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[1]
BUILD = {"path": REPO / "tools" / "test_engines" / "basilisk-d1-clock-pext-tune-pgo.exe",
         "sha": "017D811C15A1569D806330D895E1B293DC03902D2392A5C73FCB7AB4716485E6",
         "bench": 3175461, "revision": "16bcef39ff07d0a309b70098978237071486139d"}
RUN_DIR = REPO / "tools" / "results" / "d1-form"


def command(dry_run: bool) -> str:
    params = {"Mode": "match", "Games": 2000, "Seed": 40101, "Dir": str(RUN_DIR),
              "EngineA": str(BUILD["path"]), "NameA": "clock-second", "OptionsA": ["TmForm=1"],
              "EngineB": str(BUILD["path"]), "NameB": "clock-head",
              "BaseMs": 3000, "IncrementMs": 30, "MarginMs": 20, "Hash": 64, "Threads": 1,
              "ExpectRevision": BUILD["revision"],
              "ExpectBench": [BUILD["bench"]] * 2, "ExpectSha256": [BUILD["sha"]] * 2}
    parts = [f"& {ps(REPO / 'tools' / 'colosseum.ps1')}"] + [f"-{key} {ps(value)}" for key, value in params.items()]
    if dry_run:
        parts.append("-DryRun")
    return " ".join(parts) + "; exit $LASTEXITCODE"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        manifest_fields(BUILD)
        if not args.dry_run and (RUN_DIR / "result.json").exists():
            raise Refused(f"STALE RESULT - {RUN_DIR} holds a finished run; it is not extended or replaced.")
    except Refused as refusal:
        print(refusal, file=sys.stderr)
        return 2
    # The wrapper's recount calls a bare `python`: give it the one running this.
    env = os.environ | {"PATH": str(pathlib.Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")}
    return subprocess.run(powershell() + [command(args.dry_run)], cwd=REPO, env=env).returncode


if __name__ == "__main__":
    sys.exit(main())
