#!/usr/bin/env python3
"""The relational tables' fit: one tuner stage on two corpora, every existing
value held, and its comparison with the static screen that admitted the tables.

    python tools/texel/fit_relational.py fit  --work SCREEN --out DIR [--build-dir DIR] [--expect-bench N]
    python tools/texel/fit_relational.py bake --out DIR

``fit.py`` fits a whole surface to one corpus. This run differs from it in what
is fitted and keeps its records: a log a command, hashes, the model's --verify
and the played scores' hash on both sides of the bake.

* **The corpora** are the screen's (``SCREEN/prepared.json``), rehashed. Their
  train splits are joined into one file and their validation splits into
  another. No test split is read.
* **The surface** is the registry's with the tables (EVAL_RELATIONAL), every
  slot that is not a table's fixed. Nothing is ranked or frozen by a count
  here: the tables' fixed cells are ``relational_fixed_cells.tsv``.
* **The anchors** are the screen's own. A level of a queenless mobility table
  is the level of that piece's queenless squares, and a level of the kings'
  squares is nothing at all, since the two kings cancel. So in each half each
  piece's mobility cells and the kings' squares, weighed by the train rows that
  fill them, sum to zero: eight level anchors, with the screen's counts. A fit
  without them is another model. Under the same prior a level costs less on a
  dozen mobility cells than on 64 squares, and it goes there.
* **The schedule** is ``SCHEDULE``, one stage from the compiled header. K is the
  screen's pair, and the pool's constant for White is fitted beside the tables
  and written nowhere.
* **The report**, ``report.json`` and ``report.txt``: the epochs, the constant,
  the loss on the validations, the largest values, each piece's level beside the
  screen's, and the correlation of the fitted tables with the screen's stored
  ones. ``fit`` ends there.

**The anchored form.** For the comparison both vectors are put in the screen's
form: each anchored table loses its mean over its free cells, weighed by the
train rows that fill each cell, and the mobility tables' means go to their
piece's squares. On a vector whose anchors held that moves nothing but what the
rounding to integers left. The correlation is over the free slots.

``bake`` is a command of its own, for after the report has been read. It writes
the fitted values into ``src/eval_rb_params.h``, rebuilds, checks that the
rebuilt tuner holds the vector, models every row and plays the same scores, and
puts the header back. The baked header stays in the run directory.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fit as driver  # noqa: E402
import relational as rel  # noqa: E402
import surface  # noqa: E402
from relational_build import HALVES, TABLES  # noqa: E402

ROOT = driver.ROOT
EXE = driver.EXE
FitError = driver.FitError
HEADER = ROOT / "src" / "eval_rb_params.h"
SPLITS = ("train", "validation")
FREE_SLOTS = 1750
LEVEL_ANCHORS = 8
LEAST_CORRELATION = 0.95
LARGE = 300
# The stage, fixed before the fit was run (the packet's Amendments 11 and 12). It
# stops when 200 epochs together gain less than the tolerance.
SCHEDULE = ["--l2", "1e-11", "--lr", "1.0", "--epochs", "6000", "--patience", "200", "--min-delta", "1e-8",
            "--max-positions", "0", "--white-constant"]


# ---------------------------------------------------------------------------
# The pool and the surface
# ---------------------------------------------------------------------------
def join(parts: list[Path], out: Path) -> dict:
    """One rows file from several of the same split: the first one's two header
    lines, then every row in order."""
    header, rows = None, 0
    with out.open("wb") as target:
        for part in parts:
            with part.open("rb") as source:
                head = (source.readline(), source.readline())
                if header is None:
                    header = head
                    target.writelines(head)
                elif head != header:
                    raise FitError(f"{part} has another header than {parts[0]}")
                last = b"\n"
                for line in source:
                    target.write(line)
                    last, rows = line, rows + 1
                if not last.endswith(b"\n"):
                    raise FitError(f"{part} does not end its last row")
    return {"file": out.name, "rows": rows, "sha256": driver.sha256(out),
            "parts": [{"file": str(p), "sha256": driver.sha256(p)} for p in parts]}


def tables_alone(rows: list[surface.Row], anchors: dict[tuple[str, int], str]) -> list[surface.Row]:
    """The manifest with every slot outside the relational tables held, and
    the screen's anchors on the tables' slots."""
    out = [surface.Row(**vars(row)) for row in rows]
    for row in out:
        if row.group[:-2] not in surface.RELATIONAL_TABLES and row.klass == "free":
            row.lo = row.hi = row.step = ""
            row.fixed("held at the head's value: only the relational tables are fitted")
    free = [row for row in out if row.klass == "free"]
    if len(free) != FREE_SLOTS or any(row.stage != "linear" or row.anchor for row in free):
        raise FitError(f"{len(free)} free slots, not the tables' {FREE_SLOTS} linear ones")
    for row in free:
        row.anchor = anchors.get((row.group, row.sub), "")
    named = {surface.anchor_set(row.anchor) for row in free if row.anchor}
    if sum(bool(row.anchor) for row in free) != len(anchors) or len(named) != LEVEL_ANCHORS:
        raise FitError(f"{len(named)} level anchors on free slots, not the screen's {LEVEL_ANCHORS}")
    return out


def level_anchors(designs: dict) -> dict[tuple[str, int], str]:
    """Every anchored slot's anchor: the screen's own sets and train-row counts."""
    out = {}
    for fid, design in designs.items():
        cells = rel.FAMILIES[fid].cells
        for columns, weights in design.anchors:
            half, cell = divmod(int(columns[0]), len(cells))
            group = TABLES[fid] + HALVES[half]
            name = f"level:{group}/{cells[cell].split()[0]}"
            for column, weight in zip(columns, weights):
                out[group, int(column) - half * len(cells)] = f"{name}:{int(weight)}"
    return out


# ---------------------------------------------------------------------------
# The comparison with the screen
# ---------------------------------------------------------------------------
class Tables:
    """The five tables as one vector each: middlegame cells, then endgame cells."""

    def __init__(self, free: dict[str, np.ndarray], seen: dict[str, np.ndarray]):
        self.free, self.seen = free, seen     # by family: a slot's freedom, a cell's train rows

    def anchored(self, values: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        """The values with the levels the score cannot see, or sees twice, in
        the screen's place."""
        out = {fid: np.array(v, float) for fid, v in values.items()}
        squares, mobility = rel.FAMILIES["F15"], rel.FAMILIES["F6"]
        piece_run = {rel.N: range(48, 112), rel.B: range(112, 176), rel.R: range(176, 240)}
        for h in range(2):
            def level(fid: str, run: range) -> float:
                offset = h * len(rel.FAMILIES[fid].cells)
                cells = [c for c in run if self.free[fid][offset + c]]
                weight = self.seen[fid][cells].astype(float)
                at = np.array(cells) + offset
                mean = float(out[fid][at] @ weight / weight.sum())
                out[fid][at] -= mean
                return mean
            for pt, run in zip((rel.N, rel.B, rel.R), mobility.levels):
                mean = level("F6", run)
                offset = h * len(squares.cells)
                at = np.array([c for c in piece_run[pt] if self.free["F15"][offset + c]]) + offset
                out["F15"][at] += mean
            for run in squares.levels:
                level("F15", run)
        return out

    def levels(self, values: dict[str, np.ndarray]) -> dict[str, list[float]]:
        """Each piece's mean in its mobility table and over its squares, a half at
        a time, weighed by train rows over the free cells."""
        out = {}
        for fid in ("F6", "F15"):
            cells = rel.FAMILIES[fid].cells
            for piece in dict.fromkeys(name.split()[0] for name in cells):
                both = []
                for h in range(2):
                    at = np.array([c for c, name in enumerate(cells)
                                   if name.split()[0] == piece and self.free[fid][h * len(cells) + c]])
                    weight = self.seen[fid][at].astype(float)
                    both.append(float(np.asarray(values[fid], float)[h * len(cells) + at] @ weight / weight.sum()))
                out[f"{TABLES[fid]} {piece}"] = both
        return out

    def correlation(self, one: dict[str, np.ndarray], two: dict[str, np.ndarray]) -> dict:
        """Over every free slot, and by family."""
        one, two = self.anchored(one), self.anchored(two)

        def r(fids) -> float:
            a = np.concatenate([one[fid][self.free[fid]] for fid in fids])
            b = np.concatenate([two[fid][self.free[fid]] for fid in fids])
            return float(np.corrcoef(a, b)[0, 1])
        return {"all": r(TABLES), "slots": int(sum(self.free[fid].sum() for fid in TABLES)),
                "by_family": {fid: r([fid]) for fid in TABLES}}


def screen_tables(work_dir: Path) -> tuple[Tables, dict[str, np.ndarray], dict[tuple[str, int], str]]:
    """The screen's freedom and train-row counts by family, its stored tables
    (the cluster alone, every existing value held) and its anchors by slot."""
    import relational_screen as screen
    work = screen.Work(work_dir)
    rows = work.load()
    free, seen, designs = {}, {}, {}
    for fid in TABLES:
        f, counts = rel.FAMILIES[fid], work.counts(fid)
        designs[fid] = screen.family_design(f, counts, rows)
        free[fid] = designs[fid].active.copy()
        row = np.repeat(np.arange(len(rows), dtype=np.int64), np.diff(counts.start))
        seen[fid] = np.bincount(counts.cell[rows.train[row]], minlength=len(f.cells))
    report = json.loads((work_dir / "screen" / "report.json").read_text(encoding="utf-8"))
    entered, offset, values = report["cluster"]["entered"], 0, {}
    stored = screen.load_values(work_dir / "screen" / "values.npz")["cluster"]
    if set(entered) != set(TABLES):
        raise FitError(f"the screen admitted {entered}, the engine holds {sorted(TABLES)}")
    for fid in entered:
        width = 2 * len(rel.FAMILIES[fid].cells)
        values[fid] = stored[offset:offset + width]
        offset += width
    if offset != len(stored):
        raise FitError(f"the stored cluster has {len(stored)} values, not {offset}")
    return Tables(free, seen), values, level_anchors(designs)


def tables_of(vector: list[tuple[str, int, int]]) -> dict[str, np.ndarray]:
    by_group: dict[str, list[int]] = {}
    for group, sub, value in vector:
        if len(by_group.setdefault(group, [])) != sub:
            raise FitError(f"{group}[{sub}] is out of order")
        by_group[group].append(value)
    return {fid: np.array(sum((by_group[name + half] for half in HALVES), []), float)
            for fid, name in TABLES.items()}


def largest(values: dict[str, np.ndarray], count: int = 20) -> list[dict]:
    every = []
    for fid, v in values.items():
        cells = rel.FAMILIES[fid].cells
        every += [{"table": TABLES[fid] + HALVES[i // len(cells)], "cell": int(i % len(cells)),
                   "name": cells[i % len(cells)], "value": int(x)} for i, x in enumerate(v)]
    every.sort(key=lambda e: -abs(e["value"]))
    return every[:max(count, sum(abs(e["value"]) > LARGE for e in every))]


SURFACE_LINE = re.compile(r"^Surface: (\d+) free linear slots, (\d+) mean anchors\.$", re.M)
LEVEL_LINE = re.compile(r"^Level anchor: (\S+), (\d+) slots, weight (\d+)\.$", re.M)
KEPT = re.compile(r"(?:Restored best holdout epoch|Best holdout was final epoch) (\d+) \(holdout=([0-9.e+-]+)\)")
TRAVEL = re.compile(r"Largest move ([0-9.e+-]+) of the schedule's bound ([0-9.e+-]+) \(lr [0-9.]+ x (\d+) epochs\)")
CONSTANT = re.compile(r"Constant for White: ([+-][0-9.]+) ([+-][0-9.]+) units, not written; holdout without it ([0-9.]+)")


def check_free(text: str, manifest: Path) -> None:
    """The tuner's own count of what it would move, and no king-safety slot free."""
    said = SURFACE_LINE.search(text)
    if not said or (int(said[1]), int(said[2])) != (FREE_SLOTS, 0):
        raise FitError(f"the tuner says {said[0] if said else 'nothing'!r}, not {FREE_SLOTS} free linear slots")
    rows = surface.read_manifest(manifest)
    asked: dict[str, list[int]] = {}
    for row in rows:
        if row.anchor.startswith("level:"):
            name, weight = row.anchor.removeprefix("level:").rsplit(":", 1)
            asked.setdefault(name, []).append(int(weight))
    heard = {name: (int(slots), int(weight)) for name, slots, weight in LEVEL_LINE.findall(text)}
    if len(heard) != LEVEL_ANCHORS or heard != {name: (len(w), sum(w)) for name, w in asked.items()}:
        raise FitError(f"the tuner holds {len(heard)} level anchors, {sorted(heard)}, not the manifest's {len(asked)}")
    knobs = [row for row in rows if row.stage == "kingsafety"]
    if knobs:
        raise FitError(f"{len(knobs)} king-safety slots are free, e.g. {knobs[0].group}[{knobs[0].sub}]")


def probe_command(tuner: Path, seed: Path, manifest: Path, rows: Path, out: Path, k: list[str]) -> list[str]:
    """One epoch on the tuner's own sample rows, for the line it prints."""
    return [str(tuner), "--init", str(seed), "--surface", str(manifest), "--tune", "surface", str(rows), str(rows),
            str(out), *k, "--epochs", "1", "--patience", "0", "--max-positions", "0"]


def read_stage(text: str) -> dict:
    """What the tuner said of its one stage; every line must be there."""
    kept, travel, constant = (p.search(text) for p in (KEPT, TRAVEL, CONSTANT))
    if not (kept and travel and constant):
        raise FitError("the tuner's log lacks the kept epoch, the travel or the constant for White")
    return {"epoch_kept": int(kept[1]), "epochs_run": int(travel[3]), "largest_move": float(travel[1]),
            "bound": float(travel[2]), "white_constant": [float(constant[1]), float(constant[2])],
            "holdout_with_constant": float(kept[2]), "holdout_without_constant": float(constant[3])}


# ---------------------------------------------------------------------------
# The commands
# ---------------------------------------------------------------------------
def build(run: driver.Run, tree: Path, texel: bool) -> Path:
    tree = tree / ("texel" if texel else "release")
    run.step(f"configure-{tree.name}", ["cmake", "--preset", "release", "-B", str(tree), "-DCOMP=clang",
                                        f"-DTEXEL={'ON' if texel else 'OFF'}", "-DEVAL_RELATIONAL=ON"])
    targets = ["basilisk-texel"] if texel else ["basilisk", "test_eval", "eval_hash"]
    run.step(f"build-{tree.name}", ["cmake", "--build", str(tree), "--target", *targets])
    return tree


def stage_command(tuner: Path, seed: Path, manifest: Path, train: Path, validation: Path, out: Path,
                  k: list[str]) -> list[str]:
    return [str(tuner), "--init", str(seed), "--surface", str(manifest), "--tune", "surface", str(train),
            str(validation), str(out), *k, *SCHEDULE]


def clean_tree() -> str:
    if driver.git("status", "--porcelain", "--untracked-files=no"):
        raise FitError("the tree has uncommitted changes; a fit runs from a commit")
    return driver.git("rev-parse", "HEAD")


def cmd_fit(args) -> int:
    source = clean_tree()
    prepared = json.loads((args.work / "prepared.json").read_text(encoding="utf-8"))
    run = driver.Run(args.out)
    rec = run.record
    rec.update(schema="basilisk-relational-fit-v1", source_revision=source, schedule=SCHEDULE,
               work=str(args.work.resolve()), build_dir=str(args.build_dir.resolve()),
               header_sha256=driver.sha256(HEADER))
    run.save()
    rec["corpora"] = {}
    for name, corpus in prepared["corpora"].items():
        where = Path(corpus["dir"])
        driver.check_corpus(where)
        for split in SPLITS:
            if driver.sha256(where / f"{split}.csv") != corpus["sha256"][split]:
                raise FitError(f"{where / split}.csv is not the file the screen read")
        rec["corpora"][name] = corpus
    tuner = build(run, args.build_dir, texel=True) / f"basilisk-texel{EXE}"
    engine = build(run, args.build_dir, texel=False) / f"basilisk{EXE}"
    rec["binaries"] = {"tuner_sha256": driver.sha256(tuner), "engine_sha256": driver.sha256(engine)}
    rec["bench_seed"] = driver.bench(run, engine, "bench-seed")
    if args.expect_bench and rec["bench_seed"] != args.expect_bench:
        raise FitError(f"the release build benches {rec['bench_seed']}, not {args.expect_bench}")

    surface_tool = [sys.executable, str(HERE / "surface.py")]
    run.step("surface-check", [*surface_tool, "check", "--tuner", str(tuner), "--manifest",
                               str(surface.RELATIONAL_MANIFEST)])
    fitted = args.out / "surface.tsv"
    tables, stored, anchors = screen_tables(args.work)
    surface.write_manifest(tables_alone(surface.read_manifest(surface.RELATIONAL_MANIFEST), anchors), fitted,
                           "the relational tables alone, under the screen's anchors")
    rec["surface"] = {"base_sha256": driver.sha256(surface.RELATIONAL_MANIFEST), "sha256": driver.sha256(fitted),
                      "free": FREE_SLOTS, "level_anchors": LEVEL_ANCHORS}
    rec["pool"] = {split: join([Path(c["dir"]) / f"{split}.csv" for c in prepared["corpora"].values()],
                               args.out / f"{split}.csv") for split in SPLITS}
    train, validation = (args.out / f"{split}.csv" for split in SPLITS)
    run.save()

    registry = driver.registry_vector(run, tuner, "seed-vector")
    moved = [f"{g}[{s}]" for g, s, v in registry if v and g[:-2] in surface.RELATIONAL_TABLES]
    if moved:
        raise FitError(f"{len(moved)} of the tables' values are not 0 at the seed, e.g. {moved[0]}")
    seed = args.out / "seed.txt"
    driver.write_seed(seed, registry, HEADER.read_text(encoding="utf-8"))
    run.step("verify-seed", [str(tuner), "--verify", str(validation), "--max-positions", "0"])
    k = ["--K-phase", f"{prepared['k_eg']:.6f},{prepared['k_mg']:.6f}"]
    rec["K"] = k[1]
    rec["seed_loss"] = driver.parse_loss(run.step("loss-seed", [str(tuner), "--init", str(seed), "--loss",
                                                                str(validation), *k]))
    final = args.out / "fitted.txt"
    # Exit 3 is a run its one epoch stopped, which this is meant to be.
    probe = args.out / "probe.txt"
    check_free(run.step("probe", probe_command(tuner, seed, fitted, HERE / "test_positions.csv", probe, k),
                        allowed=(0, 3)), fitted)
    probe.unlink(missing_ok=True)
    text = run.step("stage", stage_command(tuner, seed, fitted, train, validation, final, k))
    check_free(text, fitted)
    rec["stage"] = read_stage(text)
    rec["fitted_sha256"] = driver.sha256(final)
    rec["final_loss"] = driver.parse_loss(run.step("loss-final", [str(tuner), "--init", str(final), "--loss",
                                                                  str(validation), *k]))
    rec["played_hash_final"] = run.step("played-final", [str(tuner), "--init", str(final), "--played-hash",
                                                         str(validation)]).split()[-1]
    run.step("verify-final", [str(tuner), "--init", str(final), "--verify", str(validation), "--max-positions", "0"])
    vector = driver.read_vector(final)
    strayed = [f"{g}[{s}]" for (g, s, v), (_, _, w) in zip(vector, registry)
               if v != w and g[:-2] not in surface.RELATIONAL_TABLES]
    if strayed or len(vector) != len(registry):
        raise FitError(f"the fit moved {len(strayed)} existing values, e.g. {strayed[:1]}")
    values = tables_of(vector)
    for fid, v in values.items():
        if v[~tables.free[fid]].any():
            raise FitError(f"{TABLES[fid]}: a fixed cell moved")
    rec["correlation"] = tables.correlation(values, stored)
    rec["levels"] = {"fitted": tables.levels(values), "screen": tables.levels(stored)}
    rec["largest"] = largest(values)
    run.save()
    write_report(args.out, rec)
    print((args.out / "report.txt").read_text(encoding="utf-8"))
    return 0


def write_report(out: Path, rec: dict) -> None:
    s, c = rec["stage"], rec["correlation"]
    seed, final = rec["seed_loss"]["loss"], rec["final_loss"]["loss"]
    over = [e for e in rec["largest"] if abs(e["value"]) > LARGE]
    lines = [f"epoch kept {s['epoch_kept']} of {s['epochs_run']} run; largest move {s['largest_move']:.1f} of the "
             f"bound {s['bound']:.0f}",
             f"constant for White {s['white_constant'][0]:+.2f} {s['white_constant'][1]:+.2f} units, not in the vector",
             f"pooled validation, played scores at the rounded vector: {seed:.8f} -> {final:.8f}, "
             f"gain {seed - final:+.3e}",
             f"correlation with the screen's stored tables, anchored form, {c['slots']} free slots: {c['all']:.4f} "
             f"({'at or over' if c['all'] >= LEAST_CORRELATION else 'UNDER'} {LEAST_CORRELATION})",
             "  " + ", ".join(f"{fid} {r:.3f}" for fid, r in c["by_family"].items()),
             "each piece's level, middlegame and endgame, fitted against the screen's:",
             *(f"  {name:16} {mg:+7.1f} {eg:+7.1f}   {rec['levels']['screen'][name][0]:+7.1f} "
               f"{rec['levels']['screen'][name][1]:+7.1f}" for name, (mg, eg) in rec["levels"]["fitted"].items()),
             f"largest values ({len(over)} over {LARGE} units):"]
    lines += [f"  {e['table']:16} {e['name']:22} {e['value']:+d}" for e in rec["largest"]]
    (out / "report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    (out / "report.json").write_text(json.dumps({k: rec[k] for k in (
        "source_revision", "stage", "seed_loss", "final_loss", "correlation", "levels", "largest",
        "played_hash_final")},
        indent=1) + "\n", encoding="utf-8", newline="\n")


def cmd_bake(args) -> int:
    fitted_run = json.loads((args.out / "run.json").read_text(encoding="utf-8"))
    if "correlation" not in fitted_run:
        raise FitError(f"{args.out} holds no finished fit")
    clean_tree()
    if driver.sha256(HEADER) != fitted_run["header_sha256"]:
        raise FitError("the header is not the one the fit started from")
    final, validation = args.out / "fitted.txt", args.out / "validation.csv"
    if driver.sha256(final) != fitted_run["fitted_sha256"]:
        raise FitError(f"{final} is not the vector the fit wrote")
    run, tree = driver.Run(args.out / "bake"), Path(fitted_run["build_dir"])
    rec = run.record
    rec.update(schema="basilisk-relational-bake-v1", source_revision=driver.git("rev-parse", "HEAD"))
    original = HEADER.read_bytes()
    try:
        run.step("bake", [sys.executable, str(HERE / "bake.py"), str(final), "--header", str(HEADER)])
        shutil.copyfile(HEADER, run.out / HEADER.name)
        rec["baked_header_sha256"] = driver.sha256(HEADER)
        tuner = build(run, tree, texel=True) / f"basilisk-texel{EXE}"
        release = build(run, tree, texel=False)
        if driver.registry_vector(run, tuner, "baked-vector") != driver.read_vector(final):
            raise FitError("the rebuilt tuner does not hold the fitted vector")
        run.step("verify-baked", [str(tuner), "--verify", str(validation), "--max-positions", "0"])
        played = run.step("played-baked", [str(tuner), "--played-hash", str(validation)]).split()[-1]
        if played != fitted_run["played_hash_final"]:
            raise FitError(f"baked played hash {played} is not the fit's {fitted_run['played_hash_final']}")
        rec["played_hash_baked"] = played
        served = run.step("served-release", [str(release / f"eval_hash{EXE}"), str(validation)])
        served = dict(line.split(": ", 1) for line in served.splitlines() if ": " in line).get("served_hash")
        if served != played:
            raise FitError(f"the release build serves {served}, the tuner plays {played}")
        rec["served_hash_release"] = served
        rec["bench_baked"] = driver.bench(run, release / f"basilisk{EXE}", "bench-baked")
        tested = run.step("test-eval-baked", [str(release / f"test_eval{EXE}")], allowed=(0, 1))
        rec["test_eval_baked"] = tested.strip().splitlines()[-1]
    finally:
        HEADER.write_bytes(original)
        run.save()
    print(f"baked: bench 13 {rec['bench_baked']}, played hash {played}; {rec['test_eval_baked']}")
    print(f"the header is {run.out / HEADER.name}; src/ is as it was")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("fit", help="the fit and its report; nothing is baked")
    one.add_argument("--work", type=Path, required=True, help="the static screen's work directory")
    one.add_argument("--out", type=Path, required=True, help="the run directory, new or empty")
    one.add_argument("--build-dir", type=Path, default=ROOT / "build" / "fit-relational")
    one.add_argument("--expect-bench", type=int, default=0)
    two = commands.add_parser("bake", help="write a read fit into a header and check the rebuilt engine")
    two.add_argument("--out", type=Path, required=True, help="the fit's run directory")
    args = parser.parse_args(argv)
    try:
        return (cmd_fit if args.command == "fit" else cmd_bake)(args)
    except (FitError, OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
