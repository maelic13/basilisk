#!/usr/bin/env python3
"""Tests for relational_screen.py on synthetic rows whose answer is known: the
fit finds a planted table, the anchors and the rare cells hold, a duplicate and a
null read nothing, no start crosses a fold, and the admission rule does what the
registration says. The live proofs are the method gates on the corpora.

    python tools/texel/test_relational_screen.py
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import relational as rel  # noqa: E402
import relational_screen as rs  # noqa: E402


REGISTERED_FOLDS = [int(hashlib.sha256(b"720026:" + s).hexdigest()[:16], 16) % 5
                    for s in (b"a354ece988acd596", b"b0e7c6facbb861ac")]


def make_rows(starts: int = 6000, per_start: int = 10, seed: int = 1) -> rs.Rows:
    """Rows with a score, a phase and no result yet; K is 1.5 throughout."""
    rng = np.random.default_rng(seed)
    n = starts * per_start
    start = np.repeat(np.arange(starts), per_start)
    role_of = np.array([rs.VALIDATION if s % 10 == 0 else rs.fold_of(f"{s:016x}") for s in range(starts)])
    ph = rng.integers(0, 129, n).astype(np.int32)
    half = np.column_stack([ph / 128, 1 - ph / 128]) * 0.6
    second = half.copy()
    exit_ = (rng.random(n) < 0.1).astype(np.int32)
    second[exit_ == 1] = 0.0
    served = np.full((n, 1), 0.6)
    rows = rs.Rows(rng.normal(0, 200, n), {"first": half, "second": second, "served": served,
                                          "served_phase": served * ((ph - 64) / 64.0)[:, None]},
                   np.zeros(n), (ph * 24 // 128).astype(np.int8), start, role_of[start].astype(np.int8),
                   (np.arange(n) % 2).astype(np.int8), exit_, ph)
    rs.set_k(rows, 1.5, 1.5)
    return rows


def make_counts(rows: rs.Rows, cells: int, seed: int, rate: float = 1.0) -> rel.Counts:
    """Every row fills two cells, with a count of -1, 0 or 1."""
    rng = np.random.default_rng(seed)
    n = len(rows)
    first = rng.integers(0, cells // 2, n)
    pairs = np.column_stack([first, rng.integers(cells // 2, cells, n)])
    count = rng.integers(-1, 2, (n, 2)) * (rng.random((n, 2)) < rate)
    return rel.Counts(np.arange(0, 2 * n + 1, 2), pairs.reshape(-1).astype(np.uint16),
                      count.reshape(-1).astype(np.int16))


def table(name: str, cells: int, placement: str = "first", **kw) -> rel.Family:
    return rel.Family(name, name, [str(i) for i in range(cells)], lambda pos, add: None, placement, **kw)


def play(rows: rs.Rows, design: rs.Design | None, theta: np.ndarray | None, seed: int = 9) -> None:
    """Results drawn from the score with the planted table in it."""
    score = rows.played.copy()
    if design is not None:
        score = score + design.block(0, len(rows)).astype(float) @ theta
    p = rs.sigmoid(rows.k * score)
    rows.result = (np.random.default_rng(seed).random(len(rows)) < p).astype(float)


def control_of(design: rs.Design) -> rs.Design:
    out = rs.Design(design.rows, design.parts, control=True)
    out.active = design.active.copy()
    return out


SMALL = {"min_rows": 1, "min_starts": 1}


class TheFit(unittest.TestCase):
    def test_a_planted_table_is_found(self):
        rows = make_rows()
        design = rs.family_design(table("T", 6), make_counts(rows, 6, 2), rows, **SMALL)
        planted = 4 * np.array([60, -40, 0, 80, -90, 30, -50, 20, 70, 0, 40, -60], float)
        play(rows, design, planted)
        reading = rs.read_design(design, rows)
        np.testing.assert_allclose(reading.theta, planted, atol=25)
        gain = (rs.losses(rows) - reading.loss)[rows.train].mean()
        truth = (rs.losses(rows) - rs.losses(rows, design.block(0, len(rows)) @ planted))[rows.train].mean()
        self.assertGreater(gain, 0.9 * truth)
        self.assertGreater(truth, 1e-3)

    def test_the_fit_is_the_minimum(self):
        # The gradient at the answer is zero, and any step away from it is worse.
        rows = make_rows(800)
        design = rs.family_design(table("T", 4), make_counts(rows, 4, 3), rows, **SMALL)
        play(rows, design, np.array([80, -80, 40, 0, 0, 60, -60, 20], float))
        model, strength = rs.Model(design), 1e-7
        theta = model.fit([strength], [None]).theta[:, 0]
        dense, train = design.block(0, len(rows)).astype(float), rows.train

        def objective(x):
            e = rs.sigmoid(rows.k * (rows.played + dense @ x)) - rows.result
            return (e[train] ** 2).mean() + strength * (x ** 2).sum()
        best = objective(theta)
        rng = np.random.default_rng(4)
        for _ in range(50):
            self.assertGreater(objective(theta + rng.normal(0, 3, len(theta))), best)

    def test_a_left_out_fold_is_not_seen(self):
        rows = make_rows(800)
        design = rs.family_design(table("T", 4), make_counts(rows, 4, 3), rows, **SMALL)
        play(rows, design, np.array([80, -80, 40, 0, 0, 60, -60, 20], float))
        before = rs.Model(design).fit([1e-8], [2]).theta
        rows.result = np.where(rows.role == 2, 1 - rows.result, rows.result)
        np.testing.assert_allclose(rs.Model(design).fit([1e-8], [2]).theta, before, atol=1e-6)
        self.assertGreater(np.abs(rs.Model(design).fit([1e-8], [3]).theta - before).max(), 1.0)

    def test_an_anchored_table_sums_to_zero_and_a_free_one_need_not(self):
        rows = make_rows(2000)
        counts = make_counts(rows, 6, 5)
        planted = np.full(12, 60.0)
        for levels in ((), (range(3), range(3, 6))):
            f = table("T", 6, levels=levels)
            design = rs.family_design(f, counts, rows, **SMALL)
            play(rows, design, planted)
            theta = rs.Model(design).fit([1e-9], [None]).theta[:, 0]
            seen = np.bincount(counts.cell[rows.train[np.repeat(np.arange(len(rows)), 2)]], minlength=6)
            sums = [abs((theta[h + a:h + a + 3] * seen[a:a + 3]).sum() / seen[a:a + 3].sum())
                    for h in (0, 6) for a in (0, 3)]
            if levels:
                self.assertLess(max(sums), 1e-6)
            else:
                self.assertGreater(min(sums), 20)

    def test_rare_cells_and_copies_stay_at_zero(self):
        rows = make_rows(2000)
        counts = make_counts(rows, 6, 5)
        # Cell 2 only in a few starts; it is seen often enough by rows.
        few = np.repeat(rows.start, 2) >= 50
        counts.cell[(counts.cell == 2) & few] = 1
        f = table("T", 6, copies=frozenset({("eg", 4)}))
        design = rs.family_design(f, counts, rows, min_rows=20, min_starts=200)
        self.assertEqual(np.flatnonzero(~design.active).tolist(), [2, 8, 10])
        play(rows, design, np.full(12, 50.0))
        theta = rs.Model(design).fit([1e-9], [None]).theta[:, 0]
        self.assertEqual(theta[[2, 8, 10]].tolist(), [0, 0, 0])
        self.assertGreater(np.abs(np.delete(theta, [2, 8, 10])).min(), 1)

    def test_a_cell_is_seen_where_its_count_nets_to_zero(self):
        rows = make_rows(500)
        counts = make_counts(rows, 6, 5, rate=0.0)
        self.assertFalse(counts.count.any())
        self.assertTrue(rs.family_design(table("T", 6), counts, rows, min_rows=20, min_starts=20).active.all())

    def test_the_second_placement_is_silent_at_the_first_exit(self):
        rows = make_rows(500)
        counts = make_counts(rows, 6, 5)
        first = rs.family_design(table("T", 6, "first"), counts, rows, **SMALL).block(0, len(rows))
        second = rs.family_design(table("T", 6, "second"), counts, rows, **SMALL).block(0, len(rows))
        out = rows.exit == 1
        self.assertTrue(first[out].any() and not second[out].any())
        np.testing.assert_array_equal(first[~out], second[~out])

    def test_a_fit_that_does_not_close_is_refused(self):
        rows = make_rows(300)
        design = rs.family_design(table("T", 4), make_counts(rows, 4, 3), rows, **SMALL)
        play(rows, design, np.full(8, 60.0))
        limit, rs.MAX_PASSES = rs.MAX_PASSES, 1
        try:
            with self.assertRaises(rs.Refused):
                rs.Model(design).fit([1e-9], [None])
        finally:
            rs.MAX_PASSES = limit

    def test_k_is_recovered(self):
        rows = make_rows(6000)
        rs.set_k(rows, 3.0, 1.2)
        play(rows, None, None)
        k_eg, k_mg = rs.fit_k(rows, np.ones(len(rows), bool))
        self.assertAlmostEqual(k_eg, 3.0, delta=0.15)
        self.assertAlmostEqual(k_mg, 1.2, delta=0.1)


class TheNet(unittest.TestCase):
    """A family over its control, without the corpora."""

    def net(self, control: rs.Design, family: rs.Design) -> float:
        rows = control.rows
        alone = rs.read_design(control, rows, (rs.CONTROL_PRIOR,))
        both = rs.read_design(rs.stack(control, family), rows,
                              start=np.concatenate([alone.theta, np.zeros(family.table)]))
        return float((alone.loss - both.loss)[rows.train].mean())

    def test_a_refit_of_old_values_is_not_a_form(self):
        rows = make_rows()
        old = rs.family_design(table("OLD", 6), make_counts(rows, 6, 2), rows, **SMALL)
        new = rs.family_design(table("NEW", 6), make_counts(rows, 6, 3), rows, **SMALL)
        planted = 4 * np.array([60, -40, 0, 80, -90, 30, -50, 20, 70, 0, 40, -60], float)
        play(rows, old, planted)
        duplicate = rs.family_design(table("COPY", 6), make_counts(rows, 6, 2), rows, **SMALL)
        gross = (rs.losses(rows) - rs.read_design(duplicate, rows).loss)[rows.train].mean()
        self.assertGreater(gross, 1e-3)
        self.assertLess(abs(self.net(control_of(old), duplicate)), 1e-5)
        # And a form that is new reads its own size over the same control.
        both = rs.stack(old, new)
        play(rows, both, np.concatenate([planted, planted]))
        self.assertGreater(self.net(control_of(old), new), 1e-3)

    def test_a_constant_for_white_is_not_a_form(self):
        # White scores better than the head says, and the table's cells do not
        # average zero: it could stand in for the constant, and must gain nothing.
        rows = make_rows()
        counts = make_counts(rows, 6, 2)
        counts.count[:] = 1
        design = rs.family_design(table("T", 6), counts, rows, **SMALL)
        score = rows.played + 120 * rows.weight["first"].sum(axis=1)
        rows.result = (np.random.default_rng(9).random(len(rows)) < rs.sigmoid(rows.k * score)).astype(float)
        constant = rs.read_constant(rows)
        self.assertGreater((rs.losses(rows) - constant.loss)[rows.train].mean(), 1e-3)
        np.testing.assert_allclose(constant.constant, [120, 120], atol=25)
        self.assertLess((constant.loss - rs.read_design(design, rows).loss)[rows.train].mean(), 5e-5)

    def test_a_null_may_read_below_zero_and_not_above(self):
        for gain, low, nothing in ((-1e-6, -2e-6, True), (1e-6, -1e-7, True), (1e-6, 1e-7, False), (-6e-6, -7e-6, False)):
            self.assertEqual(rs.reads_nothing({"gain": gain, "low": low}), nothing)

    def test_the_control_keeps_its_own_prior(self):
        rows = make_rows(300)
        old = control_of(rs.family_design(table("OLD", 4), make_counts(rows, 4, 2), rows, **SMALL))
        new = rs.family_design(table("NEW", 4), make_counts(rows, 4, 3), rows, **SMALL)
        free = np.ones((len(rows), 2))
        design = rs.stack(old, new, free=free)
        np.testing.assert_array_equal(design.penalty(1e-7),
                                      [rs.CONTROL_PRIOR] * 8 + [1e-7] * 8 + [0.0] * 2)
        self.assertEqual(design.block(0, 3)[:, -2:].tolist(), [[1, 1]] * 3)


class ByStart(unittest.TestCase):
    def test_the_deviation_is_by_start(self):
        rows = make_rows(3000)
        rng = np.random.default_rng(5)
        # One draw a start, repeated over its ten rows: the rows are not independent.
        gain = rng.normal(0, 1, 3000)[rows.start]
        by_start = rs.ByStart(rows)
        mean = by_start.add("x", gain)
        self.assertAlmostEqual(mean, gain[rows.train].mean(), places=12)
        starts = len(np.unique(rows.start[rows.train]))
        self.assertAlmostEqual(by_start.deviations()["x"], 1 / np.sqrt(starts), delta=0.1 / np.sqrt(starts))
        with self.assertRaises(rs.Refused):
            by_start.add("x", gain)

    def test_the_draws_do_not_depend_on_the_threads(self):
        rows = make_rows(300)
        by_start = rs.ByStart(rows)
        by_start.add("x", np.random.default_rng(6).normal(0, 1, len(rows)))
        self.assertEqual(by_start.deviations(draws=200, jobs=1), by_start.deviations(draws=200, jobs=7))

    def test_the_registered_bound(self):
        self.assertAlmostEqual(rs.z_at(rs.FAMILY_LEVEL / len(rel.FAMILIES)), 2.935, places=3)
        self.assertAlmostEqual(rs.Z95, 1.96, places=2)

    def test_folds(self):
        rows = make_rows(1000)
        rs.check_folds(rows)
        sizes = np.bincount([rs.fold_of(f"{i:016x}") for i in range(20000)], minlength=rs.FOLDS)
        self.assertLess(np.abs(sizes - 4000).max(), 250)
        # The registered hash: SHA-256 of "720026:" and the id, eight bytes, modulo 5.
        self.assertEqual([rs.fold_of(s) for s in ("a354ece988acd596", "b0e7c6facbb861ac")], REGISTERED_FOLDS)
        rows.role[0] = (rows.role[0] + 1) % rs.FOLDS
        with self.assertRaises(rs.Refused):
            rs.check_folds(rows)

    def test_a_permutation_stays_within_its_corpus_split_and_band(self):
        rows = make_rows(400)
        counts = make_counts(rows, 6, 7)
        # Write each row's group into its counts, so a shuffle across groups shows.
        group = (rows.corpus.astype(int) * 2 + rows.train) * 8 + rs.phase_band(rows.ph)
        counts.count[:] = np.repeat(group, 2)
        shuffled = rs.permuted(counts, rows, 720026)
        np.testing.assert_array_equal(shuffled.count, np.repeat(group, 2))
        self.assertGreater((shuffled.cell != counts.cell).mean(), 0.5)
        self.assertEqual(rs.phase_band(np.array([0, 15, 16, 127, 128])).tolist(), [0, 0, 1, 7, 7])


class TheRule(unittest.TestCase):
    @staticmethod
    def report(net: float, over: float | None = None) -> dict:
        out: dict = {"net": net}
        if over is not None:
            out["over_nested"] = {"bound": over}
        return out

    def test_a_nested_pair_enters_once(self):
        wide, narrow = "F11", "F2"
        cases = [([narrow, wide], 1e-6, [wide]), ([narrow, wide], -1e-6, [narrow]),
                 ([wide], -1e-6, [wide]), ([narrow], None, [narrow]), ([], None, [])]
        for passing, bound, want in cases:
            reports = {narrow: self.report(3e-5), wide: self.report(5e-5, bound if bound is not None else 0.0)}
            self.assertEqual(rs.replace_nested(passing, reports), want, (passing, bound))

    def test_families_enter_by_net_a_nanosecond(self):
        # F6 costs nothing and is first whatever it gains. F4 at 2.25 ns and F5
        # at 2.25 leave 0.5, which F3 at 1.3 does not fit and F10 at 0.4 does.
        reports = {"F4": self.report(9e-5), "F5": self.report(8e-5), "F3": self.report(3e-5),
                   "F10": self.report(2.1e-6), "F6": self.report(2e-5)}
        self.assertEqual(rs.enter_by_cost(list(reports), reports), ["F6", "F4", "F5", "F10"])

    def test_the_registered_grid(self):
        self.assertEqual(rs.GRID, (1e-11, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6))
        self.assertEqual(rs.CONTROL_PRIOR, 1e-11)


class Files(unittest.TestCase):
    def test_a_table_fitted_to_a_label_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            good, bad, bare = (Path(tmp) / f"{n}.npz" for n in ("good", "bad", "bare"))
            rs.save_values(good, rs.RESULT, {"F2": np.arange(3.0)})
            rs.save_values(bad, rs.LABEL, {"F2": np.arange(3.0)})
            np.savez(bare, F2=np.arange(3.0))
            self.assertEqual(rs.load_values(good)["F2"].tolist(), [0, 1, 2])
            for path in (bad, bare):
                with self.assertRaises(rs.Refused):
                    rs.load_values(path)

    def test_the_surface_names_the_free_slots(self):
        surface = HERE / "surface_rebuild_v1.tsv"
        slots = [tuple(line.split("\t")[1:3]) for line in surface.read_text(encoding="utf-8").splitlines()[2:]]
        slots = [(group, int(sub)) for group, sub in slots]
        free = dict(zip(slots, rs.free_slots(surface, slots)))
        self.assertEqual(sum(free.values()), 1262)
        self.assertTrue(free["Tempo", 0] and free["PstMgKnight", 5])
        self.assertFalse(free["PstMgPawn", 0] or free["MgVal", 1])
        with self.assertRaises(rs.Refused):
            rs.free_slots(surface, slots[1:])

    def test_the_screen_needs_every_gate_on_the_same_inputs(self):
        class Fake:
            def __init__(self, path):
                self.path = path

            def identity(self):
                return {"tuner_sha256": "A"}
        with tempfile.TemporaryDirectory() as tmp:
            work = Fake(Path(tmp))

            def write(number, **change):
                result = {"passed": True, "known_bad": False, "identity": {"tuner_sha256": "A"}, **change}
                (work.path / f"gate{number}.json").write_text(json.dumps(result), encoding="utf-8")
            for number in (1, 2, 3):
                write(number)
            with self.assertRaisesRegex(rs.Refused, "gate 4 has not run"):
                rs.check_gates(work)
            write(4)
            rs.check_gates(work)
            for change in ({"passed": False}, {"known_bad": True}, {"identity": {"tuner_sha256": "B"}}):
                write(2, **change)
                with self.assertRaises(rs.Refused):
                    rs.check_gates(work)
                write(2)


if __name__ == "__main__":
    unittest.main()
