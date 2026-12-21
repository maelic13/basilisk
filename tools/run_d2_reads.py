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
  --run games     BAS-M45: control, threads, odds and safety, in this order
  --run <one>     one of the runs above by its name
  --run threads8  BAS-M45's eight-thread leg, one game at a time; held until the
                  four-thread verdict asks for it

`threads` and `control` play with the host sampler beside them. After each run
its readers print; after the last leg, the verdict. A finished run is never
extended or replaced; an interrupted match resumes with the same command. A
fault or a time loss stops the queue. Everything lands in tools/results/d2-*.

Exit status: 0 done; 1 a run failed; 2 refused, nothing run.

Usage:
  python tools/run_d2_reads.py --run <run> [--dry-run]
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import pathlib
import subprocess
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "diag")]
from run_b66_games import Refused, powershell  # noqa: E402
from run_b111_reads import check_binary, ps  # noqa: E402
from run_c1012_gates import manifest_fields  # noqa: E402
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

LTC = {"BaseMs": 10000, "IncrementMs": 100, "Hash": HASH, "RunFile": str(TOOLS / "colosseum" / "match-fixed-ltc.toml")}
MATCHES = {
    "control": LTC | {"Games": 200, "Threads": 1, "ThreadsB": 4, "Seed": 40151},
    "threads": LTC | {"Games": 1000, "Threads": 1, "ThreadsB": 4, "Seed": 40152},
    "odds": LTC | {"Games": 1000, "Threads": 1, "BaseMsB": 20000, "IncrementMsB": 200, "Seed": 40153},
    "safety": {"Mode": "calibrate", "Games": 400, "Threads": 4, "BaseMs": 3000, "IncrementMs": 30, "Hash": 64,
               "Seed": 40154},
    "threads8": LTC | {"Games": 300, "Threads": 1, "ThreadsB": 8, "Seed": 40155},
}
SAMPLED = ("control", "threads", "safety", "threads8")
QUEUES = {"zero": ("ttd", "tree", "replay"), "games": ("control", "threads", "odds", "safety")}


class Failed(Exception):
    """A run ended without a result that can be read."""


def run_dir(name: str) -> pathlib.Path:
    return RESULTS / f"d2-{name}"


def shell(text: str) -> int:
    # The wrapper's helpers call a bare `python`: give them the one running this.
    path = str(pathlib.Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")
    return subprocess.run(powershell() + [text], cwd=REPO, env=os.environ | {"PATH": path}).returncode


def tool(name: str, *args) -> list[str]:
    return [sys.executable, str(TOOLS / "diag" / name), *map(str, args)]


def read(name: str, *args) -> int:
    print(f"\n-- {name} {args[0]}", flush=True)
    return subprocess.run(tool(name, *args), cwd=REPO, env=os.environ | {"PYTHONIOENCODING": "utf-8"}).returncode


def host_idle() -> bool:
    return not shell(f". {ps(REPO / 'harness_common.ps1')}; Assert-HarnessHostIdle | Out-Null; exit 0")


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

def match_command(name: str, dry_run: bool) -> str:
    settings = MATCHES[name]
    params = {"Mode": "match", "MarginMs": 20, "Dir": str(run_dir(name))} | settings
    engine = SF18 if name == "control" else HEAD
    label = "Stockfish 18" if name == "control" else "Basilisk"
    odds = {"safety": ("4T", "4T null"), "odds": ("1T", "1T twice the time"), "threads8": ("1T", "8T")}
    params |= {"EngineA": str(engine["path"]), "EngineB": str(engine["path"]),
               "ExpectSha256": [engine["sha"], engine["sha"]]}
    params["NameA"], params["NameB"] = (f"{label} {side}" for side in odds.get(name, ("1T", "4T")))
    if name == "control":
        params["ExpectBench"] = [-1, -1]
    else:
        params |= {"ExpectBench": [HEAD["bench"]] * 2, "ExpectRevision": HEAD["revision"]}
    parts = [f"& {ps(TOOLS / 'colosseum.ps1')}", *(f"-{key} {ps(value)}" for key, value in params.items())]
    parts += ["-ExternalB"] * (name == "control") + ["-DryRun"] * dry_run
    return " ".join(parts) + "; exit $LASTEXITCODE"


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
        if shell(match_command(name, True)):
            raise Failed(f"{name}: the dry run was refused")
        return
    if finished(name) is None:
        assert_idle()
        sampler = stop = None
        if name in SAMPLED:
            out = RESULTS / f"d2-{name}-sampler-{datetime.datetime.now():%Y%m%d_%H%M%S}"
            stop = out / "STOP"
            pattern = "stockfish*" if name == "control" else "basilisk*"
            sampler = subprocess.Popen([powershell()[0], "-NoProfile", "-File", str(TOOLS / "host_sampler.ps1"),
                                        "-OutDir", str(out), "-EnginePatterns", pattern,
                                        "-ParentPid", str(os.getpid()), "-StopFile", str(stop)], cwd=REPO)
        try:
            code = shell(match_command(name, False))
        finally:
            if sampler:
                stop.write_text("", encoding="utf-8")
                sampler.wait(30)
        if code:
            raise Failed(f"{name}: the wrapper stopped with exit {code}")
    result = finished(name)
    problems = faults_of(result, MATCHES[name]["Games"]) if result else ["no result"]
    if problems:
        raise Failed(f"{name}: {'; '.join(problems)}")
    print(f"{name}: no fault and no time loss in {MATCHES[name]['Games']} games")


def read_match(name: str) -> None:
    read("smp_read.py", "sides", run_dir(name))
    for sampler in sorted(RESULTS.glob(f"d2-{name}-sampler-*")):
        read("smp_read.py", "placement", run_dir(name), sampler)
    if name == "control":
        read("smp_read.py", "control", run_dir(name), IMPORTED / "selfrel-stockfish-threads")
    if name in ("threads", "odds") and finished("threads") and finished("odds"):
        args = ["--engine", "Basilisk", run_dir("threads"), run_dir("odds")]
        for label, key in REFERENCES.items():
            args += ["--engine", label, IMPORTED / f"selfrel-{key}-threads", IMPORTED / f"selfscale-{key}-odds"]
        read("smp_read.py", "scaling", *args)


# --------------------------------------------------------------------------

def check_inputs(names) -> None:
    if set(names) & {"ttd", *MATCHES} - {"control"}:
        manifest_fields(HEAD)
    if set(names) & {"tree", "replay"}:
        manifest_fields(DIAG)
    if set(names) & {"ttd", "control"}:
        check_binary(SF18["path"], SF18["sha"])
    if "replay" in names:
        actual = hashlib.sha256(GAMES["path"].read_bytes()).hexdigest().upper() if GAMES["path"].is_file() else "missing"
        if actual != GAMES["sha"]:
            raise Refused(f"PROVENANCE MISMATCH - {GAMES['path']} is {actual}.")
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
        print(refusal, file=sys.stderr)
        return 2
    except Failed as failure:
        print(f"STOPPED - {failure}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
