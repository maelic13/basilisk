import math
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import time_to_depth


def row(position, arm, ms, nodes, depth=16, wanted=16):
    return {"position": position, "round": 0, "arm": arm, "ms": ms, "nodes": nodes, "depth": depth, "wanted": wanted}


class ContrastTest(unittest.TestCase):
    def test_the_speedup_is_the_references_time_over_the_candidates(self):
        # t4 takes half t1's time on one position and an eighth on another, at
        # three times its nodes: geometric means 4 and 3.
        trials = [row(0, "t1", 200, 100), row(0, "t4", 100, 300), row(1, "t1", 800, 100), row(1, "t4", 100, 300)]
        read = time_to_depth.contrast(trials, "t4", "t1", 20)
        self.assertAlmostEqual(read["speedup"][0], 4.0)
        self.assertAlmostEqual(read["nodes"][0], 3.0)
        half = 1.96 * math.log(2) * math.sqrt(2) / math.sqrt(2)
        self.assertAlmostEqual(read["speedup"][1], math.exp(math.log(4) - half))

    def test_rounds_are_averaged_within_a_position(self):
        # Position 0 is read twice; it still weighs as much as position 1.
        trials = [row(0, "t1", 100, 1), row(0, "t4", 100, 1), row(0, "t1", 100, 1), row(0, "t4", 100, 1),
                  row(1, "t1", 400, 1), row(1, "t4", 100, 1)]
        self.assertAlmostEqual(time_to_depth.contrast(trials, "t4", "t1", 20)["speedup"][0], 2.0)

    def test_short_and_fast_positions_are_left_out_and_counted(self):
        trials = [row(0, "t1", 200, 1), row(0, "t4", 100, 1), row(1, "t1", 200, 1), row(1, "t4", 100, 1),
                  row(2, "t1", 200, 1), row(2, "t4", 5, 1, depth=9), row(3, "t1", 4, 1), row(3, "t4", 100, 1),
                  row(4, "t1", 30, 900), row(4, "t4", 9, 0)]  # the pool had published no block yet
        read = time_to_depth.contrast(trials, "t4", "t1", 20)
        self.assertEqual((read["positions"], read["short"], read["fast"]), (2, 1, 2))
        self.assertAlmostEqual(read["speedup"][0], 2.0)


if __name__ == "__main__":
    unittest.main()
