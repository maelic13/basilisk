"""The evaluation's tune options in an engine process (a Tune build): reuse and the box.

    python eval_tune_process_check.py <engine> <case>

reuse   An SPSA slot plays many games in one process under different values
        (tools/colosseum/spsa-tune.toml, engine-processes = "per-slot"). A
        process that searched under values A and then takes values B and
        `ucinewgame` must search as a fresh process at B: same best move, same
        score, same node count, at a fixed node budget on one thread.
box     The tune's first iteration moves every coordinate at once. Fresh
        processes at the box's corners (all low, all high, alternating) and at
        two first-iteration arms (every coordinate two generator steps off its
        seed, random signs, clipped) each search three positions to a fixed
        depth, give a legal-looking best move and exit 0.

Exit 0 when the case holds, 1 when it does not, 2 on a harness error. The
C.6.1 packet's Amendment 1, A1.8, asks for both.
"""

import os
import queue
import random
import re
import subprocess
import sys
import threading
import time

POSITIONS = [
    "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
    "r2q1rk1/pp2bppp/2n1pn2/3p4/3P4/2NBPN2/PP3PPP/R2Q1RK1 w - - 0 30",
    "8/8/4b3/1P6/3B2k1/8/5K2/8 w - - 0 1",
]
OPTION = re.compile(r"^option name (Eval\w+) type spin default (-?\d+) min (-?\d+) max (-?\d+)$")
MOVE = re.compile(r"^[a-h][1-8][a-h][1-8][nbrq]?$")


class HarnessError(Exception):
    pass


class Engine:
    """One process; stdout read on a thread, so a wait has a deadline."""

    def __init__(self, exe):
        self.proc = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.lines = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.proc.stdout:
            self.lines.put(line.rstrip("\r\n"))
        self.lines.put(None)

    def send(self, command):
        self.proc.stdin.write(command + "\n")
        self.proc.stdin.flush()

    def until(self, prefix, timeout=300):
        seen, deadline = [], time.monotonic() + timeout
        while True:
            try:
                line = self.lines.get(timeout=max(0.0, deadline - time.monotonic()))
            except queue.Empty:
                raise AssertionError(f"no `{prefix}` within {timeout} s")
            if line is None:
                raise AssertionError(f"the process ended before `{prefix}`")
            seen.append(line)
            if line.startswith(prefix):
                return seen

    def quit(self):
        self.send("quit")
        code = self.proc.wait(timeout=60)
        if code != 0:
            raise AssertionError(f"exit code {code}")


def converse(exe, commands, timeout=300):
    """Runs one process over the commands, waiting for `uciok`, `readyok` and
    each `bestmove`, then quits; returns its stdout lines."""
    engine, out = Engine(exe), []
    try:
        for command in commands:
            engine.send(command)
            if command == "uci":
                out += engine.until("uciok", timeout)
            elif command == "isready":
                out += engine.until("readyok", timeout)
            elif command.startswith("go "):
                out += engine.until("bestmove", timeout)
        engine.quit()
    finally:
        if engine.proc.poll() is None:
            engine.proc.kill()
    return out


def options_of(exe):
    found = []
    for line in converse(exe, ["uci"]):
        m = OPTION.match(line)
        if m:
            found.append((m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))))
    if len(found) != 55:
        raise HarnessError(f"{len(found)} Eval options advertised, expected 55")
    return found


def setoptions(values):
    return [f"setoption name {name} value {value}" for name, value in values.items()]


def searches(budget):
    out = []
    for fen in POSITIONS:
        out += ["ucinewgame", f"position fen {fen}", f"go {budget}", "isready"]
    return out


def results(lines):
    """(bestmove, last score, last nodes) per search, in order."""
    out, score, nodes = [], None, None
    for line in lines:
        if line.startswith("info ") and " score " in line:
            parts = line.split()
            if "score" in parts:
                i = parts.index("score")
                score = " ".join(parts[i + 1:i + 3])
            if "nodes" in parts:
                nodes = parts[parts.index("nodes") + 1]
        elif line.startswith("bestmove "):
            out.append((line.split()[1], score, nodes))
            score, nodes = None, None
    return out


def draw(options, rng):
    return {name: rng.randint(low, high) for name, _, low, high in options}


def case_reuse(exe):
    options = options_of(exe)
    rng = random.Random(69001)
    a, b = draw(options, rng), draw(options, rng)
    budget = "nodes 40000"
    reused = results(converse(exe, ["uci", "isready"] + setoptions(a) + searches(budget)
                              + setoptions(b) + searches(budget)))[len(POSITIONS):]
    fresh = results(converse(exe, ["uci", "isready"] + setoptions(b) + searches(budget)))
    if len(reused) != len(POSITIONS) or len(fresh) != len(POSITIONS):
        raise HarnessError(f"searches answered: reused {len(reused)}, fresh {len(fresh)}")
    ok = reused == fresh
    for fen, r, f in zip(POSITIONS, reused, fresh):
        print(f"{'ok  ' if r == f else 'DIFF'} {fen}: reused {r}, fresh {f}")
    return ok


def step_of(low, high):
    return max(2, (high - low + 8) // 16)


def case_box(exe):
    options = options_of(exe)
    rng = random.Random(69001)
    corners = {
        "all low": {name: low for name, _, low, _ in options},
        "all high": {name: high for name, _, _, high in options},
        "alternating": {name: (low if k % 2 else high) for k, (name, _, low, high) in enumerate(options)},
    }
    for arm in (1, 2):
        corners[f"first-iteration arm {arm}"] = {
            name: min(high, max(low, seed + rng.choice((-2, 2)) * step_of(low, high)))
            for name, seed, low, high in options}
    ok = True
    for label, values in corners.items():
        try:
            found = results(converse(exe, ["uci", "isready"] + setoptions(values) + searches("depth 9")))
        except (AssertionError, subprocess.TimeoutExpired) as error:
            print(f"FAIL {label}: {error}")
            ok = False
            continue
        good = len(found) == len(POSITIONS) and all(MOVE.match(move) for move, _, _ in found)
        print(f"{'ok  ' if good else 'FAIL'} {label}: {[move for move, _, _ in found]}")
        ok &= good
    return ok


def main(argv):
    if len(argv) != 2 or argv[1] not in ("reuse", "box"):
        print(__doc__, file=sys.stderr)
        return 2
    exe = os.path.abspath(argv[0])
    if not os.path.isfile(exe):
        print(f"harness error: no engine at {exe}", file=sys.stderr)
        return 2
    try:
        ok = case_reuse(exe) if argv[1] == "reuse" else case_box(exe)
    except HarnessError as error:
        print(f"harness error: {error}", file=sys.stderr)
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
