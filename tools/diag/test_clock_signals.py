"""clock_signals.py against a fake engine whose signals are known, and its rules
against synthetic populations."""

from __future__ import annotations

import contextlib
import io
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

# Both openings have White to play its fourth move.
OPENINGS = ("r1bqkbnr/1ppp1ppp/p1n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4",
            "rnbqkb1r/ppp2ppp/4pn2/3p4/2PP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 2 4")


def book(directory: pathlib.Path) -> str:
    path = directory / "openings.epd"
    path.write_text("\n".join(OPENINGS) + "\n", encoding="utf-8")
    return str(path)


class Identity:
    def internal(self, printed: int, material: int) -> float:
        return float(printed)


def recorded(directory: pathlib.Path, *extra: str, games: int = 2, base: int = 60000) -> list[dict]:
    out = directory / "rows.jsonl"
    status = clock_signals.main(["record", "--engine", FAKE, "--base-ms", str(base), "--inc-ms", "0",
                                 "--games", str(games), "--workers", "2", "--max-plies", "10",
                                 "--book", book(directory), "--out", str(out), *extra])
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
        # The book's move counters reach the engine: White's fourth move is ply 6.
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
        directory = pathlib.Path(self.tmp.name)
        out = directory / "rows.jsonl"
        before = out.read_bytes()
        errors = io.StringIO()
        with contextlib.redirect_stdout(errors), contextlib.redirect_stderr(errors):
            status = clock_signals.main(["record", "--engine", FAKE, "--base-ms", "1000", "--inc-ms", "0",
                                         "--games", "1", "--book", book(directory), "--out", str(out)])
        self.assertEqual(status, 2)
        self.assertIn(out.name, errors.getvalue())
        self.assertEqual(out.read_bytes(), before)


W = (5.11, 2.44)


def own_search(scores: list[int], average: int, last: int, game: int = 0) -> list[dict]:
    """A previous search that ended at `last`, and a search whose engine held `average`
    as the last move's: its `tm iter` factors are the engine's formula, to three decimals."""
    factors = []
    for j, score in enumerate(scores):
        back = scores[j - 4] if j >= 4 else last
        u = W[0] * (average - score) + W[1] * (back - score)
        factors.append([j + 1, round(min(max((11.48 + u) / 100.0, 0.576), 1.728), 3)])
    common = {"kind": "search", "game": game, "side": "w", "material": 40, "time_loss": False}
    return [{**common, "ply": 8, "iterations": [[1, 0, "cp", last, "e2e4"]], "tm_falling": [[1, 1.728]]},
            {**common, "ply": 10, "iterations": [[j + 1, j, "cp", v, "e2e4"] for j, v in enumerate(scores)],
             "tm_falling": factors}]


def own_drops(rows: list[dict]) -> tuple[list[dict], list]:
    left_out: list = []
    return clock_signals.falling_population(rows, Identity(), W, own_factor=True, left_out=left_out), left_out


class OwnFactor(unittest.TestCase):
    def test_recovered_from_an_earlier_iteration(self) -> None:
        # The engine's average was 20 and the previous final score 30, so the stand-in is
        # wrong. The last two iterations are at the ceiling; the fifth is between.
        scores = [20, 18, 15, 10, 0, -20, -40]
        population, _ = own_drops(own_search(scores, average=20, last=30))
        true = W[0] * (20 - -40) + W[1] * (15 - -40)
        self.assertEqual(population[0]["source"], "recovered")
        self.assertEqual(population[0]["state"], "ceiling")
        self.assertAlmostEqual(population[0]["u_own"], true, delta=0.06)
        self.assertGreater(abs(population[0]["u"] - true), 40.0)  # the stand-in's drop is another

    def test_exact_when_the_last_is_between(self) -> None:
        population, _ = own_drops(own_search([20, 18, 15, 10, 5, 4, 3], average=20, last=30))
        self.assertEqual(population[0]["source"], "exact")
        self.assertAlmostEqual(population[0]["u_own"], 100 * 1.276 - 11.48, places=9)
        # The recovery is checked here against the exact value: it misses by rounding only.
        self.assertAlmostEqual(population[0]["recovery_error"], 0.03, delta=0.011)

    def test_clamped_throughout_takes_the_stand_in_held_to_its_side(self) -> None:
        for average, state, limit in ((200, "ceiling", clock_signals.CEILING_U), (-100, "floor", clock_signals.FLOOR_U)):
            population, _ = own_drops(own_search([0] * 7, average=average, last=30))
            self.assertEqual(population[0]["source"], "stand-in")
            self.assertEqual(population[0]["state"], state)
            self.assertAlmostEqual(population[0]["u"], W[0] * 30)  # 153.3: between, by the stand-in
            self.assertEqual(population[0]["u_own"], limit)

    def test_unmatched_lines_leave_the_population(self) -> None:
        rows = own_search([20, 18, 15, 10, 5, 4, 3], average=20, last=30, game=7)
        del rows[1]["tm_falling"][2]
        population, left_out = own_drops(rows)
        self.assertEqual((population, left_out), ([], [7]))


def donor_population(u) -> list[dict]:
    return [{"game": i % 50, "u": float(x), "d2": float(x)} for i, x in enumerate(u)]


def own_population(true, stand_in, error: float = 0.0, games: int = 50) -> list[dict]:
    out = []
    for i, (t, s) in enumerate(zip(true, stand_in)):
        state = "floor" if t < clock_signals.FLOOR_U else "ceiling" if t >= clock_signals.CEILING_U else "between"
        out.append({"game": i % games, "u": float(s), "u_own": float(t), "d2": float(s), "state": state,
                    "source": "exact", "recovery_error": error,
                    "printed_falling": min(max((11.48 + t) / 100.0, 0.576), 1.728)})
    return out


class Rules(unittest.TestCase):
    def setUp(self) -> None:
        self.rng = np.random.default_rng(7)
        self.donor = self.rng.uniform(0, 300, 20000)

    def scaled(self, true: float, stand_in: float, **kwargs) -> list[dict]:
        return own_population(self.rng.uniform(0, 300 * true, 20000), self.rng.uniform(0, 300 * stand_in, 20000),
                              **kwargs)

    def test_two_readings_and_their_mean(self) -> None:
        # Basilisk's own drops are twice the donor's and its stand-in's 2.5 times.
        f = clock_signals.rule_f(donor_population(self.donor), self.scaled(2.0, 2.5), reps=200)
        self.assertFalse(f["keep"])
        self.assertAlmostEqual(f["reading_a"]["c"], 1 / 2.0, delta=0.015)
        self.assertAlmostEqual(f["reading_b"]["c"], 1 / 2.5, delta=0.015)
        self.assertAlmostEqual(f["c"], (f["reading_a"]["c"] + f["reading_b"]["c"]) / 2)
        self.assertAlmostEqual(f["b"], 11.48, delta=2.0)
        self.assertEqual(f["seeds"], {"TmFallAverage": round(511 * f["c"]), "TmFallScore": round(244 * f["c"]),
                                      "TmFallBase": round(100 * f["b"])})
        self.assertAlmostEqual(f["readings_apart"], 511 * 0.1 / 93.75, delta=0.15)
        self.assertLess(f["interval"]["c"][1], 0.5)
        self.assertEqual(f["stops"], [])
        # The stand-in converted onto Basilisk's own printed shares: 2 / 2.5.
        self.assertAlmostEqual(f["reported"]["stand_in_on_itself"]["c"], 0.8, delta=0.03)

    def test_equal_keeps_the_seeds(self) -> None:
        f = clock_signals.rule_f(donor_population(self.donor), own_population(self.donor, self.donor), reps=50)
        self.assertTrue(f["keep"])
        self.assertEqual(f["seeds"], {"TmFallAverage": 511, "TmFallScore": 244, "TmFallBase": 1148})
        self.assertEqual(f["stops"], [])

    def test_small_population_stops(self) -> None:
        own = own_population(self.donor, self.donor)
        f = clock_signals.rule_f(donor_population(self.donor), own[:1999], reps=50)
        self.assertEqual(len(f["stops"]), 1)
        self.assertNotIn("seeds", f)
        self.assertEqual(clock_signals.rule_f(donor_population(self.donor), own[:2000], reps=50)["stops"], [])

    def test_far_factor_stops(self) -> None:
        f = clock_signals.rule_f(donor_population(self.donor), self.scaled(3.4, 3.4), reps=50)
        self.assertEqual(len(f["stops"]), 1)
        self.assertTrue(f["stops"][0].startswith("c "))

    def test_readings_far_apart_stop(self) -> None:
        f = clock_signals.rule_f(donor_population(self.donor), self.scaled(2.0, 1.05), reps=50)
        self.assertGreater(f["readings_apart"], 2.0)
        self.assertEqual(len(f["stops"]), 1)
        self.assertIn("steps apart", f["stops"][0])
        # Two steps exactly are allowed: the mean is then a step from either reading.
        base = {"TmFallAverage": 300.0, "TmFallScore": 100.0, "TmFallBase": 1000.0}
        self.assertEqual(clock_signals.steps_apart(base, {**base, "TmFallAverage": 487.5}), 2.0)
        self.assertEqual(clock_signals.steps_apart(base, {**base, "TmFallBase": 2125.0, "TmFallScore": 150.0}), 2.0)
        self.assertFalse(clock_signals.too_far(2.0))
        self.assertTrue(clock_signals.too_far(2.001))

    def test_recovery_that_misses_stops(self) -> None:
        donor = donor_population(self.donor)
        for error, stopped in ((2.9, False), (3.1, True), (-3.1, True)):
            f = clock_signals.rule_f(donor, self.scaled(2.0, 2.0, error=error), reps=50)
            self.assertEqual([s for s in f["stops"] if s.startswith("the recovery")] != [], stopped, error)
        own = self.scaled(2.0, 2.0)
        for entry in own[::9]:  # one in nine misses by 30: the median is clean, the 90th percentile is not
            entry["recovery_error"] = 30.0
        f = clock_signals.rule_f(donor, own, reps=50)
        self.assertEqual(len(f["stops"]), 1)
        self.assertIn("90th percentile", f["stops"][0])

    def test_too_many_left_out_stops(self) -> None:
        donor, own = donor_population(self.donor), self.scaled(2.0, 2.0)
        self.assertEqual(clock_signals.rule_f(donor, own, left_out=1000, reps=50)["stops"], [])
        f = clock_signals.rule_f(donor, own, left_out=1100, reps=50)
        self.assertEqual(len(f["stops"]), 1)
        self.assertIn("left out", f["stops"][0])

    def test_conversion_not_told_from_none_stops(self) -> None:
        # Eight games whose drops are scaled very differently: resampled by game, c is
        # on either side of 1.
        donor = [{"game": i % 8, "u": float(x), "d2": float(x)} for i, x in enumerate(self.donor[:4000])]
        scale = np.array([0.2, 0.25, 0.3, 0.35, 2.5, 3.0, 3.5, 4.0])
        drops = self.rng.uniform(0, 300, 4000) * scale[np.arange(4000) % 8]
        f = clock_signals.rule_f(donor, own_population(drops, drops, games=8), reps=300)
        self.assertFalse(f["keep"])
        self.assertLessEqual(f["interval"]["c"][0], 1.0)
        self.assertGreaterEqual(f["interval"]["c"][1], 1.0)
        self.assertTrue(any("contains 1" in s for s in f["stops"]))

    def test_cross_check(self) -> None:
        seeds = {"TmFallAverage": 300.0, "TmFallScore": 143.0, "TmFallBase": 2000.0}
        moves, keeps = {"keep": False, "unrounded": seeds}, {"keep": True, "unrounded": seeds}
        s_keep, s_move = {"keep": True}, {"keep": False}
        self.assertEqual(clock_signals.cross_stops(moves, moves, s_keep, s_keep), [])
        self.assertEqual(clock_signals.cross_stops(keeps, keeps, s_move, s_move), [])
        self.assertEqual(len(clock_signals.cross_stops(moves, keeps, s_keep, s_keep)), 1)
        self.assertEqual(len(clock_signals.cross_stops(moves, moves, s_keep, s_move)), 1)
        near = {"keep": False, "unrounded": {**seeds, "TmFallBase": 2000.0 + 2 * 562.5}}
        far = {"keep": False, "unrounded": {**seeds, "TmFallBase": 2000.0 + 2 * 562.5 + 1}}
        self.assertEqual(clock_signals.cross_stops(moves, near, s_keep, s_keep), [])
        self.assertEqual(len(clock_signals.cross_stops(moves, far, s_keep, s_keep)), 1)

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


class Pairing(unittest.TestCase):
    def header(self, directory: pathlib.Path, name: str, base: int) -> pathlib.Path:
        path = directory / name
        path.write_text(json.dumps({"kind": "header", "base_ms": base, "inc_ms": 30}) + "\n", encoding="utf-8")
        return path

    def test_mixed_controls_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            directory = pathlib.Path(tmp)
            donor, own = self.header(directory, "donor.jsonl", 10000), self.header(directory, "own.jsonl", 3000)
            with self.assertRaisesRegex(clock_signals.Refused, "one control"):
                clock_signals.pairing(donor, own, Identity(), Identity(), 10)
            # At one control the pairing is read, and refused only for what it lacks.
            with self.assertRaisesRegex(clock_signals.Refused, "tm iter"):
                clock_signals.pairing(donor, self.header(directory, "own2.jsonl", 10000), Identity(), Identity(), 10)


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
