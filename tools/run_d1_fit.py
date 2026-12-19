#!/usr/bin/env python3
"""Frozen launcher for the clock's fit: its smokes, its tune, its gate, and the queue that joins them.

One Tune build plays every side. The surface is tools/spsa_configs/d1_surface.txt:
seven coordinates, with the options it SETs on both arms of the tune. The gate
plays the second clock with theta (arm A) against the defaults, the head's clock
(arm B), and asks "not worse": SPRT [-10, 0] nElo, cap 6,000 pairs.

  --run ends        every end of every range, then two corners, against the seeds:
                    16 matches, 620 games. Passes with no fault and no time loss.
  --run tune-smoke  60 iterations on a temporary surface for a ceiling of 60
  --run wire        two live proofs that TmOptMult 50 reaches the engine through
                    the gate's path and the tune's; needs tune-smoke's games
  --run tune        the registered tune; needs the three smokes passed on this
                    binary and surface
  --run gate        needs guard 1: a tune stopped with a whole theta
  --run gate-seeds  the same gate with the seeds in theta's place; needs guard 2's H0
  --run queue       tune, gate, then gate-seeds if it is owed; each guard in turn.
                    Writes one line, tools/results/d1-fit/queue-verdict.txt
  --run beside      the reads beside an adoption: the adopted clock against the
                    head's, 2,000 games at 10+0.1, then 1,000 at 40 moves in
                    one second for time losses; needs an adoption

With --dry-run nothing is played: each wrapper resolves its run, the seeds stand
in for a theta that does not exist yet, and an unmet condition is printed.

The smokes' directories carry the hash of the binary and the surface, so a pass
never outlives either. A finished run is never extended or replaced; an
interrupted one resumes by the same command. The guards read the runs' durable
files, never an exit code alone. A file named STOP in tools/results/d1-tune stops
the tune at its next checkpoint, and the queue gates that checkpoint's theta.

Exit status: 0 done; 1 a run failed or a guard halted; 2 refused, nothing played.

Usage:
  python tools/run_d1_fit.py --run <step> [--dry-run]
  python tools/run_d1_fit.py --check-run-file <run.toml>
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import time
import tomllib
from typing import NamedTuple

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "diag")]
import generate_spsa_surface as surface_tool  # noqa: E402
from colosseum_recount import recount  # noqa: E402
from run_b66_games import Refused, powershell  # noqa: E402
from run_b111_reads import ps  # noqa: E402
from run_c1012_gates import manifest_fields  # noqa: E402

REPO = TOOLS.parent
RESULTS = TOOLS / "results"
RUN_FILES = TOOLS / "colosseum"
BUILD = {"path": TOOLS / "test_engines" / "basilisk-d1-fit-pext-tune-pgo.exe",
         "sha": "9BBA3C8B00B4B07801DAE51BFA9E6D522662EAFAC6A4A3EE8A048719CA8551AB",
         "bench": 3175461, "revision": "fc81bba0c22554bfe1d83a29924ff0d6e546b337"}

CEILING, FIRST_CHECKPOINT, CHECKPOINT_EVERY = 6_000, 2_000, 1_000
BOUNDS = {"model": "normalized", "elo0": -10.0, "elo1": 0.0, "alpha": 0.05, "beta": 0.05}
MAX_PAIRS = 6_000
LTC_GAMES, CYCLIC_GAMES = 2_000, 1_000
SMOKE_ITERATIONS, WIRE_ITERATIONS, WIRE_PAIRS = 60, 20, 30
WIRE_LEVEL, WIRE_LIMIT = 50, 0.75
TIME_LOSS_CEILING = 0.5  # percent of the games, arm B's: colosseum.ps1's own
SEEDS = {"tune": 40110, "gate": 40111, "gate-seeds": 40112, "tune-smoke": 40113, "wire-gate": 40114, "wire-tune": 40115,
         "ends": 40120, "ltc": 40141, "cyclic": 40143}
# The corner that spends most; the other one is the opposite end of each range.
SPENDS_MOST = {"TmOptMult": 200, "TmFallAverage": 1500, "TmFallMost": 3000, "TmSettleTo": 2900, "TmChanges": 500,
               "TmBehind": 0, "TmDeepen": 100}
NATURAL = {"Checkmate", "Stalemate", "Threefold", "FiftyMove", "InsufficientMaterial"}
PROCEED = ("STOP_QUIET", "STOP_CEILING", "STOP_MAINTAINER")
SMOKES = ("ends", "tune-smoke", "wire")


class Halt(Exception):
    """A run failed, or a guard found no ground to go on."""


class Surface(NamedTuple):
    fitted: list[tuple[str, int, int, int]]  # name, seed, lowest, highest
    held: list[tuple[str, int]]
    digest: str  # of the generated pair's text

    @property
    def seeds(self) -> dict[str, int]:
        return {name: seed for name, seed, _, _ in self.fitted}

    def options(self, vector: dict[str, int]) -> list[str]:
        """The second clock with `vector`: the SET lines, then every coordinate."""
        if set(vector) != set(self.seeds):
            raise Halt(f"a vector of {sorted(vector)} is not the surface's {sorted(self.seeds)}")
        return [f"{n}={v}" for n, v in self.held] + [f"{n}={vector[n]}" for n in self.seeds]

    def run_file_options(self) -> list[str]:
        return ["Hash=64", "Threads=1", *(f"{n}={v}" for n, v in self.held)]


def load_surface() -> Surface:
    """The registered surface, refused when its committed pair is not a fresh render of it."""
    header = surface_tool.HEADER.read_text(encoding="utf-8")
    text = surface_tool.D1_SURFACE.read_text(encoding="utf-8")
    try:
        fitted, held = surface_tool.d1_parameters(header, text)
        outputs, _, _ = surface_tool.render_d1(header, text, CEILING, surface_tool.COLOSSEUM)
    except ValueError as error:
        raise Refused(f"SURFACE - {error}") from error
    for path, wanted in outputs.items():
        if not path.is_file() or path.read_text(encoding="utf-8") != wanted:
            raise Refused(f"STALE SURFACE - {path} is not a fresh render; regenerate it.")
    return Surface(fitted, held, hashlib.sha256("".join(outputs.values()).encode()).hexdigest().upper())


def check_run_file(path: pathlib.Path, surface: Surface) -> None:
    """Both arms of a tune play the run file's options: they must be the surface's."""
    options = tomllib.loads(path.read_text(encoding="utf-8")).get("options", {}).get("option", [])
    if sorted(options) != sorted(surface.run_file_options()):
        raise Refused(f"RUN FILE MISMATCH - {path} sets {options}, not {surface.run_file_options()}.")


def read_json(path: pathlib.Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Halt(f"unfinished: no {path.name} in {path.parent}") from None
    except (OSError, ValueError) as error:
        raise Halt(f"unreadable: {path}: {error}") from error


def finished(run_dir: pathlib.Path) -> bool:
    """A stopped run also leaves a result, whose status is cancelled; the runner resumes that one."""
    return (run_dir / "result.json").is_file() and read_json(run_dir / "result.json")["status"] != "cancelled"


def engine_options(side: dict) -> list[str]:
    return sorted(f"{name}={option['value']}" for name, option in side["options"].items())


# --------------------------------------------------------------------------
# guard 1: the tune to the gate

def last_read(run_dir: pathlib.Path) -> dict | None:
    path = run_dir / "spsa-read.jsonl"
    if not path.is_file():
        return None
    try:
        records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except ValueError as error:
        raise Halt(f"unreadable: {path}: {error}") from error
    return records[-1] if records else None


def tune_verdict(run_dir: pathlib.Path) -> str | None:
    """The last recorded read's verdict. The maintainer's stop leaves the reader's
    CONTINUE in the record and that checkpoint's theta beside it, and nothing else
    writes a theta there: the tune wrapper refuses to go on by the same sign."""
    read = last_read(run_dir)
    if read is None:
        return None
    if read["verdict"] == "CONTINUE" and (run_dir / f"theta-{read['at']}.txt").is_file():
        return "STOP_MAINTAINER"
    return read["verdict"]


def parse_theta(path: pathlib.Path, surface: Surface) -> dict[str, int]:
    """The seven names, each once, each a whole number inside its range."""
    if not path.is_file():
        raise Halt(f"no theta: {path.name} is missing")
    theta: dict[str, int] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"setoption name (\S+) value (-?\d+)", line.strip())
        if not match:
            raise Halt(f"{path.name}: not a whole number for a named option: {line.strip()!r}")
        if match.group(1) in theta:
            raise Halt(f"{path.name}: {match.group(1)} twice")
        theta[match.group(1)] = int(match.group(2))
    ranges = {name: (low, high) for name, _, low, high in surface.fitted}
    if set(theta) != set(ranges):
        raise Halt(f"{path.name} holds {sorted(theta)}, not the surface's {sorted(ranges)}")
    for name, value in theta.items():
        low, high = ranges[name]
        if not low <= value <= high:
            raise Halt(f"{path.name}: {name} {value} is outside [{low}, {high}]")
    return theta


def guard_tune(run_dir: pathlib.Path, surface: Surface) -> tuple[dict[str, int], pathlib.Path, str]:
    """Guard 1. The stopped tune's theta, its file and the verdict it stopped by."""
    read = last_read(run_dir)
    if read is None:
        raise Halt("the tune has no recorded read")
    verdict, at = tune_verdict(run_dir), read["at"]
    if verdict not in PROCEED:
        raise Halt(f"the tune's last read, at {at}, is {verdict}"
                   + (": paused or interrupted, with no theta" if verdict == "CONTINUE" else ""))
    if read["ceiling"] != CEILING or at not in range(FIRST_CHECKPOINT, CEILING + 1, CHECKPOINT_EVERY):
        raise Halt(f"a read at {at} of {read['ceiling']} is no checkpoint of the registered tune")
    if read["completed"] != at:
        raise Halt(f"the tune played {read['completed']} iterations and was read at {at}")
    code = read_json(run_dir / "launcher-exit.json")["exit"]
    if code != 0:
        raise Halt(f"the tune wrapper exited {code}")
    path = run_dir / f"theta-{at}.txt"
    theta = parse_theta(path, surface)
    if theta != {c["name"]: c["theta"] for c in read["coordinates"]}:
        raise Halt(f"{path.name} is not the recorded read's centres")
    return theta, path, f"{verdict} at {at}"


# --------------------------------------------------------------------------
# guards 2 and 3: a gate's outcome

def check_arms(run_dir: pathlib.Path, options_a: list[str], options_b: list[str], hash_mb: int = 64, threads: int = 1) -> None:
    resolved = read_json(run_dir / "resolved-config.json")
    common = [f"Hash={hash_mb}", f"Threads={threads}"]
    for side, wanted in (("engine_a", options_a), ("engine_b", options_b)):
        played = engine_options(resolved[side])
        if played != sorted(common + wanted):
            raise Halt(f"{run_dir.name}: {side} played {played}, not {sorted(common + wanted)}")


def check_faults(name: str, faults: dict, games: int) -> None:
    """A crash, an illegal move, an infrastructure fault, or any time loss by arm A."""
    other = faults["engine_a"] - faults["time_losses_a"] + faults["engine_b"] - faults["time_losses_b"]
    if faults["time_losses_a"]:
        raise Halt(f"{name}: arm A lost {faults['time_losses_a']} game(s) on time")
    if other:
        raise Halt(f"{name}: {other} engine fault(s) other than time")
    if faults["infrastructure"]:
        raise Halt(f"{name}: {faults['infrastructure']} infrastructure fault(s)")
    if 100.0 * faults["time_losses_b"] > TIME_LOSS_CEILING * games:
        raise Halt(f"{name}: arm B lost {faults['time_losses_b']} of {games} games on time, over {TIME_LOSS_CEILING}%")


def check_recount(run_dir: pathlib.Path) -> dict:
    try:
        counted = recount(run_dir)
    except (OSError, ValueError, KeyError) as error:
        raise Halt(f"{run_dir.name}: the PGN cannot be recounted: {error}") from error
    if not counted["comparable"] or not counted["agrees"]:
        raise Halt(f"{run_dir.name}: the PGN recount {counted['pentanomial']} is not the runner's "
                   f"{counted['recorded_pentanomial']}")
    return counted


def gate_outcome(run_dir: pathlib.Path, options_a: list[str], max_pairs: int = MAX_PAIRS) -> tuple[str, str]:
    """(H1, CAP or H0, the estimate) of a finished gate, from its durable files."""
    result = read_json(run_dir / "result.json")
    status, schedule, design = result["status"], result["schedule"], result["design"]
    if status not in ("h1", "h0", "inconclusive") or schedule["cancelled"] or schedule["invalid_pair"] is not None:
        raise Halt(f"{run_dir.name}: unfinished or invalid, status {status}")
    if design["parameters"] != BOUNDS or design["max_pairs"] != max_pairs:
        raise Halt(f"{run_dir.name}: played {design['parameters']} to {design['max_pairs']} pairs, "
                   f"not {BOUNDS} to {max_pairs}")
    pairs = len(schedule["official_pairs"])
    check_faults(run_dir.name, schedule["faults"], 2 * pairs)
    check_arms(run_dir, options_a, [])
    decision = schedule["statistics"]["decision"]
    if decision != {"h1": "accept-h1", "h0": "accept-h0", "inconclusive": "continue"}[status]:
        raise Halt(f"{run_dir.name}: status {status} and decision {decision} disagree")
    if status == "inconclusive" and pairs != max_pairs:
        raise Halt(f"{run_dir.name}: no decision after {pairs} of {max_pairs} pairs: unfinished")
    counted = check_recount(run_dir)
    estimate = f"{counted.get('elo', float('nan')):+.1f} Elo over {2 * pairs} games"
    return {"h1": "H1", "h0": "H0", "inconclusive": "CAP"}[status], estimate


def after_gate(outcome: str) -> str | None:
    """Guard 2: the verdict that ends the queue, or None when the seeds' gate is owed."""
    return {"H1": "ADOPT theta", "CAP": "ADOPT theta", "H0": None}[outcome]


def after_gate_seeds(outcome: str) -> str:
    """Guard 3."""
    return {"H1": "ADOPT seeds", "CAP": "ADOPT seeds", "H0": "RETURN TO RESEARCH"}[outcome]


def match_clean(run_dir: pathlib.Path, games: int, options_a: list[str], options_b: list[str]) -> None:
    """A smoke's match: complete, every game ended by the rules, no fault by either side."""
    result = read_json(run_dir / "result.json")
    if result["status"] != "completed" or result["games_completed"] != games:
        raise Halt(f"{run_dir.name}: status {result['status']}, {result['games_completed']} of {games} games")
    if any(result["faults"].values()):
        raise Halt(f"{run_dir.name}: faults {({k: v for k, v in result['faults'].items() if v})}")
    ends = {game["termination"] for game in result["games"]}
    if ends - NATURAL:
        raise Halt(f"{run_dir.name}: games ended by {sorted(ends - NATURAL)}")
    check_arms(run_dir, options_a, options_b)
    check_recount(run_dir)


# --------------------------------------------------------------------------
# the runs

def own_move_ms(pgn: pathlib.Path, engine: str) -> float:
    """Mean milliseconds a move on own moves 1 to 20, over the engines whose name holds `engine`."""
    from clock_census import read  # python-chess, which the other steps do without
    with pgn.open(encoding="utf-8", errors="replace") as handle:
        report = read(handle, engine, {})
    cells = [rows[f"own move: {band}"] for rows in report["engines"].values() for band in ("1-10", "11-20")
             if f"own move: {band}" in rows]
    return sum(c["moves"] * c["ms_per_move"] for c in cells) / sum(c["moves"] for c in cells)


def wrapper(script: str, params: dict, switches: list[str]) -> int:
    parts = [f"& {ps(TOOLS / script)}"] + [f"-{key} {ps(value)}" for key, value in params.items()]
    parts += [f"-{switch}" for switch in switches]
    return subprocess.run(powershell() + [" ".join(parts) + "; exit $LASTEXITCODE"], cwd=REPO).returncode


def wait_idle(minutes: int = 30) -> None:
    """Between two runs of one command the host settles first; the wrapper checks again."""
    check = f". {ps(REPO / 'harness_common.ps1')}; try {{ Assert-HarnessHostIdle -Quiet | Out-Null }} catch {{ exit 1 }}"
    for _ in range(minutes):
        if subprocess.run(powershell() + [check], cwd=REPO).returncode == 0:
            return
        time.sleep(60)
    raise Halt(f"the host was not idle for {minutes} minutes")


class Launcher:
    def __init__(self, surface: Surface, dry_run: bool, results: pathlib.Path = RESULTS) -> None:
        self.surface, self.dry_run, self.results = surface, dry_run, results
        self.played = False
        self.home = results / "d1-fit"
        self.tune_dir = results / "d1-tune"
        self.gate_dir = results / "d1-gate"
        self.gate_seeds_dir = results / "d1-gate-seeds"
        # A smoke's evidence belongs to one binary and one surface.
        self.key = hashlib.sha256(f"{BUILD['sha']} {surface.digest}".encode()).hexdigest()[:8]
        self.smoke_dir = self.home / f"smoke-{self.key}"

    # ---- the wrappers

    def colosseum(self, run_dir: pathlib.Path, options_a: list[str], options_b: list[str], seed: int, name_b: str,
                  *switches: str, **params) -> None:
        """One match or SPRT, unless its directory holds a finished one."""
        if not self.dry_run and finished(run_dir):
            print(f"{run_dir.name}: finished; not replayed.")
            return
        call = {"Mode": "match", "Dir": str(run_dir), "Seed": seed, "EngineA": str(BUILD["path"]), "NameA": "d1-second",
                "OptionsA": options_a, "EngineB": str(BUILD["path"]), "NameB": name_b, "OptionsB": options_b,
                "BaseMs": 3000, "IncrementMs": 30, "MarginMs": 20, "Hash": 64, "Threads": 1,
                "ExpectRevision": BUILD["revision"], "ExpectBench": [BUILD["bench"]] * 2,
                "ExpectSha256": [BUILD["sha"]] * 2, **params}
        code = self.run("colosseum.ps1", call, list(switches), run_dir)
        if self.dry_run:
            self.check_dry_run(call["Mode"], run_dir, options_a, options_b, call["Threads"])
        elif code:
            print(f"{run_dir.name}: the wrapper exited {code}; the run is judged by its files.", file=sys.stderr)

    def check_dry_run(self, mode: str, run_dir: pathlib.Path, options_a: list[str], options_b: list[str], threads: int) -> None:
        """The resolved arms must carry exactly these options."""
        latest = max(RESULTS.glob(f"colosseum_{mode}_{run_dir.name}_2*.dry-run.json"), key=lambda p: p.stat().st_mtime)
        resolved = json.loads(latest.read_text(encoding="utf-8-sig"))["resolved_configuration"]
        for side, wanted in (("engine_a", options_a), ("engine_b", options_b)):
            played, full = engine_options(resolved[side]), sorted(["Hash=64", f"Threads={threads}", *wanted])
            if played != full:
                raise Halt(f"{latest.name}: {side} would play {played}, not {full}")
        print(f"Both arms resolve to their options: A {options_a}; B {options_b}")

    def run(self, script: str, params: dict, switches: list[str], run_dir: pathlib.Path) -> int:
        print(f"\n=== {run_dir.name}{' (dry run)' if self.dry_run else ''}", flush=True)
        if self.dry_run:
            switches = [*switches, "DryRun", "AllowBusyHost"]
        elif self.played:
            wait_idle()
        self.played = True
        code = wrapper(script, params, switches)
        if self.dry_run and code:
            raise Halt(f"{run_dir.name}: the wrapper refused the dry run (exit {code})")
        if not self.dry_run and run_dir.is_dir():
            (run_dir / "launcher-exit.json").write_text(json.dumps({"exit": code, "utc": utc()}) + "\n", encoding="utf-8")
        return code

    def spsa(self, run_dir: pathlib.Path, pair: pathlib.Path, seed: int, *switches: str, **params) -> int:
        return self.run("spsa_colosseum.ps1", {
            "Engine": str(BUILD["path"]), "ExpectBench": BUILD["bench"], "ExpectRevision": BUILD["revision"],
            "Tune": str(pair / surface_tool.D1_TUNE_NAME), "RunFile": str(pair / surface_tool.D1_RUN_NAME),
            "Seed": seed, "Dir": str(run_dir), **params}, list(switches), run_dir)

    def unmet(self, reason: str) -> None:
        """A condition of this step. A dry run prints it and goes on."""
        if not self.dry_run:
            raise Refused(f"REFUSED - {reason}")
        print(f"NOT MET - {reason}; the dry run goes on.")

    # ---- the smokes

    def passed(self, name: str) -> bool:
        path = self.smoke_dir / f"{name}.pass.json"
        if not path.is_file():
            return False
        record = read_json(path)
        return record["binary_sha256"] == BUILD["sha"] and record["surface_sha256"] == self.surface.digest

    def record_pass(self, name: str, detail: str) -> None:
        if self.dry_run:
            return
        self.smoke_dir.mkdir(parents=True, exist_ok=True)
        (self.smoke_dir / f"{name}.pass.json").write_text(json.dumps({
            "run": name, "binary_sha256": BUILD["sha"], "surface_sha256": self.surface.digest,
            "passed_utc": utc(), "detail": detail}, indent=1) + "\n", encoding="utf-8")
        print(f"PASS - {name}: {detail}")

    def end_matches(self) -> list[tuple[str, dict[str, int], int]]:
        """(label, vector, games): each coordinate at each end, then the two corners."""
        seeds = self.surface.seeds
        matches = [(f"{name}-{end}", {**seeds, name: value}, 30)
                   for name, _, low, high in self.surface.fitted for end, value in (("low", low), ("high", high))]
        least = {name: low if SPENDS_MOST[name] == high else high for name, _, low, high in self.surface.fitted}
        return [*matches, ("corner-most", dict(SPENDS_MOST), 100), ("corner-least", least, 100)]

    def ends(self) -> None:
        options_b = self.surface.options(self.surface.seeds)
        matches = self.end_matches()
        for index, (label, vector, games) in enumerate(matches):
            run_dir = self.smoke_dir / f"d1-end-{label}"
            options_a = self.surface.options(vector)
            self.colosseum(run_dir, options_a, options_b, SEEDS["ends"] + index, "d1-seeds", Games=games)
            if not self.dry_run:
                match_clean(run_dir, games, options_a, options_b)
        self.record_pass("ends", f"{len(matches)} matches, {sum(m[2] for m in matches)} games, no fault")

    def smoke_pair(self, name: str, text: str, iterations: int) -> pathlib.Path:
        """A temporary surface's tune and run files, for a short ceiling."""
        pair = self.smoke_dir / f"{name}-surface"
        outputs, _, _ = surface_tool.render_d1(surface_tool.HEADER.read_text(encoding="utf-8"), text, iterations, pair)
        pair.mkdir(parents=True, exist_ok=True)
        for path, content in outputs.items():
            path.write_text(content, encoding="utf-8", newline="")
        return pair

    def smoke_tune(self, name: str, text: str, iterations: int) -> pathlib.Path:
        """A short tune, read at its last iteration: no fault, and the engines played the run file."""
        pair, run_dir = self.smoke_pair(name, text, iterations), self.smoke_dir / f"d1-{name}"
        if last_read(run_dir) is None or self.dry_run:
            self.spsa(run_dir, pair, SEEDS[name], "AllowShortRun", Ceiling=iterations, FirstCheckpoint=iterations,
                      CheckpointEvery=iterations, Window=iterations)
        if self.dry_run:
            return run_dir
        read = last_read(run_dir)
        if read is None or read["at"] != iterations:
            raise Halt(f"{run_dir.name}: no read at iteration {iterations}")
        if read["verdict"] == "FAULT" or any(read["faults"].values()):
            raise Halt(f"{run_dir.name}: faults {read['faults']}")
        wanted = tomllib.loads((pair / surface_tool.D1_RUN_NAME).read_text(encoding="utf-8"))["options"]["option"]
        played = engine_options(read_json(run_dir / "resolved-config.json")["engine"])
        if played != sorted(wanted):
            raise Halt(f"{run_dir.name}: both arms played {played}, not {sorted(wanted)}")
        return run_dir

    def tune_smoke(self) -> None:
        run_dir = self.smoke_tune("tune-smoke", surface_tool.D1_SURFACE.read_text(encoding="utf-8"), SMOKE_ITERATIONS)
        if self.dry_run:
            return
        read = last_read(run_dir)
        clamped = [c["name"] for c in read["coordinates"] if c["arm_clamped_share"] > 0]
        if clamped:
            raise Halt(f"{run_dir.name}: an arm was clamped at a bound on {', '.join(clamped)}")
        self.record_pass("tune-smoke", f"{read['verdict']} at {read['at']}, no fault, no clamped arm")

    def wire(self) -> None:
        if not self.passed("tune-smoke"):
            self.unmet("wire compares with tune-smoke's games, and tune-smoke has not passed on this binary and surface")
        seeds = self.surface.seeds
        options_a, options_b = self.surface.options({**seeds, "TmOptMult": WIRE_LEVEL}), self.surface.options(seeds)
        gate_dir = self.smoke_dir / "d1-wire-gate"
        self.colosseum(gate_dir, options_a, options_b, SEEDS["wire-gate"], "d1-seeds", Mode="sprt", Bracket="notworse",
                       MaxPairs=WIRE_PAIRS)
        text, count = re.subn(r"(?m)^TmOptMult\s.*$", f"SET TmOptMult {WIRE_LEVEL}",
                              surface_tool.D1_SURFACE.read_text(encoding="utf-8"))
        if count != 1:
            raise Refused(f"SURFACE - TmOptMult is on {count} lines of its own")
        tune_dir = self.smoke_tune("wire-tune", text, WIRE_ITERATIONS)
        if self.dry_run:
            return
        result = read_json(gate_dir / "result.json")
        if result["status"] not in ("h1", "h0", "inconclusive"):
            raise Halt(f"{gate_dir.name}: status {result['status']}")
        check_faults(gate_dir.name, result["schedule"]["faults"], 2 * len(result["schedule"]["official_pairs"]))
        check_arms(gate_dir, options_a, options_b)
        ratios = {}
        pgn = gate_dir / "games.pgn"
        ratios["the gate's path"] = own_move_ms(pgn, "(A)") / own_move_ms(pgn, "(B)")
        ratios["the tune's path"] = (own_move_ms(tune_dir / "games.pgn", "[SPSA")
                                     / own_move_ms(self.smoke_dir / "d1-tune-smoke" / "games.pgn", "[SPSA"))
        check_wire(ratios)
        self.record_pass("wire", "; ".join(f"{path} {ratio:.3f}" for path, ratio in ratios.items()) + f", under {WIRE_LIMIT}")

    # ---- the registered runs

    def tune(self) -> None:
        for name in SMOKES:
            if not self.passed(name):
                self.unmet(f"{name} has not passed on this binary and surface")
        check_run_file(surface_tool.COLOSSEUM / surface_tool.D1_RUN_NAME, self.surface)
        if not self.dry_run and tune_verdict(self.tune_dir) in (*PROCEED, "STOP_RAIL"):
            raise Refused(f"STALE RESULT - {self.tune_dir} holds a stopped tune; it is never extended.")
        code = self.spsa(self.tune_dir, surface_tool.COLOSSEUM, SEEDS["tune"])
        if code:
            raise Halt(f"the tune wrapper exited {code}; the tune's last read is {tune_verdict(self.tune_dir)}")

    def theta(self) -> tuple[dict[str, int], str]:
        """Guard 1's theta and its line for the gate's manifest."""
        try:
            theta, path, how = guard_tune(self.tune_dir, self.surface)
        except Halt as halt:
            self.unmet(f"guard 1: {halt}")
            print("The seeds stand in for theta in this dry run.")
            return self.surface.seeds, "theta_sha256:     none; a dry run with the seeds in theta's place"
        digest = hashlib.sha256(path.read_bytes()).hexdigest().upper()
        return theta, f"theta_sha256:     {digest} ({path}; {how})"

    def play_gate(self, run_dir: pathlib.Path, seed: int, vector: dict[str, int], note: str) -> None:
        self.colosseum(run_dir, self.surface.options(vector), [], seed, "d1-head", Mode="sprt", Bracket="notworse",
                       MaxPairs=MAX_PAIRS, ManifestNote=[note])

    def gate(self) -> None:
        theta, note = self.theta()
        self.play_gate(self.gate_dir, SEEDS["gate"], theta, note)

    def gate_seeds(self) -> None:
        try:
            theta, _ = self.theta()
            outcome, _ = gate_outcome(self.gate_dir, self.surface.options(theta))
            if after_gate(outcome) is not None:
                self.unmet(f"the gate read {outcome}, so the seeds' gate is not owed")
        except Halt as halt:
            self.unmet(f"guard 2: {halt}")
        digest = hashlib.sha256(surface_tool.D1_SURFACE.read_text(encoding="utf-8").encode()).hexdigest().upper()
        self.play_gate(self.gate_seeds_dir, SEEDS["gate-seeds"], self.surface.seeds,
                       f"theta_sha256:     none; the seeds of {surface_tool.D1_SURFACE.name} (text {digest})")

    def queue(self) -> str:
        """The verdict line. Each step that is finished is read, not replayed."""
        if self.dry_run:
            for step in (self.tune, self.gate, self.gate_seeds):
                step()
            return "dry run: nothing played"
        self.step = "tune"
        if tune_verdict(self.tune_dir) not in (*PROCEED, "STOP_RAIL"):
            self.tune()
        theta, _, how = guard_tune(self.tune_dir, self.surface)
        self.step = "gate"
        self.gate()
        outcome, estimate = gate_outcome(self.gate_dir, self.surface.options(theta))
        verdict = after_gate(outcome)
        if verdict:
            return f"{verdict}: the tune {how}; the gate {outcome}, {estimate}"
        self.step = "gate-seeds"
        self.gate_seeds()
        outcome, seeds_estimate = gate_outcome(self.gate_seeds_dir, self.surface.options(self.surface.seeds))
        return (f"{after_gate_seeds(outcome)}: the tune {how}; theta's gate H0, {estimate}; "
                f"the seeds' gate {outcome}, {seeds_estimate}")

    # ---- beside an adoption

    def adopted(self) -> dict[str, int]:
        theta, _, _ = guard_tune(self.tune_dir, self.surface)
        outcome, _ = gate_outcome(self.gate_dir, self.surface.options(theta))
        if after_gate(outcome):
            return theta
        outcome, _ = gate_outcome(self.gate_seeds_dir, self.surface.options(self.surface.seeds))
        if outcome == "H0":
            raise Halt("both gates read H0")
        return self.surface.seeds

    def beside(self) -> None:
        """The adopted clock against the head's at the control it was not tuned at,
        then under movestogo at the shortest period, where only time losses are read."""
        try:
            vector = self.adopted()
        except Halt as halt:
            self.unmet(f"no adoption is recorded: {halt}")
            vector = self.surface.seeds
        options = self.surface.options(vector)
        counted = self.beside_match("d1-ltc", options, SEEDS["ltc"], LTC_GAMES, BaseMs=10000, IncrementMs=100,
                                    RunFile=str(RUN_FILES / "match-fixed-ltc.toml"))
        if counted:
            print(f"d1-ltc: {ltc_verdict(counted)}")
        counted = self.beside_match("d1-40x1", options, SEEDS["cyclic"], CYCLIC_GAMES, BaseMs=1000, IncrementMs=0,
                                    MovesPerPeriod=40)
        if counted:
            print(f"d1-40x1: SAFE: no time loss by the adopted clock in {CYCLIC_GAMES} games at 40 moves in 1 s "
                  f"({counted['elo']:+.1f} +/- {counted['elo_error']:.1f} Elo, deciding nothing)")

    def beside_match(self, name: str, options: list[str], seed: int, games: int, **params) -> dict | None:
        """One of them, complete and with no fault by arm A: its recount, or None in a dry run."""
        run_dir = self.results / name
        self.colosseum(run_dir, options, [], seed, "d1-head", Games=games, **params)
        if self.dry_run:
            return None
        result = read_json(run_dir / "result.json")
        if result["status"] != "completed" or result["games_completed"] != games:
            raise Halt(f"{name}: status {result['status']}, {result['games_completed']} of {games} games")
        check_faults(name, result["faults"], games)
        check_arms(run_dir, options, [])
        return check_recount(run_dir)


def ltc_verdict(counted: dict) -> str:
    """The run can only hold the adoption, never make one."""
    elo, error = counted["elo"], counted["elo_error"]
    held = elo + error < 0
    return f"{'HELD for research' if held else 'the adoption stands'}: {elo:+.1f} +/- {error:.1f} Elo at 10+0.1"


def check_wire(ratios: dict[str, float]) -> None:
    for path, ratio in ratios.items():
        print(f"{path}: {ratio:.3f} of the time on own moves 1 to 20 at TmOptMult {WIRE_LEVEL}")
    if dead := [f"{path} {ratio:.3f}" for path, ratio in ratios.items() if not ratio < WIRE_LIMIT]:
        raise Halt(f"wire: not under {WIRE_LIMIT}: {'; '.join(dead)}: the option does not reach the engine there")


def utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")


def run_queue(launcher: Launcher) -> int:
    """The queue, with its one line written however it ends."""
    launcher.step = "start"
    path = launcher.home / "queue-verdict.txt"
    if not launcher.dry_run:
        path.unlink(missing_ok=True)
    code = 1
    try:
        line = f"{launcher.queue()}"
        code = 0
    except Refused as refusal:
        line, code = f"HALT: {refusal}", 2
    except Halt as halt:
        line = f"HALT: {halt}"
    except KeyboardInterrupt:
        line = "HALT: interrupted; the same command resumes it"
    except Exception as error:  # an unattended queue says why it died
        line = f"HALT: {type(error).__name__}: {error}"
    line = f"{utc()} ended at {launcher.step}: " + " ".join(line.split())
    if not launcher.dry_run:
        launcher.home.mkdir(parents=True, exist_ok=True)
        path.write_text(line + "\n", encoding="utf-8")
    print(line)
    return code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--run", choices=["ends", "tune-smoke", "wire", "tune", "gate", "gate-seeds", "queue", "beside"])
    what.add_argument("--check-run-file", type=pathlib.Path, metavar="RUN_TOML",
                      help="refuse a run file whose options are not the surface's, and stop")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        surface = load_surface()
        if args.check_run_file:
            check_run_file(args.check_run_file, surface)
            print(f"RUN FILE OK - {args.check_run_file}")
            return 0
        manifest_fields(BUILD)
        launcher = Launcher(surface, args.dry_run)
        if args.run == "queue":
            return run_queue(launcher)
        gate_dir = {"gate": launcher.gate_dir, "gate-seeds": launcher.gate_seeds_dir}.get(args.run)
        if gate_dir and not args.dry_run and finished(gate_dir):
            raise Refused(f"STALE RESULT - {gate_dir} holds a finished run; it is not extended or replaced.")
        getattr(launcher, args.run.replace("-", "_"))()
        if gate_dir and not args.dry_run:
            vector = launcher.theta()[0] if args.run == "gate" else surface.seeds
            outcome, estimate = gate_outcome(gate_dir, surface.options(vector))
            print(f"{args.run}: {outcome}, {estimate}")
    except Refused as refusal:
        print(refusal, file=sys.stderr)
        return 2
    except Halt as halt:
        print(f"HALT - {halt}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nSTOPPED - the games played are kept; the same command resumes the run.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
