#!/usr/bin/env python3
"""Tests for relational_build.py: the engine's relational tables count what
relational.py counts, and a wrong count is caught.

    python tools/texel/test_relational_build.py

Needs a basilisk-texel built with EVAL_RELATIONAL=ON, named by the
BASILISK_TEXEL_RELATIONAL environment variable, and is skipped without it.
"""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import relational as rel  # noqa: E402
import relational_build as build  # noqa: E402
import surface  # noqa: E402
import test_relational as hand  # noqa: E402


@unittest.skipUnless(os.environ.get("BASILISK_TEXEL_RELATIONAL"),
                     "BASILISK_TEXEL_RELATIONAL names no tuner with the relational tables")
class AgainstTheEngine(unittest.TestCase):
    tuner = Path(os.environ.get("BASILISK_TEXEL_RELATIONAL", ""))

    def compare(self, fens, families=None, weigh=None) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            rows, tail_path = hand.Rows().rows_file(Path(tmp), fens), Path(tmp) / "t"
            rel.run_tuner(self.tuner, "--dump-tail", str(rows), str(tail_path))
            tail = np.fromfile(tail_path, rel.TAIL)
            chosen = families or {fid: rel.FAMILIES[fid] for fid in build.TABLES}
            counts = {fid: build.count_with(f, rows, tail["line"]) for fid, f in chosen.items()}
            text = io.StringIO()
            with contextlib.redirect_stdout(text):
                bad = build.compare(self.tuner, rows, counts, tail, chosen, weigh(tail) if weigh else None)
        return bad, text.getvalue()

    def test_the_engine_counts_the_same_cells(self):
        fens = hand.random_fens(600, seed=21) + [fen for fid in build.TABLES for fen, _ in hand.BY_HAND[fid]]
        bad, text = self.compare(fens)
        self.assertEqual(bad, 0, text)

    def test_a_cell_one_file_over_is_caught(self):
        bad, text = self.compare(hand.random_fens(300, seed=22), {"F11": build.one_file_over()})
        self.assertEqual(bad, 2, text)

    def test_a_table_after_the_second_exit_is_caught(self):
        bad, text = self.compare(hand.random_fens(1500, seed=25), {"F15": rel.FAMILIES["F15"]},
                                 build.after_the_second_exit)
        self.assertEqual(bad, 2, text)

    def test_the_manifest_is_the_registrys(self):
        rows = surface.classify(surface.registry(self.tuner))
        self.assertEqual(surface.manifest_for(rows), surface.RELATIONAL_MANIFEST)
        self.assertEqual([r.cells() for r in rows],
                         [r.cells() for r in surface.read_manifest(surface.RELATIONAL_MANIFEST)])

    def test_the_model_reproduces_the_engine_at_nonzero_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            vector = Path(tmp) / "vector.txt"
            self.assertEqual(build.random_vector(self.tuner, vector, 23), 1884)
            rows = hand.Rows().rows_file(Path(tmp), hand.random_fens(600, seed=24))
            self.assertIsNone(build.verify(self.tuner, rows, vector))
            # At the compiled values nothing moves, and the check says so.
            still = Path(tmp) / "still.txt"
            import bake
            slots = rel.slot_table(self.tuner)
            still.write_text(bake.format_vector(slots, bake.vector_hash(slots)), encoding="utf-8", newline="\n")
            self.assertIn("nothing was checked", build.verify(self.tuner, rows, still))


if __name__ == "__main__":
    unittest.main()
