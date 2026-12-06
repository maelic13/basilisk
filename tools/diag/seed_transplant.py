#!/usr/bin/env python3
"""Write a parameter vector that takes whole evaluation families from another revision's header.

A test arm for a diagnostic match: the current `src/eval_rb_params.h` with
the slots of one or more families replaced by another revision's values,
the reference's seed for instance. The output is a tuner vector
(`basilisk-texel-vector-v2`) rooted at the current header, which
`tools/texel/bake.py` writes into the header. Nothing here is a fit, and an
arm built this way is not a release.

A family is the set of registry groups its evaluation function reads:

  passers  the passed-pawn terms (rank, file, both kings' distances, the path)
  king     the danger index and its knobs, the safe checks, the attackers'
           weights, the shelter and both storms, the king's distance to its
           pawns, and the flank terms

Every slot outside the named families keeps the current value, and the tool
refuses a registry that differs between the two headers or a family group
neither header has.

Usage:
  python tools/diag/seed_transplant.py --from-rev <revision> --family passers [--family king] --out <vector>
  python tools/texel/bake.py <vector>
"""

from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "texel"))
import bake  # noqa: E402

HEADER = "src/eval_rb_params.h"
FAMILIES = {
    "passers": ["PassedRankMg", "PassedRankEg", "PassedFileMg", "PassedFileEg", "PassedTheirKingEg",
                "PassedOurKingEg", "PassedOurKingNextEg", "PassedPathMg", "PassedPathEg"],
    "king": ["ShelterStrength", "UnblockedStorm", "BlockedStormMg", "BlockedStormEg", "KingPawnDistanceEg",
             "KingAttackWeight", "SafeCheck", "KdWeakRing", "KdUnsafeChecks", "KdBlockers", "KdKingAttacks",
             "KdFlankAttack", "KdNoQueen", "KdKnightDefender", "KdShelter", "KdFlankDefence", "KdOffset",
             "PawnlessFlankMg", "PawnlessFlankEg", "FlankAttacksMg", "FlankAttacksEg"],
}


class Refused(Exception):
    pass


def vector_of(header_text: str) -> tuple[list, list[tuple[str, int, int]]]:
    params = bake.parse_param_list(header_text)
    return params, bake.header_vector(header_text, params)


# The two king-danger knobs whose divisor C.6.2 moved from 8 to 64: a header
# says its divisor on the knob's line (`over 8` or `over 64`).
REGAUGED = {"KdFlankAttack": "kd_flank_attack", "KdShelter": "kd_shelter"}


def knob_divisor(header_text: str, member: str) -> int:
    match = re.search(rf"int {member} = -?\d+;\s*//[^\n]*?over (\d+)", header_text)
    if not match:
        raise Refused(f"the header does not say {member}'s divisor (`over 8` or `over 64`).")
    return int(match.group(1))


def regauged(current_text: str, donor_text: str, donor: list[tuple[str, int, int]]) -> list[tuple[str, int, int]]:
    """The donor's values in the current header's gauge: an older header's eighths times 8."""
    factor = {}
    for name, member in REGAUGED.items():
        have, give = knob_divisor(current_text, member), knob_divisor(donor_text, member)
        if have % give:
            raise Refused(f"{name}: the donor's divisor {give} does not divide the current {have}.")
        factor[name] = have // give
    return [(name, index, value * factor.get(name, 1)) for name, index, value in donor]


def transplant(current_text: str, donor_text: str, families: list[str]) -> tuple[list[tuple[str, int, int]], dict[str, int]]:
    """The current vector with the families' groups taken from the donor header, and the slots moved per group."""
    params, current = vector_of(current_text)
    donor_params, donor = vector_of(donor_text)
    donor = regauged(current_text, donor_text, donor)
    if params != donor_params:
        raise Refused("the two headers do not hold the same registry; a transplant needs the same slots in both.")
    names = {name for name, _, _ in params}
    groups = []
    for family in families:
        if family not in FAMILIES:
            raise Refused(f"unknown family {family!r}; known: {', '.join(FAMILIES)}.")
        missing = [group for group in FAMILIES[family] if group not in names]
        if missing:
            raise Refused(f"family {family} names groups the registry lacks: {', '.join(missing)}.")
        groups += FAMILIES[family]
    if len(set(groups)) != len(groups):
        raise Refused("a group is named by two families.")
    chosen = set(groups)
    moved = {group: 0 for group in groups}
    out = []
    for (name, index, value), (donor_name, donor_index, donor_value) in zip(current, donor):
        assert (name, index) == (donor_name, donor_index)
        if name in chosen:
            moved[name] += value != donor_value
            value = donor_value
        out.append((name, index, value))
    return out, moved


def header_at(revision: str) -> str:
    done = subprocess.run(["git", "-C", str(REPO), "show", f"{revision}:{HEADER}"], capture_output=True, text=True,
                          encoding="utf-8")
    if done.returncode != 0:
        raise Refused(f"no {HEADER} at revision {revision}: {done.stderr.strip()}")
    return done.stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--from-rev", required=True, help="the revision whose header gives the families' values")
    parser.add_argument("--family", action="append", required=True, choices=sorted(FAMILIES))
    parser.add_argument("--header", type=pathlib.Path, default=REPO / HEADER)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    args = parser.parse_args(argv)
    try:
        current_text = args.header.read_text(encoding="utf-8")
        vector, moved = transplant(current_text, header_at(args.from_rev), args.family)
    except Refused as refusal:
        print(refusal, file=sys.stderr)
        return 2
    root = bake.vector_hash(vector_of(current_text)[1])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(bake.format_vector(vector, root), encoding="utf-8", newline="\n")
    for group, count in moved.items():
        print(f"{group}: {count} slots moved")
    print(f"{sum(moved.values())} slots moved in {len(moved)} groups; vector {bake.vector_hash(vector)} written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
