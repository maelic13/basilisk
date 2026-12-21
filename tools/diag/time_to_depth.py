#!/usr/bin/env python3
"""Time to a fixed depth, arm against arm, paired by position.

What helper threads buy the main thread: each arm is an engine at a thread
count, and every trial is `go depth D` from an empty table in a process of its
own, so one trial leaves nothing to the next. The arms take turns on every
position and the order rotates, so the host's drift falls on all of them alike.

A contrast CAND:REF reads two geometric means over the positions:

  speedup  time(REF) / time(CAND); above 1, CAND reaches the depth sooner
  nodes    nodes(CAND) / nodes(REF), every thread's nodes counted

with a 95% interval from the positions' spread (a position's rounds are
averaged first). An arm named twice under two names is the null pair: its
interval must hold 1 before another contrast is read.

A position is left out, and counted, when an arm stopped short of its depth (a
mate or a table verdict ends a search early) or when the reference arm needs
less than --floor-ms on average: there the time read is the process's, not the
search's. A pool publishes its nodes in blocks, so its last line can miss a
thousand a thread and a tiny search can report none: that counts as too fast.

    python tools/diag/time_to_depth.py --out tools/results/ttd \\
        --arm t1=B.exe --arm t4=B.exe --arm t4b=B.exe --threads t4=4 --threads t4b=4 \\
        --depth 16 --contrast t4:t1 --contrast t4b:t4 --cpus 2,4,6,8 --hash 256

--cpus is one logical CPU of each physical core, as many as the largest thread
count: every arm is pinned to all of them, as both sides of a game share a slot.
The archive is <out>/trials.jsonl and <out>/read.json; `--report <out>`
recomputes the table from it.
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixed_budget_probe import sha256  # noqa: E402
from run_suite import load_suite  # noqa: E402
from wallclock import Engine, EngineError, last_info_field, pin  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


def named(specs: list[str], arms: dict, convert=str) -> dict:
    """NAME=VALUE options for the arms, each arm at most once."""
    out = {}
    for spec in specs:
        name, sep, value = spec.partition("=")
        if not sep or name not in arms or name in out:
            raise SystemExit(f"bad or repeated {spec!r}: expected NAME=VALUE for one of {', '.join(arms)}")
        out[name] = convert(value)
    return out


def trial(arm: dict, fen: str, hash_mb: int, cpus: list[int]) -> dict:
    engine = Engine(arm["name"], arm["path"], [], arm["threads"], hash_mb, [])
    try:
        if cpus:
            pin(engine.p, cpus)
        engine.send(f"position fen {fen}")
        engine.ready()
        began = engine.send(f"go depth {arm['depth']}")
        lines = engine.lines_until("bestmove", 600.0)
    finally:
        engine.close()
    return {"ms": lines[-1][0] - began, "depth": last_info_field(lines, "depth"),
            "nodes": last_info_field(lines, "nodes")}


def contrast(trials: list[dict], cand: str, ref: str, floor_ms: float) -> dict:
    """Both geometric means of one contrast, and what was left out."""
    by: dict[int, dict[str, list[dict]]] = {}
    for t in trials:
        by.setdefault(t["position"], {}).setdefault(t["arm"], []).append(t)
    logs: dict[str, list[float]] = {"speedup": [], "nodes": []}
    short = fast = 0
    for arms in by.values():
        c, r = arms.get(cand, []), arms.get(ref, [])
        if not c or not r:
            continue
        if any((t["depth"] or 0) < t["wanted"] for t in c + r):
            short += 1
        elif statistics.fmean(t["ms"] for t in r) < floor_ms or not all(t["nodes"] for t in c + r):
            fast += 1
        else:
            mean = {k: [statistics.fmean(math.log(t[k]) for t in side) for side in (c, r)] for k in ("ms", "nodes")}
            logs["speedup"].append(mean["ms"][1] - mean["ms"][0])
            logs["nodes"].append(mean["nodes"][0] - mean["nodes"][1])
    out: dict = {"cand": cand, "ref": ref, "positions": len(logs["speedup"]), "short": short, "fast": fast}
    for name, values in logs.items():
        if len(values) > 1:
            m, half = statistics.fmean(values), 1.96 * statistics.stdev(values) / math.sqrt(len(values))
            out[name] = [math.exp(m), math.exp(m - half), math.exp(m + half)]
        else:
            out[name] = None
    return out


def report(out: Path) -> int:
    meta = json.loads((out / "read.json").read_text(encoding="utf-8"))
    trials = [json.loads(line) for line in (out / "trials.jsonl").read_text(encoding="utf-8").splitlines() if line]
    print(f"{out}: {len(trials)} trials, Hash {meta['hash']}")
    for name, arm in meta["arms"].items():
        ms = [t["ms"] for t in trials if t["arm"] == name]
        print(f"  {name}: {arm['threads']} threads to depth {arm['depth']}, {sum(ms) / 1000:.0f} s in all, "
              f"median {statistics.median(ms):.0f} ms")
    for spec in meta["contrasts"]:
        c = contrast(trials, *spec.split(":"), meta["floor_ms"])
        cells = [f"{name} " + ("unread" if c[name] is None else "{:.3f} [{:.3f}, {:.3f}]".format(*c[name]))
                 for name in ("speedup", "nodes")]
        print(f"  {spec}: {'  '.join(cells)}  over {c['positions']} positions "
              f"(left out: {c['short']} short of depth, {c['fast']} under {meta['floor_ms']:g} ms)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--arm", action="append", default=[], metavar="NAME=EXE")
    parser.add_argument("--threads", action="append", default=[], metavar="NAME=N", help="default 1")
    parser.add_argument("--depth", type=int, default=16)
    parser.add_argument("--arm-depth", action="append", default=[], metavar="NAME=D", help="where it is not --depth")
    parser.add_argument("--contrast", action="append", default=[], metavar="CAND:REF")
    parser.add_argument("--suite", type=Path, default=REPO / "tools" / "diag" / "suite_v2.epd")
    parser.add_argument("--positions", type=int, default=0, help="the first N only (a smoke)")
    parser.add_argument("--rounds", type=int, default=1)
    parser.add_argument("--hash", type=int, default=256)
    parser.add_argument("--cpus", default="")
    parser.add_argument("--floor-ms", type=float, default=20.0)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--report", type=Path, help="recompute an archive's table")
    a = parser.parse_args(argv)
    if a.report:
        return report(a.report)
    if len(a.arm) < 2 or not a.contrast or not a.out:
        parser.error("a read needs two --arm, a --contrast and --out")
    paths = {spec.partition("=")[0]: spec.partition("=")[2] for spec in a.arm}
    if len(paths) != len(a.arm) or not all(Path(p).is_file() for p in paths.values()):
        parser.error("every --arm is NAME=EXE, each name once, each file present")
    threads, depths = named(a.threads, paths, int), named(a.arm_depth, paths, int)
    arms = {n: {"name": n, "path": str(Path(p).resolve()), "sha256": sha256(p), "threads": threads.get(n, 1),
                "depth": depths.get(n, a.depth)} for n, p in paths.items()}
    for spec in a.contrast:
        if spec.count(":") != 1 or not set(spec.split(":")) <= set(arms):
            parser.error(f"--contrast {spec} is not CAND:REF of the arms")
    cpus = [int(c) for c in a.cpus.split(",") if c]
    if cpus and len(cpus) < max(arm["threads"] for arm in arms.values()):
        parser.error("--cpus names fewer CPUs than the largest thread count")
    if a.out.exists() and any(a.out.iterdir()):
        parser.error(f"{a.out} is not empty; a read never overwrites one")
    fens = load_suite(a.suite)[:a.positions or None]
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "read.json").write_text(json.dumps({
        "schema": "basilisk-time-to-depth-v1", "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "arms": arms, "contrasts": a.contrast, "hash": a.hash, "cpus": cpus, "floor_ms": a.floor_ms,
        "suite": a.suite.name, "suite_sha256": sha256(a.suite), "positions": len(fens), "rounds": a.rounds,
    }, indent=1), encoding="utf-8")
    order = list(arms)
    try:
        with (a.out / "trials.jsonl").open("w", encoding="utf-8") as log:
            for i in range(a.rounds * len(fens)):
                position, turn = i % len(fens), (i + i // len(fens)) % len(order)
                for name in order[turn:] + order[:turn]:
                    row = trial(arms[name], fens[position], a.hash, cpus)
                    log.write(json.dumps({"position": position, "round": i // len(fens), "arm": name,
                                          "wanted": arms[name]["depth"], **row}) + "\n")
                log.flush()
                if (i + 1) % 25 == 0:
                    print(f"  {i + 1}/{a.rounds * len(fens)} positions", flush=True)
    except EngineError as error:
        print(f"the read stopped: {error}", file=sys.stderr)
        return 1
    return report(a.out)


if __name__ == "__main__":
    sys.exit(main())
