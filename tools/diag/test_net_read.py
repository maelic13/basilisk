#!/usr/bin/env python3
"""Tests for net_read.py: the sample's draw, the labelling run against a small
engine written here (its stop and its resume included), the refusals that keep
labels out of a fit, and the two reads on rows whose answer is planted.

    python tools/diag/test_net_read.py

The fit tools' own refusal of a labels file needs the traced tuner, named by the
BASILISK_TEXEL environment variable, and is skipped without it.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools" / "texel")]

import net_read as nr  # noqa: E402
import relational as rel  # noqa: E402
import relational_screen as rs  # noqa: E402
import test_relational_screen as rows_of  # noqa: E402

# An engine that answers from the position's text: a bound first, then an exact
# score, then a later bound that must not be read.
FAKE = '''
import sys, zlib
fen, shown = "", False
for line in sys.stdin:
    line = line.strip()
    if line == "uci":
        print("option name Threads type spin default 1\\n" + WDL + "uciok", flush=True)
    elif line == "isready": print("readyok", flush=True)
    elif line.startswith("setoption name UCI_ShowWDL value true"): shown = True
    elif line.startswith("position fen "): fen = line[13:]
    elif line.startswith("go nodes "):
        if "DIE" in fen: sys.exit(3)
        w = zlib.crc32(fen.encode()) % 700
        if shown:
            print("info depth 1 score cp 5 lowerbound wdl 1000 0 0 nodes 10 pv a2a3")
            print(f"info depth 2 score cp 5 wdl {w} 300 {700 - w} nodes 20 pv a2a3")
            print("info depth 3 score cp 9 upperbound wdl 0 0 1000 nodes 30 pv a2a3")
        print("bestmove a2a3", flush=True)
    elif line == "quit": break
'''
WDL_OPTION = 'WDL = "option name UCI_ShowWDL type check default false\\n"\n'


def fake_engine(directory: Path, wdl: bool = True) -> Path:
    path = directory / ("engine.py" if wdl else "old_engine.py")
    path.write_text((WDL_OPTION if wdl else 'WDL = ""\n') + FAKE, encoding="utf-8")
    return path


FENS = ["4k3/8/8/8/8/8/4P3/4K3 w - - 0 1", "4k3/8/8/8/8/8/4P3/4K3 b - - 0 1",
        "4k3/4p3/8/8/8/8/8/4K3 w - - 0 1", "4k3/4p3/8/8/8/8/8/4K3 b - - 0 1"]


MIDDLE = "r1bq1rk1/ppp2ppp/2np1n2/2b1p3/2B1P3/2NP1N2/PPP2PPP/R1BQ1RK1"   # served by the evaluation, not a verdict


def write_sample(out: Path, fens: list[str]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    lines = [f"# {nr.SAMPLE_SCHEMA}", "id,sample,corpus,line,start_id,nodes,fen"]
    lines += [f"{i},{'S1' if i % 2 else 'S2'},C,{i + 3},{i:016x},100,{fen}" for i, fen in enumerate(fens)]
    (out / "sample.csv").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    (out / "sample.json").write_text(json.dumps(
        {"schema": nr.SAMPLE_SCHEMA, "sample_sha256": rel.sha256_file(out / "sample.csv")}), encoding="utf-8")


class Draw(unittest.TestCase):
    corpora = {c: {s: [100 * s + i for i in range(1 + (s + shift) % 4)] for s in range(400)}
               for c, shift in (("C", 0), ("D", 0))}
    samples = (("S1", 50, 1, 200000), ("S2", 60, 2, 25000))

    def test_every_start_is_in_one_sample_and_both_corpora(self):
        drawn = nr.draw(self.corpora, self.samples)
        self.assertEqual(len(drawn), 50 * 2 + 60 * 4)
        starts = {name: {d[2] for d in drawn if d[0] == name} for name in ("S1", "S2")}
        self.assertEqual([len(starts["S1"]), len(starts["S2"])], [50, 60])
        self.assertFalse(starts["S1"] & starts["S2"])
        for name, _, per_game, nodes in self.samples:
            for start in starts[name]:
                for corpus in self.corpora:
                    mine = [d for d in drawn if d[:3] == (name, corpus, start)]
                    self.assertEqual(len({d[3] for d in mine}), per_game)
                    self.assertTrue(all(d[3] in self.corpora[corpus][start] and d[4] == nodes for d in mine))

    def test_the_draw_is_the_seeds(self):
        drawn = nr.draw(self.corpora, self.samples)
        shuffled = {c: dict(reversed([(s, lines[::-1]) for s, lines in rows.items()]))
                    for c, rows in self.corpora.items()}
        self.assertEqual(nr.draw(shuffled, self.samples), drawn)

    def test_too_few_starts_are_refused(self):
        with self.assertRaises(nr.Refused):
            nr.draw(self.corpora, (("S1", 401, 1, 1),))


class Wdl(unittest.TestCase):
    def test_the_last_exact_score_is_read(self):
        lines = ["info depth 1 score cp 1 wdl 100 800 100 nodes 1", "info depth 2 score cp 1 wdl 200 700 100 nodes 2",
                 "info depth 3 score cp 1 upperbound wdl 0 0 1000 nodes 3", "info string wdl is fun"]
        self.assertEqual(nr.last_wdl(lines[:3], "x"), (200, 700, 100))
        for bad in ([], ["info depth 3 score cp 1 nodes 3"], ["info depth 1 score cp 1 wdl 500 500 500 nodes 1"],
                    ["info depth 3 score cp 1 lowerbound wdl 0 0 1000 nodes 3"]):
            with self.assertRaises(nr.Refused):
                nr.last_wdl(bad, "x")

    def test_whites_view(self):
        self.assertAlmostEqual(nr.white_score(FENS[0], 600, 300, 100), 0.75)
        self.assertAlmostEqual(nr.white_score(FENS[1], 600, 300, 100), 0.25)


class Labelling(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "netread"
        self.engine = fake_engine(Path(self.tmp.name))
        self.command, nr.command_for = nr.command_for, lambda engine: [sys.executable, "-I", str(engine)]

    def tearDown(self):
        nr.command_for = self.command
        self.tmp.cleanup()

    def label(self, engine=None, dry_run=0) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return nr.cmd_label(argparse.Namespace(out=self.out, engine=engine or self.engine, jobs=3, dry_run=dry_run))

    def test_a_run_labels_every_row(self):
        write_sample(self.out, FENS * 5)
        self.assertEqual(self.label(), 0)
        labels = nr.read_labels(self.out / "labels.csv")
        self.assertEqual(sorted(labels), list(range(20)))
        for i, fen in enumerate(FENS):
            w = zlib.crc32(fen.encode()) % 700
            self.assertAlmostEqual(labels[i], nr.white_score(fen, w, 300, 700 - w), places=6)
        self.assertTrue(json.loads((self.out / "labels.json").read_text())["finished"])

    def test_a_stopped_run_goes_on_where_it_was(self):
        write_sample(self.out, FENS * 5)
        self.label()
        path = self.out / "labels.csv"
        whole = nr.read_labels(path)
        text = path.read_text(encoding="utf-8").split("\n")
        # Stopped after six rows, the seventh cut short.
        path.write_text("\n".join(text[:8]) + "\n" + text[8][:5], encoding="utf-8", newline="\n")
        self.assertEqual(len(nr.read_labels(path)), 6)
        kept = path.read_text(encoding="utf-8").split("\n")[:8]
        self.assertEqual(self.label(), 0)
        self.assertEqual(nr.read_labels(path), whole)
        self.assertEqual(path.read_text(encoding="utf-8").split("\n")[:8], kept)

    def test_another_engine_does_not_go_on(self):
        write_sample(self.out, FENS)
        self.label()
        other = Path(self.tmp.name) / "other.py"
        other.write_text(self.engine.read_text(encoding="utf-8") + "# another\n", encoding="utf-8")
        with self.assertRaisesRegex(nr.Refused, "another engine"):
            self.label(other)

    def test_a_dying_engine_or_one_without_wdl_is_an_error(self):
        write_sample(self.out, [*FENS, "DIE w"])
        with self.assertRaises(nr.Refused):
            self.label()
        self.assertFalse(json.loads((self.out / "labels.json").read_text())["finished"])
        with self.assertRaisesRegex(nr.Refused, "UCI_ShowWDL"):
            nr.Engine([sys.executable, "-I", str(fake_engine(Path(self.tmp.name), wdl=False))])

    def test_a_dry_run_is_kept_apart(self):
        write_sample(self.out, FENS * 5)
        self.assertEqual(self.label(dry_run=8), 0)
        self.assertFalse((self.out / "labels.csv").exists())
        self.assertEqual(len(nr.read_labels(self.out / "dry-run" / "labels.csv")), 8)

    def test_a_changed_sample_is_refused(self):
        write_sample(self.out, FENS)
        with (self.out / "sample.csv").open("a", encoding="utf-8") as f:
            f.write("9,S1,C,99,0,100,x\n")
        with self.assertRaises(nr.Refused):
            self.label()


class Refusals(unittest.TestCase):
    def test_the_labels_are_not_written_beside_a_corpus(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "results" / "netread"
            self.assertEqual(nr.check_out(good), good.resolve())
            corpus = Path(tmp) / "corpus" / "rows"
            corpus.mkdir(parents=True)
            (corpus / "manifest.json").write_text("{}", encoding="utf-8")
            bare = Path(tmp) / "bare"
            bare.mkdir()
            (bare / "train.csv").write_text("", encoding="utf-8")
            for bad in (corpus, corpus / "labels", bare, ROOT / "tools" / "texel" / "data" / "labels"):
                with self.assertRaises(nr.Refused):
                    nr.check_out(bad)

    @unittest.skipUnless(os.environ.get("BASILISK_TEXEL"), "BASILISK_TEXEL names no traced tuner")
    def test_the_fit_tools_refuse_a_network_column(self):
        tuner = str(Path(os.environ.get("BASILISK_TEXEL", "")).resolve())
        rows = ["# basilisk-texel-rows-v1 train", "fen,result,game_id,start_id,ply,phase",
                *(f"{MIDDLE} {side} - - 0 1,0.5,{i:016x},{i:016x},10,22" for i, side in enumerate("wb"))]
        labelled = [rows[0], rows[1] + ",white_expected_score", *(row + ",0.75" for row in rows[2:])]
        labels = [f"# {nr.LABEL_SCHEMA}: an engine's scores, for locating forms; never a fit's target", nr.LABEL_HEADER,
                  "0,S1,C,3,100,600,300,100,0.750000"]
        with tempfile.TemporaryDirectory() as tmp:
            for name, lines, readable in (("rows", rows, True), ("labelled", labelled, False), ("labels", labels, False)):
                path = Path(tmp) / f"{name}.csv"
                path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
                done = subprocess.run([tuner, "--dump-played", str(path), str(Path(tmp) / "x")], capture_output=True)
                self.assertEqual(done.returncode == 0, readable, name)


def labelled(rows: rs.Rows, score: np.ndarray) -> nr.Labelled:
    """Rows whose engine scores are the sigmoid of ``score``, without noise."""
    mover = np.where(np.random.default_rng(3).random(len(rows)) < 0.5, 1.0, -1.0)
    return nr.Labelled(None, rows, np.arange(len(rows)), rs.sigmoid(rows.k * (score + 12 * mover + 9)),
                       (rows.start % 3 == 0).astype(np.int64), mover, [])


class Reads(unittest.TestCase):
    """r's reading and the label column, on planted tables."""

    @classmethod
    def setUpClass(cls):
        rows = rows_of.make_rows(3000)
        rows.role = np.where(rows.role == rs.VALIDATION, 0, rows.role).astype(np.int8)
        cls.rows = rows
        cls.form = rs.family_design(rows_of.table("T", 6), rows_of.make_counts(rows, 6, 2), rows, min_rows=1, min_starts=1)
        cls.other = rs.family_design(rows_of.table("U", 6), rows_of.make_counts(rows, 6, 5), rows, min_rows=1, min_starts=1)
        cls.planted = 4 * np.array([60, -40, 0, 80, -90, 30, -50, 20, 70, 0, 40, -60], float)
        cls.truth = rows.played + cls.form.block(0, len(rows)).astype(float) @ cls.planted

    def test_the_baseline_takes_scale_side_to_move_and_white(self):
        x = labelled(self.rows, 1.4 * self.rows.played)
        offset = nr.baseline(x, self.rows, x.groups(True))
        np.testing.assert_allclose(offset, 1.4 * self.rows.played + 12 * x.mover + 9, atol=1e-4)

    def test_a_missing_form_explains_r_and_another_does_not(self):
        x = labelled(self.rows, 1.3 * self.truth)
        offset = nr.baseline(x, self.rows, x.groups(False))
        form, other = (nr.explained(x, d, offset) for d in (self.form, self.other))
        self.assertGreater(form.share, 0.9)
        self.assertGreater(form.share - rs.Z95 * form.sd, 0)
        self.assertLess(abs(other.share), 0.005)

    def test_a_label_fitted_table_is_scored_on_results(self):
        rows = self.rows
        rows.result = (np.random.default_rng(8).random(len(rows)) < rs.sigmoid(rows.k * self.truth)).astype(float)
        x = labelled(rows, 1.3 * self.truth)
        best = (rs.losses(rows) - rs.losses(rows, self.truth - rows.played)).mean()
        form, other = (nr.taught(x, d) for d in (self.form, self.other))
        self.assertGreater((rs.losses(rows) - form.loss).mean(), 0.95 * best)
        self.assertLess(abs((rs.losses(rows) - other.loss).mean()), 0.05 * best)
        # The engine's scale is 1.3 times the results', and the one number takes it out.
        for scale in form.scales:
            self.assertAlmostEqual(scale, 1 / 1.3, delta=0.05)
        # Over a control that already holds the form, the form adds nothing.
        control = rows_of.control_of(self.form)
        freed = nr.taught(x, control, strengths=(rs.CONTROL_PRIOR,))
        self.assertLess(abs((freed.loss - nr.taught(x, control, self.form).loss).mean()), 0.01 * best)

    def test_the_three_way_reading(self):
        self.assertEqual(nr.reading(True, False), "visible in results")
        self.assertEqual(nr.reading(False, True), "label-limited")
        self.assertEqual(nr.reading(False, False), "not shown label-limited at this sample")


if __name__ == "__main__":
    unittest.main()
