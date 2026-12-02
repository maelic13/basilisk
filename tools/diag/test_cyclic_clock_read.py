#!/usr/bin/env python3
"""Unit tests for tools/diag/cyclic_clock_read.py."""

from __future__ import annotations

import io
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cyclic_clock_read as ccr


def make_pgn(
    fen: str | None,
    moves: str,
    tc: str = "40/1",
    white: str = "BasiliskA",
    black: str = "BasiliskB",
    result: str = "1/2-1/2",
    termination: str = "normal",
) -> str:
    headers = [
        f'[White "{white}"]',
        f'[Black "{black}"]',
        f'[Result "{result}"]',
        f'[TimeControl "{tc}"]',
        f'[Termination "{termination}"]',
    ]
    if fen:
        headers.extend(['[SetUp "1"]', f'[FEN "{fen}"]'])
    return "\n".join(headers) + f"\n\n{moves} {result}\n"


class ParseCyclicControlTests(unittest.TestCase):
    def test_valid_controls(self):
        self.assertEqual(ccr.parse_cyclic_control("40/1"), (40, 1000.0, 0.0))
        self.assertEqual(ccr.parse_cyclic_control("40/10"), (40, 10000.0, 0.0))
        self.assertEqual(ccr.parse_cyclic_control("40/15:00"), (40, 900000.0, 0.0))
        self.assertEqual(ccr.parse_cyclic_control("40/10+0.1"), (40, 10000.0, 100.0))
        self.assertEqual(ccr.parse_cyclic_control("40/10:40/10"), (40, 10000.0, 0.0))

    def test_non_cyclic_refused(self):
        for bad in ("3+0.03", "10+0.1", "?", "-", "", "0/10", "40/0"):
            with self.assertRaises(ccr.Refused):
                ccr.parse_cyclic_control(bad)


class ParseCommentTests(unittest.TestCase):
    def test_standard_and_mate_and_telemetry(self):
        p1 = ccr.parse_fastchess_comment("+1.63/15 0.149s")
        self.assertFalse(p1["is_book"])
        self.assertAlmostEqual(p1["elapsed_ms"], 149.0)
        self.assertIsNone(p1["tl_ms"])

        p2 = ccr.parse_fastchess_comment("-M4/18 0.012s, tl=851ms, latency=2ms")
        self.assertAlmostEqual(p2["elapsed_ms"], 12.0)
        self.assertAlmostEqual(p2["tl_ms"], 851.0)
        self.assertAlmostEqual(p2["latency_ms"], 2.0)

        p3 = ccr.parse_fastchess_comment("0.00/26 0.057s, Draw by 3-fold repetition")
        self.assertAlmostEqual(p3["elapsed_ms"], 57.0)
        self.assertFalse(p3["time_forfeit"])

        p4 = ccr.parse_fastchess_comment("+0.10/12 0.250s, tl=0.851s")
        self.assertAlmostEqual(p4["tl_ms"], 851.0)

        p5 = ccr.parse_fastchess_comment("+0.10/12 0.250s, tl=00:00:00.851")
        self.assertAlmostEqual(p5["tl_ms"], 851.0)

        p6 = ccr.parse_fastchess_comment("book")
        self.assertTrue(p6["is_book"])

        p7 = ccr.parse_fastchess_comment("-1.50/10 1.050s, Black loses on time")
        self.assertTrue(p7["time_forfeit"])
        self.assertEqual(p7["forfeit_color"], "black")


class SideFromBoardTests(unittest.TestCase):
    def test_black_to_move_fen_uses_board_turn_not_ply_parity(self):
        # Real UHO-style FEN starting with Black to move (6... Nc6).
        fen = "rnbq1rk1/ppppbppp/5n2/4p1B1/4P3/2NP1P2/PPP1Q1PP/R3KBNR b KQ - 4 6"
        # 2/1 cyclic TC: each side has 2 moves per 1000 ms period.
        # Black plays 6... Nc6 (200ms) and 7... Nxe4 (300ms -> period end 500ms left).
        # White plays 7. O-O-O (100ms) and 8. Bxe7 (100ms -> period end 800ms left).
        moves = (
            "6... Nc6 {+0.10/10 0.200s} "
            "7. O-O-O {-0.10/10 0.100s} "
            "7... Nxe4 {+0.20/10 0.300s} "
            "8. Bxe7 {-0.20/10 0.100s}"
        )
        pgn_text = make_pgn(fen, moves, tc="2/1", white="WhiteEng", black="BlackEng")
        report = ccr.read_pgn(io.StringIO(pgn_text))

        w = report["engines"]["WhiteEng"]
        b = report["engines"]["BlackEng"]
        self.assertEqual(w["period_ends"], 1)
        self.assertEqual(b["period_ends"], 1)
        self.assertAlmostEqual(w["period_end_min_ms"], 800.0)
        self.assertAlmostEqual(b["period_end_min_ms"], 500.0)


class PeriodEndAndThreeSharesTests(unittest.TestCase):
    def test_reconstructed_multi_period_and_three_shares(self):
        # 4/1 cyclic control: period = 1000 ms, nominal share = 250 ms, 3x nominal = 750 ms.
        # White spends: 100, 100, 100, 600 -> period 1 ends with 100 ms left.
        # Period 2 refills to 100 + 1000 = 1100 ms.
        # Move 5: clock_before=1100, mtg=4, even_share=275, 3*even_share=825 -> spend 850 (> 3x both!)
        # Move 6: clock_before=250, mtg=3, even_share=83.33, 3*even_share=250 -> spend 250 (exact 3x: NOT past!)
        # Move 7: clock_before=0 (already 0) -> not positive clock; spend 0
        # Move 8: spend 0 -> period 2 ends with 0 ms left.
        # Black spends 50ms each move for 8 moves -> period ends 800ms, 1600ms; 0 past 3 shares.
        moves = (
            "1. e4 {+0.1/10 0.100s} e5 {+0.1/10 0.050s} "
            "2. Nf3 {+0.1/10 0.100s} Nc6 {+0.1/10 0.050s} "
            "3. Bb5 {+0.1/10 0.100s} a6 {+0.1/10 0.050s} "
            "4. Ba4 {+0.1/10 0.600s} Nf6 {+0.1/10 0.050s} "
            "5. O-O {+0.1/10 0.850s} Be7 {+0.1/10 0.050s} "
            "6. Re1 {+0.1/10 0.250s} b5 {+0.1/10 0.050s} "
            "7. Bb3 {+0.1/10 0.000s} d6 {+0.1/10 0.050s} "
            "8. c3 {+0.1/10 0.000s} O-O {+0.1/10 0.050s}"
        )
        pgn_text = make_pgn(None, moves, tc="4/1", white="W", black="B")
        report = ccr.read_pgn(io.StringIO(pgn_text))

        w = report["engines"]["W"]
        self.assertEqual(w["clock_source"], "reconstructed")
        self.assertEqual(w["period_ends"], 2)
        self.assertAlmostEqual(w["period_end_min_ms"], 0.0)
        self.assertAlmostEqual(w["period_end_median_ms"], 50.0)
        # Move 4: clock_before=700, mtg=1 -> even_share=700, spent=600 (not >3x)
        # Move 5: clock_before=1100, mtg=4 -> even_share=275, 3x=825, spent=850 (PAST)
        # Move 6: clock_before=250, mtg=3 -> even_share=83.33, 3x=250, spent=250 (NOT past, strictly >)
        self.assertEqual(w["past_3x_even_share"], 1)
        self.assertEqual(w["past_3x_nominal_share"], 1)
        self.assertEqual(w["eligible_3share_moves"], 2)  # moves 1 and 5 (mtg == 4)
        self.assertEqual(w["past_3x_even_share_eligible"], 1)

        b = report["engines"]["B"]
        self.assertEqual(b["period_ends"], 2)
        self.assertAlmostEqual(b["period_end_min_ms"], 800.0)
        self.assertAlmostEqual(b["period_end_median_ms"], 1200.0)

    def test_explicit_timeleft_before_and_after_refill(self):
        # 2/1 cyclic control: period = 1000 ms.
        # White reports pre-refill tl=300ms on move 2 (recon_after = 1000 - 400 - 300 = 300).
        # Black reports post-refill tl=1600ms on move 2 (recon_after = 1000 - 200 - 200 = 600, +1000 = 1600).
        moves = (
            "1. e4 {+0.1/10 0.400s tl=600ms latency=1ms} e5 {+0.1/10 0.200s tl=800ms latency=2ms} "
            "2. Nf3 {+0.1/10 0.300s tl=300ms latency=3ms} Nc6 {+0.1/10 0.200s tl=1600ms latency=4ms}"
        )
        pgn_text = make_pgn(None, moves, tc="2/1", white="PreRefill", black="PostRefill")
        report = ccr.read_pgn(io.StringIO(pgn_text))

        pre = report["engines"]["PreRefill"]
        post = report["engines"]["PostRefill"]
        self.assertEqual(pre["clock_source"], "timeleft")
        self.assertAlmostEqual(pre["period_end_min_ms"], 300.0)
        self.assertAlmostEqual(post["period_end_min_ms"], 600.0)
        self.assertAlmostEqual(report["combined"]["latency"]["median_ms"], 2.5)
        self.assertAlmostEqual(report["combined"]["latency"]["max_ms"], 4.0)


class SpendingProfileTests(unittest.TestCase):
    def test_spent_over_even_share_by_moves_to_go(self):
        # 4/1: four moves a period of 1,000 ms. White spends the even share
        # on every move but the last; Black front-loads and starves the end.
        w = [(250, 750), (250, 500), (250, 250), (240, 1010)]
        b = [(400, 600), (300, 300), (200, 100), (50, 1050)]
        sans = [("Nf3", "Nf6"), ("Ng1", "Ng8"), ("Nf3", "Nf6"), ("Ng1", "Ng8")]
        parts = []
        for i, ((ws, bs), (we, wtl), (be, btl)) in enumerate(zip(sans, w, b), start=1):
            parts.append(f"{i}. {ws} {{+0.10/12 {we / 1000:.3f}s, tl={wtl}ms}} "
                         f"{bs} {{-0.10/12 {be / 1000:.3f}s, tl={btl}ms}}")
        report = ccr.read_pgn(io.StringIO(make_pgn(None, " ".join(parts), tc="4/1")))
        white = report["engines"]["BasiliskA"]["spent_over_even_share"]
        black = report["engines"]["BasiliskB"]["spent_over_even_share"]
        self.assertAlmostEqual(white["4-10"]["mean"], 1.0)
        self.assertAlmostEqual(white["2-3"]["mean"], 1.0)
        self.assertAlmostEqual(white["1"]["mean"], 0.96)
        self.assertAlmostEqual(black["4-10"]["mean"], 1.6)
        self.assertAlmostEqual(black["2-3"]["mean"], (1.5 + 200 / 150) / 2, places=4)
        self.assertAlmostEqual(black["1"]["mean"], 0.5)
        self.assertEqual(black["2-3"]["moves"], 2)
        combined = report["combined"]["spent_over_even_share"]
        self.assertAlmostEqual(combined["2-3"]["mean"], (1 + 1 + 1.5 + 200 / 150) / 4, places=4)
        self.assertIn("Spent over the even share", ccr.markdown(
            {**report, "source": "t", "log_check": None}))


class TimeLossAndRefusalsTests(unittest.TestCase):
    def test_time_forfeit_and_log_scan(self):
        moves = "1. e4 {+0.1/10 0.500s} e5 {+0.1/10 1.050s, Black loses on time}"
        pgn_text = make_pgn(None, moves, tc="40/1", result="1-0", termination="time forfeit")
        log_text = (
            "Started game 1 of 2\n"
            "Finished game 1 (BasiliskA vs BasiliskB): 1-0 {Black loses on time}\n"
            "Timeouts: 1\n"
            "Crashed: 0\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = pathlib.Path(tmp)
            (run_dir / "games.pgn").write_text(pgn_text, encoding="utf-8")
            (run_dir / "fastchess.log").write_text(log_text, encoding="utf-8")
            report = ccr.read(run_dir)
            json_out = run_dir / "out.json"
            rc = ccr.main([str(run_dir), "--json", str(json_out)])
            self.assertEqual(rc, 0)
            parsed_json = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertEqual(parsed_json["combined"]["time_losses"], 1)

        self.assertEqual(report["combined"]["time_losses"], 1)
        self.assertEqual(report["engines"]["BasiliskB"]["time_losses"], 1)
        self.assertEqual(report["engines"]["BasiliskA"]["time_losses"], 0)
        self.assertEqual(len(report["time_losses_detail"]), 1)
        self.assertEqual(report["time_losses_detail"][0]["color"], "black")
        self.assertEqual(report["log_check"]["timeouts_reported"], 1)
        self.assertEqual(report["log_check"]["loses_on_time_lines"], 1)

    def test_refusals(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            with self.assertRaises(ccr.Refused):
                ccr.read(tmp_path / "missing.pgn")
            empty_pgn = tmp_path / "empty.pgn"
            empty_pgn.write_text("", encoding="utf-8")
            with self.assertRaises(ccr.Refused):
                ccr.read(empty_pgn)
            sd_pgn = tmp_path / "sd.pgn"
            sd_pgn.write_text(
                make_pgn(None, "1. e4 {+0.1/10 0.050s}", tc="3+0.03"),
                encoding="utf-8",
            )
            with self.assertRaises(ccr.Refused):
                ccr.read(sd_pgn)


if __name__ == "__main__":
    unittest.main()
