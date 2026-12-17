"""clock_signals.py against a fake engine whose signals are known, and its rules
against synthetic populations."""

from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import unittest

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clock_signals  # noqa: E402

FAKE = str(HERE / "clock_signals_fake_engine.py")


class Identity:
    def internal(self, printed: int, material: int) -> float:
        return float(printed)


def recorded(directory: pathlib.Path, *extra: str, games: int = 2, base: int = 60000) -> list[dict]:
    out = directory / "rows.jsonl"
    status = clock_signals.main(["record", "--engine", FAKE, "--base-ms", str(base), "--inc-ms", "0",
                                 "--games", str(games), "--workers", "2", "--max-plies", "10",
                                 "--out", str(out), *extra])
    if status:
        raise AssertionError(f"record exited {status}")
    return clock_signals.load(out)


class Recording(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.rows = recorded(pathlib.Path(cls.tmp.name))

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def test_rows(self) -> None:
        searches = [r for r in self.rows if r["kind"] == "search"]
        self.assertEqual(len(searches), 20)
        self.assertEqual({r["reason"] for r in self.rows if r["kind"] == "game"}, {"plies"})
        # The book's move counters reach the engine: UHO's first line is move 4.
        first = min((r for r in searches if r["game"] == 0), key=lambda r: r["ply"])
        self.assertEqual(first["ply"], 6)

    def test_bounds_are_not_iterations(self) -> None:
        for row in self.rows:
            if row["kind"] == "search":
                self.assertEqual([it[0] for it in row["iterations"]], [1, 2, 3, 4, 5, 6])
                self.assertEqual(row["iterations"][-1][3], row["ply"])

    def test_known_drops(self) -> None:
        population = clock_signals.falling_population(self.rows, Identity(), (1.0, 0.0))
        # Two games, two sides, four of five searches with a previous own one.
        self.assertEqual(len(population), 16)
        for p in population:
            self.assertEqual(p["d1"], -2.0)   # the previous own search ended two plies lower
            self.assertEqual(p["d2"], -12.0)  # four iterations back: 3 * (2 - 6)
            self.assertEqual(p["u"], -2.0)
            self.assertEqual(p["printed_falling"], 0.576)

    def test_known_settled(self) -> None:
        population = clock_signals.settled_population(self.rows)
        self.assertEqual(len(population), 20)
        self.assertEqual({p["k"] for p in population}, {3})
        self.assertEqual({p["changes"] for p in population}, {0.125})

    def test_settled_without_a_change(self) -> None:
        # The first iteration counts as the change: a move found at depth 1 and
        # kept to depth 6 has been settled for five iterations.
        row = {"iterations": [[d, d, "cp", 0, "e2e4"] for d in range(1, 7)]}
        self.assertEqual(clock_signals.settled_k(row), 5)
        self.assertEqual(clock_signals.instability_stand_in(row), 0.0)

    def test_time_loss(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rows = recorded(pathlib.Path(tmp), "--option", "Delay=50", games=1, base=80)
        games = [r for r in rows if r["kind"] == "game"]
        self.assertEqual(games[0]["reason"], "time_loss")
        losses = [r for r in rows if r["kind"] == "search" and r["time_loss"]]
        self.assertEqual(len(losses), 1)
        kept = clock_signals.searches(rows)
        self.assertEqual(sorted(r["side"] for line in kept for r in line), ["b", "w"])

    def test_never_appends(self) -> None:
        out = pathlib.Path(self.tmp.name) / "rows.jsonl"
        self.assertEqual(clock_signals.main(["record", "--engine", FAKE, "--base-ms", "1000", "--inc-ms", "0",
                                             "--games", "1", "--out", str(out)]), 2)


class Rules(unittest.TestCase):
    def setUp(self) -> None:
        self.rng = np.random.default_rng(7)

    def test_known_factor(self) -> None:
        donor = self.rng.uniform(0, 300, 20000)
        for factor in (2.0, 0.8):
            own = self.rng.uniform(0, 300 * factor, 20000)
            f = clock_signals.rule_f(donor, own)
            self.assertFalse(f["keep"])
            self.assertAlmostEqual(f["c"], 1.0 / factor, delta=0.03 / factor)
            self.assertAlmostEqual(f["b"], 11.48, delta=2.0)
            self.assertEqual(f["seeds"]["TmFallAverage"], round(511 * f["c"]))
            self.assertEqual(f["seeds"]["TmFallBase"], round(100 * f["b"]))
            self.assertEqual(f["stops"], [])

    def test_equal_keeps_the_seeds(self) -> None:
        donor = self.rng.uniform(0, 300, 5000)
        f = clock_signals.rule_f(donor, donor.copy())
        self.assertTrue(f["keep"])
        self.assertEqual(f["seeds"], {"TmFallAverage": 511, "TmFallScore": 244, "TmFallBase": 1148})
        self.assertAlmostEqual(f["c"], 1.0, delta=0.02)

    def test_small_population_stops(self) -> None:
        donor = self.rng.uniform(0, 300, 5000)
        f = clock_signals.rule_f(donor, donor[:1999])
        self.assertEqual(len(f["stops"]), 1)
        self.assertNotIn("seeds", f)
        self.assertEqual(clock_signals.rule_f(donor, donor[:2000])["stops"], [])

    def test_far_factor_stops(self) -> None:
        donor = self.rng.uniform(0, 300, 5000)
        f = clock_signals.rule_f(donor, donor * 4.0)
        self.assertTrue(any(s.startswith("c ") for s in f["stops"]))

    def test_rule_s(self) -> None:
        self.assertTrue(clock_signals.rule_s([4, 6], [5, 5])["keep"])
        s = clock_signals.rule_s([5, 5], [4, 4])
        self.assertFalse(s["keep"])
        self.assertEqual(s["seeds"], {"TmSettleFrom": round(496 * 0.8), "TmSettleTo": round(1879 * 0.8)})
        self.assertEqual(s["stops"], [])
        self.assertEqual(len(clock_signals.rule_s([5, 5], [2, 2])["stops"]), 1)

    def test_agreement(self) -> None:
        pop = [{"u": 10.0, "printed_falling": 0.576}, {"u": 100.0, "printed_falling": 1.1148},
               {"u": 200.0, "printed_falling": 1.728}, {"u": 200.0, "printed_falling": 0.576}]
        self.assertEqual(clock_signals.agreement(pop), 0.75)
        self.assertIsNone(clock_signals.agreement([{"u": 1.0, "printed_falling": None}]))


class Scales(unittest.TestCase):
    def test_donor_scale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = pathlib.Path(tmp) / "uci.cpp"
            source.write_text("constexpr double as[] = {1.0, 2.0, 3.0, 4.0};\n", encoding="utf-8")
            scale = clock_signals.DonorScale(source)
            self.assertAlmostEqual(scale.internal(100, 58), 10.0)
            self.assertAlmostEqual(scale.a(100), scale.a(78))
            self.assertAlmostEqual(scale.a(3), scale.a(17))
            source.write_text("constexpr double bs[] = {1.0};\n", encoding="utf-8")
            with self.assertRaises(clock_signals.Refused):
                clock_signals.DonorScale(source)


if __name__ == "__main__":
    unittest.main()
