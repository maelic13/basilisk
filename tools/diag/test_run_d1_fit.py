#!/usr/bin/env python3
"""The clock fit's queue on synthetic results: every outcome a night can bring, of both signs.

A fake wrapper writes the files the runner would leave, so a scenario runs the
whole queue with no engine and no game. Each scenario states the queue's verdict
and the runs it started, with their arms. The planted faults then break the
launcher one way at a time, and each must change at least one scenario.
"""

from __future__ import annotations

import contextlib
import io
import json
import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
LAUNCHER = ROOT / "tools" / "run_d1_fit.py"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "diag")]
import run_d1_fit as launcher_module  # noqa: E402

# The fit is finished and the engine's defaults have moved, so the launcher
# refuses to start it again; its rules are tested over the options it was run on.
LIVE_HEADER = launcher_module.surface_tool.HEADER
launcher_module.surface_tool.HEADER = ROOT / "tools" / "spsa_configs" / "d1_clock_options.h"

THETA = {"TmOptMult": 119, "TmFallAverage": 340, "TmFallMost": 1700, "TmSettleTo": 1901, "TmChanges": 205, "TmBehind": 88,
         "TmDeepen": 52}
SEEDS = {"TmOptMult": 110, "TmFallAverage": 301, "TmFallMost": 1728, "TmSettleTo": 1879, "TmChanges": 223, "TmBehind": 90,
         "TmDeepen": 50}
HELD = ["TmForm=1", "TmFallScore=144", "TmFallBase=2165"]
ARM_THETA = tuple(sorted([*HELD, *(f"{n}={v}" for n, v in THETA.items())]))
ARM_SEEDS = tuple(sorted([*HELD, *(f"{n}={v}" for n, v in SEEDS.items())]))
NO_FAULTS = {"engine_a": 0, "engine_b": 0, "time_losses_a": 0, "time_losses_b": 0, "infrastructure": 0}


def write(path: pathlib.Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")


# --------------------------------------------------------------------------
# what the runner and its wrappers leave behind

def tune_files(run_dir: pathlib.Path, verdict: str = "STOP_QUIET", at: int = 2000, theta: dict | None = None,
               text: str | None = None, completed: int | None = None, **_) -> None:
    """A tune's record at its last read, and its theta file unless `theta` is empty."""
    theta = THETA if theta is None else theta
    write(run_dir / "spsa-read.jsonl", json.dumps({
        "at": at, "completed": completed or at, "ceiling": 6000, "verdict": verdict, "faults": NO_FAULTS,
        "coordinates": [{"name": n, "theta": v, "arm_clamped_share": 0.0} for n, v in THETA.items()]}) + "\n")
    if theta:
        write(run_dir / f"theta-{at}.txt",
              text or "".join(f"setoption name {n} value {v}\n" for n, v in theta.items()))


def option_map(options: list[str]) -> dict:
    return {name: {"kind": "string", "value": value} for name, value in
            (o.split("=", 1) for o in ["Hash=64", "Threads=1", *options])}


def gate_files(run_dir: pathlib.Path, params: dict, status: str = "h1", pentanomial=(1, 4, 10, 18, 7), faults=None,
               finished: bool = True, lone_crash: bool = False, recorded=None, **_) -> None:
    """A finished SPRT's durable files; unfinished, what a killed one leaves."""
    write(run_dir / "resolved-config.json", {"engine_a": {"options": option_map(params["OptionsA"])},
                                             "engine_b": {"options": option_map(params["OptionsB"])}})
    if lone_crash:
        write(run_dir / "failed-games" / "20261219-031502-000-EngineCrash-d1-r77.txt", "EngineCrash (exit code: 1)\n")
    if not finished:
        write(run_dir / "run-record.json", {"command": "sprt", "status": "running"})
        return
    points = {0: ("0-1", "1-0"), 1: ("0-1", "1/2-1/2"), 2: ("1/2-1/2", "1/2-1/2"), 3: ("1-0", "1/2-1/2"), 4: ("1-0", "0-1")}
    games, pair = [], 0
    for bucket, count in enumerate(pentanomial):
        for _ in range(count):
            pair += 1
            for side, result in enumerate(points[bucket]):
                white, black = ("d1 (A)", "d1 (B)") if side == 0 else ("d1 (B)", "d1 (A)")
                games.append(f'[White "{white}"]\n[Black "{black}"]\n[Result "{result}"]\n[PairNumber "{pair}"]\n'
                             f'[ColosseumSample "official"]\n\n1. e4 {result}\n')
    write(run_dir / "games.pgn", "\n".join(games))
    write(run_dir / "run-record.json", {
        "command": "sprt", "status": "completed", "progress": {"fields": [{"label": "players", "value": "d1 (A) vs. d1 (B)"}]},
        "official_sample": {"scored_games": 2 * pair, "pentanomial": list(recorded or pentanomial)}})
    write(run_dir / "result.json", {
        "status": status,
        "design": {"parameters": {"model": "normalized", "elo0": -10.0, "elo1": 0.0, "alpha": 0.05, "beta": 0.05},
                   "max_pairs": params["MaxPairs"]},
        "schedule": {"cancelled": False, "invalid_pair": None, "official_pairs": [{"pair_id": i + 1} for i in range(pair)],
                     "faults": {**NO_FAULTS, **(faults or {})},
                     "statistics": {"decision": {"h1": "accept-h1", "h0": "accept-h0", "inconclusive": "continue"}[status]}}})


GAIN, LOSS = (1, 4, 10, 18, 7), (7, 18, 10, 4, 1)
CAP_GAIN, CAP_LOSS = (100, 1200, 3200, 1390, 110), (130, 1500, 3100, 1180, 90)
RAIL = {"verdict": "STOP_RAIL", "exit": 1}
H1, H0 = {"status": "h1", "pentanomial": GAIN}, {"status": "h0", "pentanomial": LOSS}
TUNE, GATE, GATE_SEEDS = ("d1-tune", ()), ("d1-gate", ARM_THETA), ("d1-gate-seeds", ARM_SEEDS)

# name: (the tune's files, the gate's, the seeds' gate's, the verdict's start, the runs started)
SCENARIOS = {
    "quiet stop, H1 with a gain": ({}, H1, None, "ADOPT theta", [TUNE, GATE]),
    "ceiling stop": ({"verdict": "STOP_CEILING", "at": 6000}, H1, None, "ADOPT theta", [TUNE, GATE]),
    "the maintainer's stop": ({"verdict": "CONTINUE", "at": 3000}, H1, None, "ADOPT theta", [TUNE, GATE]),
    "rail": ({**RAIL, "theta": {}}, H1, None, "HALT", [TUNE]),
    "rail with a theta beside it": ({"verdict": "STOP_RAIL"}, H1, None, "HALT", [TUNE]),
    "fault": ({"verdict": "FAULT", "theta": {}, "exit": 1}, H1, None, "HALT", [TUNE]),
    "pause": ({"verdict": "CONTINUE", "theta": {}}, H1, None, "HALT", [TUNE]),
    "the tune wrapper failed after its stop": ({"exit": 1}, H1, None, "HALT", [TUNE]),
    "a queue started again after a tune whose wrapper failed": ({"already": True, "exit": 1}, H1, None, "HALT", []),
    "a queue started again after a finished tune": ({"already": True}, H1, None, "ADOPT theta", [GATE]),
    "a queue started again after a rail": ({"already": True, "verdict": "STOP_RAIL", "theta": {}}, H1, None, "HALT", []),
    "no read": ({"missing": True, "exit": 1}, H1, None, "HALT", [TUNE]),
    "a stop with no theta file": ({"theta": {}}, H1, None, "HALT", [TUNE]),
    "theta short of a name": ({"theta": {n: v for n, v in THETA.items() if n != "TmDeepen"}}, H1, None, "HALT", [TUNE]),
    "theta past a range": ({"theta": {**THETA, "TmBehind": 101}, "record": {"TmBehind": 101}}, H1, None, "HALT", [TUNE]),
    "theta not a whole number": ({"text": "".join(f"setoption name {n} value {v}.5\n" for n, v in THETA.items())},
                                 H1, None, "HALT", [TUNE]),
    "theta not the recorded centres": ({"theta": {**THETA, "TmOptMult": 120}}, H1, None, "HALT", [TUNE]),
    "a read off the registered checkpoints": ({"at": 60}, H1, None, "HALT", [TUNE]),
    "H0 with a loss, then the seeds at H1": ({}, H0, H1, "ADOPT seeds", [TUNE, GATE, GATE_SEEDS]),
    "H0, then the seeds at H0": ({}, H0, H0, "RETURN TO RESEARCH", [TUNE, GATE, GATE_SEEDS]),
    "H0, then the seeds at the cap": ({}, H0, {"status": "inconclusive", "pentanomial": CAP_LOSS}, "ADOPT seeds",
                                      [TUNE, GATE, GATE_SEEDS]),
    "the cap with a gain": ({}, {"status": "inconclusive", "pentanomial": CAP_GAIN}, None, "ADOPT theta", [TUNE, GATE]),
    "the cap with a loss": ({}, {"status": "inconclusive", "pentanomial": CAP_LOSS}, None, "ADOPT theta", [TUNE, GATE]),
    "no decision before the cap": ({}, {"status": "inconclusive", "pentanomial": GAIN}, None, "HALT", [TUNE, GATE]),
    "H1 with a time loss by arm A": ({}, {**H1, "faults": {"engine_a": 1, "time_losses_a": 1}}, None, "HALT", [TUNE, GATE]),
    "H0 with a time loss by arm A": ({}, {**H0, "faults": {"engine_a": 1, "time_losses_a": 1}}, H1, "HALT", [TUNE, GATE]),
    "the cap with one time loss by arm B": ({}, {"status": "inconclusive", "pentanomial": CAP_GAIN,
                                                 "faults": {"engine_b": 1, "time_losses_b": 1}}, None, "ADOPT theta",
                                            [TUNE, GATE]),
    "a crash": ({}, {**H1, "faults": {"engine_b": 1}}, None, "HALT", [TUNE, GATE]),
    "an infrastructure fault": ({}, {**H1, "faults": {"infrastructure": 1}}, None, "HALT", [TUNE, GATE]),
    "a killed gate": ({}, {"finished": False, "lone_crash": True, "exit": 1}, None, "HALT", [TUNE, GATE]),
    "a gate killed once and resumed to H1": ({}, {**H1, "lone_crash": True}, None, "ADOPT theta", [TUNE, GATE]),
    "a gate refused before its first game": ({}, {"missing": True, "exit": 1}, None, "HALT", [TUNE, GATE]),
    "the PGN disagrees with the runner": ({}, {**H1, "recorded": LOSS}, None, "HALT", [TUNE, GATE]),
    "the seeds' gate with a time loss": ({}, H0, {**H1, "faults": {"engine_a": 1, "time_losses_a": 1}}, "HALT",
                                         [TUNE, GATE, GATE_SEEDS]),
}


def play(module: types.ModuleType, scenario: str, results: pathlib.Path) -> tuple[str, list]:
    """The queue's verdict line and the runs it started, (directory, arm A) each."""
    tune, gate, gate_seeds, _, _ = SCENARIOS[scenario]
    runs = []

    def fake_wrapper(script: str, params: dict, switches: list[str]) -> int:
        run_dir = pathlib.Path(params["Dir"])
        runs.append((run_dir.name, tuple(sorted(params.get("OptionsA", [])))))
        files = {"d1-tune": tune, "d1-gate": gate, "d1-gate-seeds": gate_seeds}[run_dir.name]
        if not files.get("missing"):
            if script == "spsa_colosseum.ps1":
                tune_files(run_dir, **files)
                if "record" in files:  # a recorded centre the theta file agrees with
                    path = run_dir / "spsa-read.jsonl"
                    read = json.loads(path.read_text(encoding="utf-8"))
                    for c in read["coordinates"]:
                        c["theta"] = files["record"].get(c["name"], c["theta"])
                    write(path, json.dumps(read) + "\n")
            else:
                gate_files(run_dir, params, **files)
        return files.get("exit", 0)

    module.wrapper, module.wait_idle = fake_wrapper, lambda minutes=30: None
    launcher = module.Launcher(module.load_surface(), False, results)
    for name in module.SMOKES:
        launcher.record_pass(name, "synthetic")
    if tune.get("already"):
        tune_files(launcher.tune_dir, **tune)
        write(launcher.tune_dir / "launcher-exit.json", {"exit": tune.get("exit", 0)})
    module.run_queue(launcher)
    lines = (results / "d1-fit" / "queue-verdict.txt").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1, lines
    return lines[0], runs


def verdict_of(line: str) -> str:
    return line.split(": ", 1)[1]


def wrong_scenarios(module: types.ModuleType, names=None) -> list[str]:
    wrong = []
    for name in names or SCENARIOS:
        with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            line, runs = play(module, name, pathlib.Path(scratch))
        if not verdict_of(line).startswith(SCENARIOS[name][3]) or runs != SCENARIOS[name][4]:
            wrong.append(f"{name}: {line}; started {[r[0] for r in runs]}")
    return wrong


def broken(old: str, new: str) -> types.ModuleType:
    """The launcher with one exact replacement in its source."""
    source = LAUNCHER.read_text(encoding="utf-8")
    assert source.count(old) == 1, f"{source.count(old)} places hold {old!r}"
    module = types.ModuleType("run_d1_fit_broken")
    module.__file__ = str(LAUNCHER)
    sys.modules[module.__name__] = module
    exec(compile(source.replace(old, new), str(LAUNCHER), "exec"), module.__dict__)
    return module


# name: (the source, its replacement)
PLANTED = {
    "H0 read as an adoption": ('"CAP": "ADOPT theta", "H0": None}', '"CAP": "ADOPT theta", "H0": "ADOPT theta"}'),
    "the cap read as H0": ('"inconclusive": "CAP"}[status]', '"inconclusive": "H0"}[status]'),
    "the arms exchanged": ("self.colosseum(run_dir, self.surface.options(vector), [], seed",
                           "self.colosseum(run_dir, [], self.surface.options(vector), seed"),
    "a SET line dropped from arm A": ('return [f"{n}={v}" for n, v in self.held] +', 'return [f"{n}={v}" for n, v in self.held[:-1]] +'),
    "the gate started after a rail": ('"STOP_CEILING", "STOP_MAINTAINER")\nSMOKES', '"STOP_CEILING", "STOP_MAINTAINER", "STOP_RAIL")\nSMOKES'),
    "gate-seeds started after H1": ('return {"H1": "ADOPT theta", "CAP": "ADOPT theta"', 'return {"H1": None, "CAP": "ADOPT theta"'),
    "the seeds' H0 read as an adoption": ('"H0": "RETURN TO RESEARCH"}', '"H0": "ADOPT seeds"}'),
    "theta in the seeds' gate": ("self.play_gate(self.gate_seeds_dir, SEEDS[\"gate-seeds\"], self.surface.seeds,",
                                 "self.play_gate(self.gate_seeds_dir, SEEDS[\"gate-seeds\"], theta,"),
    "the seeds in theta's gate": ('self.play_gate(self.gate_dir, SEEDS["gate"], theta, note)',
                                  'self.play_gate(self.gate_dir, SEEDS["gate"], self.surface.seeds, note)'),
    "a pause taken for the maintainer's stop": ('if read["verdict"] == "CONTINUE" and (run_dir', 'if read["verdict"] == "CONTINUE" or (run_dir'),
    "theta's range unread": ("if not low <= value <= high:", "if False:"),

    "theta not held against the record": ('if theta != {c["name"]: c["theta"] for c in read["coordinates"]}:', "if False:"),
    "the tune wrapper's exit unread": ("    if code != 0:\n        raise Halt(f\"the tune wrapper", "    if False:\n        raise Halt(f\"the tune wrapper"),
    "any checkpoint taken": ('if read["ceiling"] != CEILING or at not in', 'if read["ceiling"] != CEILING and at not in'),
    "arm A's time losses unread": ('    if faults["time_losses_a"]:', "    if False:"),
    "arm B's time losses halt": ('    if 100.0 * faults["time_losses_b"] > TIME_LOSS_CEILING * games:', '    if faults["time_losses_b"]:'),
    "crashes unread": ("    if other:\n", "    if False:\n"),
    "infrastructure faults unread": ('    if faults["infrastructure"]:', "    if False:"),
    "an unfinished gate taken for the cap": ('if status == "inconclusive" and pairs != max_pairs:', "if False:"),
    "the recount unread": ('if not counted["comparable"] or not counted["agrees"]:', "if False:"),
}


class QueueTests(unittest.TestCase):
    def test_every_outcome_takes_its_branch(self):
        self.assertEqual(wrong_scenarios(launcher_module), [])

    def test_every_planted_fault_is_caught(self):
        for name, (old, new) in PLANTED.items():
            with self.subTest(name):
                self.assertTrue(wrong_scenarios(broken(old, new)), "no scenario noticed")

    def test_a_finished_queue_is_read_and_not_replayed(self):
        with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
            results = pathlib.Path(scratch)
            first, _ = play(launcher_module, "H0, then the seeds at H0", results)
            again, runs = play(launcher_module, "H0, then the seeds at H0", results)
        self.assertEqual(verdict_of(first), verdict_of(again))
        self.assertEqual(runs, [])

    def test_the_verdict_line_carries_the_estimates_of_both_signs(self):
        with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
            line, _ = play(launcher_module, "H0 with a loss, then the seeds at H1", pathlib.Path(scratch))
        self.assertRegex(line, r"theta's gate H0, -\d+\.\d Elo over 80 games; the seeds' gate H1, \+\d+\.\d Elo over 80 games")


class ThetaTests(unittest.TestCase):
    def test_theta_is_the_seven_names_once_each_whole_and_in_range(self):
        surface = launcher_module.load_surface()
        whole = [f"setoption name {n} value {v}" for n, v in THETA.items()]
        cases = {"holds": whole[1:], "twice": [*whole, whole[0]], "not the surface's": [*whole, "setoption name TmForm value 1"],
                 "whole number": [*whole[1:], "setoption name TmOptMult value 119.4"],
                 "outside": [*whole[1:], "setoption name TmOptMult value 201"], "is missing": None}
        with tempfile.TemporaryDirectory() as scratch:
            path = pathlib.Path(scratch) / "theta-2000.txt"
            write(path, "\n".join(whole) + "\n")
            self.assertEqual(launcher_module.parse_theta(path, surface), THETA)
            for reason, lines in cases.items():
                path.unlink()
                if lines is not None:
                    write(path, "\n".join(lines) + "\n")
                with self.subTest(reason), self.assertRaisesRegex(launcher_module.Halt, reason):
                    launcher_module.parse_theta(path, surface)
                write(path, "")


class ConditionTests(unittest.TestCase):
    def launcher(self, scratch: str, dry_run: bool = False):
        return launcher_module.Launcher(launcher_module.load_surface(), dry_run, pathlib.Path(scratch))

    def test_the_tune_refuses_without_each_smoke(self):
        for missing in launcher_module.SMOKES:
            with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
                launcher = self.launcher(scratch)
                for name in launcher_module.SMOKES:
                    if name != missing:
                        launcher.record_pass(name, "synthetic")
                with self.assertRaisesRegex(launcher_module.Refused, missing):
                    launcher.tune()

    def test_a_pass_on_another_binary_or_surface_does_not_count(self):
        with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
            launcher = self.launcher(scratch)
            launcher.record_pass("ends", "synthetic")
            self.assertTrue(launcher.passed("ends"))
            path = launcher.smoke_dir / "ends.pass.json"
            record = json.loads(path.read_text(encoding="utf-8"))
            for key in ("binary_sha256", "surface_sha256"):
                write(path, {**record, key: "0" * 64})
                self.assertFalse(launcher.passed("ends"), key)
            other = launcher.surface._replace(digest="0" * 64)
            self.assertNotEqual(launcher_module.Launcher(other, False, pathlib.Path(scratch)).smoke_dir, launcher.smoke_dir)

    def test_beside_takes_the_adopted_vector(self):
        for scenario, vector in (("quiet stop, H1 with a gain", THETA), ("H0 with a loss, then the seeds at H1", SEEDS)):
            with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
                play(launcher_module, scenario, pathlib.Path(scratch))
                self.assertEqual(self.launcher(scratch).adopted(), vector)
        with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
            play(launcher_module, "H0, then the seeds at H0", pathlib.Path(scratch))
            with self.assertRaises(launcher_module.Halt):
                self.launcher(scratch).adopted()

    def beside(self, scratch: str, faults: dict | None = None, short: int = 0, where: str = "d1-ltc") -> tuple[str, list]:
        """The reads beside an adoption over a fake wrapper's files: what they printed and what
        they played. `faults` and `short`, the games missing, fall on the run named `where`."""
        calls = []

        def fake_wrapper(script, params, switches):
            calls.append(params)
            run_dir = pathlib.Path(params["Dir"])
            gate_files(run_dir, {**params, "MaxPairs": 0}, pentanomial=(20, 250, 480, 235, 15))
            hit = run_dir.name == where
            write(run_dir / "result.json", {"status": "completed", "games_completed": params["Games"] - (short if hit else 0),
                                            "faults": {**NO_FAULTS, **((faults or {}) if hit else {})}})
            return 0
        launcher_module.wrapper, out = fake_wrapper, io.StringIO()
        with contextlib.redirect_stdout(out):
            self.launcher(scratch).beside()
        return out.getvalue(), calls

    def test_beside_is_the_adopted_clock_at_the_longer_control_and_at_the_shortest_period(self):
        with tempfile.TemporaryDirectory() as scratch:
            with contextlib.redirect_stdout(io.StringIO()):
                play(launcher_module, "quiet stop, H1 with a gain", pathlib.Path(scratch))
            text, calls = self.beside(scratch)
            self.assertIn("the adoption stands", text)
            self.assertIn("SAFE", text)
            self.assertEqual([(c["BaseMs"], c["IncrementMs"], c.get("MovesPerPeriod"), c["Games"]) for c in calls],
                             [(10000, 100, None, 2000), (1000, 0, 40, 1000)])
            for call in calls:
                self.assertEqual((tuple(sorted(call["OptionsA"])), call["OptionsB"]), (ARM_THETA, []))
        loss = {"faults": {"engine_a": 1, "time_losses_a": 1}}
        for changes in (loss, {"faults": {"engine_a": 1}}, {"short": 2}, {**loss, "where": "d1-40x1"},
                        {"short": 2, "where": "d1-40x1"}):
            with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
                play(launcher_module, "quiet stop, H1 with a gain", pathlib.Path(scratch))
                with self.subTest(changes), self.assertRaises(launcher_module.Halt):
                    self.beside(scratch, **changes)

    def test_a_stopped_run_is_resumed_and_a_finished_one_is_not_replayed(self):
        with tempfile.TemporaryDirectory() as scratch:
            with contextlib.redirect_stdout(io.StringIO()):
                play(launcher_module, "quiet stop, H1 with a gain", pathlib.Path(scratch))
            stopped = pathlib.Path(scratch) / "d1-ltc" / "result.json"
            write(stopped, {"status": "cancelled", "games_completed": 700, "faults": NO_FAULTS})
            _, calls = self.beside(scratch)
            self.assertEqual([pathlib.Path(c["Dir"]).name for c in calls], ["d1-ltc", "d1-40x1"])
            _, calls = self.beside(scratch)
            self.assertEqual(calls, [])

    def test_beside_holds_the_adoption_only_below_zero(self):
        for elo, error, held in ((-9.0, 8.5, True), (-8.0, 8.5, False), (0.0, 8.5, False), (9.0, 8.5, False)):
            self.assertEqual(launcher_module.ltc_verdict({"elo": elo, "elo_error": error}).startswith("HELD"), held, elo)

    def test_a_run_file_that_lost_a_line_is_refused(self):
        surface = launcher_module.load_surface()
        path = launcher_module.surface_tool.COLOSSEUM / launcher_module.surface_tool.D1_RUN_NAME
        launcher_module.check_run_file(path, surface)
        text = path.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as scratch:
            for option in ('"TmForm=1", ', ', "TmFallBase=2165"', '"Hash=64", '):
                self.assertEqual(text.count(option), 1)
                lost = pathlib.Path(scratch) / "lost.run.toml"
                write(lost, text.replace(option, ""))
                with self.assertRaisesRegex(launcher_module.Refused, "RUN FILE MISMATCH"):
                    launcher_module.check_run_file(lost, surface)


class FinishedFitTests(unittest.TestCase):
    def test_the_engine_as_it_is_now_is_refused(self):
        with mock.patch.object(launcher_module.surface_tool, "HEADER", LIVE_HEADER), \
                self.assertRaisesRegex(launcher_module.Refused, "SURFACE"):
            launcher_module.load_surface()


class SmokeTests(unittest.TestCase):
    def setUp(self):
        self.surface = launcher_module.load_surface()

    def test_the_ends_are_every_end_and_the_two_corners(self):
        launcher = launcher_module.Launcher(self.surface, True)
        matches = launcher.end_matches()
        self.assertEqual(len(matches), 16)
        self.assertEqual(sum(games for _, _, games in matches), 620)
        for name, seed, low, high in self.surface.fitted:
            moved = [v[name] for label, v, _ in matches[:14] if v != {**v, name: seed}]
            self.assertEqual(moved, [low, high], name)
        self.assertEqual(matches[14][1], {"TmOptMult": 200, "TmFallAverage": 1500, "TmFallMost": 3000, "TmSettleTo": 2900,
                                          "TmChanges": 500, "TmBehind": 0, "TmDeepen": 100})
        self.assertEqual(matches[15][1], {"TmOptMult": 50, "TmFallAverage": 0, "TmFallMost": 1000, "TmSettleTo": 900,
                                          "TmChanges": 50, "TmBehind": 100, "TmDeepen": 20})

    def match(self, run_dir: pathlib.Path, **changes) -> None:
        options = {"OptionsA": ["TmForm=1"], "OptionsB": [], "MaxPairs": 0}
        gate_files(run_dir, options, pentanomial=(0, 0, 2, 0, 0))
        write(run_dir / "result.json", {"status": "completed", "games_completed": 4, "faults": NO_FAULTS,
                                        "games": [{"termination": "Checkmate"}] * 4, **changes})

    def test_an_end_fails_on_any_fault_by_either_side(self):
        with tempfile.TemporaryDirectory() as scratch:
            run_dir = pathlib.Path(scratch) / "end"
            self.match(run_dir)
            launcher_module.match_clean(run_dir, 4, ["TmForm=1"], [])
            for changes in ({"faults": {**NO_FAULTS, "engine_a": 1, "time_losses_a": 1}},
                            {"faults": {**NO_FAULTS, "engine_b": 1, "time_losses_b": 1}},
                            {"faults": {**NO_FAULTS, "infrastructure": 1}},
                            {"games": [{"termination": "Checkmate"}] * 3 + [{"termination": "TimeForfeit"}]},
                            {"games": [{"termination": "IllegalMove"}] * 4},
                            {"status": "cancelled"}, {"games_completed": 3}):
                self.match(run_dir, **changes)
                with self.subTest(changes), self.assertRaises(launcher_module.Halt):
                    launcher_module.match_clean(run_dir, 4, ["TmForm=1"], [])
            self.match(run_dir)
            with self.assertRaises(launcher_module.Halt):
                launcher_module.match_clean(run_dir, 4, ["TmForm=1", "TmOptMult=200"], [])

    def tune_smoke(self, verdict="STOP_QUIET", clamp=0.0, faults=None, options=None) -> None:
        """The launcher's tune-smoke over a fake wrapper's files."""
        def fake_wrapper(script, params, switches):
            run_dir = pathlib.Path(params["Dir"])
            write(run_dir / "spsa-read.jsonl", json.dumps({
                "at": 60, "completed": 60, "ceiling": 60, "verdict": verdict, "faults": {**NO_FAULTS, **(faults or {})},
                "coordinates": [{"name": n, "theta": v, "arm_clamped_share": clamp} for n, v in SEEDS.items()]}) + "\n")
            write(run_dir / "resolved-config.json", {"engine": {"options": option_map(HELD if options is None else options)}})
            return 0
        saved = launcher_module.wrapper
        launcher_module.wrapper = fake_wrapper
        try:
            with tempfile.TemporaryDirectory() as scratch, contextlib.redirect_stdout(io.StringIO()):
                launcher = launcher_module.Launcher(self.surface, False, pathlib.Path(scratch))
                launcher.tune_smoke()
                self.assertTrue(launcher.passed("tune-smoke"))
        finally:
            launcher_module.wrapper = saved

    def test_the_tune_smoke_fails_on_a_fault_a_clamp_or_a_lost_option(self):
        self.tune_smoke()
        self.tune_smoke(verdict="STOP_CEILING")
        for changes in ({"verdict": "FAULT"}, {"faults": {"time_losses_b": 1}}, {"clamp": 0.01667}, {"options": HELD[1:]}):
            with self.subTest(changes), self.assertRaises(launcher_module.Halt):
                self.tune_smoke(**changes)

    def test_the_wire_fails_when_either_path_is_dead(self):
        with contextlib.redirect_stdout(io.StringIO()):
            launcher_module.check_wire({"gate": 0.58, "tune": 0.60})
            for ratios in ({"gate": 1.0, "tune": 0.6}, {"gate": 0.6, "tune": 0.75}, {"gate": float("nan"), "tune": 0.6}):
                with self.assertRaises(launcher_module.Halt):
                    launcher_module.check_wire(ratios)

    def test_time_is_read_on_own_moves_one_to_twenty(self):
        # Knights out and back: 25 moves a side. Arm A takes 40 ms on its moves 1
        # to 20 and 400 after them; arm B 100 ms throughout.
        moves = ["Nf3", "Nf6", "Ng1", "Ng8"]
        text = ['[White "d1 (A)"]', '[Black "d1 (B)"]', '[Result "1/2-1/2"]', '[TimeControl "60+0.03"]', ""]
        for ply in range(50):
            spent = 100 if ply % 2 else 40 if ply // 2 < 20 else 400
            text.append(f"{moves[ply % 4]} {{s=10 d=9 t={spent}ms h=0ms n=1000}}")
        with tempfile.TemporaryDirectory() as scratch:
            pgn = pathlib.Path(scratch) / "games.pgn"
            write(pgn, "\n".join([*text, "1/2-1/2", ""]))
            self.assertAlmostEqual(launcher_module.own_move_ms(pgn, "(A)"), 40.0)
            self.assertAlmostEqual(launcher_module.own_move_ms(pgn, "(B)"), 100.0)
            self.assertAlmostEqual(launcher_module.own_move_ms(pgn, "d1"), 70.0)


if __name__ == "__main__":
    unittest.main()
