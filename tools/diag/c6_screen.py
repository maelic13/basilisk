#!/usr/bin/env python3
"""C.6's zero-game screen: the activation read and the curvature sweep (BAS-E69).

The frozen rules are `analysis/c61_hce_surface_2026-12-04.md`, sections 7 and 8
as Amendment 1 (A1.5) restates them. Every number here is a fixed-node count or
a static score, so a busy host changes only the wall time.

  python tools/diag/c6_screen.py check      --engine E --eval-hash H --rows-lines L --out DIR
  python tools/diag/c6_screen.py points     --engine E
  python tools/diag/c6_screen.py activation --engine E --eval-hash H --rows-lines L --out DIR
  python tools/diag/c6_screen.py sweep      --engine E --eval-hash H --rows-lines L --out DIR [--jobs N]

E is a Tune build of the engine, H the same build's `eval_hash`. L is
`basilisk-texel --dump-row-lines` of corpus C's validation rows at the seed:
the rows the tuner's loss uses. `check` reproduces L_C(R) = 0.08880492 from the
seed's per-row scores; `activation` and `sweep` run it first and stop if the
loss does not reproduce. `--only NAME` (repeatable) reads a subset. A point's
result is kept under DIR/points and is not read again.

activation  Each coordinate at its two range ends: `bench 13`'s nodes and the
            served scores over the validation rows. Live when either moves.
sweep       Each live coordinate at 0.5x, 0.75x, 1.5x and 2x its seed (a seed of
            0: one to four generator steps up), inside its range: WAC solved at
            100,000 nodes, `bench 13`, and the static loss beside, the seed's
            less the point's with a 95% bootstrap over games (positive is the
            point better). The loss decides nothing.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import math
import pathlib
import re
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
ROWS_CSV = ROOT / "tools" / "texel" / "data" / "corpusC" / "rows" / "validation.csv"
WAC = ROOT / "src" / "wac.epd"
PROBE = ROOT / "tools" / "diag" / "fixed_budget_probe.py"
K_EG, K_MG = 3.188600, 1.115073
SEED_LOSS = 0.08880492
WAC_NODES = 100_000
BOOTSTRAP = 2_000
RNG_SEED = 69001
FACTORS = (0.5, 0.75, 1.5, 2.0)
# Coordinates whose loss can improve by recalibration alone at a frozen K
# (A1.5), and the lazy exits', whose speed side neither column sees.
SLOPE = {"EvalMidgameLimit", "EvalEndgameLimit", "EvalSfDefaultBase", "EvalSfDefaultPawn", "EvalKdEgScale"}
LAZY = {"EvalLazyThreshold1", "EvalLazyThreshold2", "EvalLazyNpmDiv"}
OPTION = re.compile(r"^option name (Eval\w+) type spin default (-?\d+) min (-?\d+) max (-?\d+)$")


class ScreenError(Exception):
    pass


# ---- Pure parts --------------------------------------------------------------

def half_up(x: float) -> int:
    return int(math.floor(x + 0.5))


def generator_step(low: int, high: int) -> int:
    """tools/generate_spsa_surface.py's step."""
    return max(2, (high - low + 8) // 16)


def sweep_points(seed: int, low: int, high: int) -> list[int]:
    """The sweep's points other than the seed, inside the range, in order."""
    if seed == 0:
        raw = [k * generator_step(low, high) for k in (1, 2, 3, 4)]
    else:
        raw = [half_up(seed * f) for f in FACTORS]
    points = []
    for value in raw:
        value = min(high, max(low, value))
        if value != seed and value not in points:
            points.append(value)
    return sorted(points)


def ends(seed: int, low: int, high: int) -> list[int]:
    return [v for v in (low, high) if v != seed]


def classify_wac(solved: dict[int, int]) -> str:
    """Rarog's frozen rule (BAS-S61 section 6) over the points and the seed."""
    values = list(solved.values())
    if max(values) - min(values) <= 2:
        return "flat"
    order = sorted(solved)
    best = max(values)
    at = [v for v in order if solved[v] == best]
    if order[0] not in at and order[-1] not in at:
        return "curved"
    return "monotone"


def squared_errors(scores: np.ndarray, results: np.ndarray, phases: np.ndarray) -> np.ndarray:
    k = K_EG + (K_MG - K_EG) * phases / 24.0
    return (results - 1.0 / (1.0 + np.exp(-k * scores / 400.0))) ** 2


def paired_bootstrap(seed_err: np.ndarray, point_err: np.ndarray, games: np.ndarray,
                     resamples: int = BOOTSTRAP, rng_seed: int = RNG_SEED) -> tuple[float, float, float]:
    """The seed's loss less the point's, and its 95% interval over games."""
    d = seed_err - point_err
    _, inverse = np.unique(games, return_inverse=True)
    sums = np.bincount(inverse, weights=d)
    counts = np.bincount(inverse).astype(float)
    m = len(sums)
    rng = np.random.default_rng(rng_seed)
    out = np.empty(resamples)
    for start in range(0, resamples, 50):
        n = min(50, resamples - start)
        idx = rng.integers(0, m, size=(n, m))
        out[start:start + n] = sums[idx].sum(1) / counts[idx].sum(1)
    out.sort()
    return float(d.mean()), float(out[int(0.025 * resamples)]), float(out[int(0.975 * resamples)])


# ---- The engine and the instruments --------------------------------------------

def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def options_of(engine: pathlib.Path) -> list[tuple[str, int, int, int]]:
    done = subprocess.run([str(engine)], input="uci\nquit\n", capture_output=True, text=True, timeout=60)
    found = [(m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)))
             for m in map(OPTION.match, done.stdout.splitlines()) if m]
    if not found:
        raise ScreenError(f"{engine} advertises no Eval options: not a Tune build")
    return found


def bench_nodes(engine: pathlib.Path, settings: dict[str, int]) -> int:
    commands = [f"setoption name {k} value {v}" for k, v in settings.items()] + ["bench 13", "quit"]
    done = subprocess.run([str(engine)], input="\n".join(commands) + "\n", capture_output=True,
                          text=True, timeout=900)
    for line in done.stdout.splitlines():
        if line.startswith("Nodes searched"):
            return int(line.split(":")[1].strip().replace(",", ""))
    raise ScreenError(f"bench gave no `Nodes searched` line (exit {done.returncode})")


def served_scores(eval_hash: pathlib.Path, settings: dict[str, int]) -> tuple[str, np.ndarray]:
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "scores"
        args = [str(eval_hash), str(ROWS_CSV)]
        for k, v in settings.items():
            args += ["--set", f"{k}={v}"]
        done = subprocess.run(args + ["--scores", str(out)], capture_output=True, text=True, timeout=900)
        if done.returncode != 0:
            raise ScreenError(f"eval_hash exit {done.returncode}: {done.stderr.strip()}")
        served = next((l.split()[1] for l in done.stdout.splitlines() if l.startswith("served_hash:")), None)
        scores = np.loadtxt(out, dtype=np.int64, usecols=1, ndmin=1)
    return served or "", scores


def wac_solved(engine: pathlib.Path, settings: dict[str, int], out: pathlib.Path) -> int:
    spec = "pt=" + "|".join([str(engine)] + [f"{k}={v}" for k, v in settings.items()])
    done = subprocess.run([sys.executable, str(PROBE), "nodes", str(WAC_NODES), str(WAC), str(out), spec],
                          capture_output=True, text=True, timeout=7200)
    if done.returncode != 0:
        raise ScreenError(f"fixed_budget_probe exit {done.returncode}: {done.stderr.strip()[-400:]}")
    summary = json.loads(out.read_text(encoding="utf-8"))["summary"]["pt"]
    if summary["positions"] != 300:
        raise ScreenError(f"WAC read {summary['positions']} positions, not 300")
    return int(summary["solved"])


class Rows:
    """The validation rows: results, phases and games, and the tuner's used rows."""

    def __init__(self, rows_lines: pathlib.Path):
        lines, results, phases, games = [], [], [], []
        header = None
        with open(ROWS_CSV, encoding="utf-8") as stream:
            for lineno, raw in enumerate(stream, start=1):
                if raw.startswith("#"):
                    continue
                fields = raw.rstrip("\r\n").split(",")
                if header is None:
                    header = {name: i for i, name in enumerate(fields)}
                    continue
                lines.append(lineno)
                results.append(float(fields[header["result"]]))
                phases.append(int(fields[header["phase"]]))
                games.append(fields[header["game_id"]])
        index_of = {line: i for i, line in enumerate(lines)}
        used = []
        with open(rows_lines, encoding="utf-8") as stream:
            for raw in stream:
                line = int(raw.split()[0])
                if line not in index_of:
                    raise ScreenError(f"{rows_lines}: line {line} is no data row of {ROWS_CSV.name}")
                used.append(index_of[line])
        self.count = len(lines)
        self.used = np.array(used, dtype=np.int64)
        self.results = np.array(results)[self.used]
        self.phases = np.array(phases, dtype=float)[self.used]
        self.games = np.array(games)[self.used]

    def errors(self, scores: np.ndarray) -> np.ndarray:
        if len(scores) != self.count:
            raise ScreenError(f"{len(scores)} scores for {self.count} rows")
        return squared_errors(scores[self.used].astype(float), self.results, self.phases)


# ---- The reads --------------------------------------------------------------------

def manifest(args, out: pathlib.Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    record = {"engine": str(args.engine), "engine_sha256": sha256(args.engine),
              "eval_hash": str(args.eval_hash), "eval_hash_sha256": sha256(args.eval_hash),
              "rows_csv_sha256": sha256(ROWS_CSV), "rows_lines_sha256": sha256(args.rows_lines),
              "wac_sha256": sha256(WAC), "wac_nodes": WAC_NODES, "bootstrap": BOOTSTRAP, "rng_seed": RNG_SEED}
    (out / f"{args.mode}.manifest.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def check(args) -> tuple[Rows, str, np.ndarray]:
    rows = Rows(args.rows_lines)
    served, scores = served_scores(args.eval_hash, {})
    loss = float(rows.errors(scores).mean())
    print(f"seed: {len(rows.used)} used rows of {rows.count}; served hash {served}; loss {loss:.8f}")
    if f"{loss:.8f}" != f"{SEED_LOSS:.8f}":
        raise ScreenError(f"the seed's loss {loss:.8f} does not reproduce {SEED_LOSS:.8f}")
    return rows, served, scores


def chosen(options, only):
    if not only:
        return options
    names = {o[0] for o in options}
    unknown = [n for n in only if n not in names]
    if unknown:
        raise ScreenError(f"unknown options: {', '.join(unknown)}")
    return [o for o in options if o[0] in only]


def cached(path: pathlib.Path, compute):
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    value = compute()
    path.write_text(json.dumps(value) + "\n", encoding="utf-8")
    return value


def activation(args) -> int:
    rows, _, seed_scores = check(args)
    manifest(args, args.out)
    points = args.out / "points"
    points.mkdir(exist_ok=True)
    options = chosen(options_of(args.engine), args.only)
    seed_bench = cached(points / "bench-seed.json", lambda: bench_nodes(args.engine, {}))
    lines = ["name\tvalue\tbench_nodes\tbench_delta\trows_changed\tmean_abs_change\tlive"]
    inert = []
    for name, seed, low, high in options:
        moved_any = False
        for value in ends(seed, low, high):
            def read():
                _, scores = served_scores(args.eval_hash, {name: value})
                change = np.abs(scores - seed_scores)
                return {"bench": bench_nodes(args.engine, {name: value}),
                        "rows_changed": int((change != 0).sum()), "mean_abs": float(change.mean())}
            r = cached(points / f"act-{name}-{value}.json", read)
            moved = r["bench"] != seed_bench or r["rows_changed"] > 0
            moved_any |= moved
            lines.append(f"{name}\t{value}\t{r['bench']}\t{r['bench'] - seed_bench:+d}\t{r['rows_changed']}\t"
                         f"{r['mean_abs']:.4f}\t{'yes' if moved else 'no'}")
        if not moved_any:
            inert.append(name)
    (args.out / "activation.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(options)} coordinates; inert: {', '.join(inert) if inert else 'none'}")
    return 0


def sweep(args) -> int:
    rows, _, seed_scores = check(args)
    manifest(args, args.out)
    points = args.out / "points"
    points.mkdir(exist_ok=True)
    options = chosen(options_of(args.engine), args.only)
    seed_err = rows.errors(seed_scores)
    seed_wac = cached(points / "wac-seed.json", lambda: wac_solved(args.engine, {}, points / "wac-seed.probe.json"))
    seed_bench = cached(points / "bench-seed.json", lambda: bench_nodes(args.engine, {}))

    work = [(name, seed, low, high, value) for name, seed, low, high in options
            for value in sweep_points(seed, low, high)]

    def read(item):
        name, seed, low, high, value = item
        def compute():
            _, scores = served_scores(args.eval_hash, {name: value})
            delta, lo, hi = paired_bootstrap(seed_err, rows.errors(scores), rows.games)
            return {"wac": wac_solved(args.engine, {name: value}, points / f"wac-{name}-{value}.probe.json"),
                    "bench": bench_nodes(args.engine, {name: value}),
                    "loss_delta": delta, "lo": lo, "hi": hi}
        return item, cached(points / f"sweep-{name}-{value}.json", compute)

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results = list(pool.map(read, work))

    by_name: dict[str, dict[int, dict]] = {}
    for (name, *_rest, value), r in results:
        by_name.setdefault(name, {})[value] = r
    lines = ["name\tvalue\tfactor\twac_solved\tbench_nodes\tbench_delta\tloss_seed_minus_point\tlo95\thi95\timproves\tlabel"]
    summary_lines = ["name\twac_class\tpoints\tloss_improves"]
    improves_total = points_total = 0
    classes = {}
    for name, seed, low, high in options:
        label = "recalibration possible" if name in SLOPE else "accuracy side only" if name in LAZY else ""
        read_points = by_name.get(name, {})
        solved = {seed: seed_wac, **{v: r["wac"] for v, r in read_points.items()}}
        cls = classify_wac(solved)
        classes[name] = cls
        improves = 0
        for value in sorted(read_points):
            r = read_points[value]
            better = r["lo"] > 0
            improves += better
            factor = f"{value / seed:.3f}" if seed else f"+{value}"
            lines.append(f"{name}\t{value}\t{factor}\t{r['wac']}\t{r['bench']}\t{r['bench'] - seed_bench:+d}\t"
                         f"{r['loss_delta']:+.3e}\t{r['lo']:+.3e}\t{r['hi']:+.3e}\t{'yes' if better else 'no'}\t{label}")
        improves_total += improves
        points_total += len(read_points)
        summary_lines.append(f"{name}\t{cls}\t{len(read_points)}\t{improves}")
    (args.out / "sweep.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (args.out / "sweep_summary.tsv").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    rule8_skip = all(c in ("flat", "monotone") for c in classes.values())
    report = {"seed_wac": seed_wac, "seed_bench": seed_bench, "points_read": points_total,
              "loss_intervals_above_0": improves_total,
              "expected_by_chance_at_95": round(points_total * 0.025, 1),
              "wac_classes": {c: sum(1 for v in classes.values() if v == c) for c in ("flat", "curved", "monotone")},
              "rule8_flat_or_monotone_everywhere": rule8_skip}
    (args.out / "sweep_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


def list_points(args) -> int:
    options = chosen(options_of(args.engine), args.only)
    total = 0
    for name, seed, low, high in options:
        pts = sweep_points(seed, low, high)
        total += len(pts)
        print(f"{name}: seed {seed} in [{low}, {high}]; ends {ends(seed, low, high)}; sweep {pts}")
    print(f"{len(options)} coordinates, {total} sweep points")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("check", "points", "activation", "sweep"))
    parser.add_argument("--engine", type=pathlib.Path, required=True)
    parser.add_argument("--eval-hash", type=pathlib.Path)
    parser.add_argument("--rows-lines", type=pathlib.Path)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--only", action="append", default=[])
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args(argv)
    args.engine = args.engine.resolve()
    try:
        if args.mode == "points":
            return list_points(args)
        for need in ("eval_hash", "rows_lines", "out"):
            if getattr(args, need) is None:
                parser.error(f"{args.mode} needs --{need.replace('_', '-')}")
        args.eval_hash = args.eval_hash.resolve()
        if args.mode == "check":
            check(args)
            return 0
        return activation(args) if args.mode == "activation" else sweep(args)
    except ScreenError as error:
        print(f"c6_screen: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
