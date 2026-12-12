#!/usr/bin/env python3
"""Tests for term_ablation.py: which slots are a term, what is zeroed, and the bound's sides."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import term_ablation as ta  # noqa: E402

PARAMS = [("MgVal", 1, 139), ("PstEgPawn", 3, 7), ("DoubledMg", 0, -5), ("DoubledEg", 0, -9),
          ("KdNoQueen", 0, 1002), ("SpaceWeight", 0, 4)]


class Terms(unittest.TestCase):
    def test_halves_are_one_term_and_the_gauge_is_none(self) -> None:
        self.assertEqual(ta.term_of("DoubledMg"), ta.term_of("DoubledEg"))
        for group in ("MgVal", "EgVal", "PstMgKing", "PstEgPawn", "KdNoQueen"):
            self.assertIsNone(ta.term_of(group))

    def test_only_the_named_term_is_zeroed(self) -> None:
        text = ta.vector_text(PARAMS, frozenset(["Doubled"]), "# schema")
        self.assertEqual(text.splitlines(), ["# schema", "MgVal 1 139", "PstEgPawn 3 7", "DoubledMg 0 0",
                                             "DoubledEg 0 0", "KdNoQueen 0 1002", "SpaceWeight 0 4"])

    def test_the_listing_is_read_past_its_header(self) -> None:
        self.assertEqual(ta.parse_params("index\tgroup\tsub\tseed\n0\tMgVal\t0\t0\n"), [("MgVal", 0, 0)])
        with self.assertRaises(ta.Refused):
            ta.parse_params("index\tgroup\tsub\tseed\n")


class Bound(unittest.TestCase):
    def setUp(self) -> None:
        self.rng = np.random.default_rng(1)
        self.starts = np.repeat([f"s{i}" for i in range(2000)], 5)

    def test_a_costly_term_is_kept_and_a_cheap_one_convicted(self) -> None:
        bootstrap = ta.Bootstrap(self.starts, 400)
        noise = self.rng.normal(0, 1e-5, len(self.starts))
        for shift, want in ((1e-4, "kept"), (-1e-4, "low-information"), (0.0, "low-information")):
            mean, low, high = bootstrap.read(noise + shift)
            self.assertLess(low, mean)
            self.assertLess(mean, high)
            self.assertEqual(ta.verdict({"high": high, "moved_rows": 9}, 5e-6), want)

    def test_a_term_nothing_moves_is_dead(self) -> None:
        self.assertEqual(ta.verdict({"high": 0.0, "moved_rows": 0}, 5e-6), "dead")


if __name__ == "__main__":
    unittest.main()
