"""Tests of tools/diag/c6_screen.py's pure parts: points, the WAC rule, the loss."""

from __future__ import annotations

import importlib.util
import pathlib
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


screen = load("c6_screen", ROOT / "tools" / "diag" / "c6_screen.py")


class PointTests(unittest.TestCase):
    def test_factors_inside_the_range(self):
        self.assertEqual(screen.sweep_points(64, 32, 128), [32, 48, 96, 128])
        self.assertEqual(screen.sweep_points(1400, 700, 2800), [700, 1050, 2100, 2800])

    def test_points_clip_to_the_range_and_drop_the_seed(self):
        # 15 in [7, 30]: 0.5x rounds to 8, 2x clips to 30.
        self.assertEqual(screen.sweep_points(15, 7, 30), [8, 11, 23, 30])
        # A narrow range collapses points onto its ends, never onto the seed.
        self.assertEqual(screen.sweep_points(10, 9, 11), [9, 11])

    def test_a_zero_seed_takes_generator_steps(self):
        # [0, 200]: the step is (200 + 8) // 16 = 13.
        self.assertEqual(screen.sweep_points(0, 0, 200), [13, 26, 39, 52])

    def test_ends_skip_the_seed(self):
        self.assertEqual(screen.ends(0, 0, 200), [200])
        self.assertEqual(screen.ends(99, -100, 200), [-100, 200])


class WacRuleTests(unittest.TestCase):
    def test_flat(self):
        self.assertEqual(screen.classify_wac({8: 280, 11: 281, 15: 282, 23: 280, 30: 281}), "flat")

    def test_curved_only_with_an_interior_maximum(self):
        self.assertEqual(screen.classify_wac({8: 270, 11: 276, 15: 280, 23: 275, 30: 271}), "curved")

    def test_monotone_when_an_end_holds_the_maximum(self):
        self.assertEqual(screen.classify_wac({8: 270, 11: 274, 15: 276, 23: 279, 30: 282}), "monotone")
        # A tie between an end and the interior is not "interior only".
        self.assertEqual(screen.classify_wac({8: 282, 11: 274, 15: 282, 23: 279, 30: 270}), "monotone")


class LossTests(unittest.TestCase):
    def test_a_perfect_score_has_no_error(self):
        err = screen.squared_errors(np.array([0.0]), np.array([0.5]), np.array([12.0]))
        self.assertAlmostEqual(float(err[0]), 0.0)

    def test_bootstrap_sign_and_determinism(self):
        rng = np.random.default_rng(1)
        seed = rng.random(4000) * 0.2
        better = seed - 0.01
        games = np.repeat(np.arange(400), 10)
        first = screen.paired_bootstrap(seed, better, games)
        self.assertGreater(first[1], 0.0)            # the point is better: interval above 0
        self.assertAlmostEqual(first[0], 0.01)
        self.assertEqual(first, screen.paired_bootstrap(seed, better, games))
        same = screen.paired_bootstrap(seed, seed, games)
        self.assertEqual(same, (0.0, 0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
