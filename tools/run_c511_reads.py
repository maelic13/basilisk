#!/usr/bin/env python3
"""Frozen launcher for C.5.1.1's game reads: BAS-O21, BAS-M31, BAS-O22, BAS-O23 and BAS-E68.

The contract is analysis/c511_residual_2026-11-27.md, §4 to §6 and
Amendments 1 to 3, and the registrations, docs/experiments/BAS-O21.md,
BAS-M31.md, BAS-O22.md, BAS-O23.md and BAS-E68.md. Every read is
3,000 games on UHO `UHO_Lichess_4852_v1.epd` in random order, paired
colour-reversed openings, 1T, Hash 64, margin 20 ms, concurrency 14, no
adjudication, no tablebases, every binary pinned by SHA-256.

  e0        BAS-O21, seed 511001, `3+0.03`: one oracle built around the
            head's src/ (Stockfish 9587eeeb's search). `Use Basilisk
            HCE=false`, the donor's evaluation, against `=true`, the head's,
            `EvalAblationMask=0` on both. A two-engine gauntlet of 1,500
            cycles; the second arm is fixed at 1500 and the first arm's
            rating less 1500 is the read.
  e0n       BAS-O21, the same pair, seed and openings at equal nodes: both
            arms carry `nodestime=1000`, so the search spends nodes where it
            spent milliseconds, and the clock is `8+0.08`
            (tools/colosseum/gauntlet-node-clock.toml): 8,000,000 nodes and
            80,000 a move for each arm, whatever its speed.
  frontier  BAS-M31, seed 511002, `3+0.03`: the head against Stockfish 16
            with `Use NNUE=false`, a fixed match with an external second arm
            and the wrapper's 1% fault allowance for it.
  odds      BAS-M31, the same pair, seed and openings with Stockfish at
            `2.161+0.022`: the head's `3+0.03` is 1.388 times that, BAS-M27's
            ratio of nodes a second. The wrapper gives only the second arm a
            clock of its own, so the odds shorten Stockfish's.

  m127n, m7n, m8n, m48n, m64n
            BAS-O22, the second stage: e0n's pair, seed, openings and node
            clock with one `EvalAblationMask` on both arms, so one family
            cluster is off in both evaluations. 127 is all seven families,
            7 space, mobility and threats, 8 the king, 48 pawn structure
            and passers, 64 the piece terms.

  m32n, m16n
            BAS-O23, the singles of cluster 48: the same with the passers
            alone (32) and pawn structure alone (16) off.

  tkp, tp, tk
            BAS-E68, seed 511003, `3+0.03`, in Basilisk's own search: the
            head with whole families of its parameter header at the
            reference's seed values (the king and the passers, the
            passers, the king) against the head. A two-engine gauntlet
            of 1,500 cycles, the head fixed at 1500. Diagnostic arms,
            never shipped.

  all: e0, e0n, frontier, odds. stage2: m127n, m7n, m8n, m48n, m64n.
  singles: m32n, m16n. arms: tkp, tp, tk. A finished read is skipped; the
  first failure stops the run.

Before a read: every binary's hash and manifest. For the oracle, the
evaluation switch must move its `bench 16 1 8 default depth`; for e0n, two
searches of one position on a clock must count the same nodes with
`nodestime` and stay under the node clock; for a masked read, the mask must
move that bench under both evaluations; for an arm read, each binary's
manifest must name a clean tree, the Release flavour, its bench and one
compiler, and the arm's bench must differ from the head's. After a dry run
the launcher
refuses a launch record in which an arm does not carry exactly its options.

A finished read (result.json) is never extended or replaced. An interrupted
one has only its checkpoint, and the same command resumes it.

--smoke plays a few games per read under other arm names into
tools/results/c511-smoke-<read>, read for its exit, its time losses and the
node clock only.

Usage:
  python tools/run_c511_reads.py --read <e0|e0n|frontier|odds|all> [--dry-run | --smoke]
  python tools/run_c511_reads.py --read <m127n|m7n|m8n|m48n|m64n|stage2> [--dry-run | --smoke]
  python tools/run_c511_reads.py --read <m32n|m16n|singles> [--dry-run | --smoke]
  python tools/run_c511_reads.py --read <tkp|tp|tk|arms> [--dry-run | --smoke]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from run_b111_reads import check_binary, gauntlet_args, ps  # noqa: E402
from run_b66_games import Refused, powershell  # noqa: E402
from run_c34_reads import launched_arms, manifest_fields  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[1]
ENGINES = REPO / "tools" / "test_engines"
RESULTS = REPO / "tools" / "results"
CYCLES = 1500
GAMES = 2 * CYCLES
SMOKE_CYCLES = 4
HCE_OPTION = "Use Basilisk HCE"
MASK_OPTION = "EvalAblationMask"
NODESTIME_OPTION = "nodestime"
WIRE_BENCH = "bench 16 1 8 default depth"

# The commit the head and the oracle are built from: master's b5b8817.
REVISION = "b5b8817a5e44bfb402bda253c8936c3668daf719"
HEAD = {"path": ENGINES / "basilisk-c511-head-pext-pgo.exe",
        "sha": "31E63F9A59A2FA2ED3E9235E4123B7609C6198CBE6CE5E0320EF995E240EE989", "bench": 3525148}
# tools/oracle/build_oracle.ps1 with oracle-eval-ablate.patch,
# oracle-eval-transplant.patch, oracle-eval-reference.patch and
# oracle-eval-rebuild.patch, in that order, around REVISION's src/:
# BAS-O16's recipe on the head.
ORACLE = {"path": ENGINES / "oracle-c511-b5b8817-rebuild.exe",
          "sha": "CD44AAC920A8C7DF214157BD5A83749D36E1C67F885C4BF8F0BEEAFF3E25A67F"}
# BAS-M18's Stockfish 16 classical build, every frontier pair's second arm.
SF16 = {"path": pathlib.Path(r"D:\chess\engines\stockfish-16-x64-bmi2-classical-pgo.exe"),
        "sha": "041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442"}

# The own-search arms: the head's source with whole families of
# src/eval_rb_params.h at the reference's seed values
# (tools/diag/seed_transplant.py --from-rev 7d68e25, then tools/texel/bake.py),
# each a clean build of a throwaway commit. Their patches are kept in
# tools/results/c511-arms/.
ARMS = {
    "tkp": {"name": "Basilisk king and passers at seed", "path": ENGINES / "basilisk-c511-arm-kp-pext-pgo.exe",
            "sha": "E34F919913142C41CEDB937172D03B7C3747F1CAF699ED7EACEA287EECD16211", "bench": 4034480},
    "tp": {"name": "Basilisk passers at seed", "path": ENGINES / "basilisk-c511-arm-p-pext-pgo.exe",
           "sha": "D7DB222C7E6569F99D9050FBC59BE1845C1D278FC640FE4D6C24EE5E5F7B30F8", "bench": 3491780},
    "tk": {"name": "Basilisk king at seed", "path": ENGINES / "basilisk-c511-arm-k-pext-pgo.exe",
           "sha": "4EE49F0B5E63F1B93F11E4B1BFC987D701DC42337590B6A9F288D04922BB53DF", "bench": 4059858},
}
ARM_ORDER = ["tkp", "tp", "tk"]

METER_SEED = 511001
FRONTIER_SEED = 511002
ARM_SEED = 511003
# e0n: nodes a millisecond of the oracle's node clock, and the clock that
# makes its budget 8,000,000 nodes and 80,000 a move. The slower arm's
# slowest stretch in BAS-O16's 3,000 games ran 1,050 nodes a millisecond, so
# neither arm can outspend the wall clock.
NODES_PER_MS = 1000
NODE_CLOCK = (8000, 80)
NODE_CLOCK_RUN_FILE = REPO / "tools" / "colosseum" / "gauntlet-node-clock.toml"
# odds: Stockfish 16's clock, `3+0.03` over BAS-M27's ratio of nodes a
# second, its 2.79M over the head's 2.01M.
ODDS_CLOCK = (2161, 22)
CLOCK = (3000, 30)

ORACLE_ARMS = [("Oracle 9587 eval", "false"), ("Oracle head eval", "true")]
ORDER = ["e0", "e0n", "frontier", "odds"]
# The second stage: the family clusters switched off on both arms, on e0n's
# node clock. The read that says most comes first.
MASKS = {"m127n": 127, "m7n": 7, "m8n": 8, "m48n": 48, "m64n": 64, "m32n": 32, "m16n": 16}
STAGE2 = ["m127n", "m7n", "m8n", "m48n", "m64n"]
# The single families of the pawn cluster, which the second stage named.
SINGLES = ["m32n", "m16n"]
NODE_CLOCK_READS = {"e0n", *MASKS}
ORACLE_READS = {"e0", *NODE_CLOCK_READS}


def run_dir(read: str, smoke: bool) -> pathlib.Path:
    return RESULTS / (f"c511-smoke-{read}" if smoke else f"c511-{read}")


def label(name: str, smoke: bool) -> str:
    return name + (" smoke" if smoke else "")


def oracle_options(read: str, hce: str) -> dict[str, str]:
    options = {HCE_OPTION: hce, MASK_OPTION: str(MASKS.get(read, 0))}
    if read in NODE_CLOCK_READS:
        options[NODESTIME_OPTION] = str(NODES_PER_MS)
    return options


def check_build(build: dict, revision: str | None) -> str:
    """A Basilisk build: its hash, and a manifest naming a clean tree, the Release flavour and its bench.

    Returns its compiler. `revision` is checked when given: the head's is master's; an arm's is a
    throwaway commit, which its hash and bench pin instead.
    """
    check_binary(build["path"], build["sha"])
    fields = manifest_fields(build["path"])
    want = {"dirty_diff": "clean", "bench": str(build["bench"]), "binary_sha256": build["sha"],
            "flavor": "pext-pgo-release", "arm_option": "none"}
    if revision is not None:
        want["revision"] = revision
    for key, value in want.items():
        if fields.get(key, "").upper() != value.upper():
            raise Refused(f"PROVENANCE MISMATCH - {build['path'].with_suffix('.manifest.txt').name} records "
                          f"{key} {fields.get(key)!r}, not {value!r}.")
    if not fields.get("compiler"):
        raise Refused(f"PROVENANCE MISMATCH - {build['path'].with_suffix('.manifest.txt').name} records no compiler.")
    return fields["compiler"]


def check_head() -> str:
    return check_build(HEAD, REVISION)


def check_arm(read: str) -> None:
    """An arm read: both builds pinned, one compiler, and an arm that searches differently from the head."""
    arm = ARMS[read]
    compilers = {check_head(), check_build(arm, None)}
    if len(compilers) != 1:
        raise Refused(f"COMPILER MISMATCH - the head and the arm were built with {sorted(compilers)}.")
    if arm["bench"] == HEAD["bench"]:
        raise Refused(f"DEAD ARM - {arm['path'].name} has the head's bench, {HEAD['bench']}.")
    print(f"Arm: hashes and manifests pinned; bench {arm['bench']} against the head's {HEAD['bench']}, one compiler.")


def oracle_session(commands: list[str], until: str) -> str:
    """Send commands to the oracle, read to the first line starting with `until`, then quit."""
    process = subprocess.Popen([str(ORACLE["path"])], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True)
    try:
        process.stdin.write("\n".join(commands) + "\n")
        process.stdin.flush()
        seen = []
        for line in process.stdout:
            seen.append(line)
            if line.startswith(until):
                break
        else:
            raise Refused(f"ORACLE REFUSED - no {until!r} line after {commands[-1]!r}.")
        process.stdin.write("quit\n")
        process.stdin.flush()
        process.wait(timeout=30)
    finally:
        if process.poll() is None:
            process.kill()
    if process.returncode != 0:
        raise Refused(f"ORACLE REFUSED - exit {process.returncode} after {commands[-1]!r}.")
    return "".join(seen)


def oracle_bench(hce: str, mask: int = 0) -> int:
    text = oracle_session([f"setoption name {HCE_OPTION} value {hce}", f"setoption name {MASK_OPTION} value {mask}",
                           WIRE_BENCH], "Nodes/second")
    match = re.search(r"Nodes searched\s*:\s*(\d+)", text)
    if not match:
        raise Refused(f"ORACLE REFUSED - no bench node count with {HCE_OPTION}={hce}, {MASK_OPTION}={mask}.")
    return int(match.group(1))


def check_mask(mask: int, stock: dict[str, int]) -> None:
    """The mask's wire: both evaluations must search differently with the cluster off."""
    for _, hce in ORACLE_ARMS:
        masked = oracle_bench(hce, mask)
        if masked == stock[hce]:
            raise Refused(f"DEAD WIRE - {MASK_OPTION}={mask} does not move the oracle's {WIRE_BENCH} with "
                          f"{HCE_OPTION}={hce} ({masked} nodes both ways).")
        print(f"Mask live: {HCE_OPTION}={hce}, {stock[hce]} nodes at mask 0, {masked} at mask {mask}.")


def clock_search_nodes(hce: str, nodestime: int) -> int:
    """Nodes of one search of the start position on the node clock's `go` line."""
    base, increment = NODE_CLOCK
    text = oracle_session(["uci", f"setoption name {HCE_OPTION} value {hce}", f"setoption name {MASK_OPTION} value 0",
                           "setoption name Hash value 64", f"setoption name {NODESTIME_OPTION} value {nodestime}",
                           "ucinewgame", "position startpos",
                           f"go wtime {base} btime {base} winc {increment} binc {increment}"], "bestmove")
    counts = re.findall(r"^info .*\bnodes (\d+)", text, flags=re.MULTILINE)
    if not counts:
        raise Refused(f"ORACLE REFUSED - no node count from a clock search with {NODESTIME_OPTION}={nodestime}.")
    return int(counts[-1])


def check_node_clock() -> None:
    """`nodestime` live: a clock search repeats its node count exactly and stays under the node clock."""
    limit = NODES_PER_MS * NODE_CLOCK[0]
    for _, hce in ORACLE_ARMS:
        first, second = clock_search_nodes(hce, NODES_PER_MS), clock_search_nodes(hce, NODES_PER_MS)
        if first != second:
            raise Refused(f"DEAD WIRE - with {NODESTIME_OPTION}={NODES_PER_MS} and {HCE_OPTION}={hce} two clock "
                          f"searches count {first} and {second} nodes; a node clock repeats exactly.")
        if not 0 < first < limit:
            raise Refused(f"DEAD WIRE - a clock search with {NODESTIME_OPTION}={NODES_PER_MS} counts {first} nodes, "
                          f"outside the node clock's {limit}.")
        doubled = clock_search_nodes(hce, 2 * NODES_PER_MS)
        if doubled <= first:
            raise Refused(f"DEAD WIRE - doubling {NODESTIME_OPTION} does not raise the search's nodes "
                          f"({first} then {doubled}) with {HCE_OPTION}={hce}.")
        print(f"Node clock live: {HCE_OPTION}={hce}, {first} nodes twice at {NODESTIME_OPTION}={NODES_PER_MS}, "
              f"{doubled} at {2 * NODES_PER_MS}.")


def check_oracle(read: str) -> None:
    """The oracle: its hash and manifest, and every wire the read uses: the switch, the node clock, the mask."""
    check_binary(ORACLE["path"], ORACLE["sha"])
    fields = manifest_fields(ORACLE["path"])
    if f"({REVISION})" not in fields.get("basilisk_src", "") or "byte-identical" not in fields.get("basilisk_src", ""):
        raise Refused(f"PROVENANCE MISMATCH - the oracle's basilisk_src is {fields.get('basilisk_src')!r}, "
                      f"not {REVISION}'s, byte-identical.")
    if fields.get("binary_sha256", "").upper() != ORACLE["sha"]:
        raise Refused(f"PROVENANCE MISMATCH - the oracle's manifest records {fields.get('binary_sha256')!r}.")
    donor, head = oracle_bench("false"), oracle_bench("true")
    if donor == head:
        raise Refused(f"DEAD WIRE - {HCE_OPTION} does not move the oracle's {WIRE_BENCH} ({donor} nodes both ways).")
    print(f"Oracle: hash and manifest pinned; {WIRE_BENCH}: {donor} nodes with {HCE_OPTION}=false, {head} with true.")
    if read in NODE_CLOCK_READS:
        check_node_clock()
    if read in MASKS:
        check_mask(MASKS[read], {"false": donor, "true": head})


def check_read(read: str) -> None:
    if read in ORACLE_READS:
        check_oracle(read)
    elif read in ARMS:
        check_arm(read)
    else:
        check_head()
        check_binary(SF16["path"], SF16["sha"])
        print(f"Head: hash and manifest pinned ({REVISION[:10]}, clean, bench {HEAD['bench']}); Stockfish 16 pinned.")


def params(read: str, smoke: bool) -> dict:
    common = {"Hash": 64, "Threads": 1, "MarginMs": 20, "Dir": str(run_dir(read, smoke)),
              "Concurrency": 4 if smoke else 14}
    if read in ORACLE_READS:
        base, increment = NODE_CLOCK if read in NODE_CLOCK_READS else CLOCK
        engines = [(label(name, smoke), str(ORACLE["path"]), ORACLE["sha"], 1500, "Threads",
                    [f"{option}={value}" for option, value in oracle_options(read, hce).items()])
                   for name, hce in ORACLE_ARMS]
        extra = gauntlet_args(engines, SMOKE_CYCLES if smoke else CYCLES) + ["--max-engine-faults", "0"]
        out = {**common, "Mode": "gauntlet", "BaseMs": base, "IncrementMs": increment, "Seed": METER_SEED,
               "OpponentFaultRatePercent": 0, "ExpectBench": [-1, -1], "ExpectSha256": [e[2] for e in engines],
               "ThreadOptionNames": [e[4] for e in engines], "ExtraArgs": extra}
        if read in NODE_CLOCK_READS:
            out["RunFile"] = str(NODE_CLOCK_RUN_FILE)
        return out
    if read in ARMS:
        arm = ARMS[read]
        engines = [(label(arm["name"], smoke), str(arm["path"]), arm["sha"], 1500, "Threads", []),
                   (label("Basilisk head", smoke), str(HEAD["path"]), HEAD["sha"], 1500, "Threads", [])]
        extra = gauntlet_args(engines, SMOKE_CYCLES if smoke else CYCLES) + ["--max-engine-faults", "0"]
        return {**common, "Mode": "gauntlet", "BaseMs": CLOCK[0], "IncrementMs": CLOCK[1], "Seed": ARM_SEED,
                "OpponentFaultRatePercent": 0, "ExpectBench": [arm["bench"], HEAD["bench"]],
                "ExpectSha256": [arm["sha"], HEAD["sha"]], "ThreadOptionNames": ["Threads", "Threads"],
                "ExtraArgs": extra}
    out = {**common, "Mode": "match", "Games": 2 * SMOKE_CYCLES if smoke else GAMES, "BaseMs": CLOCK[0],
           "IncrementMs": CLOCK[1], "Seed": FRONTIER_SEED, "ExpectRevision": REVISION,
           "EngineA": str(HEAD["path"]), "NameA": label("Basilisk head", smoke),
           "EngineB": str(SF16["path"]), "NameB": label("Stockfish 16 HCE", smoke), "OptionsB": ["Use NNUE=false"],
           "ExpectBench": [HEAD["bench"], -1], "ExpectSha256": [HEAD["sha"], SF16["sha"]]}
    if read == "odds":
        out["BaseMsB"], out["IncrementMsB"] = ODDS_CLOCK
    return out


def command(read: str, dry_run: bool, smoke: bool) -> str:
    values = params(read, smoke)
    parts = [f"& {ps(REPO / 'tools' / 'colosseum.ps1')}"]
    for key, value in values.items():
        parts.append(f"-{key} {ps(value)}")
    if values["Mode"] == "match":
        parts.append("-ExternalB")
    if dry_run:
        parts.append("-DryRun")
    return " ".join(parts) + "; exit $LASTEXITCODE"


def latest_dry_run(read: str, smoke: bool) -> pathlib.Path:
    """colosseum.ps1 writes each dry run's record beside the results, named by the run directory."""
    name = run_dir(read, smoke).name
    found = sorted(RESULTS.glob(f"colosseum_*_{name}_*.dry-run.json"), key=lambda p: p.stat().st_mtime)
    if not found:
        raise Refused(f"NO LAUNCH RECORD - colosseum wrote no dry-run record for {name} in {RESULTS}.")
    return found[-1]


def clocks_in(record) -> dict[str, tuple[int, int]]:
    """Every clock in a resolved configuration by its key (`time_control`, `engine_a_time_control`, ...)."""
    found = {}
    if isinstance(record, dict):
        for key, value in record.items():
            if key.endswith("time_control") and isinstance(value, dict):
                clock = value.get("control", {}).get("Increment")
                if not isinstance(clock, dict) or set(clock) != {"base_ms", "inc_ms"}:
                    raise Refused(f"LAUNCH RECORD - {key} is {value!r}, not a base and an increment.")
                found[key] = (clock["base_ms"], clock["inc_ms"])
            found.update(clocks_in(value))
    elif isinstance(record, list):
        for value in record:
            found.update(clocks_in(value))
    return found


def check_launch_record(read: str, smoke: bool) -> None:
    """The oracle's arms must carry exactly their options, and every clock in the record must be the read's."""
    path = latest_dry_run(read, smoke)
    resolved = json.loads(path.read_text(encoding="utf-8-sig"))["resolved_configuration"]
    if read in ORACLE_READS:
        want = {label(name, smoke): {**oracle_options(read, hce), "Hash": "64", "Threads": "1"}
                for name, hce in ORACLE_ARMS}
        got = {name: {k: v.lower() for k, v in options.items()} for name, options in launched_arms(resolved).items()}
        want = {name: {k: v.lower() for k, v in options.items()} for name, options in want.items()}
        if got != want:
            raise Refused(f"LAUNCH RECORD - {path.name} gives the arms {got}, not {want}.")
    if read in ARMS:
        want = {label(name, smoke): {"hash": "64", "threads": "1"} for name in (ARMS[read]["name"], "Basilisk head")}
        got = {name: {k.lower(): v.lower() for k, v in options.items()}
               for name, options in launched_arms(resolved).items()}
        if got != want:
            raise Refused(f"LAUNCH RECORD - {path.name} gives the arms {got}, not {want}.")
    clocks = clocks_in(resolved)
    if read == "odds":
        expected = {"engine_a_time_control": CLOCK, "engine_b_time_control": ODDS_CLOCK}
        wrong = clocks != expected
    else:
        expected = NODE_CLOCK if read in NODE_CLOCK_READS else CLOCK
        wrong = not clocks or any(clock != expected for clock in clocks.values())
    if wrong:
        raise Refused(f"LAUNCH RECORD - {path.name} resolves the clocks {clocks}, not {expected}.")
    print(f"Launch record {path.name}: the options and the clocks {clocks} are the read's.")


def play(read: str, dry_run: bool, smoke: bool) -> int:
    if (run_dir(read, smoke) / "result.json").exists():
        if dry_run:
            print(f"{read}: finished; nothing to dry-run.")
            return 0
        raise Refused(f"STALE RESULT - {run_dir(read, smoke)} holds a finished read; it is not extended or replaced.")
    check_read(read)
    status = subprocess.run(powershell() + [command(read, dry_run, smoke)], cwd=REPO).returncode
    if status == 0 and dry_run:
        check_launch_record(read, smoke)
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--read", required=True, choices=ORDER + ["all"] + STAGE2 + ["stage2"]
                        + SINGLES + ["singles"] + ARM_ORDER + ["arms"])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    reads = {"all": ORDER, "stage2": STAGE2, "singles": SINGLES, "arms": ARM_ORDER}.get(args.read, [args.read])
    try:
        for read in reads:
            if len(reads) > 1 and not args.dry_run and (run_dir(read, args.smoke) / "result.json").exists():
                print(f"{read}: finished; skipped.")
                continue
            print(f"== {read}{' (smoke)' if args.smoke else ''}")
            status = play(read, args.dry_run, args.smoke)
            if status != 0:
                print(f"{read} stopped with exit {status}; the run stops here.", file=sys.stderr)
                return status
    except Refused as refusal:
        print(refusal, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
