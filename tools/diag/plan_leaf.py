#!/usr/bin/env python3
"""Print what a session reads in docs/PLAN.md for one leaf, and nothing else.

    python tools/diag/plan_leaf.py              # the next open leaf
    python tools/diag/plan_leaf.py F.2.4        # that leaf or step
    python tools/diag/plan_leaf.py --where      # line ranges only

AGENTS.md, *Token-efficient execution*, asks for the selected leaf's entry
with the lead text of its parent step and its phase, never the whole phase.
This prints those, with the note above the active workflow register and the
leaf's row in it, each under its line range so that it can be cited or edited.
PLAN's structure is read with check_roadmap.py's own patterns.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_roadmap  # noqa: E402

PLAN = Path(__file__).resolve().parents[2] / "docs" / "PLAN.md"


@dataclass(frozen=True)
class Part:
    title: str
    first: int  # 1-based, inclusive
    last: int


def trimmed(lines: list[str], title: str, start: int, end: int) -> Part | None:
    """Lines [start, end), 0-based, without blank ends; None when nothing is left."""
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return Part(title, start + 1, end) if end > start else None


def parts(text: str, plan: check_roadmap.Checklist, key: str | None) -> tuple[str, list[Part]]:
    """The leaf's identifier and the parts of PLAN to read for it, in file order."""
    lines = text.splitlines()
    if key is None:
        ordered = check_roadmap.ordered_open_leaves(plan)
        if not ordered:
            raise ValueError("no open leaf in PLAN")
        key = ordered[0]
    if key not in plan.items:
        raise ValueError(f"{key} is not a step in PLAN; a closed one is in docs/archive/ or docs/HISTORY.md")
    steps: dict[str, int] = {}
    stops = []  # every heading and step line: where the text above it ends
    for i, line in enumerate(lines):
        match = check_roadmap.ITEM.match(line)
        if match:
            steps[match.group("id")] = i
        if match or line.startswith("#"):
            stops.append(i)

    def next_stop(i: int) -> int:
        return next((s for s in stops if s > i), len(lines))

    def entry_end(step: str) -> int:
        """The first heading or step after `step` that is not one of its sub-steps."""
        inside = {i for other, i in steps.items() if other.startswith(step + ".")}
        return next((s for s in stops if s > steps[step] and s not in inside), len(lines))

    found: list[Part | None] = []
    heading = next((i for i, line in enumerate(lines)
                    if line.startswith("#") and check_roadmap.REGISTER_HEADING in line.lower()), None)
    if heading is not None:
        table = [i for i in range(heading, next_stop(heading)) if lines[i].startswith("|")]
        found.append(trimmed(lines, "Register note", heading + 1, table[0] if table else next_stop(heading)))
        for i in table:
            row = check_roadmap.REGISTER_ROW.match(lines[i])
            if row and row.group("id") == key:
                found.append(Part("Register row", i + 1, i + 1))
    phase = max(i for i, line in enumerate(lines[:steps[key]]) if check_roadmap.PHASE_HEADING.match(line))
    found.append(trimmed(lines, "Phase lead", phase, next_stop(phase)))
    pieces = key.split(".")
    for depth in range(2, len(pieces)):
        parent = ".".join(pieces[:depth])
        if parent in steps:
            found.append(trimmed(lines, f"Lead of {parent}", steps[parent], next_stop(steps[parent])))
    found.append(trimmed(lines, f"Step {key}", steps[key], entry_end(key)))
    return key, [p for p in found if p is not None]


def render(text: str, key: str, found: list[Part], where: bool) -> str:
    lines = text.splitlines()
    out = [f"# {key}: what to read in docs/PLAN.md"]
    for part in found:
        body = lines[part.first - 1:part.last]
        size = sum(len(line.encode("utf-8")) + 1 for line in body)
        out.append(("" if where else "\n") + f"== {part.title} -- docs/PLAN.md:{part.first}-{part.last} ({size:,} bytes)")
        if not where:
            out += body
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", nargs="?", help="a step of an open phase, such as F.2.4; default, the next open leaf")
    parser.add_argument("--where", action="store_true", help="print the line ranges without the text")
    parser.add_argument("--plan", type=Path, default=PLAN)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # a redirected Windows stream is not UTF-8
    try:
        text = args.plan.read_text(encoding="utf-8")
        key, found = parts(text, check_roadmap.checklist(args.plan), args.step)
    except (OSError, ValueError) as error:
        print(f"plan_leaf: {error}", file=sys.stderr)
        return 1
    print(render(text, key, found, args.where))
    return 0


if __name__ == "__main__":
    sys.exit(main())
