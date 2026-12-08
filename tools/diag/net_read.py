#!/usr/bin/env python3
"""The network read: where a strong engine's reading of a position differs from
the head's evaluation, by relational family. It locates; it accepts nothing.

A network engine searches a sample of the corpora's train rows and its expected
score is compared with the head's. No label enters a corpus, no table fitted to
a label is a value, and the labels live in their own directory: this tool refuses
to write beside a rows manifest, and the fit tools refuse what it writes.

    python tools/diag/net_read.py sample --work SCREEN --out DIR
    python tools/diag/net_read.py label --out DIR --engine EXE [--dry-run 200]
    python tools/diag/net_read.py read --work SCREEN --out DIR
    python tools/diag/net_read.py column --work SCREEN --out DIR

SCREEN is the directory relational_screen.py prepared. ``sample`` draws the rows
by a seeded hash of the start position: S1, searched deeper, which the reading
uses, and S2, which the label column adds. ``label`` searches them, one
single-thread instance a job, each position as a new game. It can be stopped and
started again: it goes on where it was, and refuses another engine.

``read`` is the registered reading of r, the engine's expected score less the
head's, over a baseline: a scale on the head's score, a side-to-move intercept
and a constant for White, each by eight bands of the taper's phase. For each family it gives the
share of r's variance that a ridge regression on the family's features explains
out of fold. The features are the cells' counts times the tail weight and the
slope of the expected score there, so the values and the prior are in the tuner's
units. A live control comes first: with an existing term removed from the head,
its feature must explain a share of r. If it does not, no family is read.

``column`` asks whether a family the screen refused holds nothing, or only cells
that game results cannot estimate. It fits each table to the engine's expected
score and scores it on the game result, over the family's control fitted the same
way. It runs only after the screen's report exists, behind a null and a live
control of its own.

Exit status: 0 done, 1 a live control or the null failed, 2 a harness error.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import json
import os
import queue
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "texel"))

import pregame_check  # noqa: E402
import relational as rel  # noqa: E402
import relational_screen as rs  # noqa: E402
from relational_screen import Refused  # noqa: E402

SEED = 720025
SAMPLE_SCHEMA = "basilisk-net-sample-v1"
LABEL_SCHEMA = "basilisk-net-labels-v1"
# Name, starts, rows a corpus's game, nodes a position.
SAMPLES = (("S1", 100000, 1, 200000), ("S2", 200000, 2, 25000))
MIN_ROWS, MIN_STARTS = 300, 150
HASH_MB = 16
BANDS = 8


# ---------------------------------------------------------------------------
# The output directory
# ---------------------------------------------------------------------------
def check_out(out: Path) -> Path:
    """Refuse a directory a fit could read: one that holds a rows manifest or
    rows, or that lies in a corpus."""
    out = out.resolve()
    for place in (out, *out.parents):
        if place == ROOT / "tools" / "texel" / "data" or (place / "manifest.json").exists():
            raise Refused(f"{out} is beside a corpus ({place}); the labels live apart")
    if out.exists() and any(p.name in ("train.csv", "validation.csv", "test.csv") for p in out.iterdir()):
        raise Refused(f"{out} holds a corpus's rows; the labels live apart")
    return out


def ranked(*parts) -> int:
    return int.from_bytes(hashlib.sha256(":".join(map(str, (SEED, *parts))).encode()).digest()[:8], "big")


# ---------------------------------------------------------------------------
# The sample
# ---------------------------------------------------------------------------
def draw(by_corpus: dict[str, dict[int, list[int]]], samples=SAMPLES) -> list[tuple[str, str, int, int, int]]:
    """(sample, corpus, start, line, nodes) of every row drawn. A start belongs to
    one sample, in the order of its hash, and needs enough rows in each corpus."""
    corpora = list(by_corpus)
    common = set.intersection(*(set(rows) for rows in by_corpus.values()))
    order = sorted(common, key=lambda s: (ranked(f"{s:016x}"), s))
    out, used = [], set()
    for name, starts, per_game, nodes in samples:
        taken = 0
        for start in order:
            if taken == starts:
                break
            if start in used or any(len(by_corpus[c][start]) < per_game for c in corpora):
                continue
            used.add(start)
            taken += 1
            for c in corpora:
                lines = sorted(by_corpus[c][start], key=lambda n: (ranked(f"{start:016x}", c, n), n))
                out += [(name, c, start, line, nodes) for line in sorted(lines[:per_game])]
        if taken < starts:
            raise Refused(f"{name}: only {taken} of {starts} starts have {per_game} rows in each corpus")
    return out


def cmd_sample(args) -> int:
    work, out = rs.Work(args.work), check_out(args.out)
    out.mkdir(parents=True, exist_ok=False)
    by_corpus: dict[str, dict[int, list[int]]] = {}
    for corpus in work.meta["corpora"]:
        rows = np.load(str(work.name(corpus, "train")) + ".rows.npz")
        mine = by_corpus[corpus] = {}
        for line, start in zip(rows["line"].tolist(), rows["start_id"].tolist()):
            mine.setdefault(start, []).append(line)
    drawn = draw(by_corpus)
    fens: dict[tuple[str, int], str] = {}
    for corpus in by_corpus:
        lines = np.array(sorted(line for _, c, _, line, _ in drawn if c == corpus))
        fens |= {(corpus, int(n)): fen for n, fen in zip(lines, rel.used_fens(work.rows_file(corpus, "train"), lines))}
    with (out / "sample.csv").open("w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {SAMPLE_SCHEMA}\nid,sample,corpus,line,start_id,nodes,fen\n")
        for i, (name, corpus, start, line, nodes) in enumerate(drawn):
            f.write(f"{i},{name},{corpus},{line},{start:016x},{nodes},{fens[corpus, line]}\n")
    meta = {"schema": SAMPLE_SCHEMA, "seed": SEED, "samples": SAMPLES, "rows": len(drawn),
            "screen": work.identity(), "sample_sha256": rel.sha256_file(out / "sample.csv")}
    (out / "sample.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    for name, starts, per_game, nodes in SAMPLES:
        print(f"{name}: {sum(d[0] == name for d in drawn)} rows of {starts} starts, {nodes} nodes a position")
    return 0


@dataclass(frozen=True)
class Task:
    id: int
    sample: str
    corpus: str
    line: int
    start: str
    nodes: int
    fen: str


def read_sample(out: Path) -> list[Task]:
    meta = json.loads((out / "sample.json").read_text(encoding="utf-8"))
    if meta["schema"] != SAMPLE_SCHEMA or rel.sha256_file(out / "sample.csv") != meta["sample_sha256"]:
        raise Refused(f"{out / 'sample.csv'} is not the sample that was drawn")
    with (out / "sample.csv").open(encoding="utf-8", newline="") as f:
        f.readline()
        return [Task(int(r["id"]), r["sample"], r["corpus"], int(r["line"]), r["start_id"], int(r["nodes"]), r["fen"])
                for r in csv.DictReader(f)]


# ---------------------------------------------------------------------------
# The labelling run
# ---------------------------------------------------------------------------
def background() -> dict:
    """Start the engines below the desktop's priority. The searches are by nodes,
    so this changes no label."""
    if os.name == "nt":
        return {"creationflags": subprocess.BELOW_NORMAL_PRIORITY_CLASS}
    return {"preexec_fn": lambda: os.nice(10)}


def command_for(engine: Path) -> list[str]:
    return [str(engine)]


class Engine:
    def __init__(self, command: list[str]):
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, text=True, bufsize=1, **background())
        self.send("uci")
        if not any(line.startswith("option name UCI_ShowWDL ") for line in self.until("uciok")):
            self.close()
            raise Refused(f"{command[0]} has no UCI_ShowWDL option")
        for name, value in (("Threads", 1), ("Hash", HASH_MB), ("UCI_ShowWDL", "true")):
            self.send(f"setoption name {name} value {value}")
        self.ready()

    def send(self, text: str) -> None:
        self.process.stdin.write(text + "\n")
        self.process.stdin.flush()

    def until(self, token: str) -> list[str]:
        lines = []
        for line in self.process.stdout:
            line = line.strip()
            if line.startswith(token):
                return lines
            lines.append(line)
        raise Refused(f"the engine stopped before {token}")

    def ready(self) -> None:
        self.send("isready")
        self.until("readyok")

    def label(self, task: Task) -> tuple[int, int, int]:
        self.send("ucinewgame")
        self.ready()
        self.send(f"position fen {task.fen}")
        self.send(f"go nodes {task.nodes}")
        return last_wdl(self.until("bestmove"), task.fen)

    def close(self) -> None:
        """End the engine, whether it listens or is gone already."""
        try:
            self.send("quit")
            self.process.wait(timeout=10)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            self.process.kill()
            self.process.wait()
        for pipe in (self.process.stdin, self.process.stdout):
            with contextlib.suppress(OSError):
                pipe.close()


def last_wdl(lines: list[str], fen: str) -> tuple[int, int, int]:
    """The side to move's win, draw and loss in permille, at the last iteration
    with an exact score."""
    for line in reversed(lines):
        words = line.split()
        if line.startswith("info ") and "wdl" in words and "lowerbound" not in words and "upperbound" not in words:
            at = words.index("wdl")
            w, d, l = (int(x) for x in words[at + 1:at + 4])
            if w + d + l != 1000 or min(w, d, l) < 0:
                raise Refused(f"{fen}: wdl {w} {d} {l} does not sum to 1000")
            return w, d, l
    raise Refused(f"{fen}: the engine gave no exact score with a wdl")


def white_score(fen: str, w: int, d: int, l: int) -> float:
    expected = (w + d / 2) / 1000
    return expected if fen.split()[1] == "w" else 1 - expected


LABEL_HEADER = "id,sample,corpus,line,nodes,w,d,l,white_expected_score"


def read_labels(path: Path) -> dict[int, float]:
    """The labels of a finished or a stopped run, by the row's id in the sample."""
    out: dict[int, float] = {}
    text = path.read_text(encoding="utf-8")
    # A run stopped while writing can leave a last line cut short.
    lines = text.split("\n")[:-1]
    if lines[:2] != [f"# {LABEL_SCHEMA}: an engine's scores, for locating forms; never a fit's target", LABEL_HEADER]:
        raise Refused(f"{path} is not a labels file")
    for line in lines[2:]:
        cells = line.split(",")
        if len(cells) != 9 or int(cells[0]) in out:
            raise Refused(f"{path}: a bad or repeated row: {line}")
        out[int(cells[0])] = float(cells[8])
    return out


def cmd_label(args) -> int:
    out = check_out(args.out)
    tasks = read_sample(out)
    where = out
    if args.dry_run:
        names = list(dict.fromkeys(t.sample for t in tasks))
        each = args.dry_run // len(names)
        tasks = [t for name in names for t in [t for t in tasks if t.sample == name][:each]]
        where = out / "dry-run"
        where.mkdir(exist_ok=False)
    identity = {"schema": LABEL_SCHEMA, "engine": str(args.engine), "engine_sha256": rel.sha256_file(args.engine),
                "sample_sha256": rel.sha256_file(out / "sample.csv"), "threads": 1, "hash_mb": HASH_MB}
    meta_path, path = where / "labels.json", where / "labels.csv"
    if meta_path.exists():
        before = json.loads(meta_path.read_text(encoding="utf-8"))
        if {k: before.get(k) for k in identity} != identity:
            raise Refused(f"{path} was begun with another engine or sample")
    meta_path.write_text(json.dumps({**identity, "finished": False}, indent=1) + "\n", encoding="utf-8")
    if path.exists():
        done = read_labels(path)
        text = path.read_text(encoding="utf-8")
        if not text.endswith("\n"):
            path.write_text(text[:text.rindex("\n") + 1], encoding="utf-8", newline="\n")
    else:
        done = {}
        path.write_text(f"# {LABEL_SCHEMA}: an engine's scores, for locating forms; never a fit's target\n"
                        f"{LABEL_HEADER}\n", encoding="utf-8", newline="\n")
    left = [t for t in tasks if t.id not in done]
    print(f"{len(done)} of {len(tasks)} rows labelled; {len(left)} to go on {args.jobs} instances", flush=True)
    began = time.monotonic()
    spent = search_all(args.engine, left, path, args.jobs)
    labels = read_labels(path)
    if set(labels) != {t.id for t in tasks}:
        raise Refused(f"{path} holds {len(labels)} labels for {len(tasks)} rows")
    meta = {**identity, "finished": True, "rows": len(labels), "labels_sha256": rel.sha256_file(path),
            "seconds_this_run": round(time.monotonic() - began, 1), "seconds_by_sample": spent}
    meta_path.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    print(f"{len(labels)} labels, {path}", flush=True)
    if args.dry_run:
        whole = read_sample(out)
        total = 0.0
        for name, seconds in spent.items():
            rate = sum(t.sample == name for t in tasks) / seconds
            count = sum(t.sample == name for t in whole)
            total += count / rate
            print(f"{name}: {rate:.0f} positions a second, {count} rows in {count / rate / 60:.0f} min")
        print(f"projected: {total / 60:.0f} min (a short run starts and ends with idle instances, so this is high)")
    return 0


def search_all(engine: Path, tasks: list[Task], path: Path, jobs: int) -> dict[str, float]:
    """Label every task and append each as it comes, a sample at a time."""
    spent = {}
    with path.open("a", encoding="utf-8", newline="\n") as out:
        for name in dict.fromkeys(t.sample for t in tasks):
            began = time.monotonic()
            search_sample(engine, [t for t in tasks if t.sample == name], out, jobs, name)
            spent[name] = time.monotonic() - began
    return spent


def search_sample(engine: Path, tasks: list[Task], out, jobs: int, name: str) -> None:
    todo: queue.SimpleQueue = queue.SimpleQueue()
    for t in tasks:
        todo.put(t)
    done: queue.Queue = queue.Queue()
    stop = threading.Event()

    def work():
        e = None
        try:
            e = Engine(command_for(engine))
            while not stop.is_set():
                try:
                    task = todo.get_nowait()
                except queue.Empty:
                    break
                done.put((task, e.label(task)))
        except (Refused, OSError, ValueError) as exc:
            done.put((None, exc))
        finally:
            if e:
                e.close()
    threads = [threading.Thread(target=work, daemon=True) for _ in range(min(jobs, len(tasks)))]
    for thread in threads:
        thread.start()
    began, told = time.monotonic(), 0.0
    try:
        for count in range(1, len(tasks) + 1):
            task, answer = done.get()
            if task is None:
                raise Refused(f"a labelling instance failed: {answer}")
            w, d, l = answer
            out.write(f"{task.id},{task.sample},{task.corpus},{task.line},{task.nodes},{w},{d},{l},"
                      f"{white_score(task.fen, w, d, l):.6f}\n")
            if count % 500 == 0 or count == len(tasks):
                out.flush()
                passed = time.monotonic() - began
                if passed - told > 30 or count == len(tasks):
                    told = passed
                    print(f"{name}: {count} of {len(tasks)}, {count / passed:.0f} a second, "
                          f"{(len(tasks) - count) * passed / count / 60:.0f} min left", flush=True)
    finally:
        stop.set()
        for thread in threads:
            thread.join(timeout=60)


# ---------------------------------------------------------------------------
# The labelled rows beside the head's
# ---------------------------------------------------------------------------
@dataclass
class Labelled:
    """The sample's rows as the screen holds them, with their labels."""
    work: rs.Work
    rows: rs.Rows
    index: np.ndarray               # each row's place among the screen's rows
    expected: np.ndarray            # the engine's expected score, White's view
    sample: np.ndarray              # 0 for S1, 1 for S2
    mover: np.ndarray               # 1 with White to move, -1 with Black
    fens: list[str]

    def design(self, fid: str, shuffle: bool = False) -> rs.Design:
        counts = rs.take_counts(self.work.counts(fid), self.index)
        if shuffle:
            counts = rs.permuted(counts, self.rows, rs.SEED)
        return rs.family_design(rel.family(fid), counts, self.rows, min_rows=MIN_ROWS, min_starts=MIN_STARTS)

    def control(self, everything: rs.Rows, groups: tuple[str, ...]) -> rs.Design:
        whole = self.work.control(everything, tuple(sorted(set(groups))))
        part = whole.parts[0]
        start, take = rs.gather(part.start, self.index)
        return rs.Design(self.rows, [rs.Part(start, part.column[take], part.value[take], part.width)], control=True)

    def groups(self, by_sample: bool) -> np.ndarray:
        band = rs.phase_band(self.rows.ph).astype(np.int64)
        return band + BANDS * self.sample if by_sample else band


def take_rows(rows: rs.Rows, index: np.ndarray) -> rs.Rows:
    return replace(rows, played=rows.played[index], weight={k: v[index] for k, v in rows.weight.items()},
                   result=rows.result[index], phase=rows.phase[index], start=rows.start[index], role=rows.role[index],
                   corpus=rows.corpus[index], exit=rows.exit[index], ph=rows.ph[index], k=rows.k[index])


def load_labelled(work: rs.Work, everything: rs.Rows, out: Path, only: tuple[str, ...] | None = None) -> Labelled:
    meta = json.loads((out / "labels.json").read_text(encoding="utf-8"))
    if not meta["finished"] or rel.sha256_file(out / "labels.csv") != meta["labels_sha256"]:
        raise Refused("the labelling run is not finished, or its file changed")
    if json.loads((out / "sample.json").read_text(encoding="utf-8"))["screen"]["corpora"] != work.identity()["corpora"]:
        raise Refused("the sample was drawn from other corpora")
    labels, names = read_labels(out / "labels.csv"), [s[0] for s in SAMPLES]
    tasks = [t for t in read_sample(out) if only is None or t.sample in only]
    facts, corpora = work.facts(), list(work.meta["corpora"])
    train = everything.train
    where = {}
    for c, corpus in enumerate(corpora):
        at = np.flatnonzero((facts["corpus"] == c) & train)
        where[corpus] = dict(zip(facts["line"][at].tolist(), at.tolist()))
    index = np.array([where[t.corpus][t.line] for t in tasks])
    tempo = work.counts("TEMPO")
    return Labelled(work, take_rows(everything, index), index, np.array([labels[t.id] for t in tasks]),
                    np.array([names.index(t.sample) for t in tasks], np.int64),
                    tempo.count[index].astype(float), [t.fen for t in tasks])


def baseline(x: Labelled, rows: rs.Rows, group: np.ndarray) -> np.ndarray:
    """The head's score through a scale, a side-to-move intercept and a constant for
    White in each group, fitted to the engine's expected score."""
    out = np.empty(len(rows))
    for g in np.unique(group):
        m = group == g
        columns = np.column_stack([rows.played[m], x.mover[m], np.ones(m.sum())])
        beta, k, y = np.array([1.0, 0.0, 0.0]), rows.k[m], x.expected[m]
        for _ in range(200):
            p = rs.sigmoid(k * (columns @ beta))
            j = columns * (p * (1 - p) * k)[:, None]
            step = np.linalg.solve(j.T @ j, j.T @ (y - p))
            beta = beta + step
            if abs(step[0]) < 1e-9 and np.abs(step[1:]).max() < 1e-6:
                break
        else:
            raise Refused("the baseline did not converge")
        out[m] = columns @ beta
    return out


def free_columns(x: Labelled, rows: rs.Rows, group: np.ndarray) -> np.ndarray:
    """The baseline's own columns, so that a table fitted beside them cannot take
    up the two evaluators' difference of scale. The score is in pawns here, which
    changes no fit: these columns have no prior."""
    groups = np.unique(group)
    inside = (group[:, None] == groups).astype(np.float32)
    return np.hstack([inside * (rows.played / 100.0)[:, None], inside * x.mover[:, None], inside]).astype(np.float32)


# ---------------------------------------------------------------------------
# The registered reading of r
# ---------------------------------------------------------------------------
PAIRS = [(s, f) for s in rs.GRID for f in range(rs.FOLDS)]


@dataclass
class Share:
    share: float
    sd: float
    strength: float
    curve: list[tuple[float, float]]
    active: int

    def report(self) -> dict:
        return {"share": self.share, "sd": self.sd, "low": self.share - rs.Z95 * self.sd,
                "high": self.share + rs.Z95 * self.sd, "strength": self.strength, "curve": self.curve,
                "active": self.active}


def explained(x: Labelled, design: rs.Design, offset: np.ndarray) -> Share:
    """The share of r's sum of squares the design explains out of fold, at the
    strength that explains most out of fold."""
    rows = design.rows
    model = rs.Model(design, x.expected, offset)
    theta = model.regress([s for s, _ in PAIRS], [f for _, f in PAIRS]).astype(np.float32)
    p = rs.sigmoid(rows.k * offset)
    r, slope = x.expected - p, p * (1 - p) * rows.k

    def work(lo, hi, dense):
        fitted = (dense @ theta) * slope[lo:hi, None]
        role = rows.role[lo:hi]
        columns = np.arange(len(rs.GRID))[None, :] * rs.FOLDS + role[:, None]
        return np.take_along_axis(fitted, columns, axis=1)
    fitted = np.concatenate(list(rs.in_blocks(design, work)))
    gains = (r ** 2)[:, None] - (r[:, None] - fitted) ** 2
    shares = gains.sum(axis=0) / (r ** 2).sum()
    best = int(np.argmax(shares))
    by_start = rs.ByStart(rows)
    by_start.add("gain", gains[:, best])
    by_start.add("square", r ** 2)
    sums = by_start.resample(SEED)
    return Share(float(shares[best]), float((sums[:, 1] / sums[:, 2]).std(ddof=1)), rs.GRID[best],
                 [(s, float(g)) for s, g in zip(rs.GRID, shares)], int(design.active.sum()))


def by_class(x: Labelled, r: np.ndarray) -> dict[str, list]:
    """r's mean square by phase band and by the pre-game check's ending classes."""
    rows, out = x.rows, {"phases": [], "classes": []}
    for name, lo, hi in pregame_check.PHASE_BANDS:
        m = (rows.phase >= lo) & (rows.phase <= hi)
        if m.any():
            out["phases"].append({"name": name, "rows": int(m.sum()), "mean_square": float((r[m] ** 2).mean())})
    classes = np.array([pregame_check.ending_class(fen, int(phase)) for fen, phase in zip(x.fens, rows.phase)])
    for name in pregame_check.CLASS_ORDER:
        m = classes == name
        if m.any():
            out["classes"].append({"name": name, "rows": int(m.sum()), "mean_square": float((r[m] ** 2).mean())})
    return out


LIVE = "KING_PROTECTOR"


def cmd_read(args) -> int:
    began, out = time.monotonic(), check_out(args.out)
    if (out / "read.json").exists():
        raise Refused(f"{out / 'read.json'} exists: the reading is made once")
    work = rs.Work(args.work)
    report: dict = {"identity": work.identity(), "tool_sha256": rel.sha256_file(Path(__file__).resolve()),
                    "labels_sha256": rel.sha256_file(out / "labels.csv"), "seed": SEED}

    # The live control: the head without a term it has, and that term's feature.
    without = rs.without(work, LIVE, "netread-live")
    x = load_labelled(work, without, out, ("S1",))
    live = explained(x, x.design(LIVE), baseline(x, x.rows, x.groups(False)))
    report["live_control"] = {"term": LIVE, **live.report(), "passed": live.share - rs.Z95 * live.sd > 0}
    if report["live_control"]["passed"]:
        x = load_labelled(work, work.load(), out, ("S1",))
        offset = baseline(x, x.rows, x.groups(False))
        r = x.expected - rs.sigmoid(x.rows.k * offset)
        report["rows"], report["starts"] = len(x.rows), len(np.unique(x.rows.start))
        report["mean_square"] = {"over_the_head": float(((x.expected - rs.sigmoid(x.rows.k * x.rows.played)) ** 2).mean()),
                                 "over_the_baseline": float((r ** 2).mean())}
        fids = rel.families_read(tuple(args.with_held))
        designs = {fid: x.design(fid) for fid in fids}
        report["families"] = {fid: {"name": rel.FAMILIES[fid].name, **explained(x, d, offset).report()}
                              for fid, d in designs.items()}
        report["together"] = explained(x, rs.stack(*designs.values()), offset).report()
        report["order"] = sorted(fids, key=lambda f: -report["families"][f]["share"])
        report |= by_class(x, r)
    report["seconds"] = round(time.monotonic() - began, 1)
    (out / "read.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    (out / "read.txt").write_text(render_read(report), encoding="utf-8")
    print(render_read(report), end="")
    return 0 if report["live_control"]["passed"] else 1


def render_read(r: dict) -> str:
    def line(name, s):
        return (f"{name:28} {s['active']:5d} {s['strength']:6.0e} {s['share']:+8.4%} "
                f"[{s['low']:+.4%}, {s['high']:+.4%}]")
    live = r["live_control"]
    out = [f"live control, the head without {live['term']}:", line("  its feature", live),
           "  PASS" if live["passed"] else "  FAIL: the read does not find a term it must; no family is read"]
    if live["passed"]:
        m = r["mean_square"]
        out += ["", f"{r['rows']} rows of {r['starts']} starts; r's mean square {m['over_the_head']:.6f} over the head, "
                f"{m['over_the_baseline']:.6f} over the baseline", "",
                f"{'share of r out of fold':28} {'free':>5} {'prior':>6} {'share':>8}  95% interval"]
        out += [line(f"{fid:4} {r['families'][fid]['name']}", r["families"][fid]) for fid in r["order"]]
        out += [line("together", r["together"]), "", "r's mean square:"]
        out += [f"  {c['name']:24} {c['rows']:7d} rows  {c['mean_square']:.6f}" for c in r["phases"] + r["classes"]]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# The label column
# ---------------------------------------------------------------------------
def fit_scale(rows: rs.Rows, table: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """On game results: the one number a table is scaled by, and the results' own
    constant for White, which a table must not be credited with."""
    columns = np.column_stack([table, rs.white_constant(rows)])
    live = np.flatnonzero([bool(c.any()) for c in columns.T])
    j, s, k, y = columns[np.ix_(mask, live)].astype(float), rows.played[mask], rows.k[mask], rows.result[mask]
    beta = np.zeros(len(live))
    for _ in range(100):
        p = rs.sigmoid(k * (s + j @ beta))
        slope = j * (p * (1 - p) * k)[:, None]
        step = np.linalg.solve(slope.T @ slope, slope.T @ (y - p))
        beta = beta + step
        if np.abs(step).max() < 1e-6:
            out = np.zeros(columns.shape[1])
            out[live] = beta
            return out
    raise Refused("a table's scale on results did not converge")


@dataclass
class Taught:
    loss: np.ndarray                # each row's game-result loss, out of fold
    theta: np.ndarray               # a column a fold
    strength: float
    scales: list[float]


def taught(x: Labelled, *designs: rs.Design, strengths=rs.GRID) -> Taught:
    """Tables fitted to the engine's expected score beside the baseline, and
    scored on the game result out of fold."""
    rows, group = designs[0].rows, x.groups(True)
    design = rs.stack(*designs, free=free_columns(x, rows, group))
    model = rs.Model(design, x.expected, baseline(x, rows, group))
    pairs = [(s, f) for s in strengths for f in range(rs.FOLDS)]
    fit = model.fit([s for s, _ in pairs], [f for _, f in pairs])
    held_out = np.array([fit.loss[f, c] for c, (_, f) in enumerate(pairs)]).reshape(len(strengths), rs.FOLDS)
    best = int(np.argmin(held_out.sum(axis=1)))
    theta = fit.theta[:, best * rs.FOLDS:(best + 1) * rs.FOLDS].copy()
    theta[design.table:] = 0.0
    values = np.concatenate(list(rs.in_blocks(design, lambda lo, hi, dense: dense @ theta.astype(np.float32))))
    scales = np.array([fit_scale(rows, values[:, f].astype(float), rows.role != f) for f in range(rs.FOLDS)])[rows.role]
    picked = values[np.arange(len(rows)), rows.role] * scales[:, 0] + (rs.white_constant(rows) * scales[:, 1:]).sum(axis=1)
    return Taught(rs.losses(rows, picked), theta[:design.table], strengths[best],
                  [float(scales[rows.role == f, 0][0]) for f in range(rs.FOLDS)])


def results_alone(rows: rs.Rows) -> np.ndarray:
    """The head's loss on results beside the constant for White, out of fold."""
    nothing, out = np.zeros(len(rows)), np.empty(len(rows))
    for f in range(rs.FOLDS):
        m = rows.role == f
        out[m] = rs.losses(rows, rs.white_constant(rows) @ fit_scale(rows, nothing, ~m)[1:])[m]
    return out


def column_net(x: Labelled, everything: rs.Rows, groups: tuple[str, ...], designs: list[rs.Design],
               alone: dict[tuple[str, ...], tuple[rs.Design, Taught]]) -> tuple[np.ndarray, Taught]:
    key = tuple(sorted(set(groups)))
    if key not in alone:
        control = x.control(everything, key)
        alone[key] = control, taught(x, control, strengths=(rs.CONTROL_PRIOR,))
    control, freed = alone[key]
    both = taught(x, control, *designs)
    return freed.loss - both.loss, both


def cmd_column(args) -> int:
    began, out = time.monotonic(), check_out(args.out)
    work = rs.Work(args.work)
    screen = work.path / "screen" / "report.json"
    if not screen.exists():
        raise Refused(f"{screen} does not exist: the column is computed after the screen is recorded")
    screened = json.loads(screen.read_text(encoding="utf-8"))
    if screened["identity"] != work.identity():
        raise Refused("the screen was read on other inputs or another version of the tools")
    if (out / "column.json").exists():
        raise Refused(f"{out / 'column.json'} exists: the column is read once")
    fids = screened["families_read"]
    z = rs.z_at(rs.FAMILY_LEVEL / len(rel.FAMILIES))
    report: dict = {"identity": work.identity(), "tool_sha256": rel.sha256_file(Path(__file__).resolve()),
                    "labels_sha256": rel.sha256_file(out / "labels.csv"), "seed": SEED, "z": z}

    def statistic(x: Labelled, gain: np.ndarray, width: float) -> dict:
        by_start = rs.ByStart(x.rows)
        mean = by_start.add("net", gain)
        sd = by_start.deviations(SEED)["net"]
        return {"net": mean, "sd": sd, "bound": mean - width * sd, "low": mean - rs.Z95 * sd, "high": mean + rs.Z95 * sd}

    # The live control: the head without a term, its table fitted to the label.
    x = load_labelled(work, rs.without(work, LIVE, "netread-live"), out)
    found = taught(x, x.design(LIVE))
    report["live_control"] = {"term": LIVE, **statistic(x, results_alone(x.rows) - found.loss, rs.Z95),
                              "strength": found.strength, "scales": found.scales}
    everything = work.load()
    x = load_labelled(work, everything, out)
    alone: dict = {}
    gain, null = column_net(x, everything, rel.FAMILIES["F2"].control, [x.design("F2", shuffle=True)], alone)
    report["null"] = {**statistic(x, gain, rs.Z95), "strength": null.strength}
    report["passed"] = bool(report["live_control"]["bound"] > 0
                            and rs.reads_nothing({"gain": report["null"]["net"], "low": report["null"]["low"]}))
    if report["passed"]:
        designs = {fid: x.design(fid) for fid in fids}
        report["families"], tables = {}, {}
        for fid, design in designs.items():
            f = rel.FAMILIES[fid]
            gain, both = column_net(x, everything, f.control, [design], alone)
            s = statistic(x, gain, z)
            seen = screened["families"][fid]["passed"]
            s |= {"name": f.name, "line": f.line, "strength": both.strength, "scales": both.scales,
                  "reading": reading(seen, s["net"] >= f.line and s["bound"] > 0)}
            report["families"][fid], tables[fid] = s, both.theta
            print(f"{fid:4} {f.name:22} read at {time.monotonic() - began:5.0f} s", flush=True)
        groups = tuple(g for fid in fids for g in rel.FAMILIES[fid].control)
        gain, both = column_net(x, everything, groups, list(designs.values()), alone)
        s = statistic(x, gain, rs.Z95)
        s |= {"line": rs.CLUSTER_LINE, "strength": both.strength, "scales": both.scales,
              "reading": reading(screened["cluster"]["admitted"], s["net"] >= rs.CLUSTER_LINE and s["bound"] > 0)}
        report["together"], tables["together"] = s, both.theta
        rs.save_values(out / "label-tables.npz", rs.LABEL, tables)
    report["rows"], report["starts"] = len(x.rows), len(np.unique(x.rows.start))
    report["seconds"] = round(time.monotonic() - began, 1)
    (out / "column.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    (out / "column.txt").write_text(render_column(report), encoding="utf-8")
    print(render_column(report), end="")
    return 0 if report["passed"] else 1


def reading(passed_screen: bool, taught_gain: bool) -> str:
    if passed_screen:
        return "visible in results"
    return "label-limited" if taught_gain else "not shown label-limited at this sample"


def render_column(r: dict) -> str:
    def line(name, s):
        return (f"{name:28} {s['net']:+10.2e} [{s['low']:+.2e}, {s['high']:+.2e}] bound {s['bound']:+.2e}"
                + (f" line {s['line']:.1e}  {s['reading']}" if "reading" in s else ""))
    out = [f"{r['rows']} labelled rows of {r['starts']} starts; fitted to the label, scored on the game result",
           line(f"live control, {r['live_control']['term']}", r["live_control"]), line("null, F2 shuffled", r["null"]),
           "PASS" if r["passed"] else "FAIL: no family is read"]
    if r["passed"]:
        out += [""] + [line(f"{fid:4} {s['name']}", s) for fid, s in r["families"].items()]
        out.append(line("together", r["together"]))
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name, text in (("sample", "draw the rows"), ("label", "search them"), ("read", "the reading of r"),
                       ("column", "the label column, after the screen")):
        one = sub.add_parser(name, help=text)
        one.add_argument("--out", type=Path, required=True)
        if name != "label":
            one.add_argument("--work", type=Path, required=True, help="the screen's prepared directory")
        if name == "read":
            one.add_argument("--with-held", action="append", default=[], metavar="ID",
                             help="also read a family that waits for a ruling")
        if name == "label":
            one.add_argument("--engine", type=Path, required=True)
            one.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
            one.add_argument("--dry-run", type=int, default=0, metavar="N", help="N positions in all, kept apart")
    args = parser.parse_args(argv)
    try:
        return {"sample": cmd_sample, "label": cmd_label, "read": cmd_read, "column": cmd_column}[args.command](args)
    except (Refused, OSError, KeyError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
