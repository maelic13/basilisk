#!/usr/bin/env python3
"""Tests for read_test_split.py on made-up corpora and a made-up tuner: the
verdict on a better and a worse candidate, starts as the unit, and every
refusal that must come before a claim.

    python tools/texel/test_read_test_split.py
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import claim_test  # noqa: E402
import read_test_split as rt  # noqa: E402

FEN = "4k3/4p3/8/8/8/8/4P3/4K3 w - - 0 1"
K_EG, K_MG = 3.0, 1.0


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


class Read(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.better = {"validation": 40.0, "test": 40.0}   # units toward the result, by split
        self.scored: list[str] = []
        self.corpora = {name: self.corpus(name) for name in ("C", "D")}
        self.run = self.root / "fit"
        (self.run / "bake").mkdir(parents=True)
        (self.run / "seed.txt").write_text("base", encoding="utf-8")
        (self.run / "fitted.txt").write_text("candidate", encoding="utf-8")
        self.tuner = self.root / "tuner.exe"
        self.tuner.write_bytes(b"tuner")
        patch = mock.patch.object(rt.pc, "dump", self.dump)
        patch.start()
        self.addCleanup(patch.stop)
        self.record()

    def corpus(self, name: str) -> Path:
        where = self.root / name
        where.mkdir()
        output = {}
        for split in ("validation", "test"):
            lines = [f"# basilisk-texel-rows-v1 {split}", "fen,result,game_id,start_id,ply,phase"]
            for start in range(200):
                result = (1.0, 0.5, 0.0)[start % 3]
                lines += [f"{FEN},{result},{name}{start:015x},{name}{start:015x},{10 + r},{r}" for r in range(3)]
            path = where / f"{split}.csv"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            output[split] = {"file": path.name, "rows": 600, "sha256": digest(path)}
        (where / "manifest.json").write_text(json.dumps({"schema": claim_test.SCHEMA, "output": output}), encoding="utf-8")
        return where

    def dump(self, tuner, vector, rows, out):
        """The base scores every row 0; the candidate leans toward its result."""
        self.scored.append(f"{rows.parent.name}/{rows.stem}")
        lean = self.better[rows.stem] if vector.read_text(encoding="utf-8") == "candidate" else 0.0
        with out.open("w", encoding="utf-8") as target:
            for number, (result, _, _) in rt.load_rows(rows).items():
                target.write(f"{number} {lean * (2 * result - 1)} 0\n")

    def record(self, **change):
        losses = []
        for lean in (0.0, self.better["validation"]):
            total = []
            for corpus in self.corpora.values():
                rows = rt.load_rows(corpus / "validation.csv").values()
                total += [(r - 1 / (1 + np.exp(-(K_EG + (K_MG - K_EG) * p / 24) * lean * (2 * r - 1) / 400))) ** 2
                          for r, p, _ in rows]
            losses.append(float(np.mean(total)))
        run = {"K": f"{K_EG},{K_MG}", "corpora": {n: {"dir": str(c)} for n, c in self.corpora.items()},
               "seed_loss": {"loss": losses[0]}, "final_loss": {"loss": losses[1]}, "played_hash_final": "abc",
               "fitted_sha256": digest(self.run / "fitted.txt"), **change}
        (self.run / "run.json").write_text(json.dumps(run), encoding="utf-8")
        (self.run / "bake" / "run.json").write_text(json.dumps({"played_hash_baked": "abc", "bench_baked": 1}),
                                                    encoding="utf-8")

    def read(self, *extra) -> tuple[int, str]:
        out = self.root / f"out{len(list(self.root.glob('out*')))}"
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = rt.main(["--run", str(self.run), "--tuner", str(self.tuner), "--out", str(out), *extra])
        return code, said.getvalue()

    def claimed(self) -> list[str]:
        return [n for n, c in self.corpora.items() if (c / claim_test.CLAIM).exists()]

    def refused(self, why: str, *extra):
        before = self.claimed()
        code, said = self.read(*extra)
        self.assertEqual(code, 2, said)
        self.assertIn(why, said)
        self.assertEqual(self.claimed(), before)
        self.assertNotIn("C/test", self.scored)
        self.assertNotIn("D/test", self.scored)

    def test_a_better_candidate_passes_and_claims_both(self):
        code, said = self.read()
        self.assertEqual(code, 0, said)
        self.assertIn("PASS", said)
        self.assertEqual(self.claimed(), ["C", "D"])
        claim = json.loads((self.corpora["C"] / claim_test.CLAIM).read_text(encoding="utf-8"))
        self.assertEqual(claim["candidate"], digest(self.run / "fitted.txt"))

    def test_a_candidate_worse_on_the_test_split_is_held(self):
        self.better["test"] = -40.0
        code, said = self.read()
        self.assertEqual(code, 1, said)
        self.assertIn("HOLD", said)

    def test_no_change_is_held(self):
        self.better["test"] = 0.0
        self.assertEqual(self.read()[0], 1)

    def test_a_rehearsal_claims_and_reads_nothing(self):
        code, said = self.read("--rehearse")
        self.assertEqual(code, 0, said)
        self.assertEqual(self.claimed(), [])
        self.assertEqual(set(self.scored), {"C/validation", "D/validation"})

    def test_a_second_read_is_refused(self):
        self.assertEqual(self.read()[0], 0)
        self.scored.clear()
        self.refused("already claimed")

    def test_one_claimed_corpus_leaves_the_other_unclaimed(self):
        with contextlib.redirect_stdout(io.StringIO()):
            claim_test.claim(self.corpora["D"], "another", "another")
        self.refused("already claimed")
        self.assertEqual(self.claimed(), ["D"])

    def test_other_validation_losses_stop_before_the_claim(self):
        self.record(final_loss={"loss": 0.2})
        self.refused("nothing was claimed")

    def test_an_unbaked_run_is_refused(self):
        (self.run / "bake" / "run.json").unlink()
        self.refused("not baked")

    def test_another_vector_is_refused(self):
        self.record(fitted_sha256="0" * 64)
        self.refused("not the vector the fit wrote")


class Pooled(unittest.TestCase):
    def part(self, gain, start):
        gain = np.asarray(gain, float)
        return {"base": gain + 0.5, "candidate": np.full(len(gain), 0.5), "start": np.asarray(start)}

    def test_the_bound_is_the_change_less_its_deviation(self):
        rng = np.random.default_rng(3)
        n = 4000
        gain = 0.01 + rng.normal(0, 0.1, n)
        out = rt.pooled({"C": self.part(gain, [f"{i}" for i in range(n)])})
        self.assertAlmostEqual(out["change"], gain.mean(), places=12)
        self.assertAlmostEqual(out["sd"] / (gain.std(ddof=1) / n ** 0.5), 1.0, delta=0.05)
        self.assertAlmostEqual(out["bound"], out["change"] - 1.645 * out["sd"], places=12)

    def test_rows_of_one_start_are_one_draw(self):
        """Nine copies of a start's row say no more than one, in one corpus or over two."""
        rng = np.random.default_rng(4)
        gain, start = rng.normal(0, 0.1, 900), [f"{i}" for i in range(900)]
        once = rt.pooled({"C": self.part(gain, start)})
        copies = rt.pooled({"C": self.part(np.repeat(gain, 9), np.repeat(start, 9))})
        both = rt.pooled({"C": self.part(gain, start), "D": self.part(gain, start)})
        self.assertAlmostEqual(copies["sd"], once["sd"], places=12)
        self.assertAlmostEqual(both["sd"], once["sd"], places=12)
        self.assertEqual(both["starts"], 900)

    def test_it_is_reproducible(self):
        gain = np.random.default_rng(5).normal(0, 1, 50)
        parts = {"C": self.part(gain, [f"{i}" for i in range(50)])}
        self.assertEqual(rt.pooled(parts), rt.pooled(parts))

    def test_dumps_of_other_rows_are_refused(self):
        rows = {1: (1.0, 0, "a"), 2: (0.0, 0, "b")}
        one, two = (np.array([1, 2]), np.zeros(2)), (np.array([1, 3]), np.zeros(2))
        for base, candidate in ((one, two), (two, two), ((np.array([1, 1]), np.zeros(2)),) * 2):
            with self.assertRaises(rt.Refused):
                rt.errors(rows, base, candidate, 3.0, 1.0)


if __name__ == "__main__":
    unittest.main()
