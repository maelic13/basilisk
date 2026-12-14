#!/usr/bin/env python3
"""C.4.5's instruments beside the profiler: Stockfish 16's builds, the counts and the rates (BAS-P69).

    python tools/run_c45_node.py build-sf16 --stockfish D:/code/stockfish
    python tools/run_c45_node.py counts --engine <counting build> --family basilisk --out <json>
    python tools/run_c45_node.py rates --arm pass=<exe>:basilisk --arm sf16=<exe>:sf16 ... --out <dir>

build-sf16  `sf_16` from a local clone, never modified, compiled by calling
            clang++ directly as tools/donor/build_donor.py does. Two builds:
              debug  the tagged source, PGO trained on the classical bench,
                     line tables with inline records; the profile's subject
              count  the tagged source plus the counter patch, no PGO
            Both must reproduce the classical bench signature. The patch
            changes Stockfish's source, so it is never tracked: it lives under
            tools/results/foreign-patches/c45/ and must match its SHA-256 in
            tools/foreign_patches.sha256.
counts      One engine over the game cohort on the session's command stream;
            reads the `c45 NAME value` lines a counting build prints at exit.
            Deterministic, so it needs no idle host.
rates       Seconds from `go` to `bestmove` of every arm on the same stream,
            one engine at a time on the last physical core, the arms' order
            rotating by cycle. Needs an idle host. With `--cohort shared` it
            compares Basilisk, Rarog and Manta on the 200 positions all three
            time themselves on, at that set's own node limit; each position
            keeps its depth, last reported nodes and best move. Arms of one
            family must search one tree unless `--own-trees` says they are
            different versions.

The command stream is the profile's (tools/profile.ps1 -SearchOnly): the
family's options once, then for every cohort position `ucinewgame`,
`isready`, `position fen`, `go nodes` to the workload's limit. A table cleared
before every position is the cohort profiles' own protocol (B.8.8); the clear itself is
outside the timed and sampled span.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import pathlib
import shutil
import statistics
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "donor"))

import build_donor  # noqa: E402
import cohort_read  # noqa: E402

PATCH = REPO / "tools" / "results" / "foreign-patches" / "c45" / "sf16-counters.patch"
PATCH_PIN = "c45/sf16-counters.patch"
SF16_CLASSICAL_BENCH = 3_684_832
# One search thread and a 64 MiB table in both families, as the games run them.
OPTIONS = {
    "basilisk": [("Hash", "64")],
    "sf16": [("Use NNUE", "false"), ("Hash", "64")],
    "rarog": [("Threads", "1"), ("Hash", "64")],
    "manta": [("Threads", "1"), ("Hash", "64")],
}
SCHEMA_COUNTS = "basilisk-c45-counts-v1"
SCHEMA_RATES = "basilisk-c45-rates-v1"


class Refused(Exception):
    pass


def exe_name(stem: str) -> str:
    """An executable's file name: `.exe` on Windows only."""
    return stem + (".exe" if sys.platform == "win32" else "")


# --------------------------------------------------------------------------
# build-sf16

def pinned_patch() -> pathlib.Path:
    if not PATCH.exists():
        raise Refused(f"no patch {PATCH}: it is kept out of git; copy it there first.")
    pins = {}
    for line in build_donor.PATCH_HASHES.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            digest, rel = line.split(None, 1)
            pins[rel.strip()] = digest
    raw = PATCH.read_bytes()
    if pins.get(PATCH_PIN) != hashlib.sha256(raw).hexdigest().upper():
        raise Refused(f"{PATCH} does not match its SHA-256 in {build_donor.PATCH_HASHES.name}.")
    if b"\r\n" in raw:
        raise Refused(f"{PATCH.name} has CRLF line endings; it is applied byte-exact.")
    return PATCH


def compile_and_link(src: pathlib.Path, objects: pathlib.Path, flags: list[str], exe: pathlib.Path,
                     jobs: int) -> int:
    host = build_donor.HOSTS["sf16"]
    sources = sorted({path for glob in host["globs"] for path in src.glob(glob)})
    if objects.exists():
        shutil.rmtree(objects)
    objects.mkdir()
    pairs = [(s, objects / ("_".join(s.relative_to(src).parts) + ".o")) for s in sources]
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        failures = [f for f in pool.map(lambda p: build_donor.compile_one(p[0], p[1], flags, src), pairs) if f]
    if failures:
        raise Refused("compile failed:\n" + "\n".join(failures))
    linked = build_donor.run(["clang++", *flags, *[str(o) for _, o in pairs], "-o", str(exe)])
    if linked.returncode != 0:
        raise Refused(f"link failed: {linked.stderr.strip()[-2000:]}")
    return len(sources)


def build_sf16(kind: str, stockfish: pathlib.Path, out: pathlib.Path, jobs: int) -> dict:
    host = build_donor.HOSTS["sf16"]
    commit = build_donor.COMMITS["sf_16"]
    resolved = build_donor.run(["git", "-C", str(stockfish), "rev-parse", "sf_16^{commit}"]).stdout.strip()
    if resolved != commit:
        raise Refused(f"{stockfish} resolves sf_16 to {resolved or 'nothing'}, not {commit}.")
    patch = pinned_patch() if kind == "count" else None
    # Outside the repository on purpose: `git apply` inside a work tree skips
    # paths outside the current directory without saying so.
    work = pathlib.Path(tempfile.mkdtemp(prefix=f"basilisk-c45-sf16-{kind}-"))
    try:
        build_donor.extract_tree(stockfish, commit, work)
        src = work / "src"
        if patch:
            applied = build_donor.run(["git", "apply", "-p1", "--whitespace=nowarn", str(patch)], cwd=work)
            if applied.returncode != 0:
                raise Refused(f"{patch.name} did not apply: {applied.stderr.strip()}")
        flags = list(host["flags"])
        exe = work / exe_name(f"sf16-c45-{kind}")
        if kind == "debug":
            flags.insert(0, "-gline-tables-only")
            raw, merged = work / "train.profraw", work / "train.profdata"
            trainer = work / exe_name("train")
            compile_and_link(src, work / "obj-train", ["-fprofile-instr-generate", *flags], trainer, jobs)
            trained = subprocess.run([str(trainer)], input=host["bench"] + "\nquit\n", capture_output=True,
                                     text=True, env={**os.environ, "LLVM_PROFILE_FILE": str(raw)})
            if trained.returncode != 0 or not raw.exists():
                raise Refused(f"the training run failed (exit {trained.returncode}).")
            merge = build_donor.run(["llvm-profdata", "merge", "-o", str(merged), str(raw)])
            if merge.returncode != 0:
                raise Refused(f"llvm-profdata failed: {merge.stderr.strip()}")
            flags.insert(0, f"-fprofile-instr-use={merged}")
        sources = compile_and_link(src, work / "obj", flags, exe, jobs)
        first, second = (build_donor.bench_nodes(exe, host["bench"]) for _ in range(2))
        if first != second or first != SF16_CLASSICAL_BENCH:
            raise Refused(f"sf16-c45-{kind}: `{host['bench']}` gave {first} then {second}, "
                          f"not {SF16_CLASSICAL_BENCH}.")
        out.mkdir(parents=True, exist_ok=True)
        target = out / exe.name
        shutil.copy2(exe, target)
        compiler = build_donor.run(["clang++", "--version"]).stdout.splitlines()[0]
        shown = ["<profdata>" if f.startswith("-fprofile-instr-use=") else f for f in flags]
        record = {"name": f"sf16-c45-{kind}", "artifact": str(target), "binary_sha256": build_donor.sha256(target),
                  "stockfish": f"sf_16 ({commit})", "patch": patch.name if patch else "none",
                  "patch_sha256": build_donor.sha256(patch) if patch else "none",
                  "pgo": "classical bench" if kind == "debug" else "none",
                  "compiler": compiler, "flags": " ".join(shown), "sources": sources,
                  "bench_command": host["bench"], "bench_nodes": first, "built_utc": cohort_read.utc()}
        lines = [f"{key + ':':<16}{value}" for key, value in record.items()]
        target.with_suffix(".manifest.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return record
    finally:
        shutil.rmtree(work, ignore_errors=True)


def command_build(args: argparse.Namespace) -> int:
    for kind in args.only:
        record = build_sf16(kind, args.stockfish, args.out, args.jobs)
        print(f"{record['name']}: bench {record['bench_nodes']}, {record['binary_sha256']}")
    return 0


# --------------------------------------------------------------------------
# the command stream

def run_stream(exe: pathlib.Path, family: str, cpu: int, fens: list[str], nodes: int) -> dict:
    """One engine over the positions. Returns per-position search seconds,
    the tree's identity and whatever the engine printed after `quit`."""
    engine = cohort_read.Engine(exe, cpu)
    try:
        engine.send("uci")
        engine.read_until("uciok")
        for name, value in OPTIONS[family]:
            engine.send(f"setoption name {name} value {value}")
        engine.send("isready")
        engine.read_until("readyok")
        seconds, searches, identity, reported = [], [], hashlib.sha256(), 0
        for fen in fens:
            engine.send("ucinewgame")
            engine.send("isready")
            engine.read_until("readyok")
            lines, elapsed = engine.search(fen, f"go nodes {nodes}")
            info = cohort_read.last_info(lines)
            best = lines[-1].split()[1]
            identity.update(f"{info['depth']} {info['nodes']} {best}\n".encode())
            reported += info["nodes"]
            searches.append([info["depth"], info["nodes"], best])
            seconds.append(elapsed)
        engine.send("quit")
        tail = engine.process.stdout.read()
        code = engine.process.wait(timeout=60)
    except BaseException:
        engine.process.kill()
        raise
    if code != 0:
        raise Refused(f"{exe.name} exited {code}.")
    return {"seconds": seconds, "searches": searches, "tree": identity.hexdigest()[:16],
            "reported_nodes": reported, "tail": tail}


def measuring_cpu() -> int:
    return cohort_read.physical_cpus()[-1]


def command_counts(args: argparse.Namespace) -> int:
    chosen = cohort_read.workload(args.cohort)
    fens, nodes = chosen.fens[: args.positions or None], args.nodes or chosen.nodes
    run = run_stream(args.engine, args.family, measuring_cpu(), fens, nodes)
    counters = {}
    for line in run["tail"].splitlines():
        words = line.split()
        if len(words) == 3 and words[0] == "c45":
            counters[words[1]] = int(words[2])
    if "MADE" not in counters:
        raise Refused(f"{args.engine.name} printed no `c45 MADE` line: not a counting build.")
    # The wire check: the nodes the engine reports are its made moves, and a
    # search stopped by its limit has made at least the reported ones.
    if counters["MADE"] < run["reported_nodes"]:
        raise Refused(f"MADE {counters['MADE']} is below the reported {run['reported_nodes']} nodes.")
    record = {"schema": SCHEMA_COUNTS, "family": args.family, "exe": str(args.engine),
              "sha256": cohort_read.sha256(args.engine), "cohort": chosen.path.name, "positions": len(fens),
              "nodes_limit": nodes, "options": OPTIONS[args.family], "tree": run["tree"],
              "reported_nodes": run["reported_nodes"], "counters": counters, "created_utc": cohort_read.utc()}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(f"{args.engine.name}: {len(fens)} positions, tree {run['tree']}, "
          f"{counters['MADE']} made moves, {len(counters)} counters -> {args.out}")
    return 0


def parse_arm(text: str) -> dict:
    name, _, rest = text.partition("=")
    path, _, family = rest.rpartition(":")
    if not name or not path or family not in OPTIONS:
        raise argparse.ArgumentTypeError(f"--arm {text!r}: write name=path:family, family one of {sorted(OPTIONS)}")
    exe = pathlib.Path(path)
    if not exe.exists():
        raise argparse.ArgumentTypeError(f"--arm {name}: no file {exe}")
    return {"name": name, "exe": exe, "family": family}


def command_rates(args: argparse.Namespace) -> int:
    chosen = cohort_read.workload(args.cohort)
    fens, nodes = chosen.fens[: args.positions or None], args.nodes or chosen.nodes
    cpu = measuring_cpu()
    args.out.mkdir(parents=True, exist_ok=True)
    log = args.out / "runs.jsonl"
    if log.exists():
        raise Refused(f"{log} exists; a read is never appended to.")
    arms = [{**arm, "sha256": cohort_read.sha256(arm["exe"])} for arm in args.arm]
    header = {"schema": SCHEMA_RATES, "cohort": chosen.path.name, "cohort_sha256": cohort_read.sha256(chosen.path),
              "positions": len(fens), "nodes_limit": nodes, "own_trees": args.own_trees,
              "cpu": cpu, "cycles": args.cycles, "created_utc": cohort_read.utc(),
              "arms": [{"name": a["name"], "exe": str(a["exe"]), "family": a["family"], "sha256": a["sha256"],
                        "options": OPTIONS[a["family"]]} for a in arms]}
    (args.out / "config.json").write_text(json.dumps(header, indent=1) + "\n", encoding="utf-8")
    trees: dict[str, str] = {}
    with open(log, "w", encoding="utf-8") as handle:
        for cycle in range(args.cycles):
            order = arms[cycle % len(arms):] + arms[: cycle % len(arms)]
            for arm in order:
                foreign = cohort_read.foreign_busy_processes(set())
                busy = cohort_read.host_busy_percent()
                if (foreign or busy > args.busy_ceiling) and not args.allow_busy:
                    raise Refused(f"the host is not idle before cycle {cycle + 1} {arm['name']}: "
                                  f"{busy:.1f}% busy, processes {foreign or 'none'}.")
                run = run_stream(arm["exe"], arm["family"], cpu, fens, nodes)
                # Arms of one family search one tree; a different one is a
                # different engine, and its rate would be applied to the wrong shares.
                # Versions compared with each other each keep to their own.
                owner = arm["name"] if args.own_trees else arm["family"]
                expected = trees.setdefault(owner, run["tree"])
                if run["tree"] != expected:
                    raise Refused(f"{arm['name']} searched tree {run['tree']}, not {owner}'s {expected}.")
                total = sum(run["seconds"])
                record = {"cycle": cycle + 1, "arm": arm["name"], "family": arm["family"], "tree": run["tree"],
                          "reported_nodes": run["reported_nodes"], "search_seconds": round(total, 6),
                          "host_busy_before": round(busy, 2), "foreign_before": foreign,
                          "position_ms": [round(1000 * s, 3) for s in run["seconds"]],
                          "searches": run["searches"]}
                handle.write(json.dumps(record) + "\n")
                handle.flush()
                print(f"cycle {cycle + 1} {arm['name']:<12} {total:8.3f} s  tree {run['tree']}  "
                      f"{1e9 * total / (nodes * len(fens)):.1f} ns a node of the limit, "
                      f"mean depth {statistics.fmean(s[0] for s in run['searches']):.2f}, last lines report "
                      f"{100.0 * run['reported_nodes'] / (nodes * len(fens)):.1f}% of it", flush=True)
    return 0


def load_rates(directory: pathlib.Path) -> dict:
    """Each arm's search seconds: the median over its cycles, with the cycles."""
    config = json.loads((directory / "config.json").read_text(encoding="utf-8"))
    runs = [json.loads(line) for line in (directory / "runs.jsonl").read_text(encoding="utf-8").splitlines() if line]
    out = {}
    for arm in config["arms"]:
        mine = [r for r in runs if r["arm"] == arm["name"]]
        if len(mine) != config["cycles"]:
            raise Refused(f"{arm['name']} has {len(mine)} of {config['cycles']} cycles in {directory}.")
        seconds = [r["search_seconds"] for r in mine]
        out[arm["name"]] = {"family": arm["family"], "sha256": arm["sha256"], "tree": mine[0]["tree"],
                            "cycles": seconds, "seconds": statistics.median(seconds),
                            "spread_percent": 100.0 * (max(seconds) - min(seconds)) / statistics.median(seconds)}
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build-sf16")
    build.add_argument("--stockfish", required=True, type=pathlib.Path,
                       help="a Stockfish clone holding the tag sf_16; never modified")
    build.add_argument("--only", nargs="+", choices=["debug", "count"], default=["debug", "count"])
    build.add_argument("--out", type=pathlib.Path, default=REPO / "tools" / "test_engines")
    build.add_argument("--jobs", type=int, default=16)
    build.set_defaults(run=command_build)
    for name, run in (("counts", command_counts), ("rates", command_rates)):
        sub = commands.add_parser(name)
        sub.add_argument("--cohort", default="game", help="game, shared, or an EPD file")
        sub.add_argument("--positions", type=int, default=0, help="the first N positions only (a smoke run)")
        sub.add_argument("--nodes", type=int, help="the node limit; default, the workload's own")
        sub.add_argument("--out", required=True, type=pathlib.Path)
        sub.set_defaults(run=run)
    counts = commands.choices["counts"]
    counts.add_argument("--engine", required=True, type=pathlib.Path)
    counts.add_argument("--family", required=True, choices=sorted(OPTIONS))
    rates = commands.choices["rates"]
    rates.add_argument("--arm", action="append", required=True, type=parse_arm, metavar="NAME=PATH:FAMILY")
    rates.add_argument("--cycles", type=int, default=3)
    rates.add_argument("--own-trees", action="store_true",
                       help="arms of one family are different versions, each held to its own tree")
    rates.add_argument("--busy-ceiling", type=float, default=cohort_read.BUSY_CEILING)
    rates.add_argument("--allow-busy", action="store_true", help="a smoke run on a loaded host; never a read")
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (Refused, build_donor.BuildError) as error:
        print(f"REFUSED: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
