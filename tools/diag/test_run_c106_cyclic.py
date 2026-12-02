#!/usr/bin/env python3
"""Unit tests for tools/run_c106_cyclic.py (zero engine runs, zero CPU load)."""

from __future__ import annotations

import hashlib
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import run_c106_cyclic as rcc  # noqa: E402


def write_fake_build(directory: pathlib.Path, **manifest_overrides: str) -> tuple[pathlib.Path, str]:
    payload = b"fake-basilisk-binary"
    sha = hashlib.sha256(payload).hexdigest().upper()
    exe = directory / "basilisk-c44-pass-pext-pgo.exe"
    exe.write_bytes(payload)
    fields = {
        "revision": rcc.BUILD["revision"],
        "dirty_diff": "clean",
        "bench": str(rcc.BUILD["bench"]),
        "binary_sha256": sha,
        "flavor": "pext-pgo-release",
        "arm_option": "none",
        "compiler": "clang version 23.1.5",
    }
    fields.update(manifest_overrides)
    manifest = exe.with_suffix(".manifest.txt")
    manifest.write_text("\n".join(f"{k}: {v}" for k, v in fields.items()) + "\n", encoding="utf-8")
    return exe, sha


class BuildFastchessArgvTests(unittest.TestCase):
    def test_40_1_and_40_10_argv_shape(self):
        engine = pathlib.Path("/tmp/basilisk.exe")
        book = pathlib.Path("/tmp/uho.epd")
        fc = pathlib.Path("/tmp/fastchess.exe")
        pgn = pathlib.Path("/tmp/games.pgn")

        argv_1 = rcc.build_fastchess_argv(
            fastchess_path=fc,
            engine_path=engine,
            book_path=book,
            pgn_out=pgn,
            tc="40/1",
            rounds=200,
            seed=106001,
            concurrency=14,
            affinity_cpus="1,2,3,4,5,6,7,8,9,10,11,12,13,14",
        )
        joined_1 = " ".join(argv_1)
        self.assertIn("name=BasiliskA", argv_1)
        self.assertIn("name=BasiliskB", argv_1)
        self.assertEqual(argv_1.count(f"cmd={engine}"), 2)
        self.assertIn("tc=40/1", argv_1)
        self.assertIn("timemargin=20", argv_1)
        self.assertIn("-rounds", argv_1)
        self.assertEqual(argv_1[argv_1.index("-rounds") + 1], "200")
        self.assertEqual(argv_1[argv_1.index("-srand") + 1], "106001")
        self.assertIn("timeleft=true", joined_1)
        self.assertIn("latency=true", joined_1)
        self.assertIn("nodes=true", joined_1)
        self.assertIn("-use-affinity", argv_1)
        self.assertNotIn("-draw", argv_1)
        self.assertNotIn("-resign", argv_1)
        self.assertNotIn("-sprt", argv_1)

        argv_10 = rcc.build_fastchess_argv(
            fastchess_path=fc,
            engine_path=engine,
            book_path=book,
            pgn_out=pgn,
            tc="40/10",
            rounds=500,
            seed=106002,
            concurrency=14,
            affinity_cpus="1,2,3",
        )
        self.assertIn("tc=40/10", argv_10)
        self.assertEqual(argv_10[argv_10.index("-rounds") + 1], "500")
        self.assertEqual(argv_10[argv_10.index("-srand") + 1], "106002")


class CheckBuildTests(unittest.TestCase):
    def test_valid_and_mismatch_refusals(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            exe, sha = write_fake_build(tmp_path)
            with mock.patch.dict(rcc.BUILD, {"sha": sha}):
                fields = rcc.check_build(exe)
                self.assertEqual(fields["bench"], str(rcc.BUILD["bench"]))

                # SHA mismatch on binary
                exe.write_bytes(b"corrupted")
                with self.assertRaisesRegex(rcc.Refused, "PROVENANCE MISMATCH"):
                    rcc.check_build(exe)

            # Manifest mismatches
            for key, bad_val in (
                ("dirty_diff", "dirty"),
                ("bench", "12345"),
                ("revision", "0000000"),
                ("flavor", "tune"),
                ("compiler", ""),
            ):
                sub = tmp_path / key
                sub.mkdir()
                exe_m, sha_m = write_fake_build(sub, **{key: bad_val})
                with mock.patch.dict(rcc.BUILD, {"sha": sha_m}):
                    with self.assertRaisesRegex(rcc.Refused, "PROVENANCE MISMATCH"):
                        rcc.check_build(exe_m)


class OverwriteAndAffinityTests(unittest.TestCase):
    def test_refuses_non_empty_existing_pgn(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp)
            (out_dir / "games.pgn").write_text("[Event \"done\"]\n", encoding="utf-8")
            with self.assertRaisesRegex(rcc.Refused, "REFUSING TO OVERWRITE"):
                rcc.run_leg(
                    leg="40-1",
                    dry_run=True,
                    engine_path=out_dir / "missing.exe",
                    book_path=out_dir / "missing.epd",
                    fastchess_path=out_dir / "fastchess.exe",
                    out_dir=out_dir,
                    requested_concurrency=None,
                    max_busy_percent=15.0,
                )

    def test_concurrency_and_affinity_16_core_topology(self):
        physical, conc, cpus = rcc.resolve_concurrency_and_affinity(
            requested=None,
            reserve_cores=2,
            physical_cores=16,
            game_cpus=list(range(1, 16)),
        )
        self.assertEqual(physical, 16)
        self.assertEqual(conc, 14)
        self.assertEqual(cpus, "1,2,3,4,5,6,7,8,9,10,11,12,13,14")

        with self.assertRaises(rcc.Refused):
            rcc.resolve_concurrency_and_affinity(
                requested=16,
                reserve_cores=2,
                physical_cores=16,
                game_cpus=list(range(1, 16)),
            )


class HostIdleAndVersionTests(unittest.TestCase):
    def test_competing_process_and_busy_cpu_refused(self):
        with mock.patch.object(rcc, "_list_competing_processes", return_value=["fastchess.exe (pid 999)"]):
            with self.assertRaisesRegex(rcc.Refused, "HOST BUSY"):
                rcc.check_host_idle()

        with mock.patch.object(rcc, "_list_competing_processes", return_value=[]):
            with mock.patch.object(rcc, "_sample_cpu_busy_percent", return_value=42.0):
                with self.assertRaisesRegex(rcc.Refused, "HOST BUSY"):
                    rcc.check_host_idle(max_busy_percent=15.0)

        with mock.patch.object(rcc, "_list_competing_processes", return_value=[]):
            with mock.patch.object(rcc, "_sample_cpu_busy_percent", return_value=2.5):
                res = rcc.check_host_idle(max_busy_percent=15.0)
                self.assertEqual(res["busy_percent"], 2.5)

    def test_fastchess_version_floor(self):
        with tempfile.TemporaryDirectory() as tmp:
            fc = pathlib.Path(tmp) / "fastchess.exe"
            fc.write_bytes(b"stub")
            old_proc = mock.Mock(returncode=0, stdout="fastchess 1.6.9\n", stderr="")
            new_proc = mock.Mock(returncode=0, stdout="fastchess alpha 1.8.0\n", stderr="")
            with mock.patch.object(sys, "platform", "win32"):
                with mock.patch.object(rcc.subprocess, "run", return_value=old_proc):
                    with self.assertRaises(rcc.Refused):
                        rcc.check_fastchess_version(fc)
                with mock.patch.object(rcc.subprocess, "run", return_value=new_proc):
                    self.assertIn("1.8.0", rcc.check_fastchess_version(fc))


class BuildSelectionTests(unittest.TestCase):
    def test_each_leg_pins_its_own_build(self):
        saved = dict(rcc.BUILD)
        try:
            rcc.select_build("40-10")
            self.assertEqual(rcc.BUILD["sha"], rcc.BUILDS["pass"]["sha"])
            with mock.patch.dict(rcc.BUILDS["fix"], {"sha": None}):
                with self.assertRaises(rcc.Refused):
                    rcc.select_build("fix-40-10")
            with mock.patch.dict(rcc.BUILDS["fix"], {"sha": "AB" * 32, "revision": "c" * 40}):
                rcc.select_build("fix-40-1")
                self.assertEqual(rcc.BUILD["filename"], "basilisk-c107-fix-pext-pgo.exe")
                self.assertEqual(rcc.LEGS["fix-40-1"]["dir"], "c107-40-1")
        finally:
            rcc.BUILD.clear()
            rcc.BUILD.update(saved)


if __name__ == "__main__":
    unittest.main()
