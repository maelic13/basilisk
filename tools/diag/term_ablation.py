#!/usr/bin/env python3
"""The low-information screen: each evaluation term zeroed, its held-out loss read.

Zero games. One term at a time is set to zero in the head's whole vector (its
middlegame and endgame halves together) and both corpora's validation rows are
scored again by the tuner. The cost is the head's loss less the arm's, negated,
so a positive cost is information lost. Nothing is refitted, and a refit can
only win some of the cost back: the cost is an upper bound of the term's
information on these rows. A small cost therefore convicts a term; a large one
does not clear it.

    python tools/diag/term_ablation.py --tuner BT/basilisk-texel.exe --out DIR

A term is **low-information** when the one-sided 97.5% upper bound of its cost,
from a bootstrap over start positions on both corpora pooled, is at most
``--line``. The flagged terms are then zeroed together and read once more: terms
that cover for one another are each cheap alone and dear together. A zeroed term
whose score moves no row at all is **dead** and named apart.

Material and the piece-square tables are the gauge, not terms, and are never
zeroed. The controls: the unchanged vector must reproduce the head's loss
exactly, and ``--control`` (default: the king protector) must cost more than the
line, or the screen refuses.

Exit status: 0 read, 1 a control failed, 2 a harness error.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ROWS = tuple(ROOT / "tools" / "texel" / "data" / corpus / "rows" / "validation.csv"
             for corpus in ("corpusC", "corpusD"))
GAUGE = re.compile(r"^(MgVal|EgVal|PstMg|PstEg)")
# Divisors and scales, not amounts: at zero they change the form, not the term.
FORM = {"KdNoQueen"}
SEED = 900001


class Refused(Exception):
    """The inputs do not belong together, or a control failed to run."""


def term_of(group: str) -> str | None:
    """The term a slot group belongs to: its name less the phase half; None for the gauge."""
    if GAUGE.match(group) or group in FORM:
        return None
    return re.sub(r"(Mg|Eg)$", "", group)


def parse_params(text: str) -> list[tuple[str, int, int]]:
    """``--list-params`` as (group, sub, value) in the tuner's order."""
    rows = []
    for line in text.splitlines():
        fields = line.split("\t")
        if len(fields) == 4 and fields[0].isdigit():
            rows.append((fields[1], int(fields[2]), int(fields[3])))
    if not rows:
        raise Refused("the tuner listed no parameter")
    return rows


def vector_text(params: list[tuple[str, int, int]], zeroed: frozenset[str], schema: str) -> str:
    lines = [schema]
    lines += [f"{group} {sub} {0 if term_of(group) in zeroed else value}" for group, sub, value in params]
    return "\n".join(lines) + "\n"


def load_rows(path: Path) -> dict[int, tuple[float, int, str]]:
    """Line number (1-based, the tuner's) -> result, phase, start."""
    rows, header = {}, None
    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip("\r\n").split(",")
            if header is None:
                header = {name: i for i, name in enumerate(fields)}
                continue
            rows[number] = (float(fields[header["result"]]), int(fields[header["phase"]]),
                            fields[header["start_id"]])
    return rows


def dump(tuner: Path, vector: Path, rows: Path, out: Path) -> tuple[np.ndarray, np.ndarray]:
    done = subprocess.run([str(tuner), "--init", str(vector), "--dump-row-lines", str(rows), str(out)],
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise Refused(f"the tuner exited {done.returncode} on {vector.name}: {done.stderr.strip()[-400:]}")
    table = np.loadtxt(out, usecols=(0, 1))
    out.unlink()
    return table[:, 0].astype(np.int64), table[:, 1]


def squared_error(score: np.ndarray, result: np.ndarray, k: np.ndarray) -> np.ndarray:
    return (result - 1.0 / (1.0 + np.exp(-k * score / 400.0))) ** 2


class Bootstrap:
    """Means of paired row differences over resampled starts, the same resamples for every term."""

    def __init__(self, starts: np.ndarray, draws: int) -> None:
        unique, self.inverse = np.unique(starts, return_inverse=True)
        self.counts = np.bincount(self.inverse).astype(float)
        rng = np.random.default_rng(SEED)
        size = len(unique)
        self.weights = [np.bincount(rng.integers(0, size, size), minlength=size) for _ in range(draws)]
        self.totals = np.array([w @ self.counts for w in self.weights])

    def read(self, delta: np.ndarray) -> tuple[float, float, float]:
        sums = np.bincount(self.inverse, weights=delta)
        means = np.sort(np.array([w @ sums for w in self.weights]) / self.totals)
        n = len(means)
        return float(delta.mean()), float(means[int(0.025 * n)]), float(means[int(0.975 * n)])


def verdict(cost: dict, line: float) -> str:
    if cost["moved_rows"] == 0:
        return "dead"
    return "low-information" if cost["high"] <= line else "kept"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tuner", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--rows", type=Path, nargs="+", default=list(ROWS))
    parser.add_argument("--k-eg", type=float, default=3.035776)
    parser.add_argument("--k-mg", type=float, default=1.140313)
    parser.add_argument("--line", type=float, default=5e-6)
    parser.add_argument("--control", default="KingProtector")
    parser.add_argument("--draws", type=int, default=2000)
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args(argv)
    try:
        args.out.mkdir(parents=True, exist_ok=True)
        listed = subprocess.run([str(args.tuner), "--list-params"], capture_output=True, text=True)
        if listed.returncode != 0:
            raise Refused("the tuner refused --list-params")
        params = parse_params(listed.stdout)
        terms = sorted({t for group, _, _ in params if (t := term_of(group)) is not None})
        if args.control not in terms:
            raise Refused(f"no term named {args.control}")
        schema = "# basilisk-texel-vector-v2"

        tables = [load_rows(path) for path in args.rows]

        def score(name: str, zeroed: frozenset[str]) -> list[tuple[np.ndarray, np.ndarray]]:
            vector = args.out / f"{name}.vector.txt"
            vector.write_text(vector_text(params, zeroed, schema), encoding="utf-8", newline="\n")
            return [dump(args.tuner, vector, path, args.out / f"{name}.{i}.lines")
                    for i, path in enumerate(args.rows)]

        base = score("head", frozenset())
        result, phase, starts = [], [], []
        for (numbers, _), table in zip(base, tables):
            picked = [table[int(n)] for n in numbers]
            result.append(np.array([p[0] for p in picked]))
            phase.append(np.array([p[1] for p in picked]))
            starts.append(np.array([p[2] for p in picked]))
        results, phases = np.concatenate(result), np.concatenate(phase)
        k = args.k_eg + (args.k_mg - args.k_eg) * phases / 24.0
        base_scores = np.concatenate([scores for _, scores in base])
        base_error = squared_error(base_scores, results, k)
        bootstrap = Bootstrap(np.concatenate(starts), args.draws)

        def read(name: str, zeroed: frozenset[str]) -> dict:
            arm = score(name, zeroed)
            for (numbers, _), (want, _) in zip(arm, base):
                if len(numbers) != len(want) or not (numbers == want).all():
                    raise Refused(f"{name} scores other rows than the head")
            scores = np.concatenate([s for _, s in arm])
            mean, low, high = bootstrap.read(squared_error(scores, results, k) - base_error)
            return {"term": name, "cost": mean, "low": low, "high": high,
                    "moved_rows": int((scores != base_scores).sum()),
                    "mean_abs_cp": float(np.abs(scores - base_scores).mean())}

        unchanged = read("unchanged", frozenset())
        if unchanged["moved_rows"] != 0:
            raise Refused("the unchanged vector moves rows: the dump is not the head's")
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
            costs = list(pool.map(lambda t: read(t, frozenset([t])), terms))
        for cost in costs:
            cost["verdict"] = verdict(cost, args.line)
        control = next(c for c in costs if c["term"] == args.control)
        flagged = [c["term"] for c in costs if c["verdict"] != "kept"]
        joint = read("joint", frozenset(flagged)) if flagged else None
        if joint is not None:
            joint["verdict"] = verdict(joint, args.line)
    except (Refused, OSError, KeyError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    costs.sort(key=lambda c: c["cost"])
    report = {"schema": "basilisk-term-ablation-v1", "tuner": str(args.tuner), "rows": len(results),
              "starts": len(bootstrap.counts), "k_eg": args.k_eg, "k_mg": args.k_mg, "line": args.line,
              "loss": float(base_error.mean()), "control": control, "flagged": flagged, "joint": joint,
              "terms": costs}
    (args.out / "report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(results)} rows of {len(bootstrap.counts)} starts; loss {base_error.mean():.8f}; line {args.line:.1e}")
    print(f"{'term':24} {'cost e-6':>9} {'95% interval':>20} {'rows moved':>10} {'mean cp':>8}  verdict")
    for c in costs + ([joint] if joint else []):
        print(f"{c['term']:24} {c['cost'] * 1e6:9.2f} [{c['low'] * 1e6:8.2f}, {c['high'] * 1e6:8.2f}] "
              f"{c['moved_rows']:10d} {c['mean_abs_cp']:8.3f}  {c['verdict']}")
    if control["verdict"] != "kept" or control["low"] <= args.line:
        print(f"CONTROL FAILED - {args.control} does not read above the line", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
