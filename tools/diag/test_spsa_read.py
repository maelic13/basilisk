"""Tests for tools/spsa_read.py: the project's lines and verdicts on synthetic
runner figures (no runner, no engine), the record, theta and fault flow
through the command line with the runner replaced, and agreement with the
reads recorded for real tunes where those and the runner are on disk."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import math
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
# The recorded tunes live in the main checkout's results; a worktree points here.
RESULTS = pathlib.Path(os.environ.get("SPSA_READ_RESULTS", ROOT / "tools" / "results"))


def load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    sys.modules[name] = module  # dataclasses resolve their module by name
    spec.loader.exec_module(module)
    return module


sr = load("spsa_read", ROOT / "tools" / "spsa_read.py")

GAMES = 6
ELO = 695.0 / (2.0 * GAMES)


def round_half_away(value: float) -> int:
    return int(math.ceil(value - 0.5)) if value < 0 else int(math.floor(value + 0.5))


def plan_of(n: int = 4, ceiling: int = 3000, bounds=(0.0, 100.0)):
    return sr.Plan(sr.Schedule(ceiling, 0.601, 0.102, ceiling / 10.0, 0.00155), [f"K{i}" for i in range(n)],
                   [float(bounds[0])] * n, [float(bounds[1])] * n)


def figures(z, *, at=2000, window=1000, completed=None, ceiling=3000, centres=None, bounds=(0.0, 100.0),
            perturbation=8.0, se=1.0, gain=(5.0, 2.0), window_gain=(1.0, 1.0), faults=None, clamp=None):
    """A runner report (colosseum-spsa-read-v1) with the given z, by the runner's definitions:
    Elo across a perturbation is z times the standard error, the outward z
    points at the nearer bound (the minimum at the middle)."""
    n = len(z)
    centres = centres or [50.0] * n
    clamp = clamp or [0.0] * n
    lo, hi = bounds
    coordinates = []
    for i in range(n):
        nearer_max = hi - centres[i] < centres[i] - lo
        coordinates.append({
            "name": f"K{i}", "z": z[i], "elo_across_perturbation": z[i] * se, "centre": centres[i],
            "value": round_half_away(centres[i]), "start": 50.0, "perturbation": perturbation,
            "distance_to_bound": min(centres[i] - lo, hi - centres[i]),
            "outward_z": z[i] if nearer_max else -z[i], "clamp_share": clamp[i]})
    excess = sum(x * x for x in z) - n
    return {
        "run_status": "running", "schema": sr.RUNNER_SCHEMA, "window": [at - window, at],
        "completed_iterations": at if completed is None else completed, "planned_iterations": ceiling,
        "coordinate_count": n, "games_per_iteration": GAMES, "elo_per_unit_score": ELO,
        "coordinate_se_elo": se, "max_abs_z": max(abs(x) for x in z), "excess": excess,
        "excess_in_sd": excess / math.sqrt(2 * n),
        "gain": {"segment": 500, "null_reps": 40, "null_seed": 1, "null_stream": "spsa-read-null",
                 "since_start": {"span": [0, at], "elo": gain[0], "null_sd": gain[1]},
                 "window": {"span": [at - window, at], "elo": window_gain[0], "null_sd": window_gain[1]}},
        "coordinates": coordinates,
        "faults": faults or {"engine_a": 0, "engine_b": 0, "time_losses_a": 0, "time_losses_b": 0,
                             "infrastructure": 0},
        "integrity": {"compared": ["the checkpoint's centres"], "worst_deviation": 0.0, "tolerance": 1e-6},
    }


QUIET = [0.5, -0.8, 1.1, 0.2]
LIVE = [4.0, 0.3, -0.5, 0.9]


class LineTests(unittest.TestCase):
    def test_familywise_lines(self):
        for n, line in ((8, 2.73), (15, 2.93), (29, 3.13), (49, 3.28)):
            self.assertAlmostEqual(sr.familywise_line(n), line, places=2)

    def test_forecast_floor_matches_the_recorded_shape(self):
        # B.5.6 forecast.txt: the floor of a quiet read at 2,000 for the next
        # 2,000 iterations at a mean D^2 of 11.6.
        elo = 695.0 / 60.0
        for r_end, floors in ((0.0031, (3.6, 5.0, 6.9, 9.0)), (0.00155, (1.8, 2.5, 3.5, 4.5))):
            schedule = sr.Schedule(6000, 0.601, 0.102, 600.0, r_end)
            factor = sr.forecast_factor(schedule, range(1000, 2000), range(2000, 4000), 11.6, elo)
            for n, floor in zip((8, 15, 29, 49), floors):
                self.assertAlmostEqual(2 * factor * math.sqrt(2 * n), floor, places=1)

    def test_mean_d2_comes_back_from_the_standard_error(self):
        d2 = [9, 1, 0, 25, 4] * 200
        se = ELO * math.sqrt(sum(d2)) / len(d2)
        self.assertAlmostEqual(sr.mean_d2(figures(QUIET, se=se)), sum(d2) / len(d2), places=9)

    def test_the_forecast_is_the_excess_through_the_schedule(self):
        plan = plan_of()
        figs = figures(LIVE, se=1.3)
        result = sr.read(figs, plan, 2000)
        factor = sr.forecast_factor(plan.schedule, range(1000, 2000), range(2000, 3000), sr.mean_d2(figs), ELO)
        self.assertEqual(result["forecast"]["elo"], round(factor * figs["excess"], 2))
        self.assertEqual(result["forecast"]["sd"], round(factor * math.sqrt(8), 2))
        self.assertEqual(result["floor"]["forecast_two_sd_elo"], round(2 * factor * math.sqrt(8), 2))
        self.assertEqual(result["floor"]["coordinate_elo"], round(sr.familywise_line(4) * 1.3, 2))

    def test_outward_reads_the_bound_a_centre_is_near(self):
        def coordinate(z, centre, perturbation=8.0, bounds=(0.0, 100.0)):
            return figures([z, 0.0], centres=[centre, 50.0], perturbation=perturbation, bounds=bounds)["coordinates"][0]
        self.assertEqual(sr.outward(coordinate(3.0, 98.0), 0.0, 100.0), 3.0)
        self.assertEqual(sr.outward(coordinate(3.0, 2.0), 0.0, 100.0), -3.0)
        self.assertEqual(sr.outward(coordinate(3.0, 50.0), 0.0, 100.0), 0.0)
        # A range narrow enough to be near both bounds: either push is outward.
        self.assertEqual(sr.outward(coordinate(3.0, 4.0, bounds=(0.0, 10.0)), 0.0, 10.0), 3.0)
        self.assertEqual(sr.outward(coordinate(-3.0, 6.0, bounds=(0.0, 10.0)), 0.0, 10.0), 3.0)


class VerdictTests(unittest.TestCase):
    def test_a_quiet_window_stops(self):
        result = sr.read(figures(QUIET), plan_of(), 2000)
        self.assertFalse(result["live"])
        self.assertEqual(result["over_line"], [])
        self.assertEqual(result["verdict"], "STOP_QUIET")
        self.assertEqual(result["schema"], sr.SCHEMA)
        self.assertEqual(result["figures"]["runner_schema"], sr.RUNNER_SCHEMA)

    def test_a_registered_quiet_stop_waits_for_its_iteration(self):
        plan = plan_of()
        held = sr.read(figures(QUIET), plan, 2000, quiet_from=2500)
        self.assertFalse(held["live"])
        self.assertEqual(held["verdict"], "CONTINUE")
        self.assertIn("no quiet stop before iteration 2500", sr.render(held))
        self.assertEqual(sr.read(figures(QUIET), plan, 2000, quiet_from=2000)["verdict"], "STOP_QUIET")
        # The ceiling ends a quiet run whatever the registration says.
        self.assertEqual(sr.read(figures(QUIET, at=3000), plan, 3000, quiet_from=9000)["verdict"], "STOP_QUIET")
        # A rail and a fault stop the tune before that iteration all the same.
        rail = figures([4.0, 0.0, 0.0, 0.0], centres=[98.0, 50.0, 50.0, 50.0])
        self.assertEqual(sr.read(rail, plan, 2000, quiet_from=2500)["verdict"], "STOP_RAIL")
        fault = figures(QUIET, faults={"engine_a": 1, "engine_b": 0})
        self.assertEqual(sr.read(fault, plan, 2000, quiet_from=2500)["verdict"], "FAULT")

    def test_a_live_window_continues_to_its_ceiling(self):
        plan = plan_of()
        at_first = sr.read(figures(LIVE, gain=(12.0, 3.0)), plan, 2000)
        self.assertTrue(at_first["live"])
        self.assertEqual(at_first["verdict"], "CONTINUE")
        self.assertEqual(at_first["over_line"], ["K0"])
        self.assertEqual(at_first["gain"], {"elo": 12.0, "null_sd": 3.0, "span": [0, 2000], "null_reps": 40,
                                            "null_stream": "spsa-read-null"})
        self.assertEqual(at_first["forecast"]["segment"], [2000, 3000])
        self.assertGreater(at_first["forecast"]["elo"], 0)
        self.assertIsNotNone(at_first["floor"]["forecast_two_sd_elo"])
        at_ceiling = sr.read(figures(LIVE, at=3000), plan, 3000)
        self.assertEqual(at_ceiling["verdict"], "STOP_CEILING")
        # No segment follows the ceiling, so no forecast floor is claimed there.
        self.assertIsNone(at_ceiling["floor"]["forecast_two_sd_elo"])
        self.assertEqual(at_ceiling["forecast"]["segment"], [3000, 3000])
        self.assertIn("the ceiling is reached", sr.render(at_ceiling))
        self.assertEqual(sr.read(figures(LIVE, at=2500), plan, 2500)["verdict"], "INTERIM")

    def test_the_excess_alone_makes_a_window_live(self):
        result = sr.read(figures([2.0, 2.0, -2.0, 2.0]), plan_of(), 2000)
        self.assertEqual(result["over_line"], [])
        self.assertGreaterEqual(result["excess"], result["excess_line"])
        self.assertTrue(result["live"])
        self.assertEqual(result["verdict"], "CONTINUE")

    def test_the_checkpoint_grid(self):
        plan = plan_of(ceiling=6000)
        for at, verdict in ((2000, "STOP_QUIET"), (3000, "INTERIM"), (4000, "STOP_QUIET"), (5500, "INTERIM"),
                            (6000, "STOP_QUIET"), (1500, "INTERIM")):
            with self.subTest(at=at):
                result = sr.read(figures(QUIET, at=at, ceiling=6000), plan, at, first=2000, every=2000)
                self.assertEqual(result["verdict"], verdict)

    def test_an_outward_push_past_the_line_is_a_rail(self):
        plan = plan_of()
        result = sr.read(figures([4.0, 0.0, 0.0, 0.0], centres=[98.0, 50.0, 50.0, 50.0],
                                 clamp=[0.6, 0.0, 0.0, 0.0]), plan, 2000)
        self.assertEqual(result["rails"], ["K0"])
        self.assertTrue(result["coordinates"][0]["rail"])
        self.assertEqual(result["clamped_over_one_percent"], ["K0"])
        self.assertEqual(result["verdict"], "STOP_RAIL")
        self.assertIn("RAIL", sr.render(result))
        at_min = sr.read(figures([-4.0, 0.0, 0.0, 0.0], centres=[2.0, 50.0, 50.0, 50.0]), plan, 2000)
        self.assertEqual(at_min["rails"], ["K0"])
        # Near both bounds of a narrow range the runner's outward z points at
        # the nearer one only; a push toward the other is a rail as well.
        narrow = sr.read(figures([4.0, 0.0, 0.0, 0.0], centres=[4.0, 5.0, 5.0, 5.0], bounds=(0.0, 10.0)),
                         plan_of(bounds=(0.0, 10.0)), 2000)
        self.assertLess(narrow["coordinates"][0]["outward_z"], 0)
        self.assertEqual(narrow["rails"], ["K0"])

    def test_a_weak_outward_push_is_a_candidate_and_stops_nothing(self):
        result = sr.read(figures([2.2, 0.0, 0.0, 0.0], centres=[98.0, 50.0, 50.0, 50.0]), plan_of(), 2000)
        self.assertFalse(result["live"])
        self.assertEqual(result["rails"], [])
        self.assertEqual(result["rail_candidates"], ["K0"])
        self.assertTrue(result["coordinates"][0]["rail_candidate"])
        self.assertEqual(result["verdict"], "STOP_QUIET")

    def test_an_inward_push_near_a_bound_is_no_rail(self):
        result = sr.read(figures([-4.0, 0.0, 0.0, 0.0], centres=[98.0, 50.0, 50.0, 50.0]), plan_of(), 2000)
        self.assertEqual(result["rails"], [])
        self.assertEqual(result["rail_candidates"], [])
        self.assertTrue(result["live"])
        self.assertEqual(result["verdict"], "CONTINUE")

    def test_a_centre_further_than_a_perturbation_is_no_rail(self):
        result = sr.read(figures([4.0, 0.0, 0.0, 0.0], centres=[91.0, 50.0, 50.0, 50.0]), plan_of(), 2000)
        self.assertEqual(result["rails"], [])
        self.assertEqual(result["verdict"], "CONTINUE")

    def test_theta_is_the_runners_rounded_centre(self):
        result = sr.read(figures(QUIET, centres=[2.5, 47.5, 50.4999, 7.945]), plan_of(), 2000)
        self.assertEqual([c["theta"] for c in result["coordinates"]], [3, 48, 50, 8])

    def test_faults_stop_the_read_until_accepted(self):
        plan = plan_of()
        counts = {"engine_a": 1, "engine_b": 0, "time_losses_a": 1, "time_losses_b": 0, "infrastructure": 0}
        fault = sr.read(figures(QUIET, faults=counts), plan, 2000)
        self.assertEqual(fault["verdict"], "FAULT")
        self.assertEqual(fault["faults_unaccepted"], {"engine_a": 1, "time_losses_a": 1})
        acceptance = {"schema": sr.ACCEPT_SCHEMA, "at": 2000, "faults": counts, "reason": "a host update"}
        accepted = sr.read(figures(QUIET, faults=counts), plan, 2000, acceptance=acceptance)
        self.assertEqual(accepted["verdict"], "STOP_QUIET")
        self.assertEqual(accepted["faults_accepted"]["reason"], "a host update")
        beyond = sr.read(figures(QUIET, faults=dict(counts, engine_a=2)), plan, 2000, acceptance=acceptance)
        self.assertEqual(beyond["verdict"], "FAULT")
        self.assertEqual(beyond["faults_unaccepted"], {"engine_a": 2})
        self.assertIsNone(beyond["faults_accepted"])

    def test_a_read_outside_the_completed_iterations_or_window_is_refused(self):
        plan = plan_of()
        with self.assertRaisesRegex(sr.ReadError, "completed iterations"):
            sr.read(figures(LIVE, at=2300, completed=2200), plan, 2300)
        with self.assertRaisesRegex(sr.ReadError, "shorter than the window"):
            sr.read(figures(LIVE, at=800, window=800), plan, 800)
        with self.assertRaisesRegex(sr.ReadError, "not the window"):
            sr.read(figures(LIVE, at=2000, window=500), plan, 2000, window_size=1000)
        with self.assertRaisesRegex(sr.ReadError, "different coordinates"):
            sr.read(figures(LIVE), plan_of(n=5), 2000)
        with self.assertRaisesRegex(sr.ReadError, "plans"):
            sr.read(figures(LIVE, ceiling=4000), plan, 2000)


class RunnerOutputTests(unittest.TestCase):
    """What a runner call yields: its report, or an error that stops the read."""

    @staticmethod
    def process(code=0, report=None, stderr=""):
        stdout = json.dumps({"type": "spsa-read", "report": report}) if report is not None else ""
        return subprocess.CompletedProcess(["colosseum-cli"], code, stdout, stderr)

    def test_a_sound_read_is_its_report(self):
        report = figures(QUIET)
        self.assertEqual(sr.interpret(self.process(report=report)), report)

    def test_an_inconsistent_run_stops_the_read(self):
        with self.assertRaisesRegex(sr.ReadError, "exited 3.*replay disagrees"):
            sr.interpret(self.process(3, stderr="worst deviation 2e-3"))
        report = figures(QUIET)
        report["integrity"]["worst_deviation"] = 2e-3
        with self.assertRaisesRegex(sr.ReadError, "replay disagrees"):
            sr.interpret(self.process(report=report))

    def test_other_refusals_and_schemas_stop_the_read(self):
        with self.assertRaisesRegex(sr.ReadError, "exited 2.*usage"):
            sr.interpret(self.process(2, stderr="--to 2300 is past the 2200 completed iterations"))
        with self.assertRaisesRegex(sr.ReadError, "exited 1.*cannot be read"):
            sr.interpret(self.process(1))
        with self.assertRaisesRegex(sr.ReadError, "schema"):
            sr.interpret(self.process(report=dict(figures(QUIET), schema="colosseum-spsa-read-v2")))

    def test_a_missing_runner_is_an_error(self):
        with self.assertRaisesRegex(sr.ReadError, "no runner"):
            sr.runner_read(pathlib.Path("no-such-runner"), pathlib.Path("."), 0, 10)


class ForecastScoringTests(unittest.TestCase):
    def test_a_forecast_is_scored_against_the_combined_sd(self):
        # A gain read 3 Elo from its forecast: outside twice the forecast's own
        # SD, inside twice the combined SD once the gain read's noise counts.
        calls = []

        def gain_over(lo, hi):
            calls.append((lo, hi))
            return {"elo": 10.0, "null_sd": 2.0}

        near = {"at": 200, "forecast": {"segment": [200, 400], "elo": 13.0, "sd": 0.2}}
        far = {"at": 200, "forecast": {"segment": [200, 400], "elo": 15.0, "sd": 0.2}}
        unplayed = {"at": 300, "forecast": {"segment": [300, 500], "elo": 1.0, "sd": 0.2}}
        empty = {"at": 400, "forecast": {"segment": [400, 400], "elo": 0.0, "sd": 0.0}}
        scored = sr.score_forecasts([near, far, unplayed, empty], 400, gain_over)
        self.assertEqual(calls, [(200, 400), (200, 400)])
        self.assertEqual(len(scored), 2)
        self.assertEqual(scored[0]["gain_read"], 10.0)
        self.assertEqual(scored[0]["gain_read_sd"], 2.0)
        self.assertGreater(scored[0]["combined_sd"], scored[0]["sd"])
        self.assertTrue(scored[0]["within_two_sd"])
        self.assertFalse(scored[1]["within_two_sd"])

    def test_three_forecasts_decide_whether_the_forecast_may_be_used(self):
        within = {"within_two_sd": True}
        self.assertIn("1 of 3", sr.forecast_status([within]))
        self.assertIn("may be used", sr.forecast_status([within] * 3))
        self.assertIn("outside", sr.forecast_status([within, {"within_two_sd": False}, within, within]))


# --------------------------------------------------------------------------
# the command line, with the runner replaced by synthetic figures

def write_schedule(directory: pathlib.Path, n: int = 4, ceiling: int = 3000) -> pathlib.Path:
    directory.mkdir(parents=True, exist_ok=True)
    plan = {"schedule": {"iterations": ceiling, "alpha": 0.601, "gamma": 0.102, "stability_constant": ceiling / 10.0},
            "r_end": 0.00155,
            "knobs": [{"name": f"K{i}", "min": 0, "max": 100, "c0": 8.0} for i in range(n)]}
    (directory / "spsa-schedule.json").write_text(json.dumps(plan), encoding="utf-8")
    return directory


class FakeRunner:
    """Stands in for runner_read: the window a read asks for, with the given z."""

    def __init__(self, z, completed=2000, **extra):
        self.z, self.completed, self.extra, self.calls = z, completed, extra, []

    def __call__(self, cli, run_dir, lo=None, hi=None, null_reps=sr.NULL_REPS):
        self.calls.append((lo, hi))
        if hi is None:
            hi, lo = self.completed, max(0, self.completed - 1000)
        if hi > self.completed:
            raise sr.ReadError(f"spsa read exited 2, a usage error: --to {hi} is past {self.completed}")
        return figures(self.z, at=hi, window=hi - lo, completed=self.completed, **self.extra)


class CommandLineTests(unittest.TestCase):
    """The reader as the wrapper runs it: --record, theta at a stop only, faults accepted."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        patcher = mock.patch.object(sr, "runner_version", lambda cli: "colosseum-cli test")
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def main(self, runner, *argv):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(sr, "runner_read", runner), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            code = sr.main([str(a) for a in argv])
        return code, out.getvalue(), err.getvalue()

    def read(self, directory, runner, *extra, at="2000"):
        args = [directory, "--record", "--json", *extra] + (["--at", at] if at else [])
        code, out, err = self.main(runner, *args)
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def test_theta_is_written_at_a_stop_and_by_the_maintainer_only(self):
        quiet = write_schedule(self.root / "quiet")
        result = self.read(quiet, FakeRunner(QUIET))
        self.assertEqual(result["verdict"], "STOP_QUIET")
        self.assertEqual(result["record"], "recorded")
        text = (quiet / "theta-2000.txt").read_text(encoding="utf-8")
        self.assertIn("setoption name K0 value 50", text)
        self.assertEqual(len(text.splitlines()), 4)
        self.assertTrue((quiet / "theta-2000.toml").read_text(encoding="utf-8").startswith("[engine.options]\nK0 = 50"))
        self.assertEqual(result["figures"]["runner_version"], "colosseum-cli test")
        rail = write_schedule(self.root / "rail")
        self.assertEqual(self.read(rail, FakeRunner([4.0, 0, 0, 0], centres=[98.0, 50, 50, 50]))["verdict"],
                         "STOP_RAIL")
        self.assertFalse((rail / "theta-2000.txt").exists())
        live = write_schedule(self.root / "live")
        self.assertEqual(self.read(live, FakeRunner(LIVE))["verdict"], "CONTINUE")
        self.assertFalse((live / "theta-2000.txt").exists())
        self.assertEqual(self.read(live, FakeRunner(LIVE), "--write-theta")["record"], "already recorded")
        self.assertTrue((live / "theta-2000.txt").is_file())

    def test_the_record_is_kept_once_and_scores_its_forecast(self):
        run = write_schedule(self.root / "record")
        first = self.read(run, FakeRunner(LIVE, completed=3000))
        self.assertEqual(sr.load_records(run)[0]["schema"], sr.SCHEMA)
        self.assertIn("verdict: CONTINUE", (run / "spsa-read.txt").read_text(encoding="utf-8"))
        with self.assertRaisesRegex(sr.ReadError, "different read"):
            sr.record(run, dict(first, verdict="STOP_QUIET"))
        # The forecast for 2,000-3,000 is the window at 3,000: no further runner call.
        runner = FakeRunner(LIVE, completed=3000, window_gain=(4.0, 1.5))
        at_ceiling = self.read(run, runner, at="3000")
        self.assertEqual(runner.calls, [(2000, 3000)])
        self.assertEqual(at_ceiling["verdict"], "STOP_CEILING")
        [scored] = at_ceiling["scored_forecasts"]
        self.assertEqual(scored["segment"], [2000, 3000])
        self.assertEqual((scored["gain_read"], scored["gain_read_sd"]), (4.0, 1.5))
        self.assertIn("1 of 3", at_ceiling["forecast_status"])
        # A segment that is not the window is read over its own span.
        runner = FakeRunner(LIVE, completed=3000)
        self.read(run, runner, "--window", "500", at="3000")
        self.assertEqual(runner.calls, [(2500, 3000), (2000, 3000)])

    def test_the_maintainer_accepts_a_fault_after_its_checkpoint(self):
        one_forfeit = {"engine_a": 1, "engine_b": 0, "time_losses_a": 1, "time_losses_b": 0, "infrastructure": 0}
        run = write_schedule(self.root / "forfeit")
        runner = FakeRunner(QUIET, faults=one_forfeit)

        def accept(reason):
            return self.main(runner, run, "--accept-faults", reason)[0]

        # Nothing to accept before the checkpoint has read the fault.
        self.assertEqual(accept("one time forfeit during a host update"), 2)
        self.assertEqual(self.read(run, runner)["verdict"], "FAULT")
        self.assertFalse((run / "theta-2000.txt").exists())
        self.assertEqual(self.read(run, runner)["record"], "already recorded")
        # The reason is required, in words.
        self.assertEqual(accept("ok"), 2)
        self.assertFalse((run / sr.ACCEPT_FILE).exists())
        self.assertEqual(accept("one time forfeit at iteration 19 during a host update; it moves no centre"), 0)
        acceptance = json.loads((run / sr.ACCEPT_FILE).read_text(encoding="utf-8"))
        self.assertEqual(acceptance["faults"], one_forfeit)
        self.assertEqual(acceptance["at"], 2000)
        # The same checkpoint now reads its real verdict, recorded after the FAULT.
        after = self.read(run, runner)
        self.assertEqual(after["verdict"], "STOP_QUIET")
        self.assertIn("fault acceptance", after["record"])
        self.assertIn("host update", after["faults_accepted"]["reason"])
        self.assertTrue((run / "theta-2000.txt").is_file())
        self.assertEqual([r["verdict"] for r in sr.load_records(run)], ["FAULT", "STOP_QUIET"])
        self.assertIn("accepted by the maintainer", (run / "spsa-read.txt").read_text(encoding="utf-8"))
        self.assertEqual(self.read(run, runner)["record"], "already recorded")
        # A read that is not a FAULT leaves nothing to accept.
        self.assertEqual(accept("a second acceptance with nothing new to accept"), 2)
        # A fault beyond the accepted counts is a FAULT again.
        beyond = FakeRunner(QUIET, faults=dict(one_forfeit, engine_a=2, time_losses_a=2))
        code, out, err = self.main(beyond, run, "--at", "2000", "--json")
        self.assertEqual(code, 0, err)
        again = json.loads(out)
        self.assertEqual(again["verdict"], "FAULT")
        self.assertEqual(again["faults_unaccepted"], {"engine_a": 2, "time_losses_a": 2})
        self.assertIsNone(again["faults_accepted"])

    def test_a_read_between_checkpoints_is_not_recorded(self):
        # The wrapper takes the record's last line as the tune's state, and
        # the first three recorded forecasts decide whether it may be used.
        live = write_schedule(self.root / "peek")
        runner = FakeRunner(LIVE, completed=2500)
        result = self.read(live, runner, at=None)
        self.assertEqual(runner.calls, [(None, None)])      # the runner's default window is the read's
        self.assertEqual(result["at"], 2500)
        self.assertEqual(result["verdict"], "INTERIM")
        self.assertIn("not recorded", result["record"])
        self.assertFalse((live / "spsa-read.jsonl").exists())
        self.assertFalse((live / "theta-2500.txt").exists())
        runner = FakeRunner(LIVE, completed=2500)
        self.assertEqual(self.read(live, runner, "--window", "600", at=None)["window"], [1900, 2500])
        self.assertEqual(runner.calls, [(None, None), (1900, 2500)])

    def test_an_error_exits_2(self):
        run = write_schedule(self.root / "bad")

        def inconsistent(*args, **kwargs):
            raise sr.ReadError("spsa read exited 3, the runner's replay disagrees with the run's own record")

        code, out, err = self.main(inconsistent, run, "--at", "2000")
        self.assertEqual(code, 2)
        self.assertIn("replay disagrees", err)
        self.assertEqual(out, "")
        code, _, err = self.main(FakeRunner(LIVE, completed=2200), run, "--at", "2300")
        self.assertEqual(code, 2)
        self.assertIn("past", err)
        self.assertFalse((run / "spsa-read.jsonl").exists())


# --------------------------------------------------------------------------
# agreement with the reads recorded for real tunes, by the runner on disk

TUNES = ["b67-spsa", "c64-spsa", "c85/smoke-run", "c86-spsa"]
PRESENT = [t for t in TUNES if (RESULTS / t / "spsa-read.jsonl").is_file()]
# A null SD from 40 re-draws has a relative SE of 1 / sqrt(2 * 39); two
# independent ones differ by sqrt(2) times that. Three of those SEs is the band.
NULL_BAND = 3.0 * math.sqrt(2.0) / math.sqrt(2.0 * (sr.NULL_REPS - 1))


def listing(directory: pathlib.Path) -> dict:
    return {str(p.relative_to(directory)): (p.stat().st_size, p.stat().st_mtime_ns) for p in directory.rglob("*")}


@unittest.skipUnless(PRESENT and sr.DEFAULT_CLI.is_file(), "the recorded tunes or the runner are not on disk")
class RecordedTuneAgreementTests(unittest.TestCase):
    """Each recorded checkpoint read again, never recorded: the verdict is the
    record's, every figure that does not depend on the null agrees to the
    record's rounding, and the null-dependent ones within sampling error."""

    FIXED = ["at", "ceiling", "run_status", "window", "coordinates_n", "familywise_line", "max_abs_z",
             "over_line", "excess", "excess_sd", "excess_line", "live", "floor", "forecast", "rails",
             "rail_candidates", "faults", "faults_unaccepted", "faults_accepted", "verdict",
             "clamped_over_one_percent", "forecast_status"]
    COORDINATE = ["name", "z", "elo_across_perturbation", "start", "theta", "arm_clamped_share", "rail",
                  "rail_candidate"]

    def test_every_recorded_checkpoint_reads_as_recorded(self):
        for tune in PRESENT:
            directory = RESULTS / tune
            before = listing(directory)
            for recorded in sr.load_records(directory):
                width = recorded["window"][1] - recorded["window"][0]
                with self.subTest(tune=tune, at=recorded["at"]):
                    new = sr.read_run(directory, sr.DEFAULT_CLI, recorded["at"], width, recorded["first"],
                                      recorded["every"], recorded.get("quiet_from", 0))
                    self.assertEqual(new["verdict"], recorded["verdict"])
                    # `completed` is the run's state when it was read, not a figure.
                    for key in self.FIXED:
                        self.assertEqual(new[key], recorded[key], key)
                    self.assertEqual(new["gain"]["elo"], recorded["gain"]["elo"])
                    self.assertEqual(len(new["coordinates"]), len(recorded["coordinates"]))
                    for got, old in zip(new["coordinates"], recorded["coordinates"]):
                        self.assertEqual({k: got[k] for k in self.COORDINATE}, {k: old[k] for k in self.COORDINATE})
                        self.assertAlmostEqual(got["centre"], old["centre"], delta=1e-9 * max(1.0, abs(old["centre"])))
                        self.assertAlmostEqual(got["perturbation"], old["perturbation"],
                                               delta=1e-12 * old["perturbation"])
                    self.assertLessEqual(abs(new["gain"]["null_sd"] / recorded["gain"]["null_sd"] - 1), NULL_BAND)
                    self.assertEqual(len(new["scored_forecasts"]), len(recorded["scored_forecasts"]))
                    for got, old in zip(new["scored_forecasts"], recorded["scored_forecasts"]):
                        for key in ("made_at", "segment", "forecast", "sd", "gain_read"):
                            self.assertEqual(got[key], old[key], key)
                        self.assertLessEqual(abs(got["gain_read_sd"] / old["gain_read_sd"] - 1), NULL_BAND)
                        # The verdict on a forecast may move only if the gain read lies
                        # within the null's sampling band of the 2 SD boundary.
                        miss = abs(got["gain_read"] - got["forecast"])
                        if not 2 * old["combined_sd"] * (1 - NULL_BAND) <= miss <= 2 * old["combined_sd"] * (1 + NULL_BAND):
                            self.assertEqual(got["within_two_sd"], old["within_two_sd"])
            self.assertEqual(listing(directory), before, f"{tune} changed under a read")


if __name__ == "__main__":
    unittest.main()
