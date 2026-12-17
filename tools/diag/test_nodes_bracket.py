#!/usr/bin/env python3
"""Tests for nodes_per_move.py and endgame_budget_bracket.py.

The bracket rule and the veto rule are registered (BAS-D23; C.2.7.1's audit,
§4), so each is tested on the inputs that decide it, and each refusal on a
known-bad input: a misnamed budget, a changed cohort, a duplicate budget.
The run reader is tested on small synthetic Colosseum run directories in
both comment forms, and on every refusal it makes.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import chess

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import endgame_budget_bracket as bracket  # noqa: E402
import nodes_per_move as npm  # noqa: E402
from test_endgame_contract import FENS, position, report  # noqa: E402


class TimeControl(unittest.TestCase):
    def test_parse(self) -> None:
        self.assertEqual(npm.parse_tc("3+0.03"), (3.0, 0.03))
        for bad in ("3", "0+0.1", "3+-1"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                npm.parse_tc(bad)

    def test_every_writer_form_reads_as_one_control(self) -> None:
        self.assertEqual(npm.expected_control("3+0.03"), "3+0.03")
        both = {chess.WHITE: "3+0.03", chess.BLACK: "3+0.03"}
        self.assertEqual(npm.side_controls({"TimeControl": "3+0.03"}), both)
        self.assertEqual(npm.side_controls(
            {"TimeControl": "white 3000ms+30ms; black 3000ms+30ms"}), both)
        self.assertEqual(npm.side_controls(
            {"WhiteTimeControl": "6+0.06", "BlackTimeControl": "3+0.03"}),
            {chess.WHITE: "6+0.06", chess.BLACK: "3+0.03"})
        self.assertEqual(npm.side_controls({"TimeControl": "40/10"}),
                         {chess.WHITE: "40/10", chess.BLACK: "40/10"})
        self.assertEqual(npm.side_controls({}), {chess.WHITE: None, chess.BLACK: None})


class BracketRule(unittest.TestCase):
    def test_round_to_two_significant_figures(self) -> None:
        self.assertEqual(npm.round_sig(137_412), 140_000)
        self.assertEqual(npm.round_sig(45_804), 46_000)
        self.assertEqual(npm.round_sig(1_234_567), 1_200_000)
        self.assertEqual(npm.round_sig(9), 9)

    def samples(self, endgame: int, other: int) -> list[dict]:
        return ([{"ply": 90, "men": 5, "nodes": 300_000} for _ in range(endgame)]
                + [{"ply": 10, "men": 30, "nodes": 90_000} for _ in range(other)])

    def test_enough_endgame_moves_set_the_bracket(self) -> None:
        b = npm.bracket_from(self.samples(npm.MIN_ENDGAME_MOVES, 1000))
        self.assertEqual(b["median"], 300_000)
        self.assertEqual(b["budgets"], [100_000, 300_000, 900_000])
        self.assertIn("at most 6 men", b["source"])

    def test_too_few_endgame_moves_fall_back_to_every_move(self) -> None:
        b = npm.bracket_from(self.samples(npm.MIN_ENDGAME_MOVES - 1, 1000))
        self.assertEqual(b["median"], 90_000)
        self.assertEqual(b["budgets"], [30_000, 90_000, 270_000])
        self.assertIn("every move", b["source"])


class Comments(unittest.TestCase):
    def test_both_writer_forms_give_the_node_count(self) -> None:
        self.assertEqual(npm.move_nodes("s=-101 d=12 t=76ms h=1ms n=70592"), ("engine", 70592))
        self.assertEqual(npm.move_nodes("s=24 d=18 t=250ms h=3ms n=500000 c=9750ms"),
                         ("engine", 500000))

    def test_book_missing_and_zero_are_told_apart(self) -> None:
        self.assertEqual(npm.move_nodes("book"), ("book", None))
        self.assertEqual(npm.move_nodes("s=5 d=3 t=1ms c=2990ms"), ("engine", None))
        self.assertEqual(npm.move_nodes(""), ("engine", None))
        self.assertEqual(npm.move_nodes("s=18 d=0 t=1ms n=0"), ("engine", 0))

    def test_a_forfeited_search_is_not_the_last_move(self) -> None:
        self.assertEqual(npm.move_nodes("s=1 d=9 t=5ms n=10 c=3000ms forfeit t=3100ms n=99999"),
                         ("engine", 10))
        self.assertEqual(npm.move_nodes("book forfeit"), ("book", None))

    def test_a_malformed_count_is_refused(self) -> None:
        with self.assertRaisesRegex(npm.RunError, "malformed"):
            npm.move_nodes("s=1 n=12k")


START = chess.STARTING_FEN
KQK = "8/8/8/4k3/8/8/8/4KQ2 w - - 0 1"
OLD_TC = '[TimeControl "white 3000ms+30ms; black 3000ms+30ms"]'
NEW_TC = '[TimeControl "3+0.03"]'


def pgn(white: str, black: str, movetext: str, tc: str = NEW_TC, fen: str | None = None,
        result: str = "*") -> str:
    """One game as the runner writes it: tags, a blank line, movetext, result."""
    tags = [f'[Event "Colosseum CLI fixed match"]', f'[White "{white}"]', f'[Black "{black}"]',
            f'[Result "{result}"]', tc]
    if fen:
        tags += ['[SetUp "1"]', f'[FEN "{fen}"]']
    return "\n".join(tags) + f"\n\n{movetext} {result}\n\n"


def make_run(directory: Path, games: list[tuple[dict, str]], version: str = "0.6.0") -> Path:
    """A minimal run directory: the journal, the PGN it indexes, config and record."""
    directory.mkdir(parents=True)
    pgn_bytes = b""
    lines = []
    for number, (ids, text) in enumerate(games, 1):
        body = text.encode("utf-8")
        record = {"number": number, "white": ids["white"], "black": ids["black"],
                  "termination": ids.get("termination", "Checkmate"), "sample": "official",
                  "scorable": True}
        lines.append(json.dumps({"v": 1, "seq": number, "game": record,
                                 "pgn": {"offset": len(pgn_bytes), "length": len(body),
                                         "sha256": hashlib.sha256(body).hexdigest()}}))
        pgn_bytes += body
    (directory / "games.pgn").write_bytes(pgn_bytes)
    (directory / "games.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    config = {"command": "match", "engine_processes": "per-slot", "execution": {"concurrency": 15},
              "engine_a": {"executable": "basilisk.exe", "label": None,
                           "options": {"Hash": {"kind": "string", "value": "64"}}}}
    (directory / "resolved-config.json").write_text(json.dumps(config), encoding="utf-8")
    sha = hashlib.sha256((directory / "resolved-config.json").read_bytes()).hexdigest()
    record = {"product_version": version, "command": "match", "status": "completed",
              "config_sha256": sha, "workflow": {"pgn_annotation_writer": "colosseum-move-comment/4"}}
    (directory / "run-record.json").write_text(json.dumps(record), encoding="utf-8")
    return directory


AB = {"white": "a", "black": "b"}
BA = {"white": "b", "black": "a"}

# The older writer's form: TimeControl per side in ms, no c=; book moves first.
# a (White) searches exd5 at ply 2 on 32 men and Nc3 at ply 4 on 30; b
# searches Qxd5 at ply 3 on 31.
OLD_GAME = pgn("basilisk (A)", "basilisk (B)",
               "1. e4 {book} d5 {book} 2. exd5 {s=10 d=12 t=76ms h=1ms n=70592} "
               "Qxd5 {s=-5 d=11 t=50ms h=0ms n=1234} 3. Nc3 {s=20 d=13 t=60ms h=1ms n=5000}",
               tc=OLD_TC)
# The current form from a set-up position with colours reversed: a (Black)
# searches Kd4 at ply 1 on 3 men.
NEW_GAME = pgn("basilisk (B)", "basilisk (A)",
               "1. Qf3 {s=900 d=20 t=10ms h=0ms n=111 c=3020ms} "
               "Kd4 {s=-900 d=18 t=12ms h=1ms n=222 c=3018ms} "
               "2. Ke2 {s=900 d=21 t=9ms h=0ms n=333 c=3041ms}", fen=KQK)


class Reader(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_of(self, games, name="run", **kwargs) -> Path:
        return make_run(self.dir / name, games, **kwargs)

    def samples(self, run: Path, labels=(), sides=()) -> list[tuple[int, int, int]]:
        read = npm.read_run(run, set(labels), set(sides))
        return [(s["ply"], s["men"], s["nodes"]) for s in read["samples"]]

    def test_a_side_reads_its_moves_in_both_forms_and_colours(self) -> None:
        run = self.run_of([(AB, OLD_GAME), (BA, NEW_GAME)])
        self.assertEqual(self.samples(run, sides={"a"}), [(2, 32, 70592), (4, 30, 5000), (1, 3, 222)])
        self.assertEqual(self.samples(run, sides={"b"}), [(3, 31, 1234), (0, 3, 111), (2, 3, 333)])
        read = npm.read_run(run, set(), {"a"})["identity"]
        self.assertEqual((read["games_read"], read["moves_read"], read["book_moves"],
                          read["moves_without_nodes"]), (2, 3, 1, 0))
        self.assertEqual(read["time_controls"], {"3+0.03": 2})
        self.assertEqual(read["runner_version"], "0.6.0")

    def test_a_label_reads_one_engine_in_a_mixed_name_game(self) -> None:
        field = pgn("Basilisk head", "Rarog 2.7.0",
                    "1. e4 {s=30 d=14 t=90ms h=1ms n=4000 c=2940ms} "
                    "e5 {s=-20 d=13 t=80ms h=0ms n=9000 c=2950ms}")
        run = self.run_of([({"white": "0001", "black": "0007"}, field), (AB, OLD_GAME)])
        self.assertEqual(self.samples(run, labels={"Basilisk head"}), [(0, 32, 4000)])
        self.assertEqual(self.samples(run, labels={"basilisk (B)"}), [(3, 31, 1234)])
        self.assertEqual(self.samples(run, sides={"0007"}), [(1, 32, 9000)])

    def test_one_name_on_both_sides_needs_a_side(self) -> None:
        same = pgn("basilisk", "basilisk", "1. e4 {n=1} e5 {n=2} 2. Nf3 {n=3}")
        run = self.run_of([(AB, same)])
        with self.assertRaisesRegex(npm.RunError, "--side"):
            npm.read_run(run, {"basilisk"}, set())
        self.assertEqual([n for _, _, n in self.samples(run, sides={"a", "b"})], [1, 2, 3])

    def test_a_forfeited_search_is_an_ending_not_a_sample(self) -> None:
        lost = pgn("basilisk (A)", "basilisk (B)",
                   "1. e4 {s=1 d=9 t=5ms h=0ms n=10 c=3000ms} {forfeit t=3100ms h=5ms n=99999}",
                   result="1-0")
        run = self.run_of([({**AB, "termination": "TimeForfeit"}, lost)])
        read = npm.read_run(run, set(), {"a", "b"})
        self.assertEqual([s["nodes"] for s in read["samples"]], [10])
        self.assertEqual(read["endings"], {"TimeForfeit": 1})

    def test_not_a_run_directory_is_refused(self) -> None:
        run = self.run_of([(AB, OLD_GAME)])
        (run / "run-record.json").unlink()
        with self.assertRaisesRegex(npm.RunError, "not a Colosseum run directory"):
            npm.read_run(run, set(), {"a"})
        with self.assertRaisesRegex(npm.RunError, "not a directory"):
            npm.read_run(self.dir / "absent", set(), {"a"})

    def test_an_edited_config_or_pgn_is_refused(self) -> None:
        run = self.run_of([(AB, OLD_GAME)], name="config")
        (run / "resolved-config.json").write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(npm.RunError, "run-record.json records"):
            npm.read_run(run, set(), {"a"})
        run = self.run_of([(AB, OLD_GAME)], name="pgn")
        text = (run / "games.pgn").read_bytes().replace(b"n=70592", b"n=70593")
        (run / "games.pgn").write_bytes(text)
        with self.assertRaisesRegex(npm.RunError, "do not match the journal"):
            npm.read_run(run, set(), {"a"})

    def test_an_absent_engine_is_refused(self) -> None:
        run = self.run_of([(AB, OLD_GAME)])
        with self.assertRaisesRegex(npm.RunError, "no game has the selected engine"):
            npm.read_run(run, {"Basilisk"}, set())
        with self.assertRaisesRegex(npm.RunError, "misnamed"):
            npm.build_report([run], {"basilisk (A)", "Basilisk"}, set(), None, 0.01)

    def test_missing_node_counts_beyond_the_share_are_refused(self) -> None:
        sparse = pgn("basilisk (A)", "basilisk (B)",
                     "1. e4 {s=1 n=10 c=3000ms} e5 {n=1} 2. Nf3 {s=1 c=2990ms} Nc6 {n=2} "
                     "3. Bc4 {s=1 n=30} Bc5 {n=3} 4. d3 {s=1 n=40}")
        run = self.run_of([(AB, sparse)])
        with self.assertRaisesRegex(npm.RunError, "1 of 4 engine moves carry no n="):
            npm.build_report([run], set(), {"a"}, None, 0.01)
        report = npm.build_report([run], set(), {"a"}, None, 0.25)
        self.assertEqual((report["moves_read"], report["moves_without_nodes"]), (3, 1))

    def test_another_control_than_the_expected_one_is_refused(self) -> None:
        run = self.run_of([(AB, OLD_GAME), (BA, NEW_GAME)])
        self.assertEqual(npm.build_report([run], set(), {"a"}, "3+0.03", 0.01)["time_control"], "3+0.03")
        with self.assertRaisesRegex(npm.RunError, "expected time control 10\\+0.1"):
            npm.build_report([run], set(), {"a"}, npm.expected_control("10+0.1"), 0.01)

    def test_a_read_across_two_controls_is_refused(self) -> None:
        slow = pgn("basilisk (A)", "basilisk (B)", "1. e4 {n=1} e5 {n=2}", tc='[TimeControl "10+0.1"]')
        run = self.run_of([(AB, OLD_GAME), (AB, slow)])
        with self.assertRaisesRegex(npm.RunError, "more than one time control"):
            npm.build_report([run], set(), {"a"}, None, 0.01)

    def test_the_command_line_writes_the_report_and_refuses_plainly(self) -> None:
        one = self.run_of([(AB, OLD_GAME)], name="one", version="0.5.0")
        two = self.run_of([(BA, NEW_GAME)], name="two")
        out = self.dir / "out" / "nodes_per_move.json"
        with contextlib.redirect_stdout(io.StringIO()):
            code = npm.main(["--run", str(one), "--run", str(two), "--side", "a",
                             "--expect-control", "3+0.03", "--output", str(out)])
        self.assertEqual(code, 0)
        report = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(report["schema"], "basilisk-nodes-per-move-v2")
        self.assertEqual((report["games"], report["moves_read"], report["moves_without_nodes"]),
                         (2, 3, 0))
        self.assertEqual(report["overall"]["median"], 5000)
        self.assertEqual(set(report["by_men"]), {"men_3_6", "men_13_32"})
        self.assertEqual(report["by_ply"]["opening"]["n"], 3)
        self.assertEqual(report["bracket"], npm.bracket_from(
            [{"men": 32, "nodes": 70592}, {"men": 30, "nodes": 5000}, {"men": 3, "nodes": 222}]))
        self.assertEqual([r["runner_version"] for r in report["runs"]], ["0.5.0", "0.6.0"])
        sha = hashlib.sha256((one / "resolved-config.json").read_bytes()).hexdigest()
        self.assertEqual(report["runs"][0]["config_sha256"], sha)
        self.assertEqual(report["runs"][0]["engines"]["a"]["options"], {"Hash": "64"})
        with contextlib.redirect_stderr(io.StringIO()) as err:
            code = npm.main(["--run", str(one), "--side", "a", "--expect-control", "1+0.01"])
        self.assertEqual(code, 2)
        self.assertIn("REFUSED", err.getvalue())

    def test_the_engine_is_named_exactly_one_way(self) -> None:
        run = self.run_of([(AB, OLD_GAME)])
        for argv in (["--run", str(run)],
                     ["--run", str(run), "--side", "a", "--engine-label", "basilisk (A)"]):
            with self.subTest(argv=argv), contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit):
                npm.main(argv)


class Budgets(unittest.TestCase):
    def test_parse(self) -> None:
        self.assertEqual(bracket.parse_budgets("360000,40000,120000"), [40000, 120000, 360000])
        for bad in ("", "40000,40000", "0,1"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                bracket.parse_budgets(bad)


def vetoes(discard=(), anomaly=()):
    out = {kind: [] for kind in bracket.MAJORITY_KINDS + bracket.ANY_BUDGET_KINDS}
    out["new_clean_win_discard"] = list(discard)
    out["engine_anomaly"] = list(anomaly)
    return out


class MajorityRule(unittest.TestCase):
    def test_one_of_three_is_provisional(self) -> None:
        r = bracket.bracket_vetoes({1: vetoes(["KBN-K/EG1"]), 2: vetoes(), 3: vetoes()})
        self.assertEqual(r["count"], 0)
        self.assertEqual(r["provisional"]["new_clean_win_discard"], {"KBN-K/EG1": [1]})

    def test_two_of_three_vetoes(self) -> None:
        r = bracket.bracket_vetoes({1: vetoes(["KBN-K/EG1"]), 2: vetoes(), 3: vetoes(["KBN-K/EG1"])})
        self.assertEqual(r["vetoes"]["new_clean_win_discard"], {"KBN-K/EG1": [1, 3]})
        self.assertEqual(r["count"], 1)

    def test_an_anomaly_vetoes_at_one_budget(self) -> None:
        r = bracket.bracket_vetoes({1: vetoes(), 2: vetoes(anomaly=["KQ-K/EG2:no_move"]), 3: vetoes()})
        self.assertEqual(r["count"], 1)


class Arms(unittest.TestCase):
    BUDGETS = [40000, 120000, 360000]

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def arm(self, name: str, lost_at=(), *, fens=None, nodes=None) -> Path:
        directory = self.dir / name
        directory.mkdir()
        for budget in self.BUDGETS:
            records = [position(i, mated=not (i == 0 and budget in lost_at),
                                preserved=3 if (i == 0 and budget in lost_at) else 4)
                       for i in range(3)]
            if fens and budget in fens:
                records[1]["fen"] = FENS[5]
            data = report({"KQ-K": records})
            data["families"]["KQ-K"]["theoretically_won"] = len(records)
            data["families"]["KQ-K"]["converted"] = sum(r["outcome"] == "mated" for r in records)
            data["nodes_per_move"] = nodes or budget
            (directory / f"truth-{budget}.json").write_text(json.dumps(data), encoding="utf-8")
        return directory

    def veto(self, base: Path, cand: Path) -> int:
        return subprocess.run(
            [sys.executable, str(HERE / "endgame_budget_bracket.py"), "veto",
             "--baseline-dir", str(base), "--candidate-dir", str(cand),
             "--budgets", ",".join(map(str, self.BUDGETS))],
            capture_output=True, text=True).returncode

    def test_a_discard_at_one_budget_passes(self) -> None:
        self.assertEqual(self.veto(self.arm("b"), self.arm("c", lost_at={40000})), 0)

    def test_a_discard_at_two_budgets_blocks(self) -> None:
        self.assertEqual(self.veto(self.arm("b"), self.arm("c", lost_at={40000, 360000})), 2)

    def test_a_misnamed_budget_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "measured at 60000"):
            bracket.load_arm(self.arm("c", nodes=60000), self.BUDGETS)

    def test_a_changed_cohort_is_refused(self) -> None:
        reports = bracket.load_arm(self.arm("c", fens={120000}), self.BUDGETS)
        self.assertIn("different position set", bracket.cohorts_agree(reports))

    def test_matching_cohorts_tabulate(self) -> None:
        reports = bracket.load_arm(self.arm("c"), self.BUDGETS)
        self.assertIsNone(bracket.cohorts_agree(reports))
        table = bracket.conversion_table(reports)
        self.assertEqual(set(table["KQ-K"]), {str(b) for b in self.BUDGETS})


if __name__ == "__main__":
    unittest.main()
