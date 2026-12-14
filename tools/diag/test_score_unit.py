import io
import math
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pgn_time_census  # noqa: E402
import replay_read  # noqa: E402
import score_unit  # noqa: E402

HEADER = ('[White "new"]\n[Black "old"]\n[Result "1-0"]\n'
          '[TimeControl "white 1000ms+10ms; black 1000ms+10ms"]\n\n')


def even(material):
    """a(m) written out again from the engine's source, not through the module."""
    x = min(max(material, 17), 78) / 58
    return ((-344.69988689 * x + 977.21149533) * x - 913.33160462) * x + 418.89711849


def printed(value, material):
    """The engine's `to_cp`: std::round, halves away from zero."""
    exact = 100.0 * value / even(material)
    return int(math.copysign(math.floor(abs(exact) + 0.5), exact))


class ScaleTest(unittest.TestCase):
    def setUp(self):
        self.scale = score_unit.WinRateScale()

    def test_a_printed_score_comes_back_within_its_rounding(self):
        for material in (0, 5, 17, 30, 45, 58, 78, 103):
            slack = even(material) / 200 + 0.5
            for value in (-3000, -300, -1, 0, 7, 299, 300, 800, 1500, 9000):
                back = self.scale.internal(printed(value, material), material)
                self.assertLessEqual(abs(back - value), slack, (material, value))

    def test_a_hundred_is_the_even_chance(self):
        self.assertEqual(self.scale.internal(100, 58), round(even(58)))

    def test_a_tablebase_result_is_not_scaled(self):
        self.assertEqual([self.scale.internal(s, 17) for s in (19990, -19872)], [19990, -19872])


class ReaderTest(unittest.TestCase):
    GAME = HEADER + "1. d4 {s=260 d=9 t=10ms} d5 {s=260 d=9 t=10ms} 2. c4 {s=260 d=9 t=10ms} e6 {s=260 d=9 t=10ms} 1-0\n"

    def test_the_census_turns_back_only_the_named_engine(self):
        # 260 printed at a full board is 311 units, over the limit; 260 units is not.
        report = pgn_time_census.census(io.StringIO(self.GAME), {"new": score_unit.WinRateScale()})
        self.assertEqual(report["engines"]["new"]["moves"], {"won": 2})
        self.assertEqual(report["engines"]["old"]["moves"], {"even": 2})
        self.assertEqual(report["win_rate_engines"], ["new"])

    def test_an_engine_that_did_not_play_is_refused(self):
        with self.assertRaisesRegex(ValueError, "no game of absent"):
            pgn_time_census.census(io.StringIO(self.GAME), {"absent": score_unit.WinRateScale()})

    def test_replay_rows_are_turned_back_by_their_material(self):
        scale = score_unit.WinRateScale()
        rows = [{"score": "cp 250", "material": 17}, {"score": "mate 3", "material": 17}, {"score": None, "material": 17}]
        back = replay_read.to_internal(rows, scale)
        self.assertEqual([r["score"] for r in back], [f"cp {round(2.5 * even(17))}", "mate 3", None])
        self.assertEqual(rows[0]["score"], "cp 250")
        with self.assertRaisesRegex(ValueError, "no material"):
            replay_read.to_internal([{"score": "cp 1"}], scale)


if __name__ == "__main__":
    unittest.main()
