#!/usr/bin/env python3
"""Frozen launcher for C.9's game reads: the evaluation programme's checkpoint.

The registrations are docs/experiments/BAS-M36.md to BAS-M39.md and BAS-O27.md.
Every read is on UHO `UHO_Lichess_4852_v1.epd` in random order, paired
colour-reversed openings, 1T, margin 20 ms, no adjudication, no tablebases,
every binary pinned by SHA-256.

  frontier  BAS-M36, seed 511002: the head against Stockfish 16 HCE, 3,000
            games at `3+0.03`. BAS-M32's match, openings and order.
  e0, e0n   BAS-O27, seed 511001: one oracle around the head's src/, the
            donor's evaluation against the head's, 3,000 games at equal time
            and 3,000 on the node clock. BAS-O21's reads.
  field     BAS-M37, seed 900037: the head against BAS-M18's field less Booot,
            a gauntlet of 600 games an opponent, Hash 128, concurrency 14,
            every opponent fixed at BAS-M18's five-anchor rating.
  pool      BAS-M38, seed 111103: BAS-M16's gauntlet, the head against the four
            targets, 400 games each.
  rarog     BAS-M39, seed 111104: Rarog 2.8.0, its latest release, 400 games.

  all       the order above. A finished read is skipped; the first failure
            stops the run. An interrupted read resumes from its checkpoint.

frontier, e0 and e0n are run_c511_reads.py's reads, wire checks and launch
record checks, given this head and this oracle.

Usage:
  python tools/run_c9_reads.py --read <frontier|e0|e0n|field|pool|rarog|all> [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_c511_reads as c511  # noqa: E402
from run_b111_reads import TARGETS, check_binary, gauntlet_args, ps  # noqa: E402
from run_b66_games import Refused, powershell  # noqa: E402
from run_c34_reads import launched_arms  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[1]
RESULTS = REPO / "tools" / "results"
ENGINES = pathlib.Path(r"D:\chess\engines")
REVISION = "85b0aabefc85a51102146f3d13cd46e739a94e91"
HEAD = {"path": c511.ENGINES / "basilisk-c9-head-pext-pgo.exe",
        "sha": "C3EB2210EF159AB17EB52169EF3DDE9B88437B35F3CBD853162D2B6AABE07729", "bench": 3450032}
ORACLE = {"path": c511.ENGINES / "oracle-c9-85b0aab-rebuild.exe",
          "sha": "1F831DCC638A0448CA150DD2DE87EFD94357ECAF2F1EFB1C0CAAD7E263FF4004"}

# Name, path, SHA-256, BAS-M18's five-anchor rating, the threads option, options.
# The options are the GUI registry's, with which BAS-M18 was played.
FIELD = [
    ("Stockfish 16 HCE", ENGINES / "stockfish-16-x64-bmi2-classical-pgo.exe",
     "041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442", 3605,
     ["Move Overhead=10", "Use NNUE=false"]),
    ("Berserk 4.7.0 HCE", ENGINES / "berserk-4.7.0-hce-native-pgo.exe",
     "2F1D85FA6E86315D1E03610E539E448AA750C9F697322C252BEA73AD1E4257BF", 3545, ["MoveOverhead=10"]),
    ("Stockfish 11", ENGINES / "stockfish" / "stockfish-11-x64-bmi2.exe",
     "271B62DCE0226789433A86CBAD8A5A14A1DD06E846974D9501CFD82DD1DA5B02", 3532, ["Move Overhead=10"]),
    ("Houdini 6.03", ENGINES / "houdini" / "Houdini_6.03_Pro_pext_x64.exe",
     "E5C0FDC5A8115387350AB484C78959E6BD68ACA32A9F67DF8BE03584041B7CBB", 3499,
     ["Move Overhead=10", "NUMA Enabled=false"]),
    ("Ethereal 14.40 HCE", ENGINES / "Ethereal-14.40-pext-pgo.exe",
     "317A21DBE9A3C37D8E7B86843712CE061569CB8FC7BD94B0E08DA1B69F74BCD8", 3467, ["MoveOverhead=10"]),
    ("Rarog 2.7.0", ENGINES / "rarog" / "rarog-2.7.0-windows-x64-pext.exe",
     "9DAD2C99A2868F9661B54B760D94053C57C99379F7447FCE69D8D328C3E0DF57", 3445, []),
    ("Dragon 3.3 HCE", ENGINES / "dragon" / "dragon-3.3-64bit-avx2.exe",
     "90CA3D6AAC9C19F46B9B443EBBEA468D2F50B3A487F038E6A964EE7F3CF6E69B", 3425,
     ["Overhead ms=10", "OwnBook=false", "Use Regular Eval=true"]),
    ("Fire 8.3", ENGINES / "Fire_8.3_x64_bmi2.exe",
     "C2967A3DF8824EF65B8E1FD8CBDC92E5DC9B2ECEEF48A3AE34E1661ADFAA1D9A", 3423, []),
    ("Ethereal 13.07", ENGINES / "Ethereal13.07-x64-pext-avx2.exe",
     "61F0270F013718C9DA0D326D9FC68AB63566CE45EF37798F9BE7198ED870ABE3", 3356, ["MoveOverhead=10"]),
    ("rofChade 2.3", ENGINES / "rofChade-2.3-bmi2.exe",
     "D68E2AC85925C2860FEF3C67A14FB88EE494A69E1DBFC4BCB63CE06E4CE130D4", 3281, ["MoveOverhead=10"]),
    ("Rarog 2.5.0", ENGINES / "rarog" / "rarog-v2.5.0-windows-pext-pgo.exe",
     "1F58452349D0DB4BA051B94D5680010D572A8A183C4627C7D89B0F8F978F4E2E", 3281, []),
    ("Koivisto 4.83", ENGINES / "Koivisto_4.83-x64-windows-popcnt-avx.exe",
     "A42384F33EAB487671A4B49B1F7C5A846985BB60BE7CDBC2859168C04EFC44D4", 3196, ["OwnBook=false"]),
]
RAROG = (ENGINES / "rarog" / "rarog-2.8.0-windows-x64-pext.exe",
         "4AF183CB3DC3510EBDB8C143956DC56271F73263E3961E959AD5917F41206D8C")
INHERITED = ("frontier", "e0", "e0n")
ORDER = [*INHERITED, "field", "pool", "rarog"]
# Games per opponent, hash and concurrency: BAS-M18's for the field, BAS-M16's for the pool.
GAUNTLETS = {"field": {"cycles": 300, "Hash": 128, "Concurrency": 14, "Seed": 900037},
             "pool": {"cycles": 200, "Hash": 64, "Concurrency": 15, "Seed": 111103}}


def run_dir(read: str, smoke: bool = False) -> pathlib.Path:
    return RESULTS / f"c9-{read}"


def adopt() -> None:
    """The inherited reads, on this head and this oracle, in this leaf's directories."""
    c511.REVISION, c511.HEAD, c511.ORACLE, c511.run_dir = REVISION, HEAD, ORACLE, run_dir


def gauntlet_engines(read: str) -> list[tuple[str, str, str, int, str, list[str]]]:
    head = ("Basilisk head", str(HEAD["path"]), HEAD["sha"], 3500, "Threads", [])
    if read == "pool":
        return [head, *TARGETS]
    return [head, *((name, str(path), sha, rating, "Threads", options)
                    for name, path, sha, rating, options in FIELD)]


def command(read: str, dry_run: bool) -> str:
    common = {"Threads": 1, "BaseMs": 3000, "IncrementMs": 30, "MarginMs": 20, "Dir": str(run_dir(read)),
              "ExpectRevision": REVISION}
    if read == "rarog":
        params = {**common, "Mode": "match", "Games": 400, "Hash": 64, "Concurrency": 15, "Seed": 111104,
                  "EngineA": str(HEAD["path"]), "NameA": "Basilisk head", "EngineB": str(RAROG[0]),
                  "NameB": "Rarog 2.8.0", "ExpectBench": [HEAD["bench"], -1], "ExpectSha256": [HEAD["sha"], RAROG[1]]}
    else:
        shape, engines = GAUNTLETS[read], gauntlet_engines(read)
        games = 2 * shape["cycles"] * (len(engines) - 1)
        extra = gauntlet_args(engines, shape["cycles"]) + ["--max-engine-faults", str(games // 100)]
        params = {**common, "Mode": "gauntlet", **{k: v for k, v in shape.items() if k != "cycles"},
                  "ExpectBench": [HEAD["bench"]] + [-1] * (len(engines) - 1),
                  "ExpectSha256": [e[2] for e in engines], "ThreadOptionNames": [e[4] for e in engines],
                  "ExtraArgs": extra}
    parts = [f"& {ps(REPO / 'tools' / 'colosseum.ps1')}"]
    parts += [f"-{key} {ps(value)}" for key, value in params.items()]
    if read == "rarog":
        parts.append("-ExternalB")
    if dry_run:
        parts.append("-DryRun")
    return " ".join(parts) + "; exit $LASTEXITCODE"


def check_options(read: str) -> None:
    """The launch record must give every opponent exactly its options."""
    path = c511.latest_dry_run(read, False)
    resolved = json.loads(path.read_text(encoding="utf-8-sig"))["resolved_configuration"]
    got = {name: {k.lower(): v.lower() for k, v in options.items()}
           for name, options in launched_arms(resolved).items()}
    for engine in gauntlet_engines(read):
        want = {"hash": str(GAUNTLETS[read]["Hash"]), engine[4].lower(): "1"}
        want.update(tuple(part.lower() for part in option.split("=", 1)) for option in engine[5])
        if got.get(engine[0]) != want:
            raise Refused(f"LAUNCH RECORD - {path.name} gives {engine[0]} {got.get(engine[0])}, not {want}.")
    print(f"Launch record {path.name}: every engine carries its registered options.")


def play(read: str, dry_run: bool) -> int:
    if read in INHERITED:
        return c511.play(read, dry_run, False)
    c511.check_head()
    if read == "rarog":
        check_binary(*RAROG)
    else:
        for engine in gauntlet_engines(read)[1:]:
            check_binary(pathlib.Path(engine[1]), engine[2])
    status = subprocess.run(powershell() + [command(read, dry_run)], cwd=REPO).returncode
    if status == 0 and dry_run and read in GAUNTLETS:
        check_options(read)
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--read", required=True, choices=[*ORDER, "all"])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    adopt()
    try:
        for read in ORDER if args.read == "all" else [args.read]:
            if (run_dir(read) / "result.json").exists():
                if args.read != "all":
                    raise Refused(f"STALE RESULT - {run_dir(read)} holds a finished read; it is not replaced.")
                print(f"{read}: finished; skipped.")
                continue
            print(f"== {read}", flush=True)
            status = play(read, args.dry_run)
            if status != 0:
                print(f"{read} stopped with exit {status}; the run stops here.", file=sys.stderr)
                return status
    except Refused as refusal:
        print(refusal, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
