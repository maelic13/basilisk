#!/usr/bin/env python3
"""A fake UCI engine with known signals: the planted case for clock_signals.py.

It plays the first legal move in UCI order. Each search prints depths 1 to 6;
at the side's ply p the score at depth d is p + 3 (d - 6), and the line's first
move is 0000 at depths 1 and 2 and the played move from depth 3 on. Depth 6 is
preceded by a lowerbound line, and a depth 7 that only ever fails low follows
it: neither is a completed iteration. `Delay` makes each search take that many
milliseconds, to plant a time loss.
"""
from __future__ import annotations

import sys
import time

import chess

delay_ms = 0.0


def say(line: str) -> None:
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def main() -> None:
    global delay_ms
    board = chess.Board()
    for raw in sys.stdin:
        tokens = raw.split()
        if not tokens:
            continue
        cmd = tokens[0]
        if cmd == "uci":
            say("id name ClockSignalsFake")
            say("option name Delay type spin default 0 min 0 max 100000")
            say("uciok")
        elif cmd == "isready":
            say("readyok")
        elif cmd == "setoption" and len(tokens) >= 5 and tokens[2] == "Delay":
            delay_ms = float(tokens[4])
        elif cmd == "position" and tokens[1] == "fen":
            at = tokens.index("moves") if "moves" in tokens else len(tokens)
            board = chess.Board(" ".join(tokens[2:at]))
            for move in tokens[at + 1:]:
                board.push_uci(move)
        elif cmd == "go":
            if delay_ms:
                time.sleep(delay_ms / 1000.0)
            best = sorted(m.uci() for m in board.legal_moves)[0]
            p = board.ply()
            for depth in range(1, 7):
                first = "0000" if depth <= 2 else best
                score = p + 3 * (depth - 6)
                if depth == 6:
                    say(f"info depth 6 seldepth 6 score cp 999 lowerbound nodes 1 time 6 pv {first}")
                say(f"info depth {depth} seldepth {depth} score cp {score} nodes {depth} time {depth} pv {first}")
            say("info depth 7 seldepth 7 score cp -999 upperbound nodes 1 time 7 pv 0000")
            say("info string tm iter depth=6 searched=6 score=0 average=0 elapsed_ms=1.0 falling=0.576"
                " reduction=1.000 instability=1.077 effort=0.838 total_ms=10.0")
            say(f"bestmove {best}")
        elif cmd == "quit":
            return


if __name__ == "__main__":
    main()
