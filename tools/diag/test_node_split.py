import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import node_split

REPO = pathlib.Path(__file__).resolve().parents[2]
SRC = "D:/code/basilisk/src/"
SF = "C:/Temp/basilisk-c45-sf16-debug-x/src/"
LIBCXX = "C:/msys64/clang64/include/c++/v1/array"
NEGAMAX = "int basilisk::Searcher::negamax<(basilisk::NodeType)1>(int, int, int, int, basilisk::SearchStack*, bool)"
QSEARCH = "Stockfish::Value Stockfish::(anonymous namespace)::qsearch<(NodeType)0>(Position&, Stack*, Value, Value, int)"


def rule(family):
    return node_split.load_rule(family)


class SourceKeyTests(unittest.TestCase):
    def test_engine_files_by_their_path_under_src(self):
        self.assertEqual(node_split.source_key("D:\\code\\basilisk\\src\\board.cpp"), "board.cpp")
        self.assertEqual(node_split.source_key(SF + "nnue/../misc.h"), "misc.h")
        self.assertEqual(node_split.source_key(SF + "syzygy/tbprobe.cpp"), "syzygy/tbprobe.cpp")
        self.assertEqual(node_split.source_key("D:/code/basilisk/external/fathom/src/tbprobe.c"), "tbprobe.c")

    def test_library_and_unknown_paths_are_not_engine_files(self):
        self.assertIsNone(node_split.source_key(LIBCXX))
        self.assertIsNone(node_split.source_key("??"))


class ChargeTests(unittest.TestCase):
    def test_a_transparent_accessor_is_charged_to_the_code_that_asked(self):
        chain = [("piece_on", SRC + "board.h", 80), ("score_quiets", SRC + "move_picker_core.cpp", 97),
                 ("next", SRC + "move_picker_core.cpp", 184), (NEGAMAX, SRC + "search_kernel_core.cpp", 1240)]
        self.assertEqual(rule("basilisk").charge(chain), ("search.score_quiets", 1))

    def test_library_frames_are_skipped_outward(self):
        chain = [("operator[]", LIBCXX, 270), ("score_quiets", SRC + "move_picker_core.cpp", 102)]
        self.assertEqual(rule("basilisk").charge(chain)[0], "search.score_quiets")

    def test_the_same_code_lands_in_one_unit_whether_or_not_it_was_inlined(self):
        inlined = [("see_ge", SRC + "board.cpp", 1760), ("score_quiets", SRC + "move_picker_core.cpp", 113)]
        outlined = [("basilisk::Board::see_ge(unsigned short, int) const", SRC + "board.cpp", 1760)]
        self.assertEqual(rule("basilisk").charge(inlined)[0], "board.see")
        self.assertEqual(rule("basilisk").charge(outlined)[0], "board.see")

    def test_a_chain_transparent_throughout_takes_its_outermost_fallback(self):
        chain = [("pop_lsb", SRC + "bitboard.h", 40), ("is_attacked_by", SRC + "board.cpp", 990)]
        self.assertEqual(rule("basilisk").charge(chain), ("board.attacks", 1))

    def test_a_function_rule_never_reaches_into_another_file(self):
        # An inline record went missing: the scope is negamax, the line is board code.
        self.assertEqual(rule("basilisk").charge([(NEGAMAX, SRC + "board.cpp", 730)])[0], "board.other")
        self.assertEqual(rule("basilisk").charge([(NEGAMAX, SRC + "search_kernel_core.cpp", 900)])[0],
                         "search.interior")

    def test_an_inlined_lambda_of_the_search_goes_to_its_node_kind(self):
        chain = [("operator()", SRC + "search_kernel_core.cpp", 1330),
                 ("quiescence<(basilisk::NodeType)1>", SRC + "search_kernel_core.cpp", 450)]
        self.assertEqual(rule("basilisk").charge(chain)[0], "search.quiescence")

    def test_table_work_is_the_tables_in_both_engines(self):
        ours = [("store", SRC + "tt.h", 260), ("tt_store", SRC + "search_kernel_core.cpp", 78),
                (NEGAMAX, SRC + "search_kernel_core.cpp", 1900)]
        theirs = [("save", SF + "tt.cpp", 40), (QSEARCH, SF + "search.cpp", 1500)]
        self.assertEqual(rule("basilisk").charge(ours)[0], "table.store")
        self.assertEqual(rule("sf16").charge(theirs)[0], "table.store")

    def test_stockfish_node_kinds_and_scoring(self):
        sf = rule("sf16")
        self.assertEqual(sf.charge([(QSEARCH, SF + "search.cpp", 1450)])[0], "search.quiescence")
        self.assertEqual(sf.charge([("search<(Stockfish::(anonymous namespace)::NodeType)2>", SF + "search.cpp", 700)])[0],
                         "search.interior")
        self.assertEqual(sf.charge([("score<(Stockfish::GenType)1>", SF + "movepick.cpp", 130)])[0],
                         "search.score_quiets")
        self.assertEqual(sf.charge([("void Stockfish::MovePicker::score<(Stockfish::GenType)0>()",
                                     SF + "movepick.cpp", 120)])[0], "search.score_captures")
        self.assertEqual(sf.charge([("attacks_by<(Stockfish::PieceType)1>", SF + "position.h", 300),
                                    ("score<(Stockfish::GenType)1>", SF + "movepick.cpp", 113)])[0],
                         "search.score_quiets")
        self.assertEqual(sf.charge([("pseudo_legal", SF + "position.cpp", 560)])[0], "board.legality")

    def test_no_engine_frame_is_library_or_unresolved(self):
        self.assertEqual(rule("basilisk").charge([("memcpy", "??", 0)])[0], node_split.LIBRARY)
        self.assertEqual(rule("basilisk").charge([("??", "??", 0)])[0], node_split.UNRESOLVED)

    def test_an_unlisted_source_file_is_refused(self):
        with self.assertRaises(node_split.Refused):
            rule("basilisk").charge([("f", SRC + "new_file.cpp", 1)])


class RuleFileTests(unittest.TestCase):
    def test_every_basilisk_source_file_is_listed(self):
        listed = set(rule("basilisk").files)
        present = {p.name for p in (REPO / "src").iterdir() if p.suffix in (".cpp", ".h")}
        self.assertEqual(sorted(present - listed), [], "add these files to tools/diag/node_split_rule.json")

    def test_the_rule_file_is_consistent(self):
        data = json.loads(node_split.RULE.read_text(encoding="utf-8"))
        node_split.check_rule(data)
        for family in ("basilisk", "sf16"):
            for _, target, _, home in node_split.Rule(data, family).functions:
                self.assertIn(target.lstrip("~").split(".")[0], node_split.BLOCKS)
                self.assertTrue(home == "*" or home in node_split.Rule(data, family).files)


class ParseTests(unittest.TestCase):
    def test_lines_are_kept(self):
        text = ("0x140001000\nscore_quiets\nD:\\code\\basilisk\\src\\move_picker_core.cpp:102:15\n"
                "next\nD:\\code\\basilisk\\src\\move_picker_core.cpp:184:17\n\n0x140004000\nmemcpy\n??:0:0\n")
        parsed = node_split.parse_symbolizer(text)
        self.assertEqual(parsed[0x140001000][0], ("score_quiets", "D:\\code\\basilisk\\src\\move_picker_core.cpp", 102))
        self.assertEqual(parsed[0x140004000], [("memcpy", "??", 0)])


def attribution(family, rows):
    by_target = {}
    for target, _, _, _, count in rows:
        by_target[target] = by_target.get(target, 0) + count
    return {"family": family, "samples": sum(by_target.values()), "by_target": by_target, "detail": rows}


class SplitTests(unittest.TestCase):
    RULE = {
        "units": {"search.interior": {"basilisk": "INTERIOR", "sf16": "INTERIOR"},
                  "search.score_quiets": {"basilisk": "QUIET_SCORED", "sf16": "QUIET_SCORED"},
                  "board.see": {"basilisk": "SEE", "sf16": "SEE"},
                  "evaluation.evaluate": {"basilisk": "EVAL", "sf16": "EVAL"}},
        "mechanisms": [
            {"id": "M", "family": "basilisk", "name": "a table Stockfish lacks", "parts": [
                {"kind": "lines", "file": "move_picker_core.cpp", "lines": [[101, 105]], "weight": 0.5},
                {"kind": "count_x_unit", "count": "SEE_CHECK_BONUS", "unit": "board.see"}]}],
    }

    def report(self):
        ours = attribution("basilisk", [["search.interior", "search_kernel_core.cpp", "negamax", 900, 400],
                                        ["search.score_quiets", "move_picker_core.cpp", "score_quiets", 102, 200],
                                        ["board.see", "board.cpp", "see_ge", 1760, 100],
                                        ["evaluation.evaluate", "eval.cpp", "evaluate", 100, 300]])
        theirs = attribution("sf16", [["search.interior", "search.cpp", "search", 900, 500],
                                      ["search.score_quiets", "movepick.cpp", "score", 130, 100],
                                      ["board.see", "position.cpp", "see_ge", 1070, 100],
                                      ["evaluation.evaluate", "evaluate.cpp", "evaluate", 1050, 300]])
        counts = {"basilisk": {"counters": {"MADE": 1000, "INTERIOR": 600, "QUIET_SCORED": 4000, "SEE": 500,
                                            "SEE_CHECK_BONUS": 100, "EVAL": 500}},
                  "sf16": {"counters": {"MADE": 1000, "INTERIOR": 500, "QUIET_SCORED": 2000, "SEE": 500,
                                        "EVAL": 500}}}
        # 500 ns a node against 400.
        return node_split.split(self.RULE, {"basilisk": ours, "sf16": theirs}, counts,
                                {"basilisk": 500e-6, "sf16": 400e-6})

    def test_blocks_sum_to_the_gap(self):
        report = self.report()
        self.assertAlmostEqual(report["gap_ns"], 100.0)
        self.assertAlmostEqual(sum(row["delta"] for row in report["blocks"].values()), 100.0)
        self.assertAlmostEqual(report["blocks"]["evaluation"]["delta"], 150.0 - 120.0)
        self.assertAlmostEqual(report["non_evaluation_gap_ns"], 70.0)

    def test_shape_prices_count_differences_at_stockfish_time(self):
        report = self.report()
        # Interior: 0.6 against 0.5 a node at 200 / 0.5 = 400 ns each; quiets: 4 against 2 at 40 / 2 = 20 ns.
        self.assertAlmostEqual(report["shape"]["search.interior"], 0.1 * 400.0)
        self.assertAlmostEqual(report["shape"]["search.score_quiets"], 2.0 * 20.0)
        self.assertNotIn("evaluation.evaluate", report["shape"])

    def test_mechanisms_and_the_remainder_close_the_account(self):
        report = self.report()
        # Half of the 100 ns on the lines, and 0.1 exchange tests a node at 50 / 0.5 = 100 ns each.
        self.assertAlmostEqual(report["mechanisms_ns"], 50.0 + 10.0)
        self.assertAlmostEqual(report["shape_ns"] + report["mechanisms_ns"] + report["remainder_ns"],
                               report["non_evaluation_gap_ns"])

    def test_the_falsifier_reads_the_search_sides_share(self):
        report = self.report()
        self.assertAlmostEqual(report["search_share_of_rest"], (300.0 - 240.0) / 70.0)
        self.assertFalse(report["h2_falsified"])

    def test_counts_are_sums_and_differences_of_counters(self):
        self.assertEqual(node_split.count_value("A+B-C", {"A": 5, "B": 3, "C": 1}), 7)
        with self.assertRaises(node_split.Refused):
            node_split.count_value("A+MISSING", {"A": 5})


if __name__ == "__main__":
    unittest.main()
