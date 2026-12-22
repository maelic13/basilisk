"""Generate the registered tune surfaces from the engine's own tables.

    python tools/generate_spsa_surface.py                      the search tables' surfaces
    python tools/generate_spsa_surface.py --check              whether those are current
    python tools/generate_spsa_surface.py --rule7c SURFACE     one tune's surface

The C++ tables own option names, defaults and bounds. A surface is
tools/spsa_configs/config_<name>.json: each coordinate's seed, range and step,
max(2, round((max - min) / 16)). Edit the table and regenerate; never edit a
surface. tools/colosseum.py makes the runner's tune file from it for each run, and
tools/spsa_surface.py shows that file and each seed's room.

--rule7c names a surface chosen for one tune: a group of the tables ("head" is all
of them), or a list in tools/spsa_configs/<name>_surface.txt. The clock's list, d1,
classes every clock option of the header as fitted, SET at a value or FIXED, so it
also writes the options both arms hold, fixed_d1.json. A finished tune's surface is
a record of what was fitted: the engine has moved on, so it is not regenerated.
--output-dir writes elsewhere.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
HEADER = ROOT / "src" / "search_params.h"
SURFACES = ROOT / "tools" / "spsa_configs"
CONFIG = SURFACES / "config_search.json"
# The core surface: the coordinates written in the kernel's table, without
# the legacy line it splices in.
CORE_CONFIG = SURFACES / "config_core.json"
# Cluster 2's surface: its table's X lines alone.
# Neither the default nor the core surface carries them.
B3_CONFIG = SURFACES / "config_b3.json"
# Cluster 3's surface: its table's X lines alone.
# B.4.6 admits the earlier clusters' coordinates to its fit.
B4_CONFIG = SURFACES / "config_b4.json"
# Cluster 4's surface: its table's X lines alone.
B5_CONFIG = SURFACES / "config_b5.json"
# B.3.3's fit surface (BAS-S42): the B3 table's X lines, with the Cluster 1
# coordinates whose consumer populations Cluster 2 moved
# (packet section 5.12, read by B.3.2 in BAS-S41).
B33_CONFIG = SURFACES / "config_b33.json"
B33_ADMITTED_CORE = (
    "CoreLmpBase", "CoreQuietFutBase", "CoreCaptFutBase", "CoreCaptSeeCoeff",
    "CoreContHistPruneSlope", "CoreRfpCorrMult", "CoreCorrUpdateScale",
    "CoreRfpPerPly", "CoreRfpImproving", "CoreRfpDepthCap",
)
# B.4.6's fit surface (BAS-S51): the B4 table's X lines with packet section 5.8's
# coordinates (its unconditional list, then the two B.4.5's read admitted).
B46_CONFIG = SURFACES / "config_b46.json"
B46_ADMITTED = (
    "CoreRazorMargin", "CoreRfpPerPly", "CoreRfpImproving", "CoreRfpWorsening",
    "CoreRfpCorrMult", "CoreRfpBetaWeight", "CoreRfpDepthCap", "B3NmpBase",
    "B3IirMinDepth", "CoreLmrCutNodeNoTt", "B3NmpPerPly", "CoreResearchDeeper",
)
# B.5.4's fit surface (BAS-S54): the B5 table's X lines with the coordinates
# packet section 5.8's median rule admitted (analysis/b54_sweep_2026-11-10.md).
B54_CONFIG = SURFACES / "config_b54.json"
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
# The clock: fitted on a surface of its own (d1), so on no other.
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


def surface_text(parameters: list[tuple[str, int, int, int]], defaults: dict[str, int] | None = None) -> str:
    """The JSON of a surface. `defaults` are the engine's own values; one that is
    not the seed is stated, so that the tune proves it has the registered engine."""
    surface = {}
    for name, seed, minimum, maximum in parameters:
        surface[name] = {"value": seed, "min_value": minimum, "max_value": maximum,
                         "step": step_of(name, seed, minimum, maximum)}
        if defaults and defaults[name] != seed:
            surface[name]["engine_default"] = defaults[name]
    return json.dumps(surface, indent=4) + "\n"


RULE7C_SURFACES = ("head", "core", "b3", "b4", "b5", "b67", "c6", "c85", "d1")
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


def head_parameters(text: str, surface: str = "head") -> list[tuple[str, int, int, int]]:
    """A surface's X lines at the seeds the head runs, its lines' defaults.
    "head" is the core, B3, B4 and B5 tables."""
    tables = {
        "core": parse_parameters(text, core=True), "b3": parse_parameters(text, b3=True),
        "b4": parse_parameters(text, b4=True), "b5": parse_parameters(text, b5=True),
    }
    chosen = [p for table in ("core", "b3", "b4", "b5") for p in tables[table]] if surface == "head" else tables[surface]
    return chosen


def render_all(text: str) -> dict[pathlib.Path, str]:
    """The surfaces the search header alone decides."""
    return {
        CONFIG: surface_text(parse_parameters(text)),
        CORE_CONFIG: surface_text(parse_parameters(text, core=True)),
        B3_CONFIG: surface_text(parse_parameters(text, b3=True)),
        B33_CONFIG: surface_text(b33_parameters(text)),
        B4_CONFIG: surface_text(parse_parameters(text, b4=True)),
        B46_CONFIG: surface_text(b46_parameters(text)),
        B5_CONFIG: surface_text(parse_parameters(text, b5=True)),
        B54_CONFIG: surface_text(b54_parameters(text)),
    }


def render_rule7c(surface: str, directory: pathlib.Path) -> dict[pathlib.Path, str]:
    """One tune's surface, and for the clock's the options both arms hold."""
    read = lambda path: path.read_text(encoding="utf-8")  # noqa: E731
    config = directory / f"config_{surface}.json"
    if surface == "d1":
        chosen, held = d1_parameters(read(HEADER), read(D1_SURFACE))
        defaults = {name: values[0] for name, values in clock_options(read(HEADER)).items()}
        return {config: surface_text(chosen, defaults),
                directory / "fixed_d1.json": json.dumps(dict(held), indent=4) + "\n"}
    if surface == "b67":
        parameters = b67_parameters(read(HEADER), read(LITERALS), read(B67_SURFACE))
    elif surface == "c85":
        parameters = c85_parameters(read(HEADER), read(LITERALS), read(EVAL_STRUCTURE), read(EVAL_PARAMS_HEADER),
                                    read(C85_SURFACE))
    elif surface == "c6":
        parameters = c6_parameters(read(EVAL_STRUCTURE), read(EVAL_PARAMS_HEADER))
    else:
        parameters = head_parameters(read(HEADER), surface)
    return {config: surface_text(parameters)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="write nothing; fail when a surface is not current")
    parser.add_argument("--rule7c", choices=RULE7C_SURFACES, metavar="SURFACE", help=", ".join(RULE7C_SURFACES))
    parser.add_argument("--output-dir", type=pathlib.Path, default=SURFACES)
    args = parser.parse_args(argv)
    try:
        outputs = render_rule7c(args.rule7c, args.output_dir) if args.rule7c \
            else render_all(HEADER.read_text(encoding="utf-8"))
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    if args.check:
        stale = [path for path, wanted in outputs.items()
                 if not path.is_file() or path.read_text(encoding="utf-8") != wanted]
        for path in stale:
            print(f"stale or missing: {path}", file=sys.stderr)
        if not stale:
            print(f"{len(outputs)} surfaces current")
        return 1 if stale else 0
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
