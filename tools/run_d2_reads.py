#!/usr/bin/env python3
"""Frozen launcher for D.2's reads: what four threads are worth to Basilisk.

The registrations are docs/experiments/BAS-R15.md (no games) and BAS-M45.md
(games); the design is analysis/d2_smp_research_2026-12-21.md. One Release build
plays and is timed; its Diag twin gives the counters. Every multi-thread run is
sibling-free.

  --run zero      BAS-R15, no games:
                    ttd     time to a fixed depth, four threads against one, for
                            Basilisk and for Stockfish 18, with a null arm
                    tree    the main thread's tree, hit rate and root table move
                            at a fixed depth: one thread, then four, four times
                    replay  games of BAS-M43 searched again at their own clocks
                            with four threads and with one
  --run games     BAS-M45: threads, then odds, about two hours
  --run <one>     one of the runs above by its name
  --run control   Stockfish 18's own leg again: only after DEFICIENT, before the
                  verdict is acted on
  --run safety, --run threads8
                  BAS-M45's clock check and eight-thread leg, held (amendment 2)

The runner gives every thread a core of its own. After each run its readers
print, the thread speedup by fifths among them; after the last leg, the verdict. A finished run is never
extended or replaced; an interrupted match resumes with the same command. A
fault or a time loss stops the queue. Everything lands in tools/results/d2-*.

Exit status: 0 done; 1 a run failed; 2 refused, nothing run.

Usage:
  python tools/run_d2_reads.py --run <run> [--dry-run]
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import subprocess
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "diag")]
from harness import Refused, check_build, host_state, load_project, pinned_cli, read_sidecar, sha256  # noqa: E402
from smp_read import VOID  # noqa: E402
from wallclock import pin  # noqa: E402

REPO = TOOLS.parent
RESULTS = TOOLS / "results"
REVISION = "273acbb754c272d89df47f063c10613f30b1e39b"
HEAD = {"path": TOOLS / "test_engines" / "basilisk-d2-head-pext-pgo.exe", "bench": 3175461, "revision": REVISION,
        "sha": "52584708A0EF6273326ED290C92D7CED302B18D283240445D513861E3F26D8E8"}
DIAG = {"path": TOOLS / "test_engines" / "basilisk-d2-diag-pext-diag-pgo.exe", "bench": 3175461, "revision": REVISION,
        "sha": "634B3C41A4D7DB6E3C06492018F6F8ECD5FC5AE11B6A876FBB1A0E5FB800CD75"}
SF18 = {"path": pathlib.Path("D:/chess/engines/stockfish/stockfish-18-windows-x86-64-bmi2.exe"),
        "sha": "BF2D8BF60AC6F3BA58DF08B1B0C5F4DEC759B994D8F4532B07FE62986DC03288"}
GAMES = {"path": RESULTS / "d1-ltc" / "games.pgn", "side": "(A)", "count": 20,
         "sha": "6BCBED066F0D3205B29C4D7BB608C79CBE583E2FAE5F2C5422195D5C586AB845"}
IMPORTED = RESULTS / "imported-rarog-2026-11-04"
REFERENCES = {"Stockfish 18": "stockfish", "Reckless 0.9.0": "reckless"}

# One logical CPU of each physical core, all in one L3 domain and none of them
# core 0's. The counters' reads leave a core for the reader beside the engine.
TTD_CPUS = [2, 4, 6, 8]
READ_CPUS = [2, 4, 6, 8, 10]
DEPTH, SF_DEPTH, TTD_ROUNDS, TREE_REPEATS, HASH = 17, 18, 2, 4, 256

LTC = ["--tc", "10+0.1", "--hash", str(HASH)]
# Each match: its mode, games, the names of its sides, and its arguments.
MATCHES = {
    "control": ("match", 200, ("1T", "4T"), [*LTC, "--threads-b", "4", "--seed", "40151"]),
    "threads": ("match", 400, ("1T", "4T"), [*LTC, "--threads-b", "4", "--seed", "40152"]),
    "odds": ("match", 1000, ("1T", "1T twice the time"), [*LTC, "--tc-b", "20+0.2", "--seed", "40153"]),
    "safety": ("calibrate", 400, (), ["--tc", "3+0.03", "--hash", "64", "--threads", "4", "--seed", "40154"]),
    "threads8": ("match", 300, ("1T", "8T"), [*LTC, "--threads-b", "8", "--seed", "40155"]),
}
QUEUES = {"zero": ("ttd", "tree", "replay"), "games": ("threads", "odds")}


class Failed(Exception):
    """A run ended without a result that can be read."""


def run_dir(name: str) -> pathlib.Path:
    return RESULTS / f"d2-{name}"


def tool(name: str, *args) -> list[str]:
    return [sys.executable, str(TOOLS / "diag" / name), *map(str, args)]


def read(name: str, *args) -> int:
    print(f"\n-- {name} {args[0]}", flush=True)
    return subprocess.run(tool(name, *args), cwd=REPO, env=os.environ | {"PYTHONIOENCODING": "utf-8"}).returncode


def host_idle() -> bool:
    state = host_state(pinned_cli(), load_project(), max_busy_percent=15)
    if state.reasons:
        print(f"the host is not idle: {'; '.join(state.reasons)}", file=sys.stderr)
    return not state.reasons


def assert_idle() -> None:
    if not host_idle():
        raise Refused("HOST NOT IDLE - nothing was started.")


# --------------------------------------------------------------------------
# without games

def zero_commands(name: str) -> list[tuple[pathlib.Path, list[str], list[int]]]:
    """(the output, the command, its CPUs) of each part of a read."""
    out = run_dir(name)
    if name == "ttd":
        arms = [("t1", HEAD, 1, DEPTH), ("t4", HEAD, 4, DEPTH), ("t4b", HEAD, 4, DEPTH),
                ("sf1", SF18, 1, SF_DEPTH), ("sf4", SF18, 4, SF_DEPTH)]
        args = ["--out", out, "--rounds", TTD_ROUNDS, "--hash", HASH, "--cpus", ",".join(map(str, TTD_CPUS))]
        for arm, engine, threads, depth in arms:
            args += ["--arm", f"{arm}={engine['path']}", "--threads", f"{arm}={threads}", "--arm-depth", f"{arm}={depth}"]
        for contrast in ("t4b:t4", "t4:t1", "t4b:t1", "sf4:sf1"):
            args += ["--contrast", contrast]
        return [(out / "trials.jsonl", tool("time_to_depth.py", *args), [])]
    if name == "tree":
        parts = [("1t", 1)] + [(f"4t-{i}", 4) for i in range(1, TREE_REPEATS + 1)]
        return [(out / f"{part}.json",
                 tool("run_suite.py", "--engine", DIAG["path"], "--depth", DEPTH, "--hash", HASH,
                      "--option", f"Threads={threads}", "--out", out / f"{part}.json"), READ_CPUS)
                for part, threads in parts]
    return [(out / f"{threads}t.jsonl",
             tool("replay_games.py", "--engine", DIAG["path"], "--pgn", GAMES["path"], "--side", GAMES["side"],
                  "--games", GAMES["count"], "--hash", HASH, "--option", f"Threads={threads}",
                  "--out", out / f"{threads}t.jsonl"), READ_CPUS)
            for threads in (4, 1)]


def play_zero(name: str, dry_run: bool) -> None:
    commands = zero_commands(name)
    out = run_dir(name)
    if (out / "done").is_file():
        raise Refused(f"STALE RESULT - {out} holds a finished read; it is not replaced.")
    if dry_run:
        for _, command, cpus in commands:
            print(f"{name}: {subprocess.list2cmdline(command)}  [CPUs {cpus or TTD_CPUS}]")
        return
    if out.exists() and any(out.iterdir()):
        raise Refused(f"PARTIAL READ - {out} is not empty; move it away, a read is taken whole.")
    assert_idle()
    if name != "ttd":  # its tool makes the directory
        out.mkdir(parents=True, exist_ok=True)
    for target, command, cpus in commands:
        print(f"\n== {name}: {target.name}, {datetime.datetime.now():%H:%M:%S}", flush=True)
        process = subprocess.Popen(command, cwd=REPO, env=os.environ | {"PYTHONIOENCODING": "utf-8"})
        if cpus:
            pin(process, cpus)  # the engines it starts inherit the CPUs, not the priority
        if process.wait() or not target.is_file():
            raise Failed(f"{name}: {target.name} was not read")
    if not host_idle():
        raise Failed(f"{name}: the host was busy when the read ended, so it does not count; move {out} away and repeat it")
    (out / "done").write_text(datetime.datetime.now(datetime.timezone.utc).isoformat(), encoding="utf-8")
    if name == "tree":
        read("smp_read.py", "tree", out / "1t.json", *sorted(out.glob("4t-*.json")))
    elif name == "replay":
        read("smp_read.py", "result", out / "4t.jsonl", out / "1t.jsonl")


# --------------------------------------------------------------------------
# with games

def match_command(name: str, dry_run: bool) -> list[str]:
    mode, games, sides, arguments = MATCHES[name]
    engine = SF18 if name == "control" else HEAD
    command = [sys.executable, str(TOOLS / "colosseum.py"), mode, str(engine["path"])]
    if mode == "match":
        label = "Stockfish 18" if name == "control" else "Basilisk"
        command += [str(engine["path"]), "--name-a", f"{label} {sides[0]}", "--name-b", f"{label} {sides[1]}"]
    if name == "control":
        command += ["--foreign-a", engine["sha"], "--foreign-b", engine["sha"]]
    else:
        command += ["--bench-a", str(engine["bench"]), "--expect-revision", engine["revision"]]
        command += ["--bench-b", str(engine["bench"])] if mode == "match" else []
    command += [*arguments, "--games", str(games), "--max-time-loss-percent", "0", "--dir", str(run_dir(name))]
    return command + ["--dry-run"] * dry_run


def finished(name: str) -> dict | None:
    """The result of a run that ended by itself; a stopped one resumes."""
    path = run_dir(name) / "result.json"
    if not path.is_file():
        return None
    result = json.loads(path.read_text(encoding="utf-8"))
    return None if result["status"] == "cancelled" else result


def faults_of(result: dict, games: int) -> list[str]:
    """What makes a run unreadable, or stops the queue. A null pair holds its
    match one level down, under a verdict on its interval that is not read here:
    its 400 games are played for the clock."""
    match = result.get("fixed_match", result)
    problems = [f"{k} {v}" for k, v in match["faults"].items() if v]
    if match["status"] != "completed" or match["games_completed"] != games:
        problems.append(f"status {match['status']}, {match['games_completed']} of {games} games")
    return problems


def play_match(name: str, dry_run: bool) -> None:
    if dry_run:
        if subprocess.run(match_command(name, True), cwd=REPO).returncode:
            raise Failed(f"{name}: the dry run was refused")
        return
    if finished(name) is None:
        assert_idle()
        code = subprocess.run(match_command(name, False), cwd=REPO).returncode
        if code:
            raise Failed(f"{name}: tools/colosseum.py stopped with exit {code}")
    result, games = finished(name), MATCHES[name][1]
    problems = faults_of(result, games) if result else ["no result"]
    if problems:
        raise Failed(f"{name}: {'; '.join(problems)}")
    print(f"{name}: no fault and no time loss in {games} games")


def read_match(name: str) -> None:
    code = read("smp_read.py", "speed", run_dir(name)) if name in ("control", "threads", "threads8") else 0
    if code == VOID:
        raise Failed(f"{name}: void, its threads did not have cores of their own")
    if code:
        raise Failed(f"{name}: played, but its speeds could not be read (exit {code}); the leg is not judged")
    if name == "control":
        read("smp_read.py", "control", run_dir(name), IMPORTED / "selfrel-stockfish-threads")
    if name in ("threads", "odds") and finished("threads") and finished("odds"):
        args = ["--engine", "Basilisk", run_dir("threads"), run_dir("odds")]
        for label, key in REFERENCES.items():
            args += ["--engine", label, IMPORTED / f"selfrel-{key}-threads", IMPORTED / f"selfscale-{key}-odds"]
        read("smp_read.py", "scaling", *args)


# --------------------------------------------------------------------------

def check_engine(engine: dict) -> None:
    build = read_sidecar(engine["path"])
    if build.sha256 != engine["sha"]:
        raise Refused(f"PROVENANCE MISMATCH - {engine['path']} is {build.sha256}.")
    check_build(build, engine["bench"], engine["revision"])


def check_file(path: pathlib.Path, sha: str) -> None:
    actual = sha256(path) if path.is_file() else "missing"
    if actual != sha:
        raise Refused(f"PROVENANCE MISMATCH - {path} is {actual}.")


def check_inputs(names) -> None:
    if set(names) & {"ttd", *MATCHES} - {"control"}:
        check_engine(HEAD)
    if set(names) & {"tree", "replay"}:
        check_engine(DIAG)
    if set(names) & {"ttd", "control"}:
        check_file(SF18["path"], SF18["sha"])
    if "replay" in names:
        check_file(GAMES["path"], GAMES["sha"])
    if set(names) & {"control", "threads", "odds"}:
        for key in REFERENCES.values():
            for leg in (f"selfrel-{key}-threads", f"selfscale-{key}-odds"):
                if not (IMPORTED / leg / "result.json").is_file():
                    raise Refused(f"MISSING REFERENCE - {IMPORTED / leg} holds no result.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", required=True, choices=[*QUEUES, *QUEUES["zero"], *MATCHES])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    names = QUEUES.get(args.run, (args.run,))
    try:
        check_inputs(names)
        for name in names:
            if name in MATCHES:
                play_match(name, args.dry_run)
                if not args.dry_run:
                    read_match(name)
            elif len(names) > 1 and not args.dry_run and (run_dir(name) / "done").is_file():
                print(f"{name}: already read")
            else:
                play_zero(name, args.dry_run)
    except Refused as refusal:
        print(f"REFUSED: {refusal}", file=sys.stderr)
        return 2
    except Failed as failure:
        print(f"STOPPED - {failure}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
