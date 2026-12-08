#!/usr/bin/env python3
"""Tests for fit_relational.py: the joined rows, the surface that frees the
tables alone under the screen's anchors, the anchored form and the tuner's log.

    python tools/texel/test_fit_relational.py

Two tests need a basilisk-texel built with EVAL_RELATIONAL=ON, named by
BASILISK_TEXEL_RELATIONAL, and are skipped without it: one stage on made-up rows,
and a planted rook level, which the squares must take and the mobility table must
not, at the exact least loss under the anchor.
"""

from __future__ import annotations

import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bake  # noqa: E402
import fit_relational as tool  # noqa: E402
import relational as rel  # noqa: E402
import surface  # noqa: E402
import test_relational as hand  # noqa: E402

FIXED = {(table, cell) for table, cell in surface.relational_fixed_cells()}


def freedom() -> dict[str, np.ndarray]:
    """The slots the tracked manifest frees, by family."""
    rows = surface.read_manifest(surface.RELATIONAL_MANIFEST)
    free = {(r.group, r.sub): r.klass == "free" for r in rows}
    return {fid: np.array([free[name + half, c] for half in tool.HALVES
                           for c in range(len(rel.FAMILIES[fid].cells))])
            for fid, name in tool.TABLES.items()}


def from_zero(tuner: Path, root: Path) -> list[str]:
    """The options that start the tuner with every relational value at 0, where the
    tests' optima are measured from, whatever the header holds."""
    slots = [(g, s, 0 if g[:-2] in surface.RELATIONAL_TABLES else v) for g, s, v in rel.slot_table(tuner)]
    path = root / "from_zero.txt"
    path.write_text(bake.format_vector(slots, bake.vector_hash(slots)), encoding="utf-8", newline="\n")
    return ["--init", str(path)]


def anchors() -> dict[tuple[str, int], str]:
    """The eight anchors, from made-up counts."""
    tables, _ = made_up(8)
    out = {}
    for fid in ("F6", "F15"):
        cells = rel.FAMILIES[fid].cells
        for h, half in enumerate(tool.HALVES):
            for run in rel.FAMILIES[fid].levels:
                for c in run:
                    if tables.free[fid][h * len(cells) + c]:
                        group = tool.TABLES[fid] + half
                        out[group, c] = f"level:{group}/{cells[c].split()[0]}:{tables.seen[fid][c]}"
    return out


def made_up(seed: int) -> tuple[tool.Tables, dict[str, np.ndarray]]:
    rng = np.random.default_rng(seed)
    free = freedom()
    seen = {fid: rng.integers(2000, 90000, len(rel.FAMILIES[fid].cells)) for fid in tool.TABLES}
    values = {fid: np.where(free[fid], rng.normal(0, 50, len(free[fid])), 0.0) for fid in tool.TABLES}
    return tool.Tables(free, seen), values


class Pool(unittest.TestCase):
    def write(self, path: Path, rows: list[str], split: str = "train", end: str = "\n") -> Path:
        path.write_bytes(("\n".join([f"# basilisk-texel-rows-v1 {split}", "fen,result,game_id,start_id,ply,phase",
                                     *rows]) + end).encode())
        return path

    def test_the_rows_are_joined_in_order_under_one_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            one, two = self.write(Path(tmp) / "a", ["x,1", "y,0"]), self.write(Path(tmp) / "b", ["z,0.5"])
            got = tool.join([one, two], Path(tmp) / "out")
            lines = (Path(tmp) / "out").read_text().split("\n")
            self.assertEqual(lines[2:], ["x,1", "y,0", "z,0.5", ""])
            self.assertEqual(got["rows"], 3)
            self.assertEqual(got["sha256"], tool.driver.sha256(Path(tmp) / "out"))

    def test_another_split_or_a_cut_file_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            one = self.write(Path(tmp) / "a", ["x,1"])
            for bad in (self.write(Path(tmp) / "b", ["y,0"], "validation"),
                        self.write(Path(tmp) / "c", ["y,0"], end="")):
                with self.assertRaises(tool.FitError):
                    tool.join([one, bad], Path(tmp) / "out")


class Surface(unittest.TestCase):
    def test_only_the_tables_are_free(self):
        rows = surface.read_manifest(surface.RELATIONAL_MANIFEST)
        alone = tool.tables_alone(rows, anchors())
        self.assertEqual(surface.invariants(alone), [])
        free = [r for r in alone if r.klass == "free"]
        self.assertEqual(len(free), 1750)
        self.assertEqual({r.group[:-2] for r in free}, set(surface.RELATIONAL_TABLES))
        for before, after in zip(rows, alone):
            self.assertEqual((before.group, before.sub, before.seed), (after.group, after.sub, after.seed))
            if before.group[:-2] in surface.RELATIONAL_TABLES:
                self.assertEqual(after.anchor, anchors().get((after.group, after.sub), ""))
                after.anchor = ""
                self.assertEqual(before.cells(), after.cells())
        for r in free:
            self.assertNotIn((r.group[:-2], r.sub), FIXED)

    def test_a_surface_with_another_count_is_refused(self):
        rows = surface.read_manifest(surface.RELATIONAL_MANIFEST)
        next(r for r in rows if r.group == "PawnPairOwnMg" and r.klass == "free").fixed("one fewer")
        with self.assertRaises(tool.FitError):
            tool.tables_alone(rows, anchors())

    def test_anchors_that_are_not_the_screens_are_refused(self):
        rows = surface.read_manifest(surface.RELATIONAL_MANIFEST)
        kings = {key: a for key, a in anchors().items() if "PstQueenless" not in a}
        fixed = next(r for r in rows if r.group == "PstQueenlessMg" and r.klass == "fixed")
        for bad in ({}, kings, anchors() | {(fixed.group, fixed.sub): "level:PstQueenlessMg/K:5"}):
            with self.assertRaises(tool.FitError):
                tool.tables_alone(rows, bad)

    def test_the_anchors_are_the_screens_sets_and_counts(self):
        """From the screen's own design of made-up rows: every free cell of an
        anchored table, with the train rows that fill it."""
        class Design:
            def __init__(self, *sets):
                self.anchors = sets
        n = len(rel.FAMILIES["F6"].cells)
        got = tool.level_anchors({"F6": Design((np.array([0, 2]), np.array([7.0, 9.0])),
                                               (np.array([n + 23, n + 24]), np.array([3.0, 4.0])))})
        self.assertEqual(got, {("MobQueenlessMg", 0): "level:MobQueenlessMg/N:7",
                               ("MobQueenlessMg", 2): "level:MobQueenlessMg/N:9",
                               ("MobQueenlessEg", 23): "level:MobQueenlessEg/R:3",
                               ("MobQueenlessEg", 24): "level:MobQueenlessEg/R:4"})

    def test_the_tuners_count_must_be_the_tables_alone(self):
        rows = surface.read_manifest(surface.RELATIONAL_MANIFEST)
        with tempfile.TemporaryDirectory() as tmp:
            alone, tracked = Path(tmp) / "alone.tsv", surface.RELATIONAL_MANIFEST
            surface.write_manifest(tool.tables_alone(rows, anchors()), alone)
            sets: dict[str, list[int]] = {}
            for anchor in anchors().values():
                _, name, weight = anchor.split(":")
                sets.setdefault(name, []).append(int(weight))
            self.assertEqual(len(sets), 8)
            lines = [f"Level anchor: {name}, {len(w)} slots, weight {sum(w)}.\n" for name, w in sets.items()]
            slots = "Surface: 1750 free linear slots, 0 mean anchors.\n"
            good = slots + "".join(lines)
            tool.check_free(good, alone)
            # The tracked manifest frees 3,012 linear slots and 59 knobs.
            for text, manifest in (("Surface: 3012 free linear slots, 26 mean anchors.\n" + "".join(lines), alone),
                                   ("Surface: 1750 free linear slots, 3 mean anchors.\n" + "".join(lines), alone),
                                   ("", alone), (good, tracked), (slots, alone), (slots + "".join(lines[1:]), alone),
                                   (good.replace("weight ", "weight 1", 1), alone)):
                with self.assertRaises(tool.FitError):
                    tool.check_free(text, manifest)


class AnchoredForm(unittest.TestCase):
    def score(self, values, pos) -> np.ndarray:
        out = np.zeros(2)
        for fid in ("F6", "F15"):
            n = len(rel.FAMILIES[fid].cells)
            for cell, count in rel.FAMILIES[fid].counts(pos).items():
                out += count * np.array([values[fid][cell], values[fid][n + cell]])
        return out

    def test_it_scores_every_position_as_before(self):
        tables, values = made_up(1)
        moved = tables.anchored(values)
        self.assertGreater(np.abs(moved["F15"] - values["F15"]).max(), 1)
        live = apart = 0
        for fen in hand.random_fens(600, seed=31):
            pos = rel.Position(fen)
            if not pos.queenless:
                continue
            # A knight on h8, in its own view, stands on the one fixed square.
            corner = any(63 in side.ours[rel.N] for side in pos.sides())
            same = np.allclose(self.score(values, pos), self.score(moved, pos), atol=1e-9)
            self.assertTrue(same or corner, fen)
            live += 1
            apart += corner
        self.assertGreater(live, 200)
        self.assertLess(apart, live // 10)

    def test_the_levels_are_gone_and_the_form_is_its_own(self):
        tables, values = made_up(2)
        once = tables.anchored(values)
        for fid, runs in (("F6", rel.FAMILIES["F6"].levels), ("F15", rel.FAMILIES["F15"].levels)):
            n = len(rel.FAMILIES[fid].cells)
            for h in range(2):
                for run in runs:
                    cells = [c for c in run if tables.free[fid][h * n + c]]
                    mean = once[fid][[h * n + c for c in cells]] @ tables.seen[fid][cells]
                    self.assertAlmostEqual(mean / tables.seen[fid][cells].sum(), 0.0, places=9)
        twice = tables.anchored(once)
        for fid in tool.TABLES:
            np.testing.assert_allclose(twice[fid], once[fid], atol=1e-9)
            self.assertFalse(once[fid][~tables.free[fid]].any())

    def test_a_shifted_level_does_not_lower_the_correlation(self):
        tables, values = made_up(3)
        other = {fid: v.copy() for fid, v in values.items()}
        n6, n15 = len(rel.FAMILIES["F6"].cells), len(rel.FAMILIES["F15"].cells)
        other["F6"][0:9] += 300                                 # the knight's mobility, middlegame
        knights = np.arange(48, 112)
        other["F15"][knights[tables.free["F15"][knights]]] -= 300
        other["F15"][n15 + 240:n15 + 304] += 500                # the kings' squares, endgame
        raw = np.corrcoef(np.concatenate([values[f] for f in tool.TABLES]),
                          np.concatenate([other[f] for f in tool.TABLES]))[0, 1]
        self.assertLess(raw, 0.9)
        self.assertGreater(tables.correlation(values, other)["all"], 0.9999)
        self.assertEqual(tables.correlation(values, other)["slots"], 1750)
        wrong = {fid: np.where(tables.free[fid], np.random.default_rng(4).permutation(v), 0)
                 for fid, v in values.items()}
        self.assertLess(tables.correlation(values, wrong)["all"], 0.5)
        self.assertEqual(n6, 38)


    def test_a_pieces_level_is_its_weighted_mean(self):
        tables, values = made_up(6)
        n = len(rel.FAMILIES["F6"].cells)
        values["F6"][n + 23:n + 38] = 12.0
        got = tables.levels(values)
        self.assertEqual(set(got), {f"MobQueenless {p}" for p in "NBR"} | {f"PstQueenless {p}" for p in "PNBRK"})
        self.assertAlmostEqual(got["MobQueenless R"][1], 12.0)
        anchored = tables.levels(tables.anchored(values))
        self.assertAlmostEqual(anchored["MobQueenless R"][1], 0.0)
        self.assertAlmostEqual(anchored["PstQueenless R"][1], got["PstQueenless R"][1] + 12.0)


class Schedule(unittest.TestCase):
    def test_the_command_carries_the_registered_schedule(self):
        paths = [Path(name) for name in ("tuner", "seed", "surface", "train", "validation", "out")]
        command = tool.stage_command(*paths, ["--K-phase", "3.035776,1.140313"])
        self.assertEqual(command[:9], ["tuner", "--init", "seed", "--surface", "surface", "--tune", "surface",
                                       "train", "validation"])
        options = command[10:]
        self.assertEqual(options.pop(), "--white-constant")
        self.assertEqual(dict(zip(options[::2], options[1::2])),
                         {"--K-phase": "3.035776,1.140313", "--l2": "1e-11", "--lr": "1.0", "--epochs": "6000",
                          "--patience": "200", "--min-delta": "1e-8", "--max-positions": "0"})
        self.assertEqual(len(options), 14)


class Report(unittest.TestCase):
    LOG = ("Stopped at epoch 812: no holdout gain for 200 epochs.\n"
           "Largest move 371.2 of the schedule's bound 812 (lr 1 x 812 epochs).\n"
           "Restored best holdout epoch 612 (holdout=0.0875123).\n"
           "Constant for White: +11.400 +4.100 units, not written; holdout without it 0.08753000\n")

    def test_the_tuners_log_is_read(self):
        got = tool.read_stage(self.LOG)
        self.assertEqual((got["epoch_kept"], got["epochs_run"], got["bound"]), (612, 812, 812.0))
        self.assertEqual(got["white_constant"], [11.4, 4.1])
        for line in self.LOG.splitlines()[1:]:
            with self.assertRaises(tool.FitError):
                tool.read_stage(self.LOG.replace(line, ""))

    def test_the_largest_values_name_their_cells_and_every_large_one(self):
        _, values = made_up(5)
        values = {fid: np.rint(v) for fid, v in values.items()}
        values["F10"][5] = -373
        top = tool.largest(values)
        self.assertEqual(len(top), 20)
        self.assertEqual((top[0]["table"], top[0]["name"], top[0]["value"]),
                         ("PasserBlockerMg", "rank 4 ours", -373))
        values["F12"][:30] = 301
        self.assertGreaterEqual(len(tool.largest(values)), 31)


@unittest.skipUnless(os.environ.get("BASILISK_TEXEL_RELATIONAL"),
                     "BASILISK_TEXEL_RELATIONAL names no tuner with the relational tables")
class Stage(unittest.TestCase):
    def test_the_schedule_runs_and_moves_the_tables_alone(self):
        tuner = Path(os.environ["BASILISK_TEXEL_RELATIONAL"])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "surface.tsv"
            surface.write_manifest(tool.tables_alone(surface.classify(surface.registry(tuner)), anchors()), manifest)

            def pool(name: str, seed: int) -> Path:
                # A made-up result: whoever has more pawns wins, whatever else stands.
                (root / name).mkdir()
                fens = hand.random_fens(1200, seed=seed)
                path = hand.Rows().rows_file(root / name, fens)
                lines = path.read_text(encoding="utf-8").splitlines()
                for k, fen in enumerate(fens):
                    side = rel.Position(fen).white
                    more = len(side.ours[rel.P]) - len(side.theirs[rel.P])
                    result = "1" if more > 0 else "0" if more < 0 else "0.5"
                    lines[k + 2] = lines[k + 2].replace(",0.5,", f",{result},", 1)
                path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
                return path

            train, validation, out = pool("train", 41), pool("validation", 42), root / "out.txt"
            # The schedule itself, with a shorter patience: the last of an option
            # given twice holds, and these few rows gain a little for ever.
            text = rel.run_tuner(tuner, *from_zero(tuner, root), "--surface", str(manifest), "--tune", "surface",
                                 str(train), str(validation), str(out), "--K-phase", "3.035776,1.140313", *tool.SCHEDULE,
                                 "--patience", "30", "--min-delta", "1e-5")
            stage = tool.read_stage(text)
            tool.check_free(text, manifest)
            # The driver's probe, on the right surface and on the tracked one.
            seed = Path(from_zero(tuner, root)[1])
            for chosen, refused in ((manifest, False), (surface.RELATIONAL_MANIFEST, True)):
                done = subprocess.run(tool.probe_command(tuner, seed, chosen, train, root / "probe.txt",
                                                         ["--K-phase", "3.035776,1.140313"]),
                                      capture_output=True, text=True, check=False)
                self.assertIn(done.returncode, (0, 3), done.stderr)
                if refused:
                    with self.assertRaises(tool.FitError):
                        tool.check_free(done.stdout, chosen)
                else:
                    tool.check_free(done.stdout, chosen)
            self.assertGreater(stage["epoch_kept"], 0)
            self.assertLess(stage["epochs_run"], 6000)
            vector = tool.driver.read_vector(out)
            slots = tool.driver.read_vector(seed)
            moved = {g[:-2] for (g, s, v), (h, t, w) in zip(vector, slots) if v != w}
            self.assertEqual([(g, s) for g, s, _ in vector], [(g, s) for g, s, _ in slots])
            self.assertTrue(moved and moved <= set(surface.RELATIONAL_TABLES), moved)
            fixed = {fid: v[~freedom()[fid]] for fid, v in tool.tables_of(vector).items()}
            self.assertFalse(any(v.any() for v in fixed.values()))
            # The anchors hold but for the rounding of each value to an integer.
            levels = made_up(8)[0].levels(tool.tables_of(vector))
            for name in ("MobQueenless N", "MobQueenless B", "MobQueenless R", "PstQueenless K"):
                self.assertLess(max(map(abs, levels[name])), 0.5, name)


@unittest.skipUnless(os.environ.get("BASILISK_TEXEL_RELATIONAL"),
                     "BASILISK_TEXEL_RELATIONAL names no tuner with the relational tables")
class PlantedLevel(unittest.TestCase):
    """Results in which a rook without queens is worth 200 more in the middlegame,
    with the rook's queenless mobility cells and squares free. The two tables hold
    that level alike, so the prior decides where it goes: mostly to the fifteen
    mobility cells, unless the anchor forbids it."""
    LEVEL, K, L2, COPIES = 200.0, 1.0, 1e-11, 40
    MOBILITY, SQUARES = ("MobQueenlessMg", range(23, 38)), ("PstQueenlessMg", range(176, 240))

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name)
        cls.tuner = Path(os.environ["BASILISK_TEXEL_RELATIONAL"])
        cls.registry = surface.registry(cls.tuner)
        at = {(r.group, r.sub): r.index for r in cls.registry}
        slots = [(group, c) for group, cells in (cls.MOBILITY, cls.SQUARES) for c in cells]
        fens = [fen for fen in hand.random_fens(5000, seed=51)
                if rel.Position(fen).queenless and "R" in fen.split()[0].upper()]
        (cls.root / "probe").mkdir()
        probe = hand.Rows().rows_file(cls.root / "probe", fens)
        cls.zero = from_zero(cls.tuner, cls.root)
        rel.run_tuner(cls.tuner, *cls.zero, "--dump-row-lines", str(probe), str(cls.root / "lines"))
        rel.run_tuner(cls.tuner, *cls.zero, "--dump-coeffs", str(probe), str(cls.root / "coeffs"))
        lines = [line.split() for line in (cls.root / "lines").read_text().splitlines()]
        played = np.array([float(p[1]) for p in lines])
        x = np.fromfile(cls.root / "coeffs", dtype="<f8").reshape(len(lines), -1)[:, [at[s] for s in slots]]
        rook = x[:, len(cls.MOBILITY[1]):].sum(axis=1)
        expected = 1 / (1 + np.exp(-cls.K * (played + cls.LEVEL * rook) / 400))
        text = probe.read_text(encoding="utf-8").splitlines()
        rows, wins = text[:2], np.rint(expected * cls.COPIES).astype(int)
        for (number, *_), won in zip(lines, wins):
            row = text[int(number) - 1]
            rows += [row.replace(",0.5,", ",1,", 1)] * won + [row.replace(",0.5,", ",0,", 1)] * (cls.COPIES - won)
        cls.rows = cls.root / "rows.csv"
        cls.rows.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        cls.seen = (x != 0).sum(axis=0)
        cls.on = np.flatnonzero(cls.seen)
        cls.x, cls.played, cls.result, cls.slots = x, played, wins / cls.COPIES, slots

    def weights(self, anchored: bool) -> np.ndarray:
        n = np.where(np.arange(len(self.slots)) < len(self.MOBILITY[1]), self.seen, 0).astype(float)
        return n if anchored else np.zeros_like(n)

    def optimum(self, anchored: bool) -> np.ndarray:
        """The least mean loss plus the prior, with the weighted sum at zero, by
        Newton's method on the model the tuner descends."""
        x, n = self.x[:, self.on], self.weights(anchored)[self.on]
        theta, unit = np.zeros(len(self.on)), n / (np.linalg.norm(n) or 1)
        for _ in range(60):
            p = 1 / (1 + np.exp(-self.K * (self.played + x @ theta) / 400))
            slope = p * (1 - p) * self.K / 400
            grad = -2 * x.T @ ((self.result - p) * slope) / len(x) + 2 * self.L2 * theta
            h = 2 * (x * (slope ** 2)[:, None]).T @ x / len(x) + 2 * self.L2 * np.eye(len(theta))
            move = np.linalg.solve(h, grad)
            if anchored:
                across = np.linalg.solve(h, unit)
                move -= across * (unit @ move) / (unit @ across)
            theta -= move
        self.assertLess(np.abs(move).max(), 1e-6)
        out = np.zeros(len(self.slots))
        out[self.on] = theta
        return out

    def fit(self, anchored: bool) -> np.ndarray:
        rows = [surface.Row(**vars(r)) for r in surface.classify(self.registry)]
        n, free = self.weights(anchored), {self.slots[i]: i for i in self.on}
        for row in rows:
            i = free.get((row.group, row.sub))
            row.lo = row.hi = row.step = row.anchor = ""
            if i is None:
                if row.klass == "free":
                    row.fixed("held for the test")
            elif n[i]:
                row.anchor = f"level:rooks:{int(n[i])}"
        manifest, out = self.root / "surface.tsv", self.root / "out.txt"
        surface.write_manifest(rows, manifest)
        text = rel.run_tuner(self.tuner, *self.zero, "--surface", str(manifest), "--tune", "surface", str(self.rows),
                             str(self.rows), str(out), "--K", str(self.K), "--l2", str(self.L2), "--lr", "1.0", "--epochs", "6000",
                             "--patience", "300", "--min-delta", "1e-10", "--max-positions", "0")
        self.assertEqual("Level anchor: rooks" in text, anchored)
        value = {(g, s): v for g, s, v in tool.driver.read_vector(out)}
        return np.array([float(value[s]) for s in self.slots])

    def level(self, theta: np.ndarray, squares: bool) -> float:
        run = slice(len(self.MOBILITY[1]), None) if squares else slice(0, len(self.MOBILITY[1]))
        return float(theta[run] @ self.seen[run] / self.seen[run].sum())

    def test_the_level_goes_where_the_anchor_lets_it(self):
        free, held = self.fit(False), self.fit(True)
        self.assertGreater(self.level(free, False), 2 * self.level(free, True))
        self.assertLess(abs(self.level(held, False)), 0.5)
        self.assertGreater(self.level(held, True), 50)
        self.assertGreater(self.level(held, True), 2 * self.level(free, True))

    def test_the_anchored_fit_is_the_least_loss_under_the_anchor(self):
        for anchored in (False, True):
            with self.subTest(anchored=anchored):
                self.assertLess(np.abs(self.fit(anchored) - self.optimum(anchored)).max(), 1.0)


if __name__ == "__main__":
    unittest.main()
