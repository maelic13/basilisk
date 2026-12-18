"""Generate SPSA inputs from the search-parameter X-macro.

The C++ table owns option names, defaults, and bounds.  This generator derives
the registered integer perturbation as max(2, round((max - min) / 16)) and
writes both the JSON surface and the Colosseum TOML, for the root table and,
separately, for each cluster's coordinates.
Generated files are checked into the tree so experiment registrations can name
an exact surface; edit the X-macro and regenerate rather than editing them.

--rule7c SURFACE --ceiling N --output PATH writes a tune file for one run under
PLAN rule 7c: each coordinate's perturbation is twice its step where its seed
has two steps of room inside its range, and otherwise the largest from one to
two steps that the room allows; a coordinate with under one step of room keeps
one step and is named. Seeds are the values the head runs, its lines'
defaults. Without --output it prints the room report only.

--rule7c d1 --ceiling N reads the clock's surface file, where every clock option
of the header is on the surface, set or fixed, exactly once, and writes the tune
file and its run file into --output-dir (default: the committed pair, for a
ceiling of 6,000 only). --surface names another file of the same form, for a
smoke. With --check it writes nothing and fails when either file differs from a
fresh render.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import re
import sys

GAMMA = 0.102
DEFAULT_ITERATIONS = 2_000
ROOT = pathlib.Path(__file__).resolve().parents[1]
HEADER = ROOT / "src" / "search_params.h"
CONFIG = ROOT / "tools" / "spsa_configs" / "config_search.json"
COLOSSEUM = ROOT / "tools" / "spsa_configs" / "colosseum"
TUNE = COLOSSEUM / "search.tune.toml"
RUN = COLOSSEUM / "search.run.toml"
# Cluster 1's surface: the coordinates written in its kernel table, without
# the legacy line it splices in. Its tune runs on the shared run file with
# --tune pointing here.
CORE_CONFIG = ROOT / "tools" / "spsa_configs" / "config_core.json"
CORE_TUNE = COLOSSEUM / "core.tune.toml"
# Cluster 2's surface: its table's X lines alone, on the same run file.
# Neither the default nor the core surface carries them.
B3_CONFIG = ROOT / "tools" / "spsa_configs" / "config_b3.json"
B3_TUNE = COLOSSEUM / "b3.tune.toml"
# Cluster 3's surface: its table's X lines alone, on the same run file.
# B.4.6 admits the earlier clusters' coordinates to its fit.
B4_CONFIG = ROOT / "tools" / "spsa_configs" / "config_b4.json"
B4_TUNE = COLOSSEUM / "b4.tune.toml"
# Cluster 4's surface: its table's X lines alone, on the same run file.
B5_CONFIG = ROOT / "tools" / "spsa_configs" / "config_b5.json"
B5_TUNE = COLOSSEUM / "b5.tune.toml"
# B.3.3's curvature-sweep registrations on the B3 surface (packet
# b30_cluster2_research_2026-10-30, amendment 3 section 4). A sweep coordinate is
# an F line the sweep reads at the listed points and SPSA never fits; an extra
# point is a value of an X coordinate the sweep reads beside its default.
# Both are rendered as notes in the B3 tune file and checked against the table.
B3_SWEEP_COORDINATES = {
    "B3SeekMateDepth": (8, 12, 16),
    "B3SingNegative": (0, 1, 3),
}
B3_SWEEP_EXTRA_POINTS = {
    "B3SingMargin": (17, 126),
}
# B.3.3's fit surface (BAS-S42): the B3 table's X lines, with the Cluster 1
# coordinates whose consumer populations Cluster 2 moved
# (packet section 5.12, read by B.3.2 in BAS-S41), on the same run file.
B33_CONFIG = ROOT / "tools" / "spsa_configs" / "config_b33.json"
B33_TUNE = COLOSSEUM / "b33.tune.toml"
B33_ADMITTED_CORE = (
    "CoreLmpBase", "CoreQuietFutBase", "CoreCaptFutBase", "CoreCaptSeeCoeff",
    "CoreContHistPruneSlope", "CoreRfpCorrMult", "CoreCorrUpdateScale",
    "CoreRfpPerPly", "CoreRfpImproving", "CoreRfpDepthCap",
)
# B.4.6's fit surface (BAS-S51): the B4 table's X lines with packet section 5.8's
# coordinates (its unconditional list, then the two B.4.5's read admitted), on
# the same run file.
B46_CONFIG = ROOT / "tools" / "spsa_configs" / "config_b46.json"
B46_TUNE = COLOSSEUM / "b46.tune.toml"
B46_ADMITTED = (
    "CoreRazorMargin", "CoreRfpPerPly", "CoreRfpImproving", "CoreRfpWorsening",
    "CoreRfpCorrMult", "CoreRfpBetaWeight", "CoreRfpDepthCap", "B3NmpBase",
    "B3IirMinDepth", "CoreLmrCutNodeNoTt", "B3NmpPerPly", "CoreResearchDeeper",
)
# B.5.4's fit surface (BAS-S54): the B5 table's X lines with the coordinates
# packet section 5.8's median rule admitted (analysis/b54_sweep_2026-11-10.md),
# on the same run file.
B54_CONFIG = ROOT / "tools" / "spsa_configs" / "config_b54.json"
B54_TUNE = COLOSSEUM / "b54.tune.toml"
B54_ADMITTED = (
    "CoreContHistPruneSlope", "CoreCorrUpdateScale", "B3NmpPerPly", "B3SingMargin",
    "B3IirMinDepth",
)
PARAM_RE = re.compile(
    r"^\s*X\(\s*[a-z][a-z0-9_]*\s*,\s*([A-Za-z][A-Za-z0-9]*)\s*,"
    r"\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)"
)
LINE_RE = re.compile(
    r"^\s*([XFS])\(\s*[a-z][a-z0-9_]*\s*,\s*([A-Za-z][A-Za-z0-9]*)\s*,"
    r"\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)"
)
# Cluster 1's kernel table. The default surface (the root table and the
# legacy line) skips its lines; the core surface is its X lines alone. Its F lines are coordinates the engine reads and a tune build
# advertises but no tune fits, so, like S lines, they are never on a surface
# (only X lines match PARAM_RE).
CORE_TABLE = "#define BASILISK_CORE_KERNEL_PARAMS("
B3_TABLE = "#define BASILISK_B3_PARAMS("
B4_TABLE = "#define BASILISK_B4_PARAMS("
B5_TABLE = "#define BASILISK_B5_PARAMS("
# The second form of the clock: off by default, so on no surface of the head's.
CLOCK_TABLE = "#define BASILISK_CLOCK_PARAMS("
# Every line's default is the value in force: B.8.2 folded the clusters'
# refits and B.6.7's joint fit into the lines, so each surface starts from
# what the engine runs.
TABLES = (CORE_TABLE, B3_TABLE, B4_TABLE, B5_TABLE, CLOCK_TABLE)


def split_tables(text: str) -> dict[str, list[str]]:
    """The header's lines by table: each arm table's own, and the rest."""
    out: dict[str, list[str]] = {"default": [], **{table: [] for table in TABLES}}
    current = None
    for line in text.splitlines():
        if current is None:
            current = next((t for t in TABLES if line.startswith(t)), None)
        out[current or "default"].append(line)
        if current is not None and not line.rstrip().endswith("\\"):
            current = None
    return out


def split_arm_lines(text: str) -> tuple[list[str], list[str]]:
    """The header's lines outside the arm tables, and the core table's own."""
    tables = split_tables(text)
    return tables["default"], tables[CORE_TABLE]


def b3_arm_lines(text: str) -> list[str]:
    return split_tables(text)[B3_TABLE]


def b4_arm_lines(text: str) -> list[str]:
    return split_tables(text)[B4_TABLE]


def b5_arm_lines(text: str) -> list[str]:
    return split_tables(text)[B5_TABLE]


def default_arm_lines(text: str) -> list[str]:
    return split_arm_lines(text)[0]


def core_arm_lines(text: str) -> list[str]:
    return split_arm_lines(text)[1]


def parse_parameters(text: str, core: bool = False, b3: bool = False,
                     b4: bool = False, b5: bool = False) -> list[tuple[str, int, int, int]]:
    parameters = []
    seen = set()
    lines = (b5_arm_lines(text) if b5 else b4_arm_lines(text) if b4 else b3_arm_lines(text) if b3
             else core_arm_lines(text) if core else default_arm_lines(text))
    for line in lines:
        match = PARAM_RE.match(line)
        if not match:
            continue
        name, default, minimum, maximum = match.groups()
        values = tuple(map(int, (default, minimum, maximum)))
        if name in seen:
            raise ValueError(f"duplicate UCI option {name}")
        if not values[1] <= values[0] <= values[2]:
            raise ValueError(f"{name}: default {values[0]} outside [{values[1]}, {values[2]}]")
        if values[1] == values[2]:
            raise ValueError(f"{name}: empty range")
        seen.add(name)
        parameters.append((name, *values))
    if not parameters:
        raise ValueError("no BASILISK_SEARCH_PARAMS entries found")
    return parameters


def sweep_notes(text: str, coordinates: dict[str, tuple[int, ...]],
                extra_points: dict[str, tuple[int, ...]]) -> list[str]:
    """The B3 table's sweep registrations as comment lines, each checked: a
    sweep coordinate is an F line whose points lie in its range and include
    its default; an extra point lies in its X line's range off the default."""
    table = {}
    for line in b3_arm_lines(text):
        match = LINE_RE.match(line)
        if match:
            kind, name, *values = match.groups()
            table[name] = (kind, *map(int, values))
    notes = []
    for name, points in coordinates.items():
        kind, default, minimum, maximum = table.get(name, ("?", 0, 0, 0))
        if kind != "F":
            raise ValueError(f"sweep coordinate {name} is not an F line of the B3 table")
        if default not in points or not all(minimum <= p <= maximum for p in points):
            raise ValueError(f"sweep coordinate {name}: points {points} must include "
                             f"{default} and lie in [{minimum}, {maximum}]")
        notes.append(f"# sweep coordinate {name}: {', '.join(map(str, points))} "
                     f"(default {default}; never fitted by SPSA)")
    for name, points in extra_points.items():
        kind, default, minimum, maximum = table.get(name, ("?", 0, 0, 0))
        if kind != "X":
            raise ValueError(f"sweep extra point {name} is not an X line of the B3 table")
        if default in points or not all(minimum <= p <= maximum for p in points):
            raise ValueError(f"sweep extra points {name}: {points} must lie in "
                             f"[{minimum}, {maximum}] off the default {default}")
        notes.append(f"# sweep extra points {name}: {', '.join(map(str, points))} "
                     f"(beside the default {default})")
    return notes


def b33_parameters(text: str) -> list[tuple[str, int, int, int]]:
    """B.3.3's fit surface: the B3 X lines, then the core X lines
    B33_ADMITTED_CORE names, in that order; every name is checked. The
    surface is Cluster 2's; every coordinate starts from its line's default."""
    b3 = parse_parameters(text, b3=True)
    core = {p[0]: p for p in parse_parameters(text, core=True)}
    missing = [name for name in B33_ADMITTED_CORE if name not in core]
    if missing:
        raise ValueError(f"B.3.3 surface names no X line: {', '.join(missing)}")
    return b3 + [core[name] for name in B33_ADMITTED_CORE]


def b46_parameters(text: str) -> list[tuple[str, int, int, int]]:
    """B.4.6's fit surface: the B4 X lines, then the coordinates B46_ADMITTED
    names from the core and B3 tables, in that order; every name is checked.
    Each starts from its line's default."""
    earlier = {p[0]: p for p in
               [*parse_parameters(text, core=True), *parse_parameters(text, b3=True)]}
    missing = [name for name in B46_ADMITTED if name not in earlier]
    if missing:
        raise ValueError(f"B.4.6 surface names no X line: {', '.join(missing)}")
    return parse_parameters(text, b4=True) + [earlier[name] for name in B46_ADMITTED]


def b54_parameters(text: str) -> list[tuple[str, int, int, int]]:
    """B.5.4's fit surface: the B5 X lines, then the coordinates B54_ADMITTED
    names from the core, B3 and B4 tables, in that order; every name is checked.
    Each starts from its line's default."""
    earlier = {p[0]: p for p in
               [*parse_parameters(text, core=True), *parse_parameters(text, b3=True),
                *parse_parameters(text, b4=True)]}
    missing = [name for name in B54_ADMITTED if name not in earlier]
    if missing:
        raise ValueError(f"B.5.4 surface names no X line: {', '.join(missing)}")
    return parse_parameters(text, b5=True) + [earlier[name] for name in B54_ADMITTED]


def perturbation(minimum: int, maximum: int) -> int:
    # Positive integer half-up rounding; unlike Python round(), ties do not
    # depend on parity.
    return max(2, (maximum - minimum + 8) // 16)


# Coordinates whose step is at most half their start value, rounded half up
# (B.5 packet, research amendment 2, section A2.5): a sixteenth of the window
# base's range is larger than the seed's distance to its lower bound, so the
# low perturbation would clamp from the first iterate.
HALF_START_STEP = frozenset({"B5AspBase"})


def step_of(name: str, start: int, minimum: int, maximum: int) -> int:
    step = perturbation(minimum, maximum)
    if name in HALF_START_STEP:
        step = max(2, min(step, (start + 1) // 2))
    return step


def render(parameters: list[tuple[str, int, int, int]], iterations: int,
           config: pathlib.Path = CONFIG, tune: pathlib.Path = TUNE,
           run: pathlib.Path | None = RUN,
           notes: list[str] | None = None) -> dict[pathlib.Path, str]:
    surface = {
        name: {
            "value": default,
            "min_value": minimum,
            "max_value": maximum,
            "step": step_of(name, default, minimum, maximum),
        }
        for name, default, minimum, maximum in parameters
    }
    decay = iterations**-GAMMA
    tune_lines = [
        "# Generated by tools/generate_spsa_surface.py from src/search_params.h.",
        f"# N = {iterations}; c_end = step * N ** -{GAMMA}.",
        "# Regenerate rather than edit; --check rejects drift.",
        *(notes or []),
    ]
    for name, spec in surface.items():
        tune_lines.extend(
            [
                "",
                "[[parameters]]",
                f'name = "{name}"',
                f"initial = {spec['value']}",
                f"min = {spec['min_value']}",
                f"max = {spec['max_value']}",
                f"c_end = {spec['step'] * decay:.4f}",
            ]
        )
    run_text = """# Generated by tools/generate_spsa_surface.py.
# Supply the engine, horizon, seed and evidence directory through the wrapper.

extend = "../../colosseum/spsa-tune.toml"

[options]
tune = "search.tune.toml"
option = ["Hash=64", "Threads=1"]
"""
    outputs = {
        config: json.dumps(surface, indent=4) + "\n",
        tune: "\n".join(tune_lines) + "\n",
    }
    if run is not None:
        outputs[run] = run_text
    return outputs


RULE7C_SURFACES = ("head", "core", "b3", "b4", "b5", "b67", "c6", "c85", "d1")
# The source a surface other than the search header's is read from.
RULE7C_SOURCES = {"c6": "src/eval_structure.h", "c85": "tools/spsa_configs/c85_surface.txt",
                  "d1": "tools/spsa_configs/d1_surface.txt"}

# B.6.7's surface (BAS-S61): a chosen subset of the head's X lines and of the
# kernel's literals (src/kernel_literals.h), one name a line in
# tools/spsa_configs/b67_surface.txt, as the relevance read and the curvature
# sweep chose it (analysis/b67_surface_2026-11-13.md). An X line keeps the
# header's range and a literal its screen option's, half to twice its value,
# unless its line names a narrower one inside that (a guard's safe side, a
# history bound a 16-bit entry holds, a range whose step suits the seed).
LITERALS = ROOT / "src" / "kernel_literals.h"
B67_SURFACE = ROOT / "tools" / "spsa_configs" / "b67_surface.txt"
LITERAL_RE = re.compile(r"^\s*L\(\s*[a-z][a-z0-9_]*\s*,\s*(Lit[A-Za-z0-9]+)\s*,\s*(-?\d+)\s*\)", re.M)


# C.6's surface (BAS-E69): the evaluation's structure coordinates and knobs,
# one name a line in src/eval_structure.h. A structure coordinate's seed is its
# table value; a knob's is the compiled vector's, src/eval_rb_params.h.
EVAL_STRUCTURE = ROOT / "src" / "eval_structure.h"
EVAL_PARAMS_HEADER = ROOT / "src" / "eval_rb_params.h"
EVAL_COORD_RE = re.compile(
    r"^\s*E\(\s*[a-z][a-z0-9_]*\s*,\s*(Eval[A-Za-z0-9]+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)", re.M)
EVAL_KNOB_RE = re.compile(
    r"^\s*K([AS])\(\s*(Eval[A-Za-z0-9]+)\s*,\s*([a-z][a-z0-9_]*)\s*,\s*(-?\d+)\s*,\s*(-?\d+)"
    r"(?:\s*,\s*(-?\d+))?\s*\)", re.M)


def member_default(params_text: str, member: str, index: int | None) -> int:
    if index is None:
        match = re.search(rf"\bint\s+{member}\s*=\s*(-?\d+)\s*;", params_text)
        if not match:
            raise ValueError(f"{member}: no scalar default in {EVAL_PARAMS_HEADER.name}")
        return int(match.group(1))
    match = re.search(rf"\bint\s+{member}\s*\[\s*\d+\s*\]\s*=\s*\{{([^}}]*)\}}", params_text)
    if not match:
        raise ValueError(f"{member}: no array default in {EVAL_PARAMS_HEADER.name}")
    values = [int(v) for v in match.group(1).replace("\n", " ").split(",") if v.strip()]
    if not 0 <= index < len(values):
        raise ValueError(f"{member}[{index}] is outside its {len(values)} values")
    return values[index]


def c6_parameters(structure_text: str, params_text: str) -> list[tuple[str, int, int, int]]:
    """C.6's surface: every structure coordinate and knob, at its seed and range."""
    chosen = [(name, int(seed), int(low), int(high))
              for name, seed, low, high in EVAL_COORD_RE.findall(structure_text)]
    for kind, name, member, a, b, c in EVAL_KNOB_RE.findall(structure_text):
        if kind == "A":
            index, low, high = int(a), int(b), int(c)
        else:
            if c:
                raise ValueError(f"{name}: a scalar knob takes a member, a minimum and a maximum")
            index, low, high = None, int(a), int(b)
        chosen.append((name, member_default(params_text, member, index), low, high))
    for name, seed, low, high in chosen:
        if not low <= seed <= high:
            raise ValueError(f"{name}: seed {seed} outside [{low}, {high}]")
    names = [p[0] for p in chosen]
    if len(set(names)) != len(names):
        raise ValueError("a name is listed twice")
    return chosen


def literal_min(value: int) -> int:
    """kernel_literal_min: about half the value; a divisor never reaches 0."""
    return value // 2 if value > 0 else value * 2 - 2


def literal_max(value: int) -> int:
    """kernel_literal_max: about twice the value (C++ division truncates toward 0)."""
    return value * 2 + 2 if value > 0 else -((1 - value) // 2)


def kernel_literals(text: str) -> dict[str, int]:
    return {name: int(value) for name, value in LITERAL_RE.findall(text)}


def b67_parameters(header_text: str, literal_text: str, surface_text: str) -> list[tuple[str, int, int, int]]:
    """B.6.7's surface: each listed name, an X line at the head's seed and range, or
    a kernel literal at its value and its option's range or a narrower one."""
    head = {p[0]: p for p in head_parameters(header_text)}
    literals = kernel_literals(literal_text)
    chosen: list[tuple[str, int, int, int]] = []
    for raw in surface_text.splitlines():
        fields = raw.split("#", 1)[0].split()
        if not fields:
            continue
        name = fields[0]
        if name in head:
            _, seed, low, high = head[name]
            if len(fields) == 3:
                narrow_low, narrow_high = int(fields[1]), int(fields[2])
                if not low <= narrow_low <= seed <= narrow_high <= high:
                    raise ValueError(f"{name}: [{narrow_low}, {narrow_high}] is not a range inside "
                                     f"the header's [{low}, {high}] around {seed}")
                low, high = narrow_low, narrow_high
            elif len(fields) != 1:
                raise ValueError(f"{name}: an X line is a name, or a name and a range")
            chosen.append((name, seed, low, high))
        elif name in literals:
            value = literals[name]
            low, high = literal_min(value), literal_max(value)
            if len(fields) == 3:
                narrow_low, narrow_high = int(fields[1]), int(fields[2])
                if not low <= narrow_low <= value <= narrow_high <= high:
                    raise ValueError(f"{name}: [{narrow_low}, {narrow_high}] is not a range inside "
                                     f"[{low}, {high}] around {value}")
                low, high = narrow_low, narrow_high
            elif len(fields) != 1:
                raise ValueError(f"{name}: a literal line is a name, or a name and a range")
            chosen.append((name, value, low, high))
        else:
            raise ValueError(f"{name}: neither a head X line nor a kernel literal")
    names = [p[0] for p in chosen]
    if len(set(names)) != len(names):
        raise ValueError("a name is listed twice")
    return chosen


# C.8.6's surface (BAS-S69): B.6.7's reader with two more kinds of line. "F" and a
# name and a range take one of the header's fixed lines, which no surface holds
# unasked; "EVAL" and a name take one of the evaluation's coordinates for the
# search's tune (BASILISK_EVAL_JOINT, src/eval_structure.h).
C85_SURFACE = ROOT / "tools" / "spsa_configs" / "c85_surface.txt"
EVAL_JOINT_RE = re.compile(
    r"^\s*J\(\s*[a-z][a-z0-9_]*\s*,\s*(Eval[A-Za-z0-9]+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)", re.M)
EVAL_JOINT_SLOT_RE = re.compile(
    r"^\s*JS\(\s*(Eval[A-Za-z0-9]+)\s*,\s*([a-z][a-z0-9_]*)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)", re.M)


def joint_eval_coordinates(structure_text: str, params_text: str) -> dict[str, tuple[int, int, int]]:
    out = {name: (int(seed), int(low), int(high))
           for name, seed, low, high in EVAL_JOINT_RE.findall(structure_text)}
    for name, member, low, high in EVAL_JOINT_SLOT_RE.findall(structure_text):
        out[name] = (member_default(params_text, member, None), int(low), int(high))
    return out


def c85_parameters(header_text: str, literal_text: str, structure_text: str, params_text: str,
                   surface_text: str) -> list[tuple[str, int, int, int]]:
    """C.8.6's surface, in the file's order: X lines and literals as B.6.7's,
    named fixed lines at a range inside the header's, evaluation coordinates."""
    fixed = {}
    for line in header_text.splitlines():
        match = LINE_RE.match(line)
        if match and match.group(1) == "F":
            fixed[match.group(2)] = tuple(map(int, match.groups()[2:]))
    joint = joint_eval_coordinates(structure_text, params_text)
    chosen: list[tuple[str, int, int, int]] = []
    for raw in surface_text.splitlines():
        fields = raw.split("#", 1)[0].split()
        if not fields:
            continue
        if fields[0] == "F":
            if len(fields) != 4 or fields[1] not in fixed:
                raise ValueError(f"{raw.strip()}: a fixed line is F, its name and a range")
            name, (seed, low, high) = fields[1], fixed[fields[1]]
            narrow_low, narrow_high = int(fields[2]), int(fields[3])
            if not low <= narrow_low <= seed <= narrow_high <= high:
                raise ValueError(f"{name}: [{narrow_low}, {narrow_high}] is not a range inside "
                                 f"the header's [{low}, {high}] around {seed}")
            chosen.append((name, seed, narrow_low, narrow_high))
        elif fields[0] == "EVAL":
            if len(fields) != 2 or fields[1] not in joint:
                raise ValueError(f"{raw.strip()}: an evaluation line is EVAL and a name of BASILISK_EVAL_JOINT")
            chosen.append((fields[1], *joint[fields[1]]))
        else:
            chosen.extend(b67_parameters(header_text, literal_text, raw))
    names = [p[0] for p in chosen]
    if len(set(names)) != len(names):
        raise ValueError("a name is listed twice")
    return chosen


# The clock's fit surface. Its file classes every option of the header whose
# name begins "Tm": fitted, SET at a value on both arms, or FIXED at the default.
D1_SURFACE = ROOT / "tools" / "spsa_configs" / "d1_surface.txt"
D1_CEILING = 6_000
D1_TUNE_NAME = "d1.rule7c.tune.toml"
D1_RUN_NAME = "d1.run.toml"
SPSA_POLICY = ROOT / "tools" / "colosseum" / "spsa-tune.toml"
CLOCK_OPTION_RE = re.compile(
    r"^\s*[A-Z]+\(\s*[a-z][a-z0-9_]*\s*,\s*(Tm[A-Za-z0-9]*)\s*,"
    r"\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)", re.M)


def clock_options(header_text: str) -> dict[str, tuple[int, int, int]]:
    """Every clock option of the header, of any kind: its default and range."""
    options = {}
    for name, *values in CLOCK_OPTION_RE.findall(header_text):
        if name in options:
            raise ValueError(f"{name}: the header has it twice")
        options[name] = tuple(map(int, values))
    if not options:
        raise ValueError("the header has no clock option")
    return options


def d1_parameters(header_text: str, surface_text: str) -> tuple[list[tuple[str, int, int, int]], list[tuple[str, int]]]:
    """The clock's surface and its SET values, in the file's order; a file that
    does not class every clock option of the header exactly once is refused."""
    header = clock_options(header_text)
    chosen: list[tuple[str, int, int, int]] = []
    held: list[tuple[str, int]] = []
    seen: set[str] = set()
    for raw in surface_text.splitlines():
        fields = raw.split("#", 1)[0].split()
        if not fields:
            continue
        kind = fields.pop(0) if fields[0] in ("SET", "FIXED") else "FIT"
        if not fields:
            raise ValueError(f"{raw.strip()}: no option is named")
        name, values = fields[0], fields[1:]
        if name not in header:
            raise ValueError(f"{name}: unknown, not a clock option of the header")
        if name in seen:
            raise ValueError(f"{name}: listed twice")
        seen.add(name)
        default, low, high = header[name]
        if len(values) != {"FIT": 3, "SET": 1, "FIXED": 0}[kind]:
            raise ValueError(f"{name}: a surface line is a name, a seed and a range, "
                             "a SET line a name and a value, and a FIXED line a name alone")
        numbers = [int(v) for v in values]
        if kind == "FIT":
            seed, minimum, maximum = numbers
            if not (low <= minimum < maximum <= high):
                raise ValueError(f"{name}: [{minimum}, {maximum}] is not a range inside the header's [{low}, {high}]")
            if not minimum <= seed <= maximum:
                raise ValueError(f"{name}: seed {seed} outside [{minimum}, {maximum}]")
            chosen.append((name, seed, minimum, maximum))
        elif kind == "SET":
            if not low <= numbers[0] <= high:
                raise ValueError(f"{name}: SET value {numbers[0]} outside the header's [{low}, {high}]")
            if numbers[0] == default:
                raise ValueError(f"{name}: SET value {numbers[0]} is the header's default; the line is FIXED")
            held.append((name, numbers[0]))
    if missing := [name for name in header if name not in seen]:
        raise ValueError(f"unclassified clock options, neither on the surface nor SET nor FIXED: {', '.join(missing)}")
    if not chosen:
        raise ValueError("the surface is empty")
    return chosen, held


def render_d1(header_text: str, surface_text: str, ceiling: int,
              directory: pathlib.Path) -> tuple[dict[pathlib.Path, str], list[str], int]:
    """The tune file and the run file for `directory`, the room report and the
    surface's size."""
    parameters, held = d1_parameters(header_text, surface_text)
    tune, report = render_rule7c(parameters, ceiling, "d1")
    try:
        policy = pathlib.Path(os.path.relpath(SPSA_POLICY, directory)).as_posix()
    except ValueError:  # another drive has no relative path
        policy = SPSA_POLICY.as_posix()
    options = ", ".join(f'"{option}"' for option in
                        ["Hash=64", "Threads=1", *(f"{name}={value}" for name, value in held)])
    run = "\n".join([
        f"# Generated by tools/generate_spsa_surface.py --rule7c from {RULE7C_SOURCES['d1']}.",
        "# Supply the engine, horizon, seed and evidence directory through the wrapper.",
        "",
        f'extend = "{policy}"',
        "",
        "[options]",
        f'tune = "{D1_TUNE_NAME}"',
        f"option = [{options}]",
    ]) + "\n"
    return {directory / D1_TUNE_NAME: tune, directory / D1_RUN_NAME: run}, report, len(parameters)


def head_parameters(text: str, surface: str = "head") -> list[tuple[str, int, int, int]]:
    """A surface's X lines at the seeds the head runs, its lines' defaults.
    "head" is the core, B3, B4 and B5 tables."""
    tables = {
        "core": parse_parameters(text, core=True), "b3": parse_parameters(text, b3=True),
        "b4": parse_parameters(text, b4=True), "b5": parse_parameters(text, b5=True),
    }
    chosen = [p for table in ("core", "b3", "b4", "b5") for p in tables[table]] if surface == "head" else tables[surface]
    return chosen


def graded_perturbation(start: int, minimum: int, maximum: int, step: int) -> tuple[float, float]:
    """(perturbation in steps, room in steps): two steps where the seed has the
    room, otherwise the largest from one to two that stays inside the range."""
    room = min(start - minimum, maximum - start) / step
    return min(2.0, max(1.0, room)), room


def render_rule7c(parameters: list[tuple[str, int, int, int]], ceiling: int,
                  surface: str) -> tuple[str, list[str]]:
    """A rule 7c tune file for a run of `ceiling` iterations, and its room report."""
    decay = ceiling ** -GAMMA
    lines = [
        f"# Generated by tools/generate_spsa_surface.py --rule7c from {RULE7C_SOURCES.get(surface, 'src/search_params.h')}.",
        f"# Surface {surface}; rule 7c ceiling N = {ceiling}; perturbation = graded steps (two where",
        f"# the seed has the room); c_end = perturbation * step * N ** -{GAMMA}. Run at r_end 0.00155.",
        "# Regenerate rather than edit.",
    ]
    report = []
    for name, start, minimum, maximum in parameters:
        step = step_of(name, start, minimum, maximum)
        steps, room = graded_perturbation(start, minimum, maximum, step)
        if room < 2.0:
            if room < 1.0:
                note = "under one step of room: one step, named"
            else:
                note = "1 step" if steps == 1.0 else f"{steps:g} steps"
            report.append(f"{name}: seed {start} in [{minimum}, {maximum}], step {step}, "
                          f"room {room:.2f} steps -> {note}")
        lines.extend(["", "[[parameters]]", f'name = "{name}"', f"initial = {start}",
                      f"min = {minimum}", f"max = {maximum}",
                      # Rounded down: the runner recovers c0 = c_end * N ** gamma,
                      # and a c0 above the room would play its first arm clamped.
                      f"c_end = {math.floor(steps * step * decay * 1e4) / 1e4:.4f}"])
        if room < 2.0:
            lines.append(f"# room {room:.2f} steps at the seed: {note}")
    newline = "\n"
    return newline.join(lines) + newline, report


def render_all(text: str, iterations: int) -> dict[pathlib.Path, str]:
    """The default surface and run file, then the core, B3, B.3.3, B4, B.4.6,
    B5 and B.5.4 surfaces."""
    outputs = render(parse_parameters(text), iterations)
    outputs.update(render(parse_parameters(text, core=True), iterations,
                          config=CORE_CONFIG, tune=CORE_TUNE, run=None))
    outputs.update(render(parse_parameters(text, b3=True), iterations,
                          config=B3_CONFIG, tune=B3_TUNE, run=None,
                          notes=sweep_notes(text, B3_SWEEP_COORDINATES,
                                            B3_SWEEP_EXTRA_POINTS)))
    outputs.update(render(b33_parameters(text), iterations,
                          config=B33_CONFIG, tune=B33_TUNE, run=None,
                          notes=["# B.3.3's fit surface (BAS-S42): the B3 X lines with "
                                 "section 5.12's Cluster 1 admissions."]))
    outputs.update(render(parse_parameters(text, b4=True), iterations,
                          config=B4_CONFIG, tune=B4_TUNE, run=None))
    outputs.update(render(b46_parameters(text), iterations,
                          config=B46_CONFIG, tune=B46_TUNE, run=None,
                          notes=["# B.4.6's fit surface (BAS-S51): the B4 X lines with "
                                 "section 5.8's coordinates."]))
    outputs.update(render(parse_parameters(text, b5=True), iterations,
                          config=B5_CONFIG, tune=B5_TUNE, run=None))
    outputs.update(render(b54_parameters(text), iterations,
                          config=B54_CONFIG, tune=B54_TUNE, run=None,
                          notes=["# B.5.4's fit surface (BAS-S54): the B5 X lines with "
                                 "section 5.8's median-rule joiners."]))
    return outputs


def print_room(surface: str, size: int, report: list[str]) -> None:
    under = sum("under one step" in line for line in report)
    print(f"{surface}: {size} coordinates; {len(report)} lack two steps of room, {under} of them under one step")
    for line in report:
        print(f"  {line}")


def main_d1(args: argparse.Namespace) -> int:
    directory = (args.output_dir or COLOSSEUM).resolve()
    surface = args.surface or D1_SURFACE
    if directory == COLOSSEUM.resolve() and (args.ceiling != D1_CEILING or surface.resolve() != D1_SURFACE.resolve()):
        print(f"the committed pair is {D1_SURFACE.name} at a ceiling of {D1_CEILING}; another needs --output-dir",
              file=sys.stderr)
        return 2
    try:
        outputs, report, size = render_d1(HEADER.read_text(encoding="utf-8"), surface.read_text(encoding="utf-8"),
                                          args.ceiling, directory)
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    if args.check:
        stale = [path for path, wanted in outputs.items()
                 if not path.is_file() or path.read_text(encoding="utf-8").replace("\r\n", "\n") != wanted]
        for path in stale:
            print(f"stale or missing: {path}", file=sys.stderr)
        if stale:
            return 1
        print(f"{len(outputs)} generated files current ({size} coordinates)")
        return 0
    print_room("d1", size, report)
    directory.mkdir(parents=True, exist_ok=True)
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8", newline="")
        print(f"wrote {path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=DEFAULT_ITERATIONS)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--rule7c", choices=RULE7C_SURFACES, default=None,
                        help="write a rule 7c tune file for one run (see the module docstring)")
    parser.add_argument("--ceiling", type=int, default=0, help="rule 7c: the run's registered ceiling in iterations")
    parser.add_argument("--output", type=pathlib.Path, default=None, help="rule 7c: the tune file to write")
    parser.add_argument("--output-dir", type=pathlib.Path, default=None,
                        help="rule 7c, d1: the directory for the tune file and its run file")
    parser.add_argument("--surface", type=pathlib.Path, default=None,
                        help="rule 7c, d1: another surface file of the same form, for a smoke")
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("--iterations must be positive")
    if args.rule7c == "d1":
        if args.ceiling < 1 or args.output:
            parser.error("--rule7c d1 needs a positive --ceiling, and --output-dir in place of --output")
        return main_d1(args)
    if args.output_dir or args.surface:
        parser.error("--output-dir and --surface belong to --rule7c d1")
    if args.rule7c:
        if args.check or args.ceiling < 1:
            parser.error("--rule7c needs a positive --ceiling and is not a --check")
        try:
            if args.rule7c == "b67":
                parameters = b67_parameters(HEADER.read_text(encoding="utf-8"),
                                            LITERALS.read_text(encoding="utf-8"),
                                            B67_SURFACE.read_text(encoding="utf-8"))
            elif args.rule7c == "c85":
                parameters = c85_parameters(HEADER.read_text(encoding="utf-8"),
                                            LITERALS.read_text(encoding="utf-8"),
                                            EVAL_STRUCTURE.read_text(encoding="utf-8"),
                                            EVAL_PARAMS_HEADER.read_text(encoding="utf-8"),
                                            C85_SURFACE.read_text(encoding="utf-8"))
            elif args.rule7c == "c6":
                parameters = c6_parameters(EVAL_STRUCTURE.read_text(encoding="utf-8"),
                                           EVAL_PARAMS_HEADER.read_text(encoding="utf-8"))
            else:
                parameters = head_parameters(HEADER.read_text(encoding="utf-8"), args.rule7c)
        except ValueError as error:
            print(error, file=sys.stderr)
            return 2
        tune, report = render_rule7c(parameters, args.ceiling, args.rule7c)
        print_room(args.rule7c, len(parameters), report)
        if args.output:
            args.output.write_text(tune, encoding="utf-8", newline="")
            print(f"wrote {args.output}")
        return 0
    elif args.ceiling or args.output:
        parser.error("--ceiling and --output belong to --rule7c")
    try:
        text = HEADER.read_text(encoding="utf-8")
        outputs = render_all(text, args.iterations)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    if args.check:
        stale = [
            path
            for path, wanted in outputs.items()
            if not path.is_file()
            or path.read_text(encoding="utf-8").replace("\r\n", "\n") != wanted
        ]
        for path in stale:
            print(f"stale or missing: {path}", file=sys.stderr)
        if stale:
            return 1
        print(f"{len(outputs)} generated files current ({len(parse_parameters(text))} default, "
              f"{len(parse_parameters(text, core=True))} core, "
              f"{len(parse_parameters(text, b3=True))} B3, "
              f"{len(b33_parameters(text))} B.3.3 fit-surface, "
              f"{len(parse_parameters(text, b4=True))} B4, "
              f"{len(b46_parameters(text))} B.4.6 fit-surface, "
              f"{len(parse_parameters(text, b5=True))} B5 and "
              f"{len(b54_parameters(text))} B.5.4 fit-surface parameters)")
        return 0
    COLOSSEUM.mkdir(parents=True, exist_ok=True)
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8", newline="")
        print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
