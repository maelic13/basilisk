#!/usr/bin/env python3
"""Tests for .github/what-changed.sh: which CI jobs a pull request runs."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LISTS = ("tests", "tuner", "binaries")


def git(where: Path, *args: str) -> str:
    done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *args],
                          cwd=where, capture_output=True, text=True, check=True)
    return done.stdout


def bash() -> str:
    """Git's own bash on Windows, where the bash on PATH can be WSL's."""
    if os.name == "nt":
        for folder in Path(git(ROOT, "--exec-path").strip()).parents:
            if (folder / "bin" / "bash.exe").is_file() and (folder / "cmd").is_dir():
                return str(folder / "bin" / "bash.exe")
    return shutil.which("bash") or "bash"


class WhatChanged(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(cls.temp.cleanup)
        cls.repo = Path(cls.temp.name)
        shutil.copytree(ROOT / ".github", cls.repo / ".github")
        for name in ("src/a.cpp", "docs/a.md", "tools/texel/README.md"):
            (cls.repo / name).parent.mkdir(parents=True, exist_ok=True)
            (cls.repo / name).write_text("a line that a rename keeps\n" * 9, encoding="utf-8")
        git(cls.repo, "init", "-q")
        git(cls.repo, "add", "-A")
        git(cls.repo, "commit", "-qm", "base")
        cls.base = git(cls.repo, "rev-parse", "HEAD").strip()

    def changed(self, *names: str, move: tuple[str, str] | None = None, event: str = "pull_request") -> set[str]:
        git(self.repo, "reset", "-q", "--hard", self.base)
        for name in names:
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / name).write_text("changed\n", encoding="utf-8")
        if move:
            git(self.repo, "mv", *move)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "change")
        done = subprocess.run([bash(), ".github/what-changed.sh"], cwd=self.repo, capture_output=True, text=True,
                              env={**os.environ, "GITHUB_EVENT_NAME": event}, check=True)
        printed = dict(line.split("=") for line in done.stdout.split())
        self.assertEqual(set(printed), set(LISTS))
        return {name for name, value in printed.items() if value == "true"}

    def test_a_change_no_job_reads_runs_none(self) -> None:
        self.assertEqual(self.changed("logo/basilisk.png", "README.md", "docs/a.md", "tools/texel/README.md",
                                      "tools/nps.py", "a_new_folder/file"), set())

    def test_each_list_answers_for_its_own_files(self) -> None:
        self.assertEqual(self.changed("src/a.cpp"), {"tests", "binaries"})
        self.assertEqual(self.changed("tools/texel/fit.py"), {"tuner"})
        self.assertEqual(self.changed("tools/diag/verify_isa.py", "docs/a.md"), {"binaries"})

    def test_a_file_moved_out_of_a_list_counts(self) -> None:
        self.assertEqual(self.changed(move=("src/a.cpp", "docs/b.cpp")), {"tests", "binaries"})

    def test_only_a_pull_request_skips(self) -> None:
        self.assertEqual(self.changed("docs/a.md", event="push"), set(LISTS))

    def test_every_listed_path_exists(self) -> None:
        for name in LISTS:
            paths = (ROOT / ".github" / "reads" / name).read_text(encoding="utf-8").split()
            git(ROOT, "ls-files", "--error-unmatch", "--", *paths)  # fails on a path with no tracked file


if __name__ == "__main__":
    unittest.main()
