import argparse
import contextlib
import io
import itertools
import json
import pathlib
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import cohort_read  # noqa: E402
import run_c45_node  # noqa: E402

BASE = 1_900_000.0
OFFSETS = [1.0000, 1.0015, 0.9988, 1.0006]


def config(engines=14, mode="gain", arms=("a", "b")):
    return {
        "schema": cohort_read.SCHEMA, "label": "t", "engines": engines, "foreign_cpus": 1.6,
        "cpus": list(range(4, 32, 2))[:engines] if engines > 1 else [30],
        "arms": [{"name": n, "builds": [{"sha256": f"{n}{i}"} for i in range(4)]} for n in arms],
        "contrasts": [{"name": "read", "base": arms[0], "cand": arms[1], "mode": mode}],
    }


def records(cfg, delta=0.0, wobble=None, foreign=None, tree=None):
    out = []
    for cycle in range(1, cohort_read.CYCLES + 1):
        for p in cohort_read.cycle_plan(cfg, cycle):
            scale = 1.0 + (delta / 100.0 if p["arm"] == cfg["arms"][1]["name"] else 0.0)
            level = (wobble or {}).get((p["arm"], cycle), 1.0)
            out.append({"kind": "reading", "cycle": cycle, **p, "sha256": f"{p['arm']}{p['build']}",
                        "nps": BASE * OFFSETS[p["build"]] * scale * level, "nodes": 30_000_000,
                        "tree": (tree or {}).get(p["arm"], "t0"), "early_ends": 0})
        out.append({"kind": "cycle", "cycle": cycle, "foreign_cpus": (foreign or {}).get(cycle, 0.2),
                    "busy_processes": []})
    return out


class PlanTest(unittest.TestCase):
    def test_every_build_every_cycle_and_cores_swap(self):
        cfg = config()
        for cycle in range(1, 7):
            plan = cohort_read.cycle_plan(cfg, cycle)
            self.assertEqual(len(plan), 14)
            self.assertEqual(len({p["cpu"] for p in plan}), 14)
            for arm in ("a", "b"):
                mine = [p for p in plan if p["arm"] == arm]
                self.assertEqual(len(mine), 7)
                self.assertEqual({p["build"] for p in mine}, {0, 1, 2, 3})
            nxt = cohort_read.cycle_plan(cfg, cycle + 1)
            for p, q in zip(plan, nxt):
                self.assertEqual(p["cpu"], q["cpu"])
                self.assertNotEqual(p["arm"], q["arm"])

    def test_single_engine_reads_each_build_once(self):
        cfg = config(engines=1, arms=("a", "b", "c"))
        plan = cohort_read.cycle_plan(cfg, 1)
        self.assertEqual(len(plan), 12)
        self.assertEqual(sorted((p["arm"], p["build"]) for p in plan),
                         sorted((a, i) for a in "abc" for i in range(4)))


class DecisionTest(unittest.TestCase):
    def test_null_admitted_at_zero(self):
        cfg = config(mode="null")
        report = cohort_read.analyse(cfg, records(cfg))
        self.assertEqual(report["contrasts"][0]["verdict"], "ADMITTED")

    def test_null_refused_off_zero(self):
        cfg = config(mode="null")
        for delta in (-1.5, 1.5):
            report = cohort_read.analyse(cfg, records(cfg, delta=delta))
            self.assertEqual(report["contrasts"][0]["verdict"], "NOT_ADMITTED", delta)

    def test_gain_rules(self):
        cfg = config(mode="gain")
        big = cohort_read.analyse(cfg, records(cfg, delta=2.0))["contrasts"][0]
        self.assertEqual((big["verdict"], big["loaded_rule"]), ("ACCEPT", "MET"))
        small = cohort_read.analyse(cfg, records(cfg, delta=0.7))["contrasts"][0]
        self.assertEqual((small["verdict"], small["loaded_rule"]), ("ACCEPT", "NOT_MET"))
        loss = cohort_read.analyse(cfg, records(cfg, delta=-2.0))["contrasts"][0]
        self.assertEqual((loss["verdict"], loss["loaded_rule"]), ("NO_CHANGE", "NOT_MET"))
        self.assertAlmostEqual(big["delta_percent"], 2.0, places=6)

    def test_no_regression(self):
        cfg = config(mode="no-regression")
        self.assertEqual(cohort_read.analyse(cfg, records(cfg, delta=-2.0))["contrasts"][0]["verdict"], "FAIL")
        self.assertEqual(cohort_read.analyse(cfg, records(cfg, delta=0.0))["contrasts"][0]["verdict"], "PASS")

    def test_guard(self):
        cfg = config(engines=1, mode="guard")
        held = cohort_read.analyse(cfg, records(cfg, delta=0.0))["contrasts"][0]
        self.assertEqual(held["verdict"], "GUARD_HELD")
        lost = cohort_read.analyse(cfg, records(cfg, delta=-0.3))["contrasts"][0]
        self.assertEqual(lost["verdict"], "GUARD_FAILED")  # small, but resolved
        deep = cohort_read.analyse(cfg, records(cfg, delta=-0.8))["contrasts"][0]
        self.assertEqual(deep["verdict"], "GUARD_FAILED")
        gain = cohort_read.analyse(cfg, records(cfg, delta=1.0))["contrasts"][0]
        self.assertEqual(gain["verdict"], "GUARD_HELD")

    def test_disturbance(self):
        cfg = config(mode="null")
        two = {("a", 2): 1.03, ("a", 5): 0.97}
        self.assertEqual(cohort_read.analyse(cfg, records(cfg, wobble=two))["contrasts"][0]["verdict"], "ADMITTED")
        three = {**two, ("b", 1): 1.02, ("b", 3): 1.02, ("b", 4): 0.98}
        self.assertEqual(cohort_read.analyse(cfg, records(cfg, wobble=three))["contrasts"][0]["verdict"],
                         "REPEAT_READ")
        host = cohort_read.analyse(cfg, records(cfg, foreign={1: 3.0, 2: 2.0, 3: 1.7}))
        self.assertEqual(host["host_disturbed_cycles"], [1, 2, 3])
        self.assertEqual(host["contrasts"][0]["verdict"], "REPEAT_READ")

    def test_tree_mismatch_is_reported(self):
        cfg = config()
        report = cohort_read.analyse(cfg, records(cfg, tree={"b": "t1"}))
        self.assertIn("TREES DIFFER", cohort_read.render(report))

    def test_wrong_binary_refused(self):
        cfg = config()
        recs = records(cfg)
        recs[0]["sha256"] = "zz"
        with self.assertRaises(cohort_read.nps_read.ArchiveError):
            cohort_read.analyse(cfg, recs)


class CountTest(unittest.TestCase):
    def test_counted_nodes(self):
        limit = ["info depth 13 seldepth 20 score cp 30 nodes 66681 nps 1 time 2 pv e2e4\n", "bestmove e2e4\n"]
        self.assertEqual(cohort_read.counted_nodes(limit, 150000, 100), (150000, False))
        mate = ["info depth 3 score mate 1 nodes 812 nps 1 time 1 pv h5f7\n", "bestmove h5f7\n"]
        self.assertEqual(cohort_read.counted_nodes(mate, 150000, 100), (812, True))
        cap = ["info depth 100 score cp 0 nodes 9000 nps 1 time 1 pv a1a2\n", "bestmove a1a2\n"]
        self.assertEqual(cohort_read.counted_nodes(cap, 150000, 100), (9000, True))


FENS = ["r7/4kp1P/pR1Rb3/P5p1/2r1p1P1/1pP5/1P6/2KB4 b - - 2 26", "8/8/7k/4P3/4q3/6Q1/6PK/8 w - - 3 59"]

# A UCI engine that reports one completed iteration short of its limit and
# writes every command it was sent to the file it is given.
FAKE_ENGINE = """
import sys
with open(sys.argv[1], "a") as log:
    for line in sys.stdin:
        log.write(line)
        log.flush()
        words = line.split()
        if words[0] == "uci":
            print("uciok", flush=True)
        elif words[0] == "isready":
            print("readyok", flush=True)
        elif words[0] == "go":
            print(f"info depth 12 score cp 5 nodes {int(words[2]) - 1000} pv e2e4", flush=True)
            print("bestmove e2e4", flush=True)
        elif words[0] == "quit":
            break
"""


class WorkloadTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = pathlib.Path(directory.name)
        self.set = self.dir / "nps_positions_v1.jsonl"
        self.set.write_text("".join(json.dumps({"fen": f, "band": "45+"}) + "\n" for f in FENS),
                            encoding="utf-8", newline="\n")
        self.pins = self.dir / "shared.local-sha256"
        self.pins.write_text(f"{cohort_read.sha256(self.set).lower()}  {self.set.name}\n", encoding="utf-8")
        for name, value in (("SHARED", self.set), ("SHARED_PINS", self.pins)):
            patcher = mock.patch.object(cohort_read, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def fake_start(self, arguments, cpu, **popen):
        script = self.dir / "fake_engine.py"
        script.write_text(FAKE_ENGINE, encoding="utf-8")
        return subprocess.Popen([sys.executable, str(script), str(self.dir / "sent.txt")], **popen)

    def sent(self):
        return (self.dir / "sent.txt").read_text(encoding="utf-8").splitlines()

    def test_shared_set_keeps_its_counters_and_limit(self):
        chosen = cohort_read.workload("shared")
        self.assertEqual((chosen.fens, chosen.nodes, chosen.admitted), (FENS, 186_000, False))

    def test_game_set_is_the_default_and_unchanged(self):
        chosen = cohort_read.workload("game")
        self.assertEqual((chosen.path, len(chosen.fens), chosen.nodes, chosen.admitted),
                         (cohort_read.COHORT, 1000, 150_000, True))
        self.assertTrue(all(f.endswith(" 0 1") for f in chosen.fens))
        self.assertIsNotNone(chosen.fingerprint)

    def test_an_altered_or_missing_shared_set_is_refused(self):
        self.set.write_text(self.set.read_text(encoding="utf-8").replace("2 26", "0 26"),
                            encoding="utf-8", newline="\n")
        with self.assertRaisesRegex(SystemExit, "PROVENANCE MISMATCH"):
            cohort_read.workload("shared")
        self.set.unlink()
        with self.assertRaisesRegex(SystemExit, "docs/reference/README.md"):
            cohort_read.workload("shared")

    def test_the_shared_set_decides_nothing_before_its_null(self):
        shared, game = cohort_read.workload("shared"), cohort_read.workload("game")
        for mode in cohort_read.MODES:
            contrasts = [{"name": "read", "mode": mode}]
            cohort_read.check_admitted(game, contrasts)
            if mode in ("null", "report"):
                cohort_read.check_admitted(shared, contrasts)
            else:
                with self.assertRaisesRegex(SystemExit, "has passed no null"):
                    cohort_read.check_admitted(shared, contrasts)

    def test_a_cohort_reading_sends_the_shared_positions(self):
        chosen = cohort_read.workload("shared")
        cfg = {"hash_mb": 64, "nodes": chosen.nodes, "positions": 2, "depth_cap": 100}
        clock = itertools.count(1.0)  # the fake engine uses too little CPU time to read
        with mock.patch.object(cohort_read, "start_pinned", self.fake_start), \
                mock.patch.object(cohort_read, "process_cpu_seconds", lambda _: next(clock)):
            reading = cohort_read.run_session(pathlib.Path("fake"), 0, chosen.fens, cfg, None, None, [],
                                              threading.Lock(), 1)
        self.assertEqual(reading["nodes"], 2 * 186_000)
        self.assertEqual([s for s in self.sent() if s.startswith(("position", "go"))],
                         [f"position fen {FENS[0]}", "go nodes 186000", f"position fen {FENS[1]}", "go nodes 186000"])

    def rates(self, families, own_trees=False):
        args = argparse.Namespace(
            cohort="shared", positions=0, nodes=None, out=self.dir / f"rates-{own_trees}", cycles=2,
            busy_ceiling=10.0, allow_busy=True, own_trees=own_trees,
            arm=[{"name": f"a{i}", "exe": self.set, "family": f} for i, f in enumerate(families)])
        with mock.patch.object(cohort_read, "start_pinned", self.fake_start), \
                mock.patch.object(cohort_read, "host_busy_percent", lambda: 0.0), \
                mock.patch.object(cohort_read, "foreign_busy_processes", lambda _: []), \
                contextlib.redirect_stdout(io.StringIO()) as shown:
            self.assertEqual(run_c45_node.command_rates(args), 0)
        return args.out, shown.getvalue()

    def test_three_engines_are_rated_on_the_shared_set(self):
        out, shown = self.rates(["basilisk", "rarog", "manta"])
        runs = [json.loads(line) for line in (out / "runs.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([r["arm"] for r in runs], ["a0", "a1", "a2", "a1", "a2", "a0"])
        self.assertEqual(runs[0]["searches"], [[12, 185_000, "e2e4"]] * 2)
        self.assertEqual(json.loads((out / "config.json").read_text(encoding="utf-8"))["nodes_limit"], 186_000)
        self.assertIn("mean depth 12.00, last lines report 99.5% of it", shown)
        self.assertEqual(set(run_c45_node.load_rates(out)), {"a0", "a1", "a2"})
        sent = self.sent()
        self.assertEqual(sent.count("ucinewgame"), sent.count("go nodes 186000"))

    def test_two_versions_need_own_trees(self):
        trees = iter(["t0", "t1"] * 4)

        def stream(*_):
            return {"seconds": [0.1, 0.1], "searches": [[12, 1, "e2e4"]] * 2, "tree": next(trees),
                    "reported_nodes": 2, "tail": ""}

        with mock.patch.object(run_c45_node, "run_stream", stream):
            with self.assertRaisesRegex(run_c45_node.Refused, "not rarog's t0"):
                self.rates(["rarog", "rarog"])
        # One version must still search one tree in every cycle.
        trees = iter(["t0", "t1", "t1", "t0"])
        with mock.patch.object(run_c45_node, "run_stream", stream):
            self.rates(["rarog", "rarog"], own_trees=True)
        trees = iter(["t0", "t1", "t0", "t0"])
        with mock.patch.object(run_c45_node, "run_stream", stream):
            with self.assertRaisesRegex(run_c45_node.Refused, "not a1's t1"):
                args_out = self.dir / "rates-True"
                (args_out / "runs.jsonl").unlink()
                self.rates(["rarog", "rarog"], own_trees=True)


if __name__ == "__main__":
    unittest.main()
