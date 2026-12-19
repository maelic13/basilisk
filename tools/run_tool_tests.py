#!/usr/bin/env python3
"""Every Python tool's tests, side by side: tools/diag/test_*.py and tools/texel/test_*.py.

    python tools/run_tool_tests.py [--jobs N] [NAME ...]

Each file runs in its own process, one that measures time after the others. A failing one prints its output; the slowest
are listed, so that a test which grows shows. With BASILISK_TEXEL naming the
traced tuner the tests that need it run too, and skip without it. Exit status 1
when any file fails.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys
import time

TOOLS = pathlib.Path(__file__).resolve().parent
TIMEOUT = 300
ALONE = ("test_wallclock.py",)  # it measures time


def run(path: pathlib.Path) -> tuple[pathlib.Path, int, float, str]:
    started = time.monotonic()
    try:
        done = subprocess.run([sys.executable, str(path)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              cwd=TOOLS.parent, timeout=TIMEOUT)
        code, output = done.returncode, done.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as late:
        code, output = 1, (late.stdout or b"").decode("utf-8", "replace") + f"\nno end after {TIMEOUT} s"
    return path, code, time.monotonic() - started, output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", help="only the files whose name holds one of these")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    args = parser.parse_args(argv)
    paths = [p for folder in ("diag", "texel") for p in sorted((TOOLS / folder).glob("test_*.py"))
             if not args.names or any(name in p.name for name in args.names)]
    if not paths:
        parser.error("no test file has such a name")
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(run, [p for p in paths if p.name not in ALONE]))
    results += [run(p) for p in paths if p.name in ALONE]
    failed = [r for r in results if r[1]]
    for path, code, _, output in failed:
        print(f"==== {path.name}: exit {code}\n{output}")
    skipped = sum(int(n) for r in results for n in re.findall(r"skipped=(\d+)", r[3]))
    slow = sorted(results, key=lambda r: -r[2])[:5]
    print("slowest: " + ", ".join(f"{p.name} {seconds:.1f} s" for p, _, seconds, _ in slow))
    print(f"{len(results) - len(failed)} of {len(results)} tool test files pass, {skipped} tests skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
