#!/usr/bin/env python3
"""Charge a profile's samples to the blocks of a node under one written rule (C.4.5, BAS-P69).

    python tools/diag/node_split.py sweep --exe <exe> --family basilisk|sf16 [--list <txt>]
    python tools/diag/node_split.py attribute --family F --samples <samples.json>... --json <out>
    python tools/diag/node_split.py split --basilisk <attribution> --sf16 <attribution> \
        --basilisk-counts <json> --sf16-counts <json> --rates <dir> \
        --basilisk-arm <name> --sf16-arm <name> --json <out> \
        [--basilisk-profiled-arm <name> --sf16-profiled-arm <name>]

Two engines are compared, so the rule cannot be "the source file of the
innermost frame", as profile_regions.py reads one engine: the two compilers
inline differently, and a helper inlined in one engine and called in the other
would move time between blocks. The rule (node_split_rule.json) charges a
sample to the innermost frame of its inline chain that is not *transparent*.
Transparent frames are library code and the small accessors and primitives a
header defines (a piece on a square, a magic lookup, a bit scan): their time
belongs to the code that asked. A frame's target is decided by its function
name where a function rule names it in its own source file, otherwise by its
source file: the line table says where code came from even where an inline
record is missing, so a function rule never reaches into another file. A chain
that is transparent throughout is charged to the fallback of its outermost
engine file; a chain with no engine frame at all is `outside.library`.

A target is `block.unit`. The blocks are search, evaluation, table, board and
outside (the protocol, clears, threads, tablebases, the unresolved). A unit is
work whose occurrences both engines count, so its time splits into how often
and how long.

`sweep` reads no profile: it symbolizes every sixteenth byte of an executable's
code and charges it, so the rule is proven to cover a binary - every source
file known, every function rule matching code - before a sample is taken.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import posixpath
import re
import shutil
import statistics
import struct
import subprocess
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
RULE = HERE / "node_split_rule.json"
BLOCKS = ("search", "evaluation", "table", "board", "outside")
NON_EVALUATION = ("search", "table", "board", "outside")
LIBRARY = "outside.library"
UNRESOLVED = "outside.unresolved"
OTHER_MODULE = "outside.other_module"
# The registered lines (analysis/c45_node_split_2026-12-02.md, sections 5 to 7).
W2_RULES = ("P_CONTHIST", "P_FUT", "P_QSEE", "P_QCHECK_SEE")  # delivered quiets pruned before the make
W2_EXCHANGE = ("P_QSEE", "P_QCHECK_SEE")                      # of them, the rules that ran an exchange test
STOP_RULE_SHARE = 0.03      # mechanisms and waste ceilings under this share of the node: no C.8 leaf
EXACT_ITEM_SHARE = 0.005    # a function is listed from this share of an engine's samples
SPREAD_LIMIT = 2.0          # percent between an arm's cycles
PROFILED_LIMIT = {"basilisk": 2.0, "sf16": 6.0}  # percent, a profiled build from its rated binary
AGREEMENT_SHARE, AGREEMENT_POINTS = 0.02, 0.5    # targets this large agree this closely between runs
OUTSIDE_LIMIT = 0.02        # samples with no engine frame
Frame = tuple[str, str, int]  # function, source path, line


class Refused(Exception):
    pass


# --------------------------------------------------------------------------
# the rule

def source_key(path: str) -> str | None:
    """An engine source file's path under its `src/`, or None for anything else."""
    norm = posixpath.normpath(path.replace("\\", "/").lower())
    if "/include/" in norm or "/src/" not in norm:
        return None
    return norm.rsplit("/src/", 1)[1]


class Rule:
    def __init__(self, data: dict, family: str):
        if data.get("schema") != "basilisk-node-split-rule-v1":
            raise Refused("not a basilisk-node-split-rule-v1 rule")
        engine = data["engines"][family]
        self.family = family
        self.files: dict[str, str] = {}
        for target, names in engine["files"].items():
            check_target(target)
            for name in names:
                if name in self.files:
                    raise Refused(f"{family}: {name} is listed twice")
                self.files[name] = target
        self.functions = []
        for pattern, target, home in engine["functions"]:
            check_target(target)
            if home != "*" and home not in self.files:
                raise Refused(f"{family}: function rule {pattern!r} names the unknown file {home}")
            self.functions.append((re.compile(pattern), target, pattern, home))

    def frame_target(self, frame: Frame) -> str | None:
        """`block.unit`, `~block.unit` for a transparent frame with that fallback,
        or None for a library frame."""
        key = source_key(frame[1])
        if key is None:
            return None
        for pattern, target, _, home in self.functions:
            if home in ("*", key) and pattern.search(frame[0]):
                return target
        if key not in self.files:
            raise Refused(f"{self.family}: source file {key} is not in the rule (function {frame[0]})")
        return self.files[key]

    def charge(self, chain: list[Frame]) -> tuple[str, int]:
        """The target of a chain (innermost frame first) and the index of the
        frame that carries it."""
        fallback = None
        for index, frame in enumerate(chain):
            target = self.frame_target(frame)
            if target is None:
                continue
            if not target.startswith("~"):
                return target, index
            fallback = (target[1:], index)
        if fallback:
            return fallback
        named = any(f[0] and f[0] != "??" for f in chain)
        return (LIBRARY if named else UNRESOLVED), 0


def code_frame(chain: list[Frame]) -> tuple[str, str, int]:
    """Where a sample's code is: the source key, function and line of its
    innermost engine frame, or its symbol when no frame is the engine's."""
    for function, path, line in chain:
        key = source_key(path)
        if key is not None:
            return key, function, line
    return "-", (chain[0][0] if chain else "??"), 0


def check_rule(data: dict) -> None:
    """The units and mechanisms name targets, files and kinds that exist."""
    for target, counts in data["units"].items():
        check_target(target)
        if not set(counts) <= {"basilisk", "sf16"}:
            raise Refused(f"unit {target}: unknown engine in {sorted(counts)}")
    for mechanism in data["mechanisms"]:
        files = {name for names in data["engines"][mechanism["family"]]["files"].values() for name in names}
        for part in mechanism["parts"]:
            if part["kind"] == "lines":
                if part["file"] not in files:
                    raise Refused(f"{mechanism['id']}: {part['file']} is not a {mechanism['family']} source file")
            elif part["kind"] == "target":
                check_target(part["target"])
            elif part["kind"] == "count_x_unit":
                if mechanism["family"] not in data["units"].get(part["unit"], {}):
                    raise Refused(f"{mechanism['id']}: unit {part['unit']} has no {mechanism['family']} count")
            else:
                raise Refused(f"{mechanism['id']}: unknown part kind {part['kind']!r}")


def check_target(target: str) -> None:
    block = target.lstrip("~").split(".")[0]
    if block not in BLOCKS or "." not in target:
        raise Refused(f"target {target!r} is not block.unit with a block of {BLOCKS}")


def load_rule(family: str, path: pathlib.Path = RULE) -> Rule:
    data = json.loads(path.read_text(encoding="utf-8"))
    check_rule(data)
    return Rule(data, family)


# --------------------------------------------------------------------------
# symbols

def find_symbolizer(explicit: str | None = None) -> str:
    for candidate in (explicit, shutil.which("llvm-symbolizer"), "C:/msys64/clang64/bin/llvm-symbolizer.exe"):
        if candidate and pathlib.Path(candidate).exists():
            return str(candidate)
    raise Refused("llvm-symbolizer not found; pass --symbolizer")


def parse_symbolizer(text: str) -> dict[int, list[Frame]]:
    """Blocks of `--print-address` output: the address, then function and
    `file:line:column` pairs, innermost frame first."""
    chains: dict[int, list[Frame]] = {}
    for block in text.replace("\r\n", "\n").strip().split("\n\n"):
        lines = [line for line in block.split("\n") if line.strip()]
        if not lines or not lines[0].startswith("0x"):
            continue
        frames = []
        for i in range(1, len(lines) - 1, 2):
            parts = lines[i + 1].strip().rsplit(":", 2)
            if len(parts) == 3 and parts[1].isdigit():
                frames.append((lines[i].strip(), parts[0], int(parts[1])))
            else:
                frames.append((lines[i].strip(), lines[i + 1].strip(), 0))
        chains[int(lines[0], 16)] = frames
    return chains


def symbolize(exe: pathlib.Path, addresses: list[int], symbolizer: str) -> dict[int, list[Frame]]:
    args = [symbolizer, f"--obj={exe}", "--print-address", "--demangle", "--functions=linkage", "--inlines"]
    payload = "\n".join(hex(a) for a in addresses) + "\n"
    result = subprocess.run(args, input=payload, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise Refused(f"llvm-symbolizer failed ({result.returncode}): {result.stderr.strip()}")
    chains = parse_symbolizer(result.stdout)
    missing = [a for a in addresses if a not in chains]
    if missing:
        raise Refused(f"the symbolizer returned nothing for {len(missing)} addresses, first {missing[0]:#x}")
    return chains


def code_sections(exe: pathlib.Path) -> tuple[int, list[tuple[int, int]]]:
    """The preferred image base and the (rva, size) of every executable section."""
    raw = exe.read_bytes()
    pe = struct.unpack_from("<I", raw, 0x3C)[0]
    if raw[pe:pe + 4] != b"PE\0\0" or struct.unpack_from("<H", raw, pe + 24)[0] != 0x20B:
        raise Refused(f"{exe} is not a PE32+ image")
    sections, optional = struct.unpack_from("<H", raw, pe + 6)[0], struct.unpack_from("<H", raw, pe + 20)[0]
    base = struct.unpack_from("<Q", raw, pe + 24 + 24)[0]
    out = []
    for index in range(sections):
        at = pe + 24 + optional + 40 * index
        size, rva = struct.unpack_from("<II", raw, at + 8)
        if struct.unpack_from("<I", raw, at + 36)[0] & 0x20000000:
            out.append((rva, size))
    return base, out


# --------------------------------------------------------------------------
# sweep

def sweep(exe: pathlib.Path, rule: Rule, symbolizer: str, stride: int) -> dict:
    base, sections = code_sections(exe)
    addresses = [base + rva + offset for rva, size in sections for offset in range(0, size, stride)]
    chains = symbolize(exe, addresses, symbolizer)
    by_target: Counter = Counter()
    frames: Counter = Counter()
    matched: Counter = Counter()
    lines: Counter = Counter()
    for address in addresses:
        chain = chains[address]
        target, index = rule.charge(chain)
        by_target[target] += 1
        frame = chain[index] if chain else ("??", "??", 0)
        frames[(target, source_key(frame[1]) or "-", frame[0])] += 1
        lines[code_frame(chain)[::2]] += 1
        for function, path, _ in chain:
            key = source_key(path)
            if key is None:
                continue
            for pattern, _, text, home in rule.functions:
                if home in ("*", key) and pattern.search(function):
                    matched[text] += 1
                    break
    unmatched = [text for _, _, text, _ in rule.functions if not matched[text]]
    return {"exe": str(exe), "family": rule.family, "addresses": len(addresses), "stride": stride,
            "by_target": dict(sorted(by_target.items())), "unmatched_function_rules": unmatched,
            "lines": lines,
            "frames": [[t, k, f, n] for (t, k, f), n in sorted(frames.items(), key=lambda e: (e[0][0], -e[1]))]}


def command_sweep(args: argparse.Namespace) -> int:
    report = sweep(args.exe, load_rule(args.family, args.rule), find_symbolizer(args.symbolizer), args.stride)
    total = report["addresses"]
    print(f"{args.exe.name}: {total} addresses, every {args.stride} bytes of code")
    for target, count in report["by_target"].items():
        print(f"  {target:<28}{100.0 * count / total:6.2f}%")
    if args.list:
        lines = [f"{t:<28}{n:>7}  {k:<28}{f}" for t, k, f, n in report["frames"]]
        args.list.write_text("\n".join(lines) + "\n", encoding="utf-8")
    failed = False
    if report["unmatched_function_rules"]:
        print("function rules that match no code:\n  " + "\n  ".join(report["unmatched_function_rules"]))
        failed = True
    # A mechanism's lines must be code: a range no address falls in prices
    # nothing, as after an edit that moved the source.
    data = json.loads(args.rule.read_text(encoding="utf-8"))
    for mechanism in data["mechanisms"]:
        for part in mechanism["parts"]:
            if mechanism["family"] != args.family or part["kind"] != "lines":
                continue
            for low, high in part["lines"]:
                if not any(report["lines"][(part["file"], line)] for line in range(low, high + 1)):
                    print(f"{mechanism['id']}: no code at {part['file']}:{low}-{high}")
                    failed = True
    return 1 if failed else 0


# --------------------------------------------------------------------------
# attribute

def attribute(samples: list[dict], rule: Rule, symbolizer: str) -> dict:
    first = samples[0]
    for other in samples[1:]:
        if other["sha256"] != first["sha256"] or other["cohort"] != first["cohort"]:
            raise Refused("the sample files are of different binaries or cohorts")
    if not all(s.get("search_only") for s in samples):
        raise Refused("a sample file was not taken with -SearchOnly: its clears would be charged to the node")
    exe = pathlib.Path(first["exe"])
    base = int(first["image_base"], 16)
    counts: Counter = Counter()
    for sample in samples:
        for rva, count in sample["in_module"].items():
            counts[base + int(rva, 16)] += count
    chains = symbolize(exe, sorted(counts), symbolizer)
    charged = {address: (rule.charge(chains[address])[0], *code_frame(chains[address])) for address in counts}
    detail: Counter = Counter()
    for address, count in counts.items():
        detail[charged[address]] += count
    outside = sum(s["outside_module"] for s in samples)
    if outside:
        detail[(OTHER_MODULE, "-", "-", 0)] += outside
    total = sum(detail.values())
    by_target: Counter = Counter()
    for (target, _, _, _), count in detail.items():
        by_target[target] += count
    runs = []
    for sample in samples:
        mine: Counter = Counter()
        for rva, count in sample["in_module"].items():
            mine[charged[base + int(rva, 16)][0]] += count
        if sample["outside_module"]:
            mine[OTHER_MODULE] += sample["outside_module"]
        runs.append(dict(sorted(mine.items())))
    return {"schema": "basilisk-node-attribution-v1", "family": rule.family, "exe": str(exe),
            "sha256": first["sha256"], "cohort": first["cohort"], "runs": len(samples), "samples": total,
            "per_run": [sum(s["in_module"].values()) + s["outside_module"] for s in samples],
            "by_target": dict(sorted(by_target.items())), "by_target_per_run": runs,
            "detail": [[t, k, f, line, n] for (t, k, f, line), n in sorted(detail.items(), key=lambda e: -e[1])]}


def command_attribute(args: argparse.Namespace) -> int:
    samples = [json.loads(path.read_text(encoding="utf-8-sig")) for path in args.samples]
    report = attribute(samples, load_rule(args.family, args.rule), find_symbolizer(args.symbolizer))
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"{report['samples']} samples of {pathlib.Path(report['exe']).name} in {report['runs']} runs -> {args.json}")
    return 0


# --------------------------------------------------------------------------
# split

def count_value(expression: str, counters: dict) -> float:
    """A registered count: counter names joined by `+` and `-`."""
    total, sign = 0.0, 1.0
    for token in re.findall(r"[+-]|[A-Z0-9_]+", expression):
        if token in "+-":
            sign = 1.0 if token == "+" else -1.0
        else:
            if token not in counters:
                raise Refused(f"counter {token} is not in the counts file")
            total += sign * counters[token]
            sign = 1.0
    return total


def engine_table(attribution: dict, counts: dict, seconds: float, units: dict, family: str) -> dict:
    """Per unit: ns a node, occurrences a node and ns an occurrence."""
    nodes = counts["counters"]["MADE"]
    ns_node = 1e9 * seconds / nodes
    total = attribution["samples"]
    table = {}
    for target, samples in attribution["by_target"].items():
        entry = {"samples": samples, "share": samples / total, "ns_node": ns_node * samples / total}
        expression = units.get(target, {}).get(family)
        if expression:
            per_node = count_value(expression, counts["counters"]) / nodes
            entry["count"] = expression
            entry["per_node"] = per_node
            entry["ns_each"] = entry["ns_node"] / per_node if per_node else 0.0
        table[target] = entry
    return {"nodes": nodes, "ns_node": ns_node, "samples": total, "units": table}


def mechanism_ns(parts: list[dict], attribution: dict, table: dict, counts: dict) -> list[dict]:
    """Time of one mechanism in one engine, by its registered parts."""
    out = []
    per_sample = table["ns_node"] / table["samples"]
    for part in parts:
        kind = part["kind"]
        if kind == "count_x_unit":
            unit = table["units"].get(part["unit"], {})
            ns = count_value(part["count"], counts["counters"]) / table["nodes"] * unit.get("ns_each", 0.0)
        elif kind == "target":
            ns = attribution["by_target"].get(part["target"], 0) * per_sample
        else:
            hit = sum(count for _, key, _, line, count in attribution["detail"]
                      if key == part["file"] and any(low <= line <= high for low, high in part["lines"]))
            ns = hit * per_sample * part.get("weight", 1.0)
        out.append({**part, "ns_node": ns})
    return out


def waste(table: dict, counters: dict) -> dict:
    """Basilisk's two registered kinds of waste, ns a node (the packet's section 5).

    W1, quiets scored and never delivered: the undelivered share of the quiet
    score is the floor; the ceiling adds the same share of the quiets' part, by
    moves, of the sort and of generation. W2, delivered quiets pruned before the
    make: a picker call and a check test each, and an exchange test where the
    rule ran one.
    """
    def need(name: str) -> float:
        if name not in counters:
            raise Refused(f"counter {name} is not in the counts file")
        return counters[name]

    def unit(name: str, key: str) -> float:
        return table["units"].get(name, {}).get(key, 0.0)

    scored = need("QUIET_SCORED")
    undelivered = 1.0 - need("QUIET_DELIVERED") / scored
    generated = scored + need("CAP_SCORED") + need("QS_CAP_SCORED") + need("PC_CAP_SCORED")
    parts = {"score": unit("search.score_quiets", "ns_node"),
             "sort": unit("search.sort", "ns_node") * scored / need("SORT_MOVES"),
             "generate": unit("board.generate", "ns_node") * scored / generated}
    pruned = sum(need(name) for name in W2_RULES) / table["nodes"]
    tested = sum(need(name) for name in W2_EXCHANGE) / table["nodes"]
    return {"undelivered_share": undelivered, "w1_parts_ns": parts,
            "w1_floor_ns": undelivered * parts["score"], "w1_ceiling_ns": undelivered * sum(parts.values()),
            "w2_pruned_per_node": pruned, "w2_exchange_per_node": tested,
            "w2_ns": pruned * (unit("search.picker", "ns_each") + unit("board.gives_check", "ns_each"))
                     + tested * unit("board.see", "ns_each")}


def evaluation_check(tables: dict) -> float | None:
    """(Time of one evaluation, Basilisk less Stockfish) times Basilisk's evaluations a node."""
    each = {}
    for family, table in tables.items():
        calls = table["units"].get("evaluation.evaluate", {}).get("per_node")
        if not calls:
            return None
        block = sum(e["ns_node"] for target, e in table["units"].items() if target.startswith("evaluation."))
        each[family] = (block / calls, calls)
    return (each["basilisk"][0] - each["sf16"][0]) * each["basilisk"][1]


def top_functions(attribution: dict, floor: float = EXACT_ITEM_SHARE) -> list[list]:
    """Every function holding `floor` of an engine's samples or more: [share, file, function, targets]."""
    held: Counter = Counter()
    targets: dict = {}
    for target, key, function, _, count in attribution["detail"]:
        held[(key, function)] += count
        targets.setdefault((key, function), Counter())[target] += count
    total = attribution["samples"]
    return [[count / total, key, function, [t for t, _ in targets[(key, function)].most_common()]]
            for (key, function), count in held.most_common() if count / total >= floor]


def validity(rates: dict, attributions: dict, arms: dict, profiled: dict) -> dict:
    """The session's registered checks (the packet's section 6). Nothing refuses: every breach is named."""
    out: dict = {"spread_percent": {}, "profiled_percent": {}, "agreement_points": {}, "outside_share": {},
                 "cautions": []}
    for name, arm in rates.items():
        out["spread_percent"][name] = arm["spread_percent"]
        if arm["spread_percent"] > SPREAD_LIMIT:
            out["cautions"].append(f"{name}: its cycles spread {arm['spread_percent']:.2f}% (limit {SPREAD_LIMIT})")
    for family in ("basilisk", "sf16"):
        if profiled.get(family):
            percent = 100.0 * (rates[profiled[family]]["seconds"] / rates[arms[family]]["seconds"] - 1.0)
            out["profiled_percent"][family] = percent
            if abs(percent) > PROFILED_LIMIT[family]:
                out["cautions"].append(f"{family}: the profiled build is {percent:+.2f}% from the rated binary "
                                       f"(limit {PROFILED_LIMIT[family]})")
        attribution = attributions[family]
        total = attribution["samples"]
        runs = attribution.get("by_target_per_run", [])
        ranges = {}
        for target, samples in attribution["by_target"].items():
            if samples / total < AGREEMENT_SHARE or len(runs) < 2:
                continue
            shares = [100.0 * run.get(target, 0) / sum(run.values()) for run in runs]
            ranges[target] = max(shares) - min(shares)
            if ranges[target] > AGREEMENT_POINTS:
                out["cautions"].append(f"{family}: {target} differs {ranges[target]:.2f} points between runs "
                                       f"(limit {AGREEMENT_POINTS})")
        out["agreement_points"][family] = ranges
        outside = sum(attribution["by_target"].get(t, 0) for t in (LIBRARY, UNRESOLVED, OTHER_MODULE)) / total
        out["outside_share"][family] = outside
        if outside > OUTSIDE_LIMIT:
            out["cautions"].append(f"{family}: {100 * outside:.2f}% of samples have no engine frame "
                                   f"(limit {100 * OUTSIDE_LIMIT:.0f}%): the split is limited")
    return out


def split(rule_data: dict, attributions: dict, counts: dict, seconds: dict) -> dict:
    units = rule_data["units"]
    tables = {family: engine_table(attributions[family], counts[family], seconds[family], units, family)
              for family in ("basilisk", "sf16")}
    ours, theirs = tables["basilisk"], tables["sf16"]
    blocks = {}
    for block in BLOCKS:
        mine = sum(e["ns_node"] for t, e in ours["units"].items() if t.startswith(block + "."))
        other = sum(e["ns_node"] for t, e in theirs["units"].items() if t.startswith(block + "."))
        blocks[block] = {"basilisk": mine, "sf16": other, "delta": mine - other}
    gap = ours["ns_node"] - theirs["ns_node"]
    rest = sum(blocks[b]["delta"] for b in NON_EVALUATION)
    # The tree's shape: every count that differs, priced at Stockfish's time for it.
    shape = {}
    for target in sorted(set(ours["units"]) | set(theirs["units"])):
        if target.startswith("evaluation.") or target not in units:
            continue
        mine, other = ours["units"].get(target, {}), theirs["units"].get(target, {})
        if "per_node" in mine and "per_node" in other:
            shape[target] = (mine["per_node"] - other["per_node"]) * other["ns_each"]
    mechanisms = []
    for mechanism in rule_data["mechanisms"]:
        parts = mechanism_ns(mechanism["parts"], attributions[mechanism["family"]], tables[mechanism["family"]],
                             counts[mechanism["family"]])
        mechanisms.append({"id": mechanism["id"], "name": mechanism["name"], "family": mechanism["family"],
                           "ns_node": sum(p["ns_node"] for p in parts), "parts": parts})
    lacks = sum(m["ns_node"] for m in mechanisms if m["family"] == "basilisk")
    extra = sum(m["ns_node"] for m in mechanisms if m["family"] == "sf16")
    shape_total = sum(shape.values())
    wasted = waste(ours, counts["basilisk"]["counters"])
    stop = lacks + wasted["w1_ceiling_ns"] + wasted["w2_ns"]
    return {"schema": "basilisk-node-split-v1", "engines": tables, "blocks": blocks, "gap_ns": gap,
            "non_evaluation_gap_ns": rest, "search_share_of_rest": blocks["search"]["delta"] / rest if rest else 0.0,
            "h2_falsified": blocks["search"]["delta"] < 0.5 * rest,
            "shape_ns": shape_total, "shape": shape,
            "mechanisms_ns": lacks, "sf16_only_mechanisms_ns": extra, "mechanisms": mechanisms,
            "remainder_ns": rest - shape_total - lacks,
            "waste": wasted,
            "stop_rule": {"ns": stop, "share_of_node": stop / ours["ns_node"], "limit": STOP_RULE_SHARE,
                          "fires": stop < STOP_RULE_SHARE * ours["ns_node"]},
            "evaluation_check_ns": evaluation_check(tables),
            "functions": {family: top_functions(attributions[family]) for family in ("basilisk", "sf16")}}


def load_rates(directory: pathlib.Path) -> dict:
    """Each arm's search seconds in a kept rates read: the median over its cycles, with the cycles."""
    config = json.loads((directory / "config.json").read_text(encoding="utf-8"))
    runs = [json.loads(line) for line in (directory / "runs.jsonl").read_text(encoding="utf-8").splitlines() if line]
    out = {}
    for arm in config["arms"]:
        mine = [r for r in runs if r["arm"] == arm["name"]]
        if len(mine) != config["cycles"]:
            raise Refused(f"{arm['name']} has {len(mine)} of {config['cycles']} cycles in {directory}.")
        seconds = [r["search_seconds"] for r in mine]
        middle = statistics.median(seconds)
        out[arm["name"]] = {"family": arm["family"], "sha256": arm["sha256"], "tree": mine[0]["tree"],
                            "cycles": seconds, "seconds": middle,
                            "spread_percent": 100.0 * (max(seconds) - min(seconds)) / middle}
    return out


def command_split(args: argparse.Namespace) -> int:
    rule_data = json.loads(args.rule.read_text(encoding="utf-8"))
    check_rule(rule_data)
    attributions = {"basilisk": json.loads(args.basilisk.read_text(encoding="utf-8")),
                    "sf16": json.loads(args.sf16.read_text(encoding="utf-8"))}
    counts = {"basilisk": json.loads(args.basilisk_counts.read_text(encoding="utf-8")),
              "sf16": json.loads(args.sf16_counts.read_text(encoding="utf-8"))}
    rates = load_rates(args.rates)
    seconds = {}
    for family, arm in (("basilisk", args.basilisk_arm), ("sf16", args.sf16_arm)):
        if rates[arm]["family"] != family or counts[family]["family"] != family \
                or attributions[family]["family"] != family:
            raise Refused(f"{family}: an input is of the other family")
        if rates[arm]["tree"] != counts[family]["tree"]:
            raise Refused(f"{family}: the rated arm searched tree {rates[arm]['tree']}, "
                          f"the counting build {counts[family]['tree']}")
        seconds[family] = rates[arm]["seconds"]
    report = split(rule_data, attributions, counts, seconds)
    report["rates"] = rates
    profiled = {"basilisk": args.basilisk_profiled_arm, "sf16": args.sf16_profiled_arm}
    for family, arm in profiled.items():
        if arm and (arm not in rates or rates[arm]["family"] != family):
            raise Refused(f"{family}: {arm} is not a rated arm of that family")
    report["validity"] = validity(rates, attributions, {"basilisk": args.basilisk_arm, "sf16": args.sf16_arm},
                                  profiled)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(render(report))
    return 0


def render(report: dict) -> str:
    ours, theirs = report["engines"]["basilisk"], report["engines"]["sf16"]
    lines = [f"ns a node: Basilisk {ours['ns_node']:.1f}, Stockfish 16 {theirs['ns_node']:.1f}, "
             f"gap {report['gap_ns']:+.1f}", "", f"{'block':<14}{'Basilisk':>10}{'SF16':>10}{'delta':>10}"]
    for block, row in report["blocks"].items():
        lines.append(f"{block:<14}{row['basilisk']:>10.1f}{row['sf16']:>10.1f}{row['delta']:>+10.1f}")
    lines += ["", f"outside the evaluation {report['non_evaluation_gap_ns']:+.1f} ns: search side "
              f"{100 * report['search_share_of_rest']:.0f}% (H2 falsified: {report['h2_falsified']})",
              f"  the tree's shape      {report['shape_ns']:+.1f}",
              f"  mechanisms SF16 lacks {report['mechanisms_ns']:+.1f}",
              f"  remainder             {report['remainder_ns']:+.1f}", "",
              f"{'unit':<26}{'B ns':>8}{'B /node':>9}{'B each':>8}{'S ns':>8}{'S /node':>9}{'S each':>8}{'shape':>8}"]
    for target in sorted(set(ours["units"]) | set(theirs["units"])):
        mine, other = ours["units"].get(target, {}), theirs["units"].get(target, {})

        def cell(entry: dict, key: str, form: str) -> str:
            return format(entry[key], form) if key in entry else " " * int(form.split(".")[0])

        shape = report["shape"].get(target)
        lines.append(f"{target:<26}{cell(mine, 'ns_node', '8.1f')}{cell(mine, 'per_node', '9.3f')}"
                     f"{cell(mine, 'ns_each', '8.1f')}{cell(other, 'ns_node', '8.1f')}"
                     f"{cell(other, 'per_node', '9.3f')}{cell(other, 'ns_each', '8.1f')}"
                     + (f"{shape:>+8.1f}" if shape is not None else ""))
    lines += ["", "mechanisms:"]
    for mechanism in report["mechanisms"]:
        lines.append(f"  {mechanism['id']:<5}{mechanism['family']:<10}{mechanism['ns_node']:>7.1f}  {mechanism['name']}")
    wasted, stop = report["waste"], report["stop_rule"]
    node = ours["ns_node"]
    lines += ["", f"waste (Basilisk): {100 * wasted['undelivered_share']:.1f}% of scored quiets undelivered",
              f"  W1 floor {wasted['w1_floor_ns']:.1f} ns ({100 * wasted['w1_floor_ns'] / node:.1f}% of the node), "
              f"ceiling {wasted['w1_ceiling_ns']:.1f} ns ({100 * wasted['w1_ceiling_ns'] / node:.1f}%): score "
              f"{wasted['w1_parts_ns']['score']:.1f}, sort {wasted['w1_parts_ns']['sort']:.1f}, generate "
              f"{wasted['w1_parts_ns']['generate']:.1f}",
              f"  W2 {wasted['w2_ns']:.1f} ns ({100 * wasted['w2_ns'] / node:.1f}%)",
              f"stop rule: mechanisms and waste {stop['ns']:.1f} ns, {100 * stop['share_of_node']:.1f}% of the node "
              f"against {100 * stop['limit']:.0f}% (fires: {stop['fires']})"]
    if report["evaluation_check_ns"] is not None:
        lines.append(f"evaluation check: {report['evaluation_check_ns']:+.1f} ns a node")
    for family, rows in report["functions"].items():
        lines += ["", f"{family}: functions holding {100 * EXACT_ITEM_SHARE:.1f}% of samples or more"]
        lines += [f"  {100 * share:5.2f}%  {key}  {function}  [{', '.join(targets)}]"
                  for share, key, function, targets in rows]
    check = report.get("validity")
    if check:
        lines += ["", "validity:",
                  "  cycle spread %: " + ", ".join(f"{k} {v:.2f}" for k, v in check["spread_percent"].items()),
                  "  profiled from rated %: " + ", ".join(f"{k} {v:+.2f}" for k, v in check["profiled_percent"].items()),
                  "  no engine frame %: " + ", ".join(f"{k} {100 * v:.2f}" for k, v in check["outside_share"].items())]
        for family, ranges in check["agreement_points"].items():
            worst = max(ranges.items(), key=lambda e: e[1], default=None)
            if worst:
                lines.append(f"  {family}: widest run-to-run range {worst[1]:.2f} points ({worst[0]}), "
                             f"{len(ranges)} targets read")
        lines += [f"  CAUTION {text}" for text in check["cautions"]] or ["  no caution"]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name, run in (("sweep", command_sweep), ("attribute", command_attribute), ("split", command_split)):
        sub = commands.add_parser(name)
        sub.add_argument("--rule", type=pathlib.Path, default=RULE)
        sub.add_argument("--symbolizer")
        sub.set_defaults(run=run)
    sweeper = commands.choices["sweep"]
    sweeper.add_argument("--exe", required=True, type=pathlib.Path)
    sweeper.add_argument("--family", required=True, choices=("basilisk", "sf16"))
    sweeper.add_argument("--stride", type=int, default=16)
    sweeper.add_argument("--list", type=pathlib.Path, help="write every charged function with its target")
    attributor = commands.choices["attribute"]
    attributor.add_argument("--family", required=True, choices=("basilisk", "sf16"))
    attributor.add_argument("--samples", required=True, nargs="+", type=pathlib.Path)
    attributor.add_argument("--json", required=True, type=pathlib.Path)
    splitter = commands.choices["split"]
    for option in ("--basilisk", "--sf16", "--basilisk-counts", "--sf16-counts", "--rates", "--json"):
        splitter.add_argument(option, required=True, type=pathlib.Path)
    splitter.add_argument("--basilisk-arm", required=True)
    splitter.add_argument("--sf16-arm", required=True)
    splitter.add_argument("--basilisk-profiled-arm", help="the rated arm of the profiled build, for the validity read")
    splitter.add_argument("--sf16-profiled-arm")
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except Refused as error:
        print(f"REFUSED: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
