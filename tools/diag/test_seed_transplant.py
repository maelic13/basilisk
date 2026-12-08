#!/usr/bin/env python3
"""Tests for seed_transplant.py: only the named families move, the families cover what their
evaluation functions read, and the refusals."""

from __future__ import annotations

import pathlib
import re
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import seed_transplant as tool  # noqa: E402

HEADER = (REPO / "src" / "eval_rb_params.h").read_text(encoding="utf-8")


def shifted(header_text: str, by: int) -> str:
    """The header with every scalar and one-dimensional initializer's values raised by `by`."""
    def bump(match: re.Match) -> str:
        return match.group(1) + re.sub(r"-?\d+", lambda m: str(int(m.group()) + by), match.group(2)) + ";"
    return re.sub(r"(\bint\s+[a-z0-9_]+\s*(?:\[\d+\])?\s*=\s*)([^;\[]*?);", bump, header_text)


def members_read_by(path: str, function: str) -> set[str]:
    """The registry members a function's body names, from its definition to the next top-level one.
    The relational tables' own lines are left out: the tool moves the registry without them."""
    text = (REPO / path).read_text(encoding="utf-8")
    text = re.sub(r"#ifdef BASILISK_EVAL_RELATIONAL\n.*?#endif\n", "", text, flags=re.S)
    start = re.search(r"\n[A-Za-z].*\b%s\s*\(" % re.escape(function), text)
    if start is None:
        raise AssertionError(f"no {function} in {path}")
    rest = text[start.end():]
    end = re.search(r"\n(?:template|inline|static)\b", rest)
    body = rest[:end.start()] if end else rest
    members = dict((member, name) for name, member in re.findall(r"X\(\s*([A-Za-z0-9_]+)\s*,\s*([a-z0-9_]+)", HEADER))
    return {members[member] for member in members if re.search(r"\.%s\b" % re.escape(member), body)}


class Transplant(unittest.TestCase):
    def test_only_the_named_family_moves(self) -> None:
        donor = shifted(HEADER, 1000)
        vector, moved = tool.transplant(HEADER, donor, ["passers"])
        _, current = tool.vector_of(HEADER)
        changed = {name for (name, _, value), (_, _, old) in zip(vector, current) if value != old}
        self.assertEqual(changed, set(tool.FAMILIES["passers"]))
        self.assertEqual(sum(moved.values()), sum(1 for name, _, _ in current if name in changed))
        self.assertTrue(all(value == old + 1000 for (name, _, value), (_, _, old) in zip(vector, current)
                            if name in changed))

    def test_two_families_move_together_and_nothing_else(self) -> None:
        vector, _ = tool.transplant(HEADER, shifted(HEADER, 7), ["passers", "king"])
        _, current = tool.vector_of(HEADER)
        changed = {name for (name, _, value), (_, _, old) in zip(vector, current) if value != old}
        self.assertEqual(changed, set(tool.FAMILIES["passers"]) | set(tool.FAMILIES["king"]))

    def test_the_same_header_moves_nothing(self) -> None:
        vector, moved = tool.transplant(HEADER, HEADER, ["king"])
        self.assertEqual(vector, tool.vector_of(HEADER)[1])
        self.assertEqual(sum(moved.values()), 0)

    def test_the_families_are_what_their_functions_read(self) -> None:
        self.assertEqual(members_read_by("src/eval_rb_threats.h", "passer_terms"), set(tool.FAMILIES["passers"]))
        king = (members_read_by("src/eval_rb_king.h", "king_terms") | members_read_by("src/eval_rb_pawns.h", "shelter")
                | members_read_by("src/eval_rb_pawns.h", "king_pawns") | {"KingAttackWeight"})
        self.assertEqual(king, set(tool.FAMILIES["king"]))

    def test_refusals(self) -> None:
        with self.assertRaises(tool.Refused):
            tool.transplant(HEADER, HEADER, ["mobility"])
        with self.assertRaises(tool.Refused):
            renamed = HEADER.replace("X(Tempo,", "X(Tempi,")
            self.assertNotEqual(renamed, HEADER)
            tool.transplant(HEADER, renamed, ["king"])


if __name__ == "__main__":
    unittest.main()
