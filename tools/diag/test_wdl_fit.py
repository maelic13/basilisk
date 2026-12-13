#!/usr/bin/env python3
"""Tests for tools/wdl_fit.py: the reader, the likelihood, the recovery of known constants, the check."""
from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

import chess
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import wdl_fit as wf  # noqa: E402

A = [-90.0, 300.0, -380.0, 320.0]
B = [10.0, 5.0, -30.0, 80.0]
SOURCE = ("constexpr double kWinRateA[4] = {%s};\nconstexpr double kWinRateB[4] = {%s};\n")

# One legal position for each of these materials, White to move with a spare king move.
BOARDS = {
    18: "4k3/8/8/8/8/8/8/QQK5 w - - 0 1", 22: "4k3/8/8/8/8/8/PPPP4/QQK5 w - - 0 1",
    28: "4k3/8/8/8/8/8/8/QQRRK3 w - - 0 1", 32: "4k3/8/8/8/8/8/PPPP4/QQRRK3 w - - 0 1",
    40: "4k3/8/8/8/8/8/PPPPPP2/QQRRNKB1 w - - 0 1", 46: "4k3/pppp4/8/8/8/8/PPPPP3/QQRRBKNN w - - 0 1",
    56: "r3k2r/pppp4/8/8/8/8/PPPPP3/QQRRBKNN w - - 0 1", 64: "r1nbk2r/pppp4/8/8/8/PP6/PPPPP3/QQRRBKNN w - - 0 1",
    78: "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
}


def game(white, black, result, fen, moves, **headers):
    head = {"Event": "t", "White": white, "Black": black, "Result": result, "SetUp": "1", "FEN": fen, **headers}
    return "\n".join(f'[{k} "{v}"]' for k, v in head.items()) + f"\n\n{moves} {result}\n\n"


def outcomes(rng, score, a, b):
    win, _, loss = wf.rates(score, a, b)
    draw = rng.random(len(score))
    return np.where(draw < win, 1, np.where(draw > 1.0 - loss, -1, 0))


class Temp(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return path


class Reader(Temp):
    START = chess.STARTING_FEN

    def read(self, text, *engines, **keywords):
        return wf.read_games([self.write("g.pgn", text)], engines or ("us",), **keywords)

    def test_each_side_reads_its_own_moves_and_the_result_from_its_side(self):
        text = (game("us", "them", "1-0", self.START, "1. e4 {s=30 d=9 t=1ms} e5 {s=-77 d=9 t=1ms} 2. Nf3 {s=41 d=9}")
                + game("them", "us", "1-0", self.START, "1. e4 {s=-5 d=9} e5 {s=-12 d=9} 2. Nf3 {s=6 d=9}"))
        rows = self.read(text)
        self.assertEqual(rows.score, [30, 41, -12])
        self.assertEqual(rows.outcome, [1, 1, -1])
        self.assertEqual(rows.material, [78, 78, 78])
        self.assertEqual((rows.games, rows.moves), (2, 3))

    def test_a_drawn_game_is_a_draw_for_both(self):
        rows = self.read(game("us", "us", "1/2-1/2", self.START, "1. e4 {s=3 d=1} e5 {s=-3 d=1}"))
        self.assertEqual(rows.outcome, [0, 0])
        self.assertEqual(rows.score, [3, -3])

    def test_two_named_engines_are_both_read_and_both_must_have_played(self):
        text = game("us", "them", "1-0", self.START, "1. e4 {s=30 d=9} e5 {s=-77 d=9} 2. Nf3 {s=41 d=9}")
        rows = self.read(text, "us", "them")
        self.assertEqual((rows.score, rows.outcome, rows.games), ([30, -77, 41], [1, -1, 1], 1))
        with self.assertRaisesRegex(wf.Refused, "other"):
            self.read(text, "us", "other")

    def test_the_material_is_the_position_before_the_move(self):
        fen = "4k3/8/8/3r4/8/8/8/QQ1RK3 w - - 0 1"          # the capture leaves 23
        rows = self.read(game("us", "them", "1-0", fen, "1. Rxd5 {s=900 d=1} Ke7 {s=-9 d=1}"))
        self.assertEqual(rows.material, [28])

    def test_what_is_left_out_is_counted(self):
        low = "4k3/8/8/8/8/8/8/Q3K3 w - - 0 1"              # 9, under the range
        text = (game("us", "them", "1-0", self.START,
                     "1. e4 {s=#5 d=9} e5 2. d4 {s=#-5 d=9} d5 3. c4 {s=10000 d=9} c5 4. b4 {s=-10000 d=9} b5 "
                     "5. g3 {d=9} g6 6. h3 {s=9999 d=9}")
                + game("us", "them", "1-0", low, "1. Qa4+ {s=700 d=9}")
                + game("us", "them", "*", self.START, "1. e4 {s=1 d=9}")
                + game("x", "them", "1-0", self.START, "1. e4 {s=1 d=9}"))
        rows = self.read(text)
        self.assertEqual(rows.score, [9999])
        self.assertEqual(rows.left_out, {"mate": 2, "known_win": 2, "material": 1, "no_score": 1, "no_result": 1})

    def test_the_two_games_of_an_opening_are_one_pair(self):
        one = "1. e4 {s=1 d=9}"
        rows = self.read(game("us", "a", "1-0", self.START, one, PairNumber=1)
                         + game("us", "a", "0-1", self.START, one, PairNumber=1)
                         + game("us", "a", "0-1", self.START, one, PairNumber=2)
                         + game("us", "b", "0-1", self.START, one, PairNumber=1))
        self.assertEqual(rows.pair, [0, 0, 1, 2])

    def test_a_name_that_never_played_and_a_broken_score_are_refused(self):
        text = game("us", "them", "1-0", self.START, "1. e4 {s=0.31 d=9}")
        for engine in ("basilisk", "us"):
            with self.assertRaises(wf.Refused):
                self.read(text, engine)

    def test_a_printed_score_turns_back_into_internal_units(self):
        fen, internal = BOARDS[32], 250
        a = float(np.polyval(A, 32 / 58))
        text = game("us", "them", "1-0", fen, f"1. Kf1 {{s={round(100 * internal / a)} d=9}}")
        rows = self.read(text, printed_with=(A, B))
        self.assertAlmostEqual(rows.score[0], internal, delta=a / 200 + 1e-9)


class Model(unittest.TestCase):
    def test_the_rates_are_stockfish_s_formula_and_sum_to_one(self):
        for v in (-900.0, -100.0, 0.0, 40.0, 300.0):
            win, draw, loss = (float(x) for x in wf.rates(v, 120.0, 45.0))
            self.assertAlmostEqual(win, 1 / (1 + np.exp((120 - v) / 45)), places=12)
            self.assertAlmostEqual(loss, 1 / (1 + np.exp((120 + v) / 45)), places=12)
            self.assertAlmostEqual(win + draw + loss, 1.0, places=12)
        self.assertAlmostEqual(float(wf.rates(120.0, 120.0, 45.0)[0]), 0.5, places=12)

    def test_the_likelihood_s_derivatives(self):
        rng = np.random.default_rng(3)
        score = rng.normal(0, 2, 400)
        likelihood = wf.Likelihood(score, outcomes(rng, score, 1.2, 0.8), rng.integers(0, 4, 400))
        at, h = np.array([1.1, 1.7]), 1e-5
        _, gradient, hessian = likelihood(*at)
        for i in range(2):
            e = np.eye(2)[i] * h
            up, down = likelihood(*(at + e)), likelihood(*(at - e))
            self.assertAlmostEqual((up[0] - down[0]) / (2 * h), gradient[i], delta=1e-4)
            for j in range(2):
                self.assertAlmostEqual((up[1][j] - down[1][j]) / (2 * h), hessian[i][j], delta=1e-3)

    def test_the_fit_does_not_depend_on_its_start(self):
        rng = np.random.default_rng(4)
        score = rng.normal(0, 250, 6000)
        outcome = outcomes(rng, score, 130.0, 60.0)
        near = wf.fit_count(score, outcome, start=(130.0, 60.0))
        for start in ((10.0, 400.0), (900.0, 30.0)):
            self.assertTrue(np.allclose(wf.fit_count(score, outcome, start=start), near, rtol=1e-5), start)

    def test_a_far_score_against_the_result_stays_finite(self):
        score = np.array([9999.0, -9999.0, 50.0, -50.0, 200.0, -200.0, 400.0] * 20)
        outcome = np.array([0, 0, 0, 0, 1, -1, 1] * 20)
        self.assertTrue(np.all(np.isfinite(wf.fit_count(score, outcome))))

    def test_weights_count_as_repeated_rows(self):
        rng = np.random.default_rng(5)
        score = rng.normal(0, 200, 1500)
        outcome, weight = outcomes(rng, score, 120.0, 50.0), rng.integers(0, 4, 1500)
        self.assertTrue(np.allclose(wf.fit_count(score, outcome, weight),
                                    wf.fit_count(np.repeat(score, weight), np.repeat(outcome, weight)), rtol=1e-5))

    def test_no_draws_is_refused(self):
        with self.assertRaises(wf.Refused):
            wf.fit_count(np.array([1.0, -1.0]), np.array([1, -1]))


class Recovery(unittest.TestCase):
    def test_known_constants_come_back(self):
        rng = np.random.default_rng(7)
        material = rng.integers(wf.MATERIAL_MIN, wf.MATERIAL_MAX + 1, 400_000)
        x = wf.scaled(material)
        a, b = np.polyval(A, x), np.polyval(B, x)
        score = np.round(rng.normal(0, 1.5, len(x)) * a)
        outcome = outcomes(rng, score, a, b)
        counts = wf.fit_counts(score, material, outcome, 1000)
        self.assertEqual(len(counts), 62)
        fitted = wf.fit_cubics(counts)
        every = wf.scaled(range(wf.MATERIAL_MIN, wf.MATERIAL_MAX + 1))
        for true, found in zip((A, B), fitted):
            off = np.polyval(found, every) / np.polyval(true, every) - 1
            self.assertLess(np.abs(off).max(), 0.04)
        for band in wf.calibration(score, material, outcome, fitted):
            for seen, said in zip(band["observed"], band["predicted"]):
                self.assertAlmostEqual(seen, said, delta=4 * (0.25 / band["positions"]) ** 0.5 + 0.005)
        pair = np.arange(len(score)) // 80
        spread = wf.bootstrap(score, material, outcome, pair, 1000, counts, 20)
        for i, m in enumerate(wf.SHOWN_MATERIALS):
            low, high = spread["a"][i]
            self.assertLess(low, np.polyval(fitted[0], m / 58))
            self.assertLess(np.polyval(fitted[0], m / 58), high)

    def test_a_thin_count_is_left_out_and_too_few_are_refused(self):
        rng = np.random.default_rng(8)
        material = np.repeat(np.arange(20, 30), 300)
        score = rng.normal(0, 200, len(material))
        outcome = outcomes(rng, score, 200.0, 60.0)
        keep = np.ones(len(material), bool)
        keep[:1] = False                                        # count 20 falls to 299
        arrays = score[keep], material[keep], outcome[keep]
        self.assertEqual([c["material"] for c in wf.fit_counts(*arrays, 300)], list(range(21, 30)))
        with self.assertRaises(wf.Refused):
            wf.fit_counts(*arrays, 301)


class Tool(Temp):
    """The whole tool, on games whose results follow known constants."""

    def synthetic(self, printed=False):
        rng, parts = np.random.default_rng(11), []
        for material, fen in BOARDS.items():
            board = chess.Board(fen)
            self.assertTrue(board.is_valid(), fen)
            self.assertEqual(wf.material_count(board), material)
            move = board.san(next(iter(board.legal_moves)))
            a, b = np.polyval(A, material / 58), np.polyval(B, material / 58)
            score = np.round(rng.normal(0, 1.5, 250) * a)
            for s, o in zip(score, outcomes(rng, score, a, b)):
                shown = round(100 * s / a) if printed else int(s)
                parts.append(game("us", "them", {1: "1-0", 0: "1/2-1/2", -1: "0-1"}[int(o)], fen,
                                  f"1. {move} {{s={shown} d=9}}"))
        return self.write("synthetic.pgn", "".join(parts))

    def run_tool(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = wf.main([str(a) for a in args])
        return status, out.getvalue() + err.getvalue()

    def test_fit_check_and_a_changed_constant(self):
        pgn, fit = self.synthetic(), self.dir / "fit.json"
        status, _ = self.run_tool(pgn, "--engine", "us", "--min-positions", 200, "--out", fit)
        self.assertEqual(status, 0)
        found = json.loads(fit.read_text(encoding="utf-8"))
        self.assertEqual([c["material"] for c in found["counts"]], sorted(BOARDS))
        x = wf.scaled(sorted(BOARDS))
        self.assertLess(np.abs(np.polyval(found["a"], x) / np.polyval(A, x) - 1).max(), 0.20)

        held = [", ".join(f"{c:.8f}" for c in found[name]) for name in ("a", "b")]
        source = self.write("win_rate.cpp", SOURCE % tuple(held))
        check = (pgn, "--engine", "us", "--min-positions", 200, "--check", source)
        status, text = self.run_tool(*check)
        self.assertEqual(status, 0, text)
        self.assertIn("holds the fitted constants", text)
        source.write_text(SOURCE % (re.sub(r"\d(?=,)", lambda m: str((int(m[0]) + 1) % 10), held[0], count=1),
                                    held[1]), encoding="utf-8")
        status, text = self.run_tool(*check)
        self.assertEqual(status, 1, text)
        self.assertIn("OTHER constants", text)

    def test_printed_games_give_the_scale_they_were_played_on(self):
        source = self.write("win_rate.cpp", SOURCE % (", ".join(map(str, A)), ", ".join(map(str, B))))
        fits = []
        for printed in (False, True):
            args = [self.synthetic(printed), "--engine", "us", "--min-positions", 200, "--out", self.dir / "f.json"]
            status, text = self.run_tool(*args, *(("--printed-with", source) if printed else ()))
            self.assertEqual(status, 0, text)
            fits.append(json.loads((self.dir / "f.json").read_text(encoding="utf-8")))
        x = wf.scaled(sorted(BOARDS))
        ratio = np.polyval(fits[1]["a"], x) / np.polyval(fits[0]["a"], x)
        self.assertLess(np.abs(ratio - 1).max(), 0.01)

    def test_a_source_without_the_constants_is_refused(self):
        status, text = self.run_tool(self.synthetic(), "--engine", "us", "--min-positions", 200,
                                     "--check", self.write("other.cpp", "int x;"))
        self.assertEqual(status, 2)
        self.assertIn("kWinRateA", text)


if __name__ == "__main__":
    unittest.main()
