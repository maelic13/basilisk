#!/usr/bin/env python3
"""Read a Colosseum SPSA run by its gradient test, at a checkpoint or live.

    python tools/spsa_read.py <run-dir> [--at K] [--record] [--json]

A tune is one run read at checkpoints (PLAN rule 7c). At a checkpoint K the
last --window iterations are read. Every figure is the pinned runner's own,
from `colosseum-cli spsa read <run-dir> --from K-W --to K --json` (schema
colosseum-spsa-read-v1, defined in the runner's docs/architecture/
spsa-read-definitions.md): each coordinate's z on the signs the runner drew,
its Elo across one perturbation, the excess sum(z^2) - n, a coordinate's
standard error, the cross-fitted gain reads with their null SDs, each
coordinate's centre, rounded value, perturbation, distance to its nearer
bound, outward z and clamp share, the fault counters, and the replay's
integrity against the run's own record of its centres. This reader applies
the project's lines to those figures and adds nothing to them:

  live    some |z| passes the familywise 5% line for n coordinates, or
          sum(z^2) - n is at least 2 * sqrt(2n). Otherwise quiet.
  floor   what quiet rules out: no coordinate is worth more than the line times
          a coordinate's standard error across one perturbation, and the
          forecast's upper reading for the next segment is under 2 SD.
  rails   a centre within one current perturbation of a bound, its z
          pointing outward past the familywise line: the window would stay
          live for a coordinate that cannot move. An outward z of
          RAIL_CANDIDATE_Z or more under the line is a candidate, reported
          and deciding nothing.
  gain    the runner's read of what the tune has gained since iteration 0:
          gradient times move, cross-fitted within segments of 500
          iterations, with a sign-randomised null SD.
  forecast  the next segment's gain at most, from the window's sum(z^2) - n
          held constant through the gain schedule, with its SD at no
          gradient. Frozen in the record and scored, once the segment has
          been played, against the runner's gain read over that segment
          (`spsa read --from s --to t`, its window gain), within twice the
          two reads' combined SD.

The null SDs come from the runner's own `spsa-read-null` stream (seed 1, 40
re-draws). Reads recorded before the runner computed them drew the same
re-draws with Python's random.Random(1), so a null SD read again now differs
from its record within sampling error, a relative SE of about
1 / sqrt(2 * (40 - 1)), 11%; every other figure agrees with those records to
their rounding. An overlapped tune (settings.overlap) needs nothing here: the
runner reads its own journal, overlap included.

The verdict at a registered checkpoint (iteration --first, then every
--every, and the ceiling) is CONTINUE, STOP_QUIET, STOP_CEILING or STOP_RAIL.
With --quiet-from K a quiet window before iteration K reads CONTINUE: a
registration whose surface is too large for its first windows to rule much out
names the first checkpoint that may end the tune. Rails and faults stop it at
every checkpoint.
Anywhere else the read is INTERIM and decides nothing. A run with any engine,
time or infrastructure fault reads FAULT at its checkpoint and stops there for
the maintainer; see --accept-faults. A stop writes theta, the runner's rounded
centres at K, as theta-<K>.txt (setoption lines) and theta-<K>.toml; so does
--write-theta at a live checkpoint, when the maintainer stops the tune there.
A rail stop writes none: the range is registered again.

Inputs, all read without changing the run:
  - the runner's `spsa read --json` over the window, and over each scored
    forecast's segment (safe while the tune runs);
  - spsa-schedule.json: each coordinate's bounds and the gain schedule, which
    the forecast and the rail's two-bound case need.

--record appends the read to <run>/spsa-read.jsonl (once per checkpoint) and
rewrites <run>/spsa-read.txt; a read between checkpoints is printed and not
recorded.

--accept-faults "<reason>" is the maintainer's decision after a FAULT read has
been analysed: it writes <run>/faults-accepted.json with the fault counts that
read recorded and the reason. The next read at that checkpoint then gives its
real verdict, recorded after the FAULT one, and the tune resumes or stops by
it. A fault beyond the accepted counts reads FAULT again.

The exit status is 0 for any read, 2 for an error, the runner's refusal of
an inconsistent run (its replay disagreeing with the run's own centres)
included.
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import statistics
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import NormalDist
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]


def runner_name() -> str:
    """The pinned runner's file name, staged by tools/setup_tools.ps1: .exe on Windows only."""
    return "colosseum-cli.exe" if sys.platform == "win32" else "colosseum-cli"


DEFAULT_CLI = ROOT / "tools" / "bin" / runner_name()
NULL_REPS = 40
FORECAST_SPAN = 2000
RAIL_CANDIDATE_Z = 2.0
SCHEMA = "basilisk-spsa-read-v2"
RUNNER_SCHEMA = "colosseum-spsa-read-v1"
ACCEPT_FILE = "faults-accepted.json"
ACCEPT_SCHEMA = "basilisk-spsa-faults-accepted-v1"
# The runner's exit statuses for `spsa read`.
RUNNER_EXIT = {1: "the run cannot be read", 2: "a usage error, or not an SPSA tune",
               3: "the runner's replay disagrees with the run's own record of its centres"}


class ReadError(Exception):
    pass


# --------------------------------------------------------------------------
# the project's lines

def familywise_line(n: int, family: float = 0.05) -> float:
    """|z| that n independent coordinates pass together with probability family."""
    per = 1.0 - (1.0 - family) ** (1.0 / n)
    return NormalDist().inv_cdf(1.0 - per / 2.0)


@dataclass
class Schedule:
    iterations: int
    alpha: float
    gamma: float
    stability: float
    r_end: float

    def perturbation_factor(self, k: int) -> float:
        """c_k / c0 at iteration k (0-based)."""
        return (k + 1) ** -self.gamma

    def ratio(self, k: int) -> float:
        n, a = self.iterations, self.stability
        return self.r_end * ((k + 1) / n) ** (2 * self.gamma) * ((a + n) / (a + k + 1)) ** self.alpha


def forecast_factor(schedule: Schedule, window: range, segment: range, mean_d2: float, elo: float) -> float:
    """Elo of the next segment's gain per unit of the window's sum(z^2) - n.

    A coordinate's gradient g (Elo across one perturbation) gives E[z^2] - 1 =
    g^2 * W / (elo^2 * mean D^2 * ...); held constant, the segment gains
    sum over its iterations of g * move. The coordinate's c0 cancels, so the
    factor is the same for every coordinate.
    """
    if not segment:
        return 0.0
    move = sum(schedule.ratio(k) * schedule.perturbation_factor(k) ** 2 for k in segment)
    held = statistics.mean(schedule.perturbation_factor(k) ** 2 for k in window)
    return move * mean_d2 * elo / (2.0 * held * len(window))


def mean_d2(figures: dict) -> float:
    """The window's mean D^2, recovered from the runner's standard error E * sqrt(sum D^2) / W."""
    lo, hi = figures["window"]
    width = hi - lo
    sum_d2 = (figures["coordinate_se_elo"] * width / figures["elo_per_unit_score"]) ** 2
    return sum_d2 / width


def outward(coordinate: dict, minimum: float, maximum: float) -> float:
    """The coordinate's z toward a bound it is within one perturbation of; 0 when near neither.

    The runner's outward z points at the nearer bound. Near both bounds of a
    narrow range either push is outward, so |z| is read there.
    """
    near = coordinate["distance_to_bound"] <= coordinate["perturbation"]
    far = (maximum - minimum) - coordinate["distance_to_bound"]
    if near and far <= coordinate["perturbation"]:
        return abs(coordinate["z"])
    return coordinate["outward_z"] if near else 0.0


# --------------------------------------------------------------------------
# the run

@dataclass
class Plan:
    """What the forecast and the rails need from spsa-schedule.json."""
    schedule: Schedule
    names: list[str]
    minimum: list[float]
    maximum: list[float]


def load_plan(run_dir: Path) -> Plan:
    plan = json.loads((run_dir / "spsa-schedule.json").read_text(encoding="utf-8"))
    sched = plan["schedule"]
    knobs = plan["knobs"]
    return Plan(Schedule(int(sched["iterations"]), float(sched["alpha"]), float(sched["gamma"]),
                         float(sched["stability_constant"]), float(plan["r_end"])),
                [k["name"] for k in knobs], [float(k["min"]) for k in knobs], [float(k["max"]) for k in knobs])


def interpret(process: subprocess.CompletedProcess) -> dict:
    """The runner's report from one `spsa read --json`, or a ReadError saying why there is none."""
    if process.returncode != 0:
        meaning = RUNNER_EXIT.get(process.returncode, "an unexpected status")
        raise ReadError(f"spsa read exited {process.returncode}, {meaning}: {process.stderr.strip()[-400:]}")
    report = json.loads(process.stdout)["report"]
    if report.get("schema") != RUNNER_SCHEMA:
        raise ReadError(f"spsa read reports schema {report.get('schema')!r}; this reader knows {RUNNER_SCHEMA!r}")
    integrity = report["integrity"]
    if integrity["worst_deviation"] > integrity["tolerance"]:
        raise ReadError(f"{RUNNER_EXIT[3]} (worst {integrity['worst_deviation']:.2e} of a unit move)")
    return report


def runner_read(cli: Path, run_dir: Path, lo: int | None = None, hi: int | None = None,
                null_reps: int = NULL_REPS) -> dict:
    """The runner's figures over iterations [lo, hi), by default its last 1,000."""
    if not cli.is_file():
        raise ReadError(f"no runner at {cli}; pass --cli")
    command = [str(cli), "spsa", "read", str(run_dir), "--json", "--null-reps", str(null_reps)]
    if lo is not None:
        command += ["--from", str(lo), "--to", str(hi)]
    return interpret(subprocess.run(command, capture_output=True, text=True))


def runner_version(cli: Path) -> str:
    process = subprocess.run([str(cli), "--version"], capture_output=True, text=True)
    return process.stdout.strip() if process.returncode == 0 else "unknown"


def load_acceptance(run_dir: Path) -> dict:
    path = run_dir / ACCEPT_FILE
    if not path.is_file():
        return {}
    acceptance = json.loads(path.read_text(encoding="utf-8"))
    if acceptance.get("schema") != ACCEPT_SCHEMA or not isinstance(acceptance.get("faults"), dict):
        raise ReadError(f"{path} is not a fault acceptance this reader knows")
    return acceptance


def accept_faults(run_dir: Path, reason: str) -> dict:
    """The maintainer accepts the faults of the run's last read, a FAULT at a checkpoint."""
    reason = " ".join(reason.split())
    if len(reason) < 10:
        raise ReadError("--accept-faults takes the reason in words: what the faults were and why they are accepted")
    records = load_records(run_dir)
    if not records or records[-1]["verdict"] != "FAULT":
        raise ReadError("the run's last recorded read is not a FAULT; faults are accepted only after the "
                        "checkpoint that read them")
    last = records[-1]
    acceptance = {
        "schema": ACCEPT_SCHEMA, "at": last["at"], "faults": {key: int(value) for key, value in last["faults"].items()},
        "reason": reason,
        "accepted_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ"),
    }
    (run_dir / ACCEPT_FILE).write_text(json.dumps(acceptance, indent=2) + "\n", encoding="utf-8")
    return acceptance


# --------------------------------------------------------------------------
# the read

def check_at(at: int, window_size: int, completed: int | None = None) -> None:
    if at <= 0 or (completed is not None and at > completed):
        raise ReadError(f"--at {at}: the run has {completed} completed iterations")
    if at < window_size:
        raise ReadError(f"--at {at} is shorter than the window of {window_size}")


def read(figures: dict, plan: Plan, at: int, window_size: int = 1000, first: int = 2000, every: int = 1000,
         quiet_from: int = 0, acceptance: dict | None = None, run: str = "", source: dict | None = None) -> dict:
    """The verdict at iteration `at` from the runner's figures over the window that ends there."""
    acceptance = acceptance or {}
    check_at(at, window_size, int(figures["completed_iterations"]))
    window = range(at - window_size, at)
    if list(figures["window"]) != [window.start, window.stop]:
        raise ReadError(f"the runner read iterations {figures['window']}, not the window {[window.start, window.stop]}")
    coordinates_in = figures["coordinates"]
    if [c["name"] for c in coordinates_in] != plan.names:
        raise ReadError("the runner and spsa-schedule.json name different coordinates")
    ceiling = int(figures["planned_iterations"])
    if ceiling != plan.schedule.iterations:
        raise ReadError(f"the runner plans {ceiling} iterations, spsa-schedule.json {plan.schedule.iterations}")
    n = len(plan.names)
    line = familywise_line(n)
    excess = float(figures["excess"])
    excess_line = 2.0 * math.sqrt(2.0 * n)
    over = [c["name"] for c in coordinates_in if abs(c["z"]) >= line]
    live = bool(over) or excess >= excess_line
    se_elo = float(figures["coordinate_se_elo"])
    coordinates = []
    rails = []
    candidates = []
    for i, c in enumerate(coordinates_in):
        push = outward(c, plan.minimum[i], plan.maximum[i])
        rail = push >= line
        if rail:
            rails.append(c["name"])
        elif push >= RAIL_CANDIDATE_Z:
            candidates.append(c["name"])
        coordinates.append({
            "name": c["name"], "z": round(c["z"], 4),
            "elo_across_perturbation": round(c["elo_across_perturbation"], 3),
            "centre": c["centre"], "start": c["start"], "theta": int(c["value"]),
            "arm_clamped_share": round(c["clamp_share"], 5),
            "perturbation": c["perturbation"], "rail": rail, "rail_candidate": c["name"] in candidates,
            "outward_z": round(c["outward_z"], 4), "distance_to_bound": c["distance_to_bound"],
        })
    segment = range(at, min(at + FORECAST_SPAN, ceiling))
    factor = forecast_factor(plan.schedule, window, segment, mean_d2(figures), float(figures["elo_per_unit_score"]))
    gain = figures["gain"]
    faults = {key: int(value) for key, value in figures["faults"].items()}
    accepted = acceptance.get("faults", {})
    unaccepted = {key: value for key, value in faults.items() if value > int(accepted.get(key, 0))}
    checkpoint = at >= first and ((at - first) % every == 0 or at == ceiling) or at == ceiling
    if unaccepted:
        verdict = "FAULT"
    elif not checkpoint:
        verdict = "INTERIM"
    elif rails:
        verdict = "STOP_RAIL"
    elif not live and (at >= quiet_from or at >= ceiling):
        verdict = "STOP_QUIET"
    elif at >= ceiling:
        verdict = "STOP_CEILING"
    else:
        verdict = "CONTINUE"
    return {
        "schema": SCHEMA,
        "run": run,
        "at": at, "completed": int(figures["completed_iterations"]), "ceiling": ceiling,
        "run_status": figures["run_status"],
        "window": [window.start, window.stop], "first": first, "every": every, "quiet_from": quiet_from,
        "coordinates_n": n, "familywise_line": round(line, 4),
        "max_abs_z": round(float(figures["max_abs_z"]), 4), "over_line": over,
        "excess": round(excess, 3), "excess_sd": round(float(figures["excess_in_sd"]), 3),
        "excess_line": round(excess_line, 3), "live": live,
        "floor": {
            "coordinate_elo": round(line * se_elo, 2),
            "coordinate_se_elo": round(se_elo, 3),
            # At the ceiling no segment follows, so the forecast rules nothing out.
            "forecast_two_sd_elo": round(2.0 * factor * math.sqrt(2.0 * n), 2) if segment else None,
        },
        "gain": {"elo": round(gain["since_start"]["elo"], 2), "null_sd": round(gain["since_start"]["null_sd"], 2),
                 "span": list(gain["since_start"]["span"]), "null_reps": int(gain["null_reps"]),
                 "null_stream": gain.get("null_stream")},
        "forecast": {"segment": [segment.start, segment.stop], "elo": round(factor * excess, 2),
                     "sd": round(factor * math.sqrt(2.0 * n), 2)},
        "rails": rails, "rail_candidates": candidates, "faults": faults, "faults_unaccepted": unaccepted,
        "faults_accepted": dict(acceptance) if any(faults.values()) and not unaccepted else None,
        "verdict": verdict,
        "coordinates": coordinates,
        # The runner's integrity figure: the worst gap between its replay and the
        # run's own centres, in the unit move the old closed-form check used.
        "move_check_worst_error": figures["integrity"]["worst_deviation"],
        "clamped_over_one_percent": [c["name"] for c in coordinates if c["arm_clamped_share"] > 0.01],
        "figures": {"source": "runner", "runner_schema": RUNNER_SCHEMA, **(source or {}),
                    "integrity": figures["integrity"]},
    }


def score_forecasts(records: list[dict], at: int, gain_over: Callable[[int, int], dict]) -> list[dict]:
    """Each earlier forecast whose segment has been played, against the gain read over it.

    gain_over(s, t) is the runner's gain read over [s, t), {"elo", "null_sd"}.
    That read is itself noisy, usually more than the forecast, so the two SDs
    combine: a forecast is within 2 SD when it is within twice
    sqrt(forecast SD^2 + gain read's null SD^2) of the gain read.
    """
    scored = []
    for record in records:
        lo, hi = record["forecast"]["segment"]
        if hi <= lo or hi > at:
            continue
        read_over = gain_over(lo, hi)
        actual, actual_sd = float(read_over["elo"]), float(read_over["null_sd"])
        forecast, sd = record["forecast"]["elo"], record["forecast"]["sd"]
        combined = math.sqrt(sd ** 2 + actual_sd ** 2)
        scored.append({"made_at": record["at"], "segment": [lo, hi], "forecast": forecast, "sd": sd,
                       "gain_read": round(actual, 2), "gain_read_sd": round(actual_sd, 2),
                       "combined_sd": round(combined, 2),
                       "within_two_sd": abs(actual - forecast) <= 2.0 * combined})
    return scored


def forecast_status(scored: list[dict]) -> str:
    first_three = scored[:3]
    if len(first_three) < 3:
        return f"decides nothing: {len(scored)} of 3 forecasts scored"
    if all(s["within_two_sd"] for s in first_three):
        return "the first three forecasts each fell within 2 combined SD: the forecast may be used"
    return "decides nothing: a forecast among the first three fell outside 2 combined SD"


# --------------------------------------------------------------------------
# record and report

def render(result: dict) -> str:
    lines = [
        f"SPSA read of {result['run']} at iteration {result['at']} "
        f"(window {result['window'][0]}-{result['window'][1]}, ceiling {result['ceiling']}, "
        f"run {result['run_status']})",
        f"  verdict: {result['verdict']}",
        f"  {result['coordinates_n']} coordinates; familywise line {result['familywise_line']:.2f}; "
        f"max |z| {result['max_abs_z']:.2f}; over the line: {', '.join(result['over_line']) or 'none'}",
        f"  sum z^2 - n = {result['excess']:+.1f} ({result['excess_sd']:+.1f} SD; line "
        f"{result['excess_line']:.1f}); {'LIVE' if result['live'] else 'quiet'}"
        + (f" (no quiet stop before iteration {result['quiet_from']})"
           if not result['live'] and result['verdict'] == 'CONTINUE' else ""),
        f"  floor: no coordinate above {result['floor']['coordinate_elo']:.1f} Elo across a perturbation "
        f"(SE {result['floor']['coordinate_se_elo']:.2f}); "
        + (f"the forecast's 2 SD is {result['floor']['forecast_two_sd_elo']:.1f} Elo"
           if result['floor']['forecast_two_sd_elo'] is not None else "no forecast floor at the ceiling"),
        f"  the tune's own read of its gain since iteration 0: {result['gain']['elo']:+.1f} Elo "
        f"(null SD {result['gain']['null_sd']:.1f})",
        (f"  forecast for iterations {result['forecast']['segment'][0]}-{result['forecast']['segment'][1]}: "
         f"at most {result['forecast']['elo']:+.1f} +/- {result['forecast']['sd']:.1f} Elo"
         if result['forecast']['segment'][0] < result['forecast']['segment'][1]
         else "  forecast: none, the ceiling is reached"),
        f"  arms clamped on over 1% of iterations: {', '.join(result['clamped_over_one_percent']) or 'none'}",
        f"  rails: {', '.join(result['rails']) or 'none'}; rail candidates (outward z of "
        f"{RAIL_CANDIDATE_Z:g} or more, under the line; they decide nothing): "
        f"{', '.join(result['rail_candidates']) or 'none'}",
        f"  faults: "
        f"{', '.join(f'{k} {v}' for k, v in result['faults'].items() if v) or 'none'}"
        + (f" (accepted by the maintainer at iteration {result['faults_accepted']['at']}: "
           f"{result['faults_accepted']['reason']})" if result.get("faults_accepted") else ""),
    ]
    for item in result.get("scored_forecasts", []):
        lines.append(f"  forecast made at {item['made_at']} for {item['segment'][0]}-{item['segment'][1]}: "
                     f"{item['forecast']:+.1f} +/- {item['sd']:.1f}; gain read {item['gain_read']:+.1f} "
                     f"+/- {item['gain_read_sd']:.1f}; "
                     f"{'within' if item['within_two_sd'] else 'outside'} 2 combined SD ({item['combined_sd']:.1f})")
    if "forecast_status" in result:
        lines.append(f"  forecast: {result['forecast_status']}")
    lines.append("  coordinates (z, Elo across one perturbation, centre, theta):")
    for c in sorted(result["coordinates"], key=lambda c: -abs(c["z"])):
        lines.append(f"    {c['name']:32} z {c['z']:+6.2f}  {c['elo_across_perturbation']:+6.2f} Elo  "
                     f"{c['centre']:12.4f}  {c['theta']}{'  RAIL' if c['rail'] else '  rail candidate' if c['rail_candidate'] else ''}")
    return "\n".join(lines) + "\n"


def write_theta(run_dir: Path, result: dict) -> list[Path]:
    at = result["at"]
    txt = run_dir / f"theta-{at}.txt"
    toml = run_dir / f"theta-{at}.toml"
    txt.write_text("".join(f"setoption name {c['name']} value {c['theta']}\n" for c in result["coordinates"]),
                   encoding="utf-8")
    toml.write_text("[engine.options]\n" + "".join(f"{c['name']} = {c['theta']}\n"
                                                   for c in sorted(result["coordinates"], key=lambda c: c["name"])),
                    encoding="utf-8")
    return [txt, toml]


def load_records(run_dir: Path) -> list[dict]:
    path = run_dir / "spsa-read.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def record(run_dir: Path, result: dict) -> str:
    """Append once per checkpoint; an existing record for it must agree.

    The one read that may follow another at the same checkpoint is the real
    verdict after the maintainer accepted the faults of a FAULT read there.
    """
    records = load_records(run_dir)
    same = [r for r in records if r["at"] == result["at"]]
    after_acceptance = bool(same and same[-1]["verdict"] == "FAULT" and result["verdict"] != "FAULT"
                            and result.get("faults_accepted"))
    if same and not after_acceptance:
        keep = ("verdict", "excess", "max_abs_z", "forecast")
        if any(same[-1][key] != result[key] for key in keep):
            raise ReadError(f"spsa-read.jsonl already holds a different read at {result['at']}")
        return "already recorded"
    with (run_dir / "spsa-read.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(result) + "\n")
    (run_dir / "spsa-read.txt").write_text("".join(render(r) + "\n" for r in [*records, result]), encoding="utf-8")
    return "recorded after the maintainer's fault acceptance" if after_acceptance else "recorded"


def read_run(run_dir: Path, cli: Path, at: int = 0, window_size: int = 1000, first: int = 2000, every: int = 1000,
             quiet_from: int = 0, null_reps: int = NULL_REPS) -> dict:
    """The read at `at` (default: the last completed iteration) with its earlier forecasts scored."""
    plan = load_plan(run_dir)
    acceptance = load_acceptance(run_dir)
    if at:
        check_at(at, window_size)
        figures = runner_read(cli, run_dir, at - window_size, at, null_reps)
    else:
        figures = runner_read(cli, run_dir, null_reps=null_reps)
        at = int(figures["completed_iterations"])
        check_at(at, window_size, at)
        if list(figures["window"]) != [at - window_size, at]:
            figures = runner_read(cli, run_dir, at - window_size, at, null_reps)
    source = {"runner": str(cli), "runner_version": runner_version(cli)}
    result = read(figures, plan, at, window_size, first, every, quiet_from, acceptance, str(run_dir), source)

    def gain_over(lo: int, hi: int) -> dict:
        if [lo, hi] == list(figures["window"]):
            return figures["gain"]["window"]
        return runner_read(cli, run_dir, lo, hi, null_reps)["gain"]["window"]

    # One forecast a checkpoint: a read after a fault acceptance repeats the FAULT read's.
    earlier = list({r["at"]: r for r in load_records(run_dir) if r["at"] < at}.values())
    result["scored_forecasts"] = score_forecasts(earlier, at, gain_over)
    result["forecast_status"] = forecast_status(result["scored_forecasts"])
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--at", type=int, default=0, help="checkpoint iteration (default: the last completed)")
    parser.add_argument("--window", type=int, default=1000)
    parser.add_argument("--first", type=int, default=2000)
    parser.add_argument("--every", type=int, default=1000)
    parser.add_argument("--quiet-from", type=int, default=0,
                        help="a registered run's first iteration at which a quiet window may stop it")
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--cli", type=Path, default=DEFAULT_CLI)
    parser.add_argument("--null-reps", type=int, default=NULL_REPS)
    parser.add_argument("--write-theta", action="store_true",
                        help="with --record: the maintainer stops a live tune at this checkpoint; write its theta")
    parser.add_argument("--accept-faults", metavar="REASON", default=None,
                        help="the maintainer accepts the faults of the last read, a FAULT, for this reason; no read")
    args = parser.parse_args(argv)
    if args.accept_faults is not None:
        try:
            acceptance = accept_faults(args.run_dir, args.accept_faults)
        except (ReadError, OSError, KeyError, ValueError, json.JSONDecodeError) as error:
            print(f"spsa_read: {error}", file=sys.stderr)
            return 2
        counts = ", ".join(f"{key} {value}" for key, value in acceptance["faults"].items() if value)
        print(f"accepted at iteration {acceptance['at']}: {counts}\n  reason: {acceptance['reason']}\n"
              f"  wrote {args.run_dir / ACCEPT_FILE}; run the tune's command again to read the checkpoint and go on")
        return 0
    try:
        result = read_run(args.run_dir, args.cli, args.at, args.window, args.first, args.every,
                          args.quiet_from, args.null_reps)
        if args.record and result["verdict"] == "INTERIM":
            # Only a registered checkpoint enters the record: a read between
            # checkpoints decides nothing, and its forecast is never scored.
            result["record"] = "not recorded: not a registered checkpoint"
        elif args.record:
            result["record"] = record(args.run_dir, result)
            stop = result["verdict"] in ("STOP_QUIET", "STOP_CEILING")
            chosen = args.write_theta and result["verdict"] == "CONTINUE"
            if stop or chosen:
                result["theta_files"] = [str(p) for p in write_theta(args.run_dir, result)]
    except (ReadError, OSError, KeyError, ValueError, TypeError, json.JSONDecodeError) as error:
        print(f"spsa_read: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2) if args.json else render(result), end="" if not args.json else "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
