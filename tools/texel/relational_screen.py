#!/usr/bin/env python3
"""The static screen of the relational families: would a table the engine does
not have predict held-out results better than the head does?

The offset model. A row's score is the head's played score plus, for every new
slot, its value times the cell's count (relational.py) times the tail weight:
the tuner's own derivative of the played score at that placement, so the taper,
the scale factors, winnable's clamps, the endgame layer and the lazy exits are
the engine's. The head's values do not move. The loss is the tuner's, the
squared error of the sigmoid at a K frozen at the head, and the prior is the
tuner's ``--l2``: the mean loss plus a strength times the sum of squares, so a
strength chosen here means the same in a later fit.

A new table can gain by absorbing a small misfit of the values it overlaps. So
what decides is the net: the loss with the family's control freed alone (the
existing slots that hold part of what it says), less the loss with the control
and the family freed. Both arms also hold a free constant for White, which the
games have and a colour-symmetric evaluation cannot: without it, a table whose
counts do not average zero is credited with it. Both are read out of fold: five folds by start position, no
row scored by a model that saw its start in either corpus. A bound is the
statistic less z standard deviations of a bootstrap over starts. Test splits are
never opened.

    python tools/texel/relational_screen.py prepare --tuner EXE --eval-hash EXE \\
        --corpus C=tools/texel/data/corpusC/rows --corpus D=tools/texel/data/corpusD/rows --work DIR
    python tools/texel/relational_screen.py gate 1 --work DIR
    python tools/texel/relational_screen.py gate 2 --work DIR
    python tools/texel/relational_screen.py gate 3 --work DIR
    python tools/texel/relational_screen.py gate 4 --work DIR
    python tools/texel/relational_screen.py screen --work DIR

``prepare`` proves the tuner (exact on both validations, its played hash the
release build's), dumps and counts every row and freezes K. The gates show that
the method works on terms the engine already has; ``--known-bad`` runs a gate on
an input that must fail it. ``screen`` reads the candidate families, once: it
refuses without the four gates passed on the same inputs, and it refuses to run
again over its own report.

Exit status: 0 passed or read, 1 a gate failed, 2 a harness error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from statistics import NormalDist

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bake  # noqa: E402
import relational as rel  # noqa: E402

SEED = 720026
FOLDS = 5
VALIDATION = FOLDS                  # a row's role: its fold, or the validation split
SPLITS = ("train", "validation")
MIN_ROWS, MIN_STARTS = 2000, 1000
GRID = (1e-11, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6)
CONTROL_PRIOR = GRID[0]             # the existing slots' strength, with the family and without
DRAWS = 2000
FAMILY_LEVEL = 0.025                # one-sided, divided by every registered family, read or held
CLUSTER_LINE, CLUSTER_NS = 8.0e-5, 5.0
BLOCK = 65536
CONVERGED = 1.0e-11                 # predicted decrease of the mean loss at the last step
MAX_PASSES = 40


class Refused(Exception):
    """A harness error: the inputs do not belong together, or a fit did not close."""


# ---------------------------------------------------------------------------
# Rows and columns
# ---------------------------------------------------------------------------
@dataclass
class Rows:
    """The rows of every file, in one order: what the model needs of each."""
    played: np.ndarray              # the head's served score, White's view, cp
    weight: dict[str, np.ndarray]   # by placement: (n, 2) for the halves, (n, 1) served
    result: np.ndarray
    phase: np.ndarray               # 0 to 24, which K reads
    start: np.ndarray               # a code a start position, over every file
    role: np.ndarray                # the fold, or VALIDATION
    corpus: np.ndarray
    exit: np.ndarray
    ph: np.ndarray                  # the taper's phase, 0 to 128
    k: np.ndarray | None = None     # K at the row's phase, over 400

    def __len__(self) -> int:
        return len(self.played)

    @property
    def train(self) -> np.ndarray:
        return self.role != VALIDATION


def tail_weights(tail: np.ndarray) -> dict[str, np.ndarray]:
    served = tail["served"][:, None].astype(np.float64)
    return {"first": tail["first"], "second": tail["second"], "served": served,
            "served_phase": served * ((tail["ph"] - 64) / 64.0)[:, None]}


def fold_of(start: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{SEED}:{start}".encode()).digest()[:8], "big") % FOLDS


def phase_band(ph: np.ndarray) -> np.ndarray:
    """Eight equal bands of the taper's phase."""
    return np.minimum(ph // 16, 7)


@dataclass
class Part:
    """Sparse columns over the rows: row i's are ``column[start[i]:start[i + 1]]``,
    each at most once."""
    start: np.ndarray
    column: np.ndarray
    value: np.ndarray
    width: int


class Design:
    """Columns beside the head's score, dense a block of rows at a time.

    ``control`` marks the existing slots' columns, ``active`` those that are
    fitted. ``anchors`` are (columns, weights) whose weighted sum stays zero.
    ``free`` are dense columns with no prior, which no table holds."""

    def __init__(self, rows: Rows, parts: list[Part], control: bool = False, free: np.ndarray | None = None):
        self.rows, self.parts, self.free = rows, parts, free
        self.table = sum(p.width for p in parts)
        self.width = self.table + (free.shape[1] if free is not None else 0)
        self.active = np.ones(self.width, bool)
        self.control = np.full(self.width, control)
        self.anchors: list[tuple[np.ndarray, np.ndarray]] = []

    def block(self, lo: int, hi: int) -> np.ndarray:
        dense = np.zeros((hi - lo, self.width), np.float32)
        flat, offset = dense.reshape(-1), 0
        for p in self.parts:
            a, b = p.start[lo], p.start[hi]
            base = np.repeat(np.arange(hi - lo, dtype=np.int64) * self.width + offset,
                             np.diff(p.start[lo:hi + 1]))
            flat[base + p.column[a:b]] = p.value[a:b]
            offset += p.width
        if self.free is not None:
            dense[:, offset:] = self.free[lo:hi]
        return dense

    def blocks(self):
        n = len(self.rows)
        return [(lo, min(lo + BLOCK, n)) for lo in range(0, n, BLOCK)]

    def penalty(self, strength: float) -> np.ndarray:
        out = np.where(self.control, CONTROL_PRIOR, strength)
        out[self.table:] = 0.0
        return out


def white_constant(rows: Rows) -> np.ndarray:
    """A unit for White in each half, before the first exit."""
    return rows.weight["first"].astype(np.float32)


def stack(*designs: Design, free: np.ndarray | None = None) -> Design:
    """The designs' columns side by side, with ``free`` after them."""
    out = Design(designs[0].rows, [p for d in designs for p in d.parts], free=free)
    offset = 0
    for d in designs:
        out.active[offset:offset + d.table] = d.active[:d.table]
        out.control[offset:offset + d.table] = d.control[:d.table]
        out.anchors += [(columns + offset, weights) for columns, weights in d.anchors]
        offset += d.table
    return out


def family_design(f: rel.Family, counts: rel.Counts, rows: Rows, placement: str | None = None,
                  min_rows: int = MIN_ROWS, min_starts: int = MIN_STARTS) -> Design:
    """A family's columns, one block of cells a half: the count times the half's
    tail weight. A cell that either side fills in too few train rows or starts
    stays at zero, as a copy of an existing slot does, and each level is anchored
    by the cells' train-row counts."""
    if len(counts) != len(rows):
        raise Refused(f"{f.fid}: {len(counts)} counted rows against {len(rows)}")
    weight, sizes = rows.weight[placement or f.placement], np.diff(counts.start)
    parts = []
    for half in f.halves:
        w = weight[:, {"mg": 0, "eg": 1, "served": 0}[half]]
        parts.append(Part(counts.start, counts.cell, (counts.count * np.repeat(w, sizes)).astype(np.float32),
                          len(f.cells)))
    design = Design(rows, parts)
    row = np.repeat(np.arange(len(rows), dtype=np.int64), sizes)
    live = rows.train[row]
    cell, row = counts.cell[live], row[live]
    seen = np.bincount(cell, minlength=len(f.cells))
    keep = seen >= min_rows
    # A start has a game in each corpus and a handful of rows a game, so only a
    # thinly seen cell can have too few starts.
    for c in np.flatnonzero(keep & (seen < 40 * min_starts)):
        keep[c] = len(np.unique(rows.start[row[cell == c]])) >= min_starts
    for h, half in enumerate(f.halves):
        offset = h * len(f.cells)
        design.active[offset:offset + len(f.cells)] = keep
        for where, c in f.copies:
            if where == half:
                design.active[offset + c] = False
        for run in f.levels:
            members = np.array([c for c in run if keep[c]], dtype=np.int64)
            if len(members):
                design.anchors.append((members + offset, seen[members].astype(float)))
    return design


# ---------------------------------------------------------------------------
# The fit
# ---------------------------------------------------------------------------
def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def in_blocks(design: Design, work, jobs: int = 6):
    """Run ``work(lo, hi, dense)`` over the blocks and yield in order."""
    def one(span):
        lo, hi = span
        return work(lo, hi, design.block(lo, hi))
    with ThreadPoolExecutor(jobs) as pool:
        yield from pool.map(one, design.blocks())


@dataclass
class Fit:
    theta: np.ndarray               # (columns, configurations)
    loss: np.ndarray                # (roles, configurations): summed squared error at theta
    passes: int


def role_matrix(role: np.ndarray) -> np.ndarray:
    return (role[:, None] == np.arange(FOLDS + 1)).astype(np.float64)


class Model:
    """Fits of one design: the target and the folds are fixed, the strength and the
    folds left out vary. ``target`` is the game result, or an external expected
    score on the same scale."""

    def __init__(self, design: Design, target: np.ndarray | None = None, offset: np.ndarray | None = None):
        self.d, self.rows = design, design.rows
        if self.rows.k is None:
            raise Refused("K is not set")
        self.y = self.rows.result if target is None else target
        self.offset = self.rows.played if offset is None else offset
        self.n = np.bincount(self.rows.role, minlength=FOLDS + 1).astype(float)
        self.hessian: np.ndarray | None = None

    def curvature(self) -> None:
        """The Gauss-Newton matrix of every role at the offset, once: each fit
        sums the folds it trains on and walks with it."""
        rows, width = self.rows, self.d.width

        def work(lo, hi, dense):
            p = sigmoid(rows.k[lo:hi] * self.offset[lo:hi])
            dense *= (math.sqrt(2.0) * p * (1 - p) * rows.k[lo:hi])[:, None].astype(np.float32)
            out = np.zeros((FOLDS, width, width))
            for f in range(FOLDS):
                part = dense[rows.role[lo:hi] == f]
                out[f] = part.T @ part
            return out
        self.hessian = np.zeros((FOLDS, width, width))
        for piece in in_blocks(self.d, work, jobs=3):
            self.hessian += piece

    def evaluate(self, theta: np.ndarray, trained: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The summed squared error by role, and the summed gradient over the
        roles each configuration trains on."""
        rows = self.rows
        t32, use = theta.astype(np.float32), trained.astype(np.float64)

        def work(lo, hi, dense):
            k = rows.k[lo:hi, None]
            p = sigmoid(k * (self.offset[lo:hi, None] + (dense @ t32).astype(np.float64)))
            e = p - self.y[lo:hi, None]
            roles = role_matrix(rows.role[lo:hi])
            slope = 2.0 * e * p * (1 - p) * k * (roles @ use)
            return roles.T @ (e * e), (dense.T @ slope.astype(np.float32)).astype(np.float64)
        loss = np.zeros((FOLDS + 1, theta.shape[1]))
        grad = np.zeros(theta.shape)
        for one, two in in_blocks(self.d, work):
            loss += one
            grad += two
        return loss, grad

    def walk(self, penalty: np.ndarray, folds: np.ndarray, total: float) -> np.ndarray:
        """The matrix a step multiplies the gradient by: the inverse curvature,
        held to the anchors and to the fitted columns."""
        d = self.d
        on = np.flatnonzero(d.active)
        h = self.hessian[folds].sum(axis=0)[np.ix_(on, on)] / total
        h[np.diag_indices(len(on))] += 2 * penalty[on]
        inverse = np.linalg.inv(h)
        if d.anchors:
            held = np.zeros((len(d.anchors), d.width))
            for i, (columns, weights) in enumerate(d.anchors):
                held[i, columns] = weights / np.linalg.norm(weights)
            held = held[:, on]
            across = inverse @ held.T
            inverse = inverse - across @ np.linalg.solve(held @ across, across.T)
        out = np.zeros((d.width, d.width))
        out[np.ix_(on, on)] = inverse
        return out

    def plan(self, strengths: list[float], left_out: list[int | None]):
        """What each (strength, fold left out) trains on and walks with."""
        if self.hessian is None:
            self.curvature()
        count = len(strengths)
        trained = np.ones((FOLDS + 1, count), bool)
        trained[VALIDATION] = False
        for c, fold in enumerate(left_out):
            if fold is not None:
                trained[fold, c] = False
        total = np.array([self.n[trained[:, c]].sum() for c in range(count)])
        penalties = np.column_stack([self.d.penalty(s) for s in strengths])
        walks = [self.walk(penalties[:, c], trained[:FOLDS, c], total[c]) for c in range(count)]
        return trained, total, penalties, walks

    def regress(self, strengths: list[float], left_out: list[int | None]) -> np.ndarray:
        """The ridge regression of the target's residual at the offset on the
        columns, each times the slope of the expected score there: one step."""
        trained, total, _, walks = self.plan(strengths, left_out)
        _, grad = self.evaluate(np.zeros((self.d.width, len(strengths))), trained)
        return -np.column_stack([walk @ g for walk, g in zip(walks, (grad / total).T)])

    def fit(self, strengths: list[float], left_out: list[int | None], start: np.ndarray | None = None) -> Fit:
        """Minimise the mean loss over the trained folds plus the priors, for every
        (strength, fold left out) at once. ``start`` is one set of values."""
        trained, total, penalties, walks = self.plan(strengths, left_out)
        count = len(strengths)
        theta = np.zeros((self.d.width, count)) if start is None else np.tile(start[:, None], (1, count))
        for passes in range(1, MAX_PASSES + 1):
            loss, grad = self.evaluate(theta, trained)
            grad = grad / total + 2 * penalties * theta
            step = -np.column_stack([walks[c] @ grad[:, c] for c in range(count)])
            decrease = -np.einsum("ic,ic->c", grad, step) / 2
            if (decrease < CONVERGED).all():
                return Fit(theta, loss, passes)
            theta = theta + step
        raise Refused(f"the fit did not close in {MAX_PASSES} passes (last predicted decrease {decrease.max():.1e})")

    def out_of_fold(self, theta: np.ndarray) -> np.ndarray:
        """What every column adds to each train row's score under the fit that left
        its fold out (column f of ``theta`` left fold f out); zero on validation."""
        rows, t32 = self.rows, theta.astype(np.float32)

        def work(lo, hi, dense):
            role = rows.role[lo:hi]
            values = dense @ t32
            picked = values[np.arange(hi - lo), np.minimum(role, FOLDS - 1)]
            return np.where(role == VALIDATION, 0.0, picked)
        return np.concatenate(list(in_blocks(self.d, work)))


def losses(rows: Rows, table: np.ndarray | float = 0.0) -> np.ndarray:
    return (sigmoid(rows.k * (rows.played + table)) - rows.result) ** 2


def fit_k(rows: Rows, mask: np.ndarray) -> tuple[float, float]:
    """K_eg and K_mg, K linear in the phase between them: the least squares of
    the head's score on the masked rows."""
    s, y = rows.played[mask] / 400.0, rows.result[mask]
    t = rows.phase[mask] / 24.0
    basis = np.stack([1 - t, t], axis=1)
    k = np.array([3.0, 1.2])
    for _ in range(100):
        p = sigmoid((basis @ k) * s)
        j = basis * (p * (1 - p) * s)[:, None]
        step = np.linalg.solve(j.T @ j, j.T @ (y - p))
        k = k + step
        if np.abs(step).max() < 1e-9:
            return float(k[0]), float(k[1])
    raise Refused("K did not converge")


def set_k(rows: Rows, k_eg: float, k_mg: float) -> None:
    rows.k = (k_eg + (k_mg - k_eg) * rows.phase / 24.0) / 400.0


# ---------------------------------------------------------------------------
# The bootstrap over starts
# ---------------------------------------------------------------------------
@dataclass
class ByStart:
    """Per-start sums of per-row gains on the train rows, named."""
    rows: Rows
    names: list[str] = field(default_factory=list)
    sums: list[np.ndarray] = field(default_factory=list)

    def __post_init__(self):
        train = self.rows.train
        _, self.code = np.unique(self.rows.start[train], return_inverse=True)
        self.count = np.bincount(self.code).astype(float)

    def add(self, name: str, gain: np.ndarray) -> float:
        """Add a train-row gain (zero elsewhere) and return its mean."""
        if name in self.names:
            raise Refused(f"{name} read twice")
        g = gain[self.rows.train]
        self.names.append(name)
        self.sums.append(np.bincount(self.code, weights=g))
        return float(g.mean())

    def resample(self, seed: int = SEED, draws: int = DRAWS, jobs: int | None = None) -> np.ndarray:
        """The sums over resampled starts, a row a draw: the rows drawn, then every
        name in order. Every name sees the same draws."""
        table = np.column_stack([self.count, *self.sums])
        n, size = len(self.count), 50
        spans = [min(size, draws - i) for i in range(0, draws, size)]
        seeds = np.random.SeedSequence(seed).spawn(len(spans))

        def one(task):
            rng = np.random.default_rng(task[0])
            out = np.empty((task[1], table.shape[1]))
            for i in range(task[1]):
                out[i] = np.bincount(rng.integers(0, n, n), minlength=n) @ table
            return out
        with ThreadPoolExecutor(jobs or rel.workers()) as pool:
            return np.concatenate(list(pool.map(one, zip(seeds, spans))))

    def deviations(self, seed: int = SEED, draws: int = DRAWS, jobs: int | None = None) -> dict[str, float]:
        """Each name's mean's standard deviation over resampled starts."""
        sums = self.resample(seed, draws, jobs)
        sd = (sums[:, 1:] / sums[:, :1]).std(axis=0, ddof=1)
        return {name: float(sd[i]) for i, name in enumerate(self.names)}


def z_at(level: float) -> float:
    """The standard normal's quantile at a one-sided level."""
    return NormalDist().inv_cdf(1 - level)


Z95 = z_at(0.025)


# ---------------------------------------------------------------------------
# Reading one family
# ---------------------------------------------------------------------------
@dataclass
class Reading:
    strength: float
    curve: list[tuple[float, float]]    # each strength's validation gain over the head
    loss: np.ndarray                    # each row's loss, out of fold on train
    theta: np.ndarray                   # the table's values, fitted on every train row
    constant: np.ndarray                # and the constant for White beside them
    passes: int

    @property
    def validation_gain(self) -> float:
        return dict(self.curve)[self.strength]


def read_design(design: Design | None, rows: Rows, strengths=GRID, start: np.ndarray | None = None) -> Reading:
    """The design beside the constant for White, or the constant alone. The strength
    is chosen on validation, from a fit on every train row; then the five folds are
    fitted at it."""
    white = white_constant(rows)
    whole = stack(design, free=white) if design else Design(rows, [], free=white)
    model = Model(whole)
    base = losses(rows)[rows.role == VALIDATION].sum()
    strengths = list(strengths)
    if start is not None:
        start = np.concatenate([start, np.zeros(white.shape[1])])
    fit = model.fit(strengths, [None] * len(strengths), start)
    gains = (base - fit.loss[VALIDATION]) / model.n[VALIDATION]
    best = int(np.argmax(gains))
    theta = fit.theta[:, best]
    folds = model.fit([strengths[best]] * FOLDS, list(range(FOLDS)), theta)
    return Reading(strengths[best], [(float(s), float(g)) for s, g in zip(strengths, gains)],
                   losses(rows, model.out_of_fold(folds.theta)), theta[:whole.table], theta[whole.table:],
                   fit.passes + folds.passes)


def read_constant(rows: Rows) -> Reading:
    """The head beside the constant for White alone: what a table is read over."""
    return read_design(None, rows, (CONTROL_PRIOR,))


@dataclass
class Net:
    """A family read over its control, each row's losses out of fold."""
    freed: np.ndarray                   # with the control alone
    both: np.ndarray                    # with the control and the family
    reading: Reading                    # of the two together
    control_gain: float                 # on validation


class Controls:
    """Each control fitted once, alone, at its own prior."""

    def __init__(self, work: "Work", rows: Rows):
        self.work, self.rows = work, rows
        self.done: dict[tuple[str, ...], tuple[Design, Reading]] = {}

    def get(self, groups: tuple[str, ...]) -> tuple[Design, Reading]:
        key = tuple(sorted(set(groups)))
        if key not in self.done:
            design = self.work.control(self.rows, key)
            self.done[key] = design, read_design(design, self.rows, (CONTROL_PRIOR,))
        return self.done[key]

    def net(self, groups: tuple[str, ...], *families: Design) -> Net:
        design, alone = self.get(groups)
        start = np.concatenate([alone.theta, np.zeros(sum(f.table for f in families))])
        both = read_design(stack(design, *families), self.rows, start=start)
        return Net(alone.loss, both.loss, both, alone.validation_gain)


# ---------------------------------------------------------------------------
# The work directory
# ---------------------------------------------------------------------------
class Work:
    """The prepared inputs: each corpus split's tail, rows, counts and columns."""

    def __init__(self, path: Path):
        self.path = path
        self.meta = json.loads((path / "prepared.json").read_text(encoding="utf-8"))
        self.tuner = Path(self.meta["tuner"])
        if rel.sha256_file(self.tuner) != self.meta["tuner_sha256"]:
            raise Refused(f"{self.tuner} is not the tuner the rows were prepared with")
        if self.meta["relational_sha256"] != rel.sha256_file(HERE / "relational.py"):
            raise Refused("relational.py changed since the rows were prepared; prepare again")
        self.free = free_slots(Path(self.meta["surface"]), [(s[0], s[1]) for s in self.meta["slots"]])
        self.files = [(corpus, split) for corpus in self.meta["corpora"] for split in SPLITS]
        self.slots = [tuple(s) for s in self.meta["slots"]]

    def name(self, corpus: str, split: str) -> Path:
        return self.path / f"{corpus}.{split}"

    def rows_file(self, corpus: str, split: str) -> Path:
        return Path(self.meta["corpora"][corpus]["dir"]) / f"{split}.csv"

    def identity(self) -> dict:
        return {"tuner_sha256": self.meta["tuner_sha256"], "relational_sha256": self.meta["relational_sha256"],
                "screen_sha256": rel.sha256_file(Path(__file__).resolve()),
                "corpora": {c: v["sha256"] for c, v in self.meta["corpora"].items()}}

    def facts(self) -> dict[str, np.ndarray]:
        """What the rows files say of each used row, joined over the files."""
        parts = [np.load(str(self.name(c, s)) + ".rows.npz") for c, s in self.files]
        out = {key: np.concatenate([p[key] for p in parts]) for key in ("line", "result", "phase", "role", "start_id")}
        codes, out["start"] = np.unique(out.pop("start_id"), return_inverse=True)
        out["corpus"] = np.concatenate([np.full(len(p["line"]), list(self.meta["corpora"]).index(c), np.int8)
                                        for (c, _), p in zip(self.files, parts)])
        return out

    def tails(self, vector: Path | None = None, tag: str = "") -> list[np.ndarray]:
        """The tail dump of every file, at the head or at another vector."""
        out = []
        for corpus, split in self.files:
            path = Path(str(self.name(corpus, split)) + (f".{tag}" if tag else "") + ".tail")
            if vector is not None:
                rel.run_tuner(self.tuner, "--init", str(vector), "--dump-tail",
                              str(self.rows_file(corpus, split)), str(path))
            out.append(np.fromfile(path, rel.TAIL))
        return out

    def load(self) -> Rows:
        return self.assemble(self.tails(), self.facts())

    def assemble(self, tails: list[np.ndarray], facts: dict[str, np.ndarray]) -> Rows:
        tail = np.concatenate(tails)
        if not np.array_equal(tail["line"], facts["line"]):
            raise Refused("the tails and the rows do not name the same lines")
        rows = Rows(tail["played"].astype(np.float64), tail_weights(tail), facts["result"], facts["phase"],
                    facts["start"], facts["role"], facts["corpus"], tail["exit"], tail["ph"])
        check_folds(rows)
        set_k(rows, self.meta["k_eg"], self.meta["k_mg"])
        return rows

    def counts(self, fid: str) -> rel.Counts:
        parts = [rel.load_counts(Path(str(self.name(c, s)) + ".counts"), fid,
                                 {"module_sha256": self.meta["relational_sha256"]}) for c, s in self.files]
        offsets = np.cumsum([0] + [p.start[-1] for p in parts])
        return rel.Counts(np.concatenate([parts[0].start[:1]] + [p.start[1:] + o for p, o in zip(parts, offsets)]),
                          np.concatenate([p.cell for p in parts]), np.concatenate([p.count for p in parts]))

    def control(self, rows: Rows, groups: tuple[str, ...]) -> Design:
        """The free slots of the named groups, as the tuner's coefficients."""
        named = {group for group, _, _ in self.slots}
        if not set(groups) <= named:
            raise Refused(f"no group is named {sorted(set(groups) - named)}")
        wanted = [i for i, (group, _, _) in enumerate(self.slots) if group in groups and self.free[i]]
        remap = np.full(len(self.slots), -1, np.int32)
        remap[wanted] = np.arange(len(wanted))
        starts, columns, values, offset = [np.zeros(1, np.int64)], [], [], 0
        for corpus, split in self.files:
            base = str(self.name(corpus, split)) + ".columns"
            start = np.load(base + ".start.npy")
            column = remap[np.load(base + ".slot.npy")]
            keep = column >= 0
            kept = np.concatenate([[0], np.cumsum(keep, dtype=np.int64)])
            starts.append(kept[start[1:]] + offset)
            offset += int(kept[-1])
            columns.append(column[keep].astype(np.uint16))
            values.append(np.load(base + ".value.npy")[keep])
        return Design(rows, [Part(np.concatenate(starts), np.concatenate(columns), np.concatenate(values),
                                  len(wanted))], control=True)

    def design(self, rows: Rows, fid: str, placement: str | None = None, counts: rel.Counts | None = None) -> Design:
        return family_design(rel.family(fid), counts or self.counts(fid), rows, placement)

    def vector(self, name: str, change) -> Path:
        """A complete vector file: the head's values through ``change(group, sub, value)``."""
        path = self.path / f"{name}.txt"
        path.write_text(bake.format_vector([(g, s, change(g, s, v)) for g, s, v in self.slots],
                                           bake.vector_hash(self.slots)), encoding="utf-8", newline="\n")
        return path

    def head_values(self, fid: str) -> np.ndarray:
        """An existing term's values at the head, in its family's column order."""
        groups = rel.CONTROLS[fid].control
        return np.array([v for name in groups for g, _, v in self.slots if g == name], float)


def check_folds(rows: Rows) -> None:
    """No start lies in two folds, or in a fold and validation, over the corpora."""
    pairs = np.unique(rows.start.astype(np.int64) * (FOLDS + 1) + rows.role)
    if len(pairs) != len(np.unique(rows.start)):
        raise Refused("a start lies in two folds")


def free_slots(surface: Path, slots: list[tuple[str, int]]) -> np.ndarray:
    """Which slots the surface manifest lets a linear fit move."""
    lines = [line for line in surface.read_text(encoding="utf-8").splitlines() if not line.startswith("#")]
    header = lines[0].split("\t")
    rows = [dict(zip(header, line.split("\t"))) for line in lines[1:]]
    if [(r["group"], int(r["sub"])) for r in rows] != slots:
        raise Refused(f"{surface} is not the tuner's registry")
    return np.array([r["class"] == "free" and r["stage"] == "linear" for r in rows])


def read_rows_file(path: Path, lines: np.ndarray, validation: bool) -> dict[str, np.ndarray]:
    results, phases, starts, roles = [], [], [], []
    wanted = iter(lines.tolist())
    want = next(wanted, None)
    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            if number == want:
                _, result, _, start, _, phase = line.rstrip("\r\n").split(",")
                results.append(float(result))
                phases.append(int(phase))
                starts.append(int(start, 16))
                roles.append(VALIDATION if validation else fold_of(start))
                want = next(wanted, None)
    if want is not None:
        raise Refused(f"{path} has no line {want}")
    return {"line": lines, "result": np.array(results), "phase": np.array(phases, np.int8),
            "start_id": np.array(starts, np.uint64), "role": np.array(roles, np.int8)}


def control_groups() -> tuple[str, ...]:
    return tuple(sorted({group for f in rel.FAMILIES.values() for group in f.control}))


def cmd_prepare(args) -> int:
    corpora = {}
    for spec in args.corpus:
        name, _, where = spec.partition("=")
        if not where or not name.isalnum():
            raise Refused(f"--corpus takes NAME=DIR, not {spec!r}")
        where = Path(where).resolve()
        manifest = json.loads((where / "manifest.json").read_text(encoding="utf-8"))
        hashes = {}
        for split in SPLITS:
            published = manifest["output"][split]
            actual = rel.sha256_file(where / published["file"])
            if published["file"] != f"{split}.csv" or actual != published["sha256"].upper():
                raise Refused(f"{where / published['file']} is not the corpus's published {split} split")
            hashes[split] = actual
        corpora[name] = {"dir": str(where), "sha256": hashes}
    work, tuner = args.work.resolve(), args.tuner.resolve()
    work.mkdir(parents=True, exist_ok=False)
    slots = rel.slot_table(tuner)
    proofs = {}
    for name, corpus in corpora.items():
        validation = Path(corpus["dir"]) / "validation.csv"
        verify = rel.run_tuner(tuner, "--verify", str(validation), "--max-positions", "0")
        if not verify.rstrip().endswith("PASS: the model reproduces the engine on every row."):
            raise Refused(f"the tuner does not reproduce the engine on {validation}")
        played = rel.run_tuner(tuner, "--played-hash", str(validation)).split()[-1]
        done = subprocess.run([str(args.eval_hash), str(validation)], capture_output=True, text=True)
        served = {k: v for k, _, v in (line.partition(": ") for line in done.stdout.splitlines())}.get("served_hash")
        if done.returncode or served != played:
            raise Refused(f"{name}: the tuner's played hash {played} is not the release build's {served}")
        proofs[name] = played
        print(f"{name}: --verify exact, played hash {played} is the release build's", flush=True)
    for name, corpus in corpora.items():
        for split in SPLITS:
            rows, base = Path(corpus["dir"]) / f"{split}.csv", work / f"{name}.{split}"
            rel.run_tuner(tuner, "--dump-tail", str(rows), f"{base}.tail")
            lines = np.fromfile(f"{base}.tail", rel.TAIL)["line"]
            np.savez(f"{base}.rows.npz", **read_rows_file(rows, lines, split == "validation"))
            rel.run_tuner(tuner, "--dump-columns", str(rows), f"{base}.raw", ",".join(control_groups()))
            raw = np.fromfile(f"{base}.raw", rel.COLUMN)
            np.save(f"{base}.columns.start.npy", np.concatenate(
                [[0], np.cumsum(np.bincount(raw["row"], minlength=len(lines)), dtype=np.int64)]))
            np.save(f"{base}.columns.slot.npy", raw["slot"].astype(np.uint16))
            np.save(f"{base}.columns.value.npy", raw["value"])
            del raw
            Path(f"{base}.raw").unlink()
            meta = rel.identity(rows, lines)
            fids = (*rel.FAMILIES, *rel.CONTROLS)
            for fid, counts in rel.count_rows(rows, lines, fids).items():
                rel.save_counts(Path(f"{base}.counts"), fid, counts, meta)
            print(f"{name} {split}: {len(lines)} used rows dumped and counted", flush=True)
    meta = {"tuner": str(tuner), "tuner_sha256": rel.sha256_file(tuner),
            "eval_hash_sha256": rel.sha256_file(args.eval_hash),
            "relational_sha256": rel.sha256_file(HERE / "relational.py"),
            "surface": str(args.surface.resolve()), "surface_sha256": rel.sha256_file(args.surface),
            "played_hash": proofs, "corpora": corpora, "slots": slots, "k_eg": 1.0, "k_mg": 1.0}
    (work / "prepared.json").write_text(json.dumps(meta), encoding="utf-8")
    rows = Work(work).load()
    meta["k_eg"], meta["k_mg"] = fit_k(rows, ~rows.train)
    (work / "prepared.json").write_text(json.dumps(meta), encoding="utf-8")
    train = rows.train
    print(f"K on both validations: K_eg {meta['k_eg']:.6f}, K_mg {meta['k_mg']:.6f}; "
          f"{train.sum()} train rows of {len(np.unique(rows.start[train]))} starts, {(~train).sum()} validation rows")
    return 0


# ---------------------------------------------------------------------------
# The method gates
# ---------------------------------------------------------------------------
GATE1_STEP, GATE1_ROWS = 8, 100000
GATE1_UNEXPLAINED, GATE1_MOVED = 0.05, 0.01
GATE1_TEMPO_CP, GATE1_TEMPO_SHARE = 1.0, 0.99
GATE2_SHARE = {"KING_PROTECTOR": 0.90, "CONNECTED": 0.85, "TEMPO": 0.90}
GATE2_UNITS, GATE2_RELATIVE = 2.0, 0.15
# The terms whose fitted values must also be the head's. A table's rare cells have
# sampling errors wider than the tolerance, and one group's best values alone are not
# those of a fit of the whole surface, so a table is read on its recovery.
GATE2_VALUES = ("KING_PROTECTOR", "TEMPO")
NOTHING = 5.0e-6                    # what gates 3 and 4 call nothing


def join_lines(a: list[np.ndarray], b: list[np.ndarray], take: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The rows ``take`` of a and the same rows of b, where b holds them: a
    moved term can turn a row into a verdict, which leaves the dump."""
    def keys(dumps):
        which = np.repeat(np.arange(len(dumps), dtype=np.int64), [len(d) for d in dumps])
        return which << 32 | np.concatenate([d["line"] for d in dumps])
    ka, kb = keys(a), keys(b)
    at = np.searchsorted(kb, ka[take])
    found = kb[np.minimum(at, len(kb) - 1)] == ka[take]
    return take[found], at[found]


def row_totals(work: "Work", fid: str) -> np.ndarray:
    """The sum of a term's counts in each row."""
    counts = work.counts(fid)
    return np.diff(np.concatenate([[0.0], np.cumsum(counts.count, dtype=np.float64)])[counts.start])


def gate1(work: Work, known_bad: bool) -> dict:
    """The tail weights are the engine's: the predicted change of the played
    score against the tuner's own, for a term on either side of the first exit.
    The engine's score is an integer and an exit can move, so the read is the
    share of the change left unexplained, by exit, on the rows that keep theirs.
    The tempo, which the engine truncates on its own, is read apart. Known-bad:
    each of the two terms in turn at the other's placement."""
    fids = ("KING_PROTECTOR", "CONNECTED")
    groups = {g for fid in fids for g in rel.CONTROLS[fid].control}
    head = work.tails()
    a = np.concatenate(head)
    sample = np.flatnonzero(work.facts()["role"] == VALIDATION)
    sample = np.sort(np.random.default_rng(SEED).permutation(sample)[:GATE1_ROWS])
    moved = work.tails(work.vector("gate1", lambda g, s, v: v + GATE1_STEP * (g in groups)), "gate1")
    b = np.concatenate(moved)
    take, at = join_lines(head, moved, sample)
    change = (b["played"][at] - a["played"][take]).astype(float)
    kept, weight = a["exit"][take] == b["exit"][at], tail_weights(a[take])
    totals = {fid: row_totals(work, fid)[take] for fid in fids}

    def read(misplaced: str | None) -> dict:
        predicted = np.zeros(len(take))
        for fid in fids:
            place = rel.CONTROLS[fid].placement
            if fid == misplaced:
                place = {"first": "second", "second": "first"}[place]
            predicted += GATE1_STEP * totals[fid] * weight[place].sum(axis=1)
        error = predicted - change
        out = {"misplaced": misplaced, "mean_absolute_error": float(np.abs(error).mean()), "exits": []}
        for x in range(3):
            k = kept & (a["exit"][take] == x)
            out["exits"].append({"exit": x, "rows": int(k.sum()), "mean_absolute_error": float(np.abs(error[k]).mean()),
                                 "unexplained": float((error[k] ** 2).sum() / (change[k] ** 2).sum())})
        out["passed"] = all(e["unexplained"] <= GATE1_UNEXPLAINED for e in out["exits"])
        return out
    reads = [read(fid) for fid in fids] if known_bad else [read(None)]
    out = {"rows": len(take), "moved_exit": float(1 - kept.mean()), "reads": reads}
    if known_bad:
        # Both misplacements must be caught, so one that passes is the failure.
        out["passed"] = any(r["passed"] for r in reads)
        return out

    moved = work.tails(work.vector("gate1-tempo", lambda g, s, v: v + GATE1_STEP * (g == "Tempo")), "gate1-tempo")
    b = np.concatenate(moved)
    take, at = join_lines(head, moved, sample)
    tempo = next(v for g, _, v in work.slots if g == "Tempo")
    unit = float(a["served"].max())          # the conversion to centipawns, undamped
    truncated = int((tempo + GATE1_STEP) * unit) - int(tempo * unit)
    predicted = row_totals(work, "TEMPO")[take] * truncated * a["served"][take] / unit
    error = np.abs(predicted - (b["played"][at] - a["played"][take]))
    out["tempo"] = {"served_cp": truncated, "within": float((error <= GATE1_TEMPO_CP).mean())}
    out["passed"] = bool(reads[0]["passed"] and out["moved_exit"] <= GATE1_MOVED
                         and out["tempo"]["within"] >= GATE1_TEMPO_SHARE)
    return out


def without(work: Work, fid: str, tag: str) -> Rows:
    """The rows as the engine would serve them with an existing term at 0."""
    groups = rel.CONTROLS[fid].control
    tails = work.tails(work.vector(tag, lambda g, s, v: 0 if g in groups else v), tag)
    return work.assemble(tails, work.facts())


def gate2(work: Work, known_bad: bool) -> dict:
    """A known term is found at its size: set to 0 in the base and offered as a
    family. Known-bad: offered with its counts shuffled between rows, which must
    fail for every term."""
    head = read_constant(work.load()).loss
    out: dict = {"terms": {}}
    for fid, share in GATE2_SHARE.items():
        f, rows = rel.CONTROLS[fid], without(work, fid, f"gate2-{fid}")
        train = rows.train
        base = read_constant(rows).loss
        cost = float((base - head)[train].mean())
        counts = work.counts(fid)
        design = work.design(rows, fid, counts=permuted(counts, rows, SEED) if known_bad else counts)
        reading = read_design(design, rows)
        gain = float((base - reading.loss)[train].mean())
        want, on = work.head_values(fid), design.active
        close = np.abs(reading.theta - want) <= np.maximum(GATE2_UNITS, GATE2_RELATIVE * np.abs(want))
        out["terms"][fid] = {
            "cost": cost, "gain": gain, "share": gain / cost, "needed": share, "strength": reading.strength,
            "curve": reading.curve, "passes": reading.passes, "values": int(on.sum()),
            "values_close": int((close & on).sum()), "fitted": [round(float(x), 2) for x in reading.theta],
            "head": want.tolist(), "active": on.tolist(), "recovered": bool(gain >= share * cost),
            "values_required": fid in GATE2_VALUES,
            "passed": bool(gain >= share * cost and (fid not in GATE2_VALUES or (close | ~on).all()))}
    # A known-bad term that passes is the failure, so one is enough.
    out["passed"] = (any if known_bad else all)(t["passed"] for t in out["terms"].values())
    return out


def take_counts(counts: rel.Counts, order: np.ndarray) -> rel.Counts:
    """The counts of the rows ``order`` names, in that order."""
    start, take = gather(counts.start, order)
    return rel.Counts(start, counts.cell[take], counts.count[take])


def gather(start: np.ndarray, order: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The offsets and the entries of a sparse table's rows in another order."""
    sizes = np.diff(start)[order]
    out = np.concatenate([[0], np.cumsum(sizes, dtype=np.int64)])
    return out, np.repeat(start[:-1][order] - out[:-1], sizes) + np.arange(out[-1])


def permuted(counts: rel.Counts, rows: Rows, seed: int) -> rel.Counts:
    """The counts' rows shuffled within corpus, split and phase band."""
    rng = np.random.default_rng(seed)
    order = np.arange(len(rows))
    key = (rows.corpus.astype(np.int64) * 2 + rows.train) * 8 + phase_band(rows.ph)
    by_key = np.argsort(key, kind="stable")
    for group in np.split(by_key, np.flatnonzero(np.diff(key[by_key])) + 1):
        order[group] = rng.permutation(group)
    return take_counts(counts, order)


def with_interval(by_start: ByStart, means: dict[str, float]) -> dict[str, dict]:
    sd = by_start.deviations()
    return {name: {"gain": mean, "sd": sd[name], "low": mean - Z95 * sd[name], "high": mean + Z95 * sd[name]}
            for name, mean in means.items()}


def reads_nothing(r: dict) -> bool:
    """Small, and not above zero. It may lie below: the bootstrap resamples the
    starts and holds the fits, so it does not carry what fitting noise costs."""
    return abs(r["gain"]) < NOTHING and r["low"] <= 0.0


def gate3(work: Work, known_bad: bool) -> dict:
    """A null finds nothing: F2's rows permuted, alone and over F2's control.
    Known-bad: an existing term the base lacks, not permuted."""
    if known_bad:
        rows = without(work, "CONNECTED", "gate3")
        design = work.design(rows, "CONNECTED")
    else:
        rows = work.load()
        design = work.design(rows, "F2", counts=permuted(work.counts("F2"), rows, SEED))
    by_start, reading, means = ByStart(rows), read_design(design, rows), {}
    means["alone"] = by_start.add("alone", read_constant(rows).loss - reading.loss)
    if not known_bad:
        net = Controls(work, rows).net(rel.FAMILIES["F2"].control, design)
        means["net"] = by_start.add("net", net.freed - net.both)
    reads = with_interval(by_start, means)
    return {"reads": reads, "strength": reading.strength, "curve": reading.curve,
            "passed": all(reads_nothing(r) for r in reads.values())}


def gate4(work: Work, known_bad: bool) -> dict:
    """A duplicate reads nothing: an existing term offered again over itself.
    Known-bad: offered over another term's control, on a base that lacks it."""
    f = rel.CONTROLS["KING_PROTECTOR"]
    rows = without(work, f.fid, "gate4") if known_bad else work.load()
    net = Controls(work, rows).net(("Tempo",) if known_bad else f.control, work.design(rows, f.fid))
    by_start = ByStart(rows)
    reads = with_interval(by_start, {"net": by_start.add("net", net.freed - net.both)})
    return {"reads": reads, "strength": net.reading.strength, "curve": net.reading.curve,
            "passed": abs(reads["net"]["gain"]) < NOTHING}


GATES = {1: gate1, 2: gate2, 3: gate3, 4: gate4}


def cmd_gate(args) -> int:
    began, work = time.monotonic(), Work(args.work)
    result = GATES[args.number](work, args.known_bad)
    result = {"gate": args.number, "known_bad": args.known_bad, "identity": work.identity(),
              "seconds": round(time.monotonic() - began, 1), **result}
    name = f"gate{args.number}" + (".known-bad" if args.known_bad else "")
    (work.path / f"{name}.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (work.path / f"{name}.txt").write_text(render_gate(result), encoding="utf-8")
    print(render_gate(result), end="")
    return 0 if result["passed"] else 1


def render_gate(r: dict) -> str:
    out = [f"gate {r['gate']}{' on its known-bad input' if r['known_bad'] else ''} ({r['seconds']:.0f} s)"]
    if r["gate"] == 1:
        out.append(f"  {r['rows']} validation rows, two terms moved by {GATE1_STEP}; the exit moved on "
                   f"{r['moved_exit']:.4f} of them (at most {GATE1_MOVED})")
        for read in r["reads"]:
            if read["misplaced"]:
                out.append(f"  {read['misplaced']} at the wrong placement:")
            for e in read["exits"]:
                out.append(f"  exit {e['exit']}: {e['rows']:6d} rows, error {e['mean_absolute_error']:.3f} cp, "
                           f"unexplained {e['unexplained']:.4f} (at most {GATE1_UNEXPLAINED})")
        if "tempo" in r:
            out.append(f"  the tempo: {r['tempo']['served_cp']} cp served, within {GATE1_TEMPO_CP:.0f} cp on "
                       f"{r['tempo']['within']:.4f} (at least {GATE1_TEMPO_SHARE})")
    elif r["gate"] == 2:
        for fid, t in r["terms"].items():
            out.append(f"  {fid}: removal costs {t['cost']:.3e}, the model recovers {t['gain']:.3e}, "
                       f"{t['share']:.1%} (at least {t['needed']:.0%}); strength {t['strength']:.0e}; "
                       f"{t['values_close']} of {t['values']} values within {GATE2_UNITS:.0f} units or "
                       f"{GATE2_RELATIVE:.0%}{'' if t['values_required'] else ' (not required)'}")
            out.append("    validation gain by strength: " + "  ".join(f"{s:.0e} {g:.3e}" for s, g in t["curve"]))
    else:
        for name, s in r["reads"].items():
            out.append(f"  {name}: {s['gain']:+.2e} [{s['low']:+.2e}, {s['high']:+.2e}] (under {NOTHING:.0e}"
                       f"{', its lower limit not above zero' if r['gate'] == 3 else ''})")
        out.append(f"  strength {r['strength']:.0e}")
    out.append("  PASS" if r["passed"] else "  FAIL")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# The screen
# ---------------------------------------------------------------------------
def check_gates(work: Work) -> None:
    for number in GATES:
        path = work.path / f"gate{number}.json"
        if not path.exists():
            raise Refused(f"gate {number} has not run on {work.path}")
        result = json.loads(path.read_text(encoding="utf-8"))
        if not result["passed"] or result["known_bad"]:
            raise Refused(f"gate {number} did not pass; the leaf goes back to research")
        if result["identity"] != work.identity():
            raise Refused(f"gate {number} passed on other inputs or another version of the tools")


def replace_nested(passing: list[str], reports: dict[str, dict]) -> list[str]:
    """At most one of a nested pair: the wider when it passes and the narrower
    fails, or when its net over the narrower is above zero; otherwise the narrower,
    if it passes."""
    out = list(passing)
    for fid in passing:
        narrow = rel.FAMILIES[fid].nests
        if narrow in out:
            out.remove(narrow if reports[fid]["over_nested"]["bound"] > 0 else fid)
    return out


RESULT, LABEL = "game result", "external label"


def save_values(path: Path, target: str, values: dict[str, np.ndarray]) -> None:
    """Fitted tables, with what they were fitted to."""
    np.savez(path, target=np.array(target), **values)


def load_values(path: Path) -> dict[str, np.ndarray]:
    """Tables fitted to the game result; any other target is refused, so that a
    table fitted to an engine's score cannot become a value or a comparison."""
    with np.load(path) as stored:
        if "target" not in stored or str(stored["target"]) != RESULT:
            raise Refused(f"{path} does not hold tables fitted to the {RESULT}")
        return {name: stored[name] for name in stored.files if name != "target"}


def piece_levels(f: rel.Family, design: Design, counts: rel.Counts, theta: np.ndarray) -> dict[str, list[float]]:
    """Each piece's mean value over its squares by train-row count, a half at a
    time: the part of a piece-square table that is the piece's own worth."""
    row = np.repeat(np.arange(len(design.rows), dtype=np.int64), np.diff(counts.start))
    seen = np.bincount(counts.cell[design.rows.train[row]], minlength=len(f.cells)).astype(float)
    out = {}
    for piece in dict.fromkeys(cell.split()[0] for cell in f.cells):
        mine = np.array([cell.split()[0] == piece for cell in f.cells])
        out[piece] = [float((theta[h * len(f.cells):][:len(f.cells)] * seen * mine).sum() / (seen * mine).sum())
                      for h in range(len(f.halves))]
    return out


def enter_by_cost(candidates: list[str], reports: dict[str, dict]) -> list[str]:
    """The families that enter: by net a nanosecond, one that costs nothing
    first. One that does not fit the budget is passed over."""
    def rate(fid):
        cost = rel.FAMILIES[fid].cost_ns
        return reports[fid]["net"] / cost if cost else math.inf
    entered, spent = [], 0.0
    for fid in sorted(candidates, key=rate, reverse=True):
        cost = rel.FAMILIES[fid].cost_ns
        if spent + cost <= CLUSTER_NS + 1e-9:
            entered.append(fid)
            spent += cost
    return entered


def cmd_screen(args) -> int:
    began, work = time.monotonic(), Work(args.work)
    check_gates(work)
    out = work.path / "screen"
    try:
        out.mkdir()
    except FileExistsError:
        raise Refused(f"{out} exists: the screen is read once") from None
    rows = work.load()
    constant, by_start, controls = read_constant(rows), ByStart(rows), Controls(work, rows)
    head = constant.loss
    fids = rel.families_read(tuple(args.with_held))
    z = z_at(FAMILY_LEVEL / len(rel.FAMILIES))
    reports: dict[str, dict] = {}
    both: dict[str, np.ndarray] = {}
    thetas: dict[str, np.ndarray] = {}
    for fid in fids:
        f, design = rel.FAMILIES[fid], work.design(rows, fid)
        net = controls.net(f.control, design)
        alone = read_design(design, rows, (net.reading.strength,))
        both[fid], thetas[fid] = net.both, alone.theta
        thetas[f"{fid} over its control"] = net.reading.theta
        reports[fid] = {
            "name": f.name, "slots": f.slots, "active": int(design.active.sum()), "line": f.line,
            "strength": net.reading.strength, "at_grid_edge": net.reading.strength in (GRID[0], GRID[-1]),
            "curve": net.reading.curve, "validation_net": net.reading.validation_gain - net.control_gain,
            "control_gain": float((head - net.freed)[rows.train].mean()),
            "gain": by_start.add(f"{fid} alone", head - alone.loss),
            "net": by_start.add(fid, net.freed - net.both)}
        if f.nests:
            # The two share a control, so the difference of their nets is the
            # difference of their losses.
            reports[fid]["over_nested"] = {
                "family": f.nests, "net": by_start.add(f"{fid} over {f.nests}", both[f.nests] - both[fid])}
        if f.name == "PSQT_QUEENLESS":
            reports[fid]["piece_levels"] = piece_levels(f, design, work.counts(fid), alone.theta)
        print(f"{fid:4} {f.name:22} read at {time.monotonic() - began:5.0f} s", flush=True)
    sd = by_start.deviations()
    for fid, r in reports.items():
        r["sd"], r["gain_sd"] = sd[fid], sd[f"{fid} alone"]
        r["bound"] = r["net"] - z * r["sd"]
        if "over_nested" in r:
            o = r["over_nested"]
            o["sd"] = sd[f"{fid} over {o['family']}"]
            o["bound"] = o["net"] - z * o["sd"]
        r["passed"] = bool(r["net"] >= r["line"] and r["bound"] > 0)
    passing = [fid for fid in fids if reports[fid]["passed"]]
    entered = enter_by_cost(replace_nested(passing, reports), reports)
    cluster: dict = {"passing": passing, "entered": entered, "net": 0.0, "line": CLUSTER_LINE, "admitted": False}
    if entered:
        designs = [work.design(rows, fid) for fid in entered]
        net = controls.net(tuple(g for fid in entered for g in rel.FAMILIES[fid].control), *designs)
        # The values a later fit is compared with: the families alone, every
        # existing value held, at the joint fit's one strength.
        alone = read_design(stack(*designs), rows, (net.reading.strength,))
        one = ByStart(rows)
        cluster["net"] = one.add("net", net.freed - net.both)
        cluster["gain"] = one.add("alone", head - alone.loss)
        cluster["sd"] = one.deviations()["net"]
        cluster["bound"] = cluster["net"] - Z95 * cluster["sd"]
        cluster["strength"], cluster["curve"] = net.reading.strength, net.reading.curve
        cluster["validation_net"] = net.reading.validation_gain - net.control_gain
        cluster["admitted"] = bool(cluster["net"] >= CLUSTER_LINE and cluster["bound"] > 0)
        thetas["cluster"], thetas["cluster over its control"] = alone.theta, net.reading.theta
    report = {"identity": work.identity(), "k_eg": work.meta["k_eg"], "k_mg": work.meta["k_mg"],
              "train_rows": int(rows.train.sum()), "starts": len(by_start.count), "families_read": fids,
              "families_held": [fid for fid in rel.FAMILIES if fid not in fids],
              "z": z, "draws": DRAWS, "seed": SEED, "seconds": round(time.monotonic() - began, 1),
              "white_constant": {"values": constant.constant.tolist(),
                                 "gain": float((losses(rows) - head)[rows.train].mean())},
              "families": reports, "cluster": cluster}
    save_values(out / "values.npz", RESULT, thetas)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    (out / "report.txt").write_text(render(report), encoding="utf-8")
    print(render(report), end="")
    return 0


def render(report: dict) -> str:
    out = [f"{report['train_rows']} train rows, {report['starts']} starts, {len(report['families_read'])} families"
           f"{' (held: ' + ', '.join(report['families_held']) + ')' if report['families_held'] else ''}; "
           f"a bound is the net less {report['z']:.3f} standard deviations",
           f"the constant for White, in both arms of every read: {report['white_constant']['values'][0]:+.1f} "
           f"{report['white_constant']['values'][1]:+.1f} units, worth {report['white_constant']['gain']:.2e}", "",
           f"{'id':4} {'family':22} {'free':>5} {'prior':>6} {'net':>10} {'sd':>8} {'bound':>10} {'line':>8} "
           f"{'control':>10} {'alone':>10} {'validation':>10}"]
    for fid, r in report["families"].items():
        out.append(f"{fid:4} {r['name']:22} {r['active']:5d} {r['strength']:6.0e} {r['net']:+10.2e} {r['sd']:8.1e} "
                   f"{r['bound']:+10.2e} {r['line']:8.1e} {r['control_gain']:+10.2e} {r['gain']:+10.2e} "
                   f"{r['validation_net']:+10.2e}{'  PASSES' if r['passed'] else ''}"
                   f"{'  (prior at the edge of the grid)' if r['at_grid_edge'] else ''}")
        if "over_nested" in r:
            o = r["over_nested"]
            out.append(f"{'':4} over {o['family']}: {o['net']:+.2e}, bound {o['bound']:+.2e}")
        if "piece_levels" in r:
            out.append(f"{'':4} each piece's level, middlegame and endgame: " + "; ".join(
                f"{piece} {mg:+.1f} {eg:+.1f}" for piece, (mg, eg) in r["piece_levels"].items()))
    c = report["cluster"]
    out += ["", f"passing: {', '.join(c['passing']) or 'none'}; entered: {', '.join(c['entered']) or 'none'}",
            f"joint net {c['net']:+.2e}" + (f", bound {c['bound']:+.2e}" if "bound" in c else "")
            + f", against {c['line']:.1e}: {'ADMITTED' if c['admitted'] else 'not admitted'}"]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("prepare", help="prove the tuner, dump and count every row, freeze K")
    one.add_argument("--tuner", type=Path, required=True)
    one.add_argument("--eval-hash", type=Path, required=True, help="the release build's eval_hash")
    one.add_argument("--corpus", action="append", required=True, metavar="NAME=DIR")
    one.add_argument("--surface", type=Path, default=HERE / "surface_rebuild_v1.tsv")
    one.add_argument("--work", type=Path, required=True, help="a new directory")
    two = sub.add_parser("gate", help="a method gate, on terms the engine has")
    two.add_argument("number", type=int, choices=tuple(GATES))
    two.add_argument("--work", type=Path, required=True)
    two.add_argument("--known-bad", action="store_true", help="the input that must fail")
    three = sub.add_parser("screen", help="read the candidate families, once")
    three.add_argument("--work", type=Path, required=True)
    three.add_argument("--with-held", action="append", default=[], metavar="ID",
                       help="also read a family that waits for a ruling")
    args = parser.parse_args(argv)
    try:
        return {"prepare": cmd_prepare, "gate": cmd_gate, "screen": cmd_screen}[args.command](args)
    except (Refused, OSError, KeyError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
