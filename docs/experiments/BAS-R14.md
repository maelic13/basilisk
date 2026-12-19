# BAS-R14

**BAS-R14 — D.1: the wall-clock overhead read again, on the engine with the
new clock, against Stockfish 19 on the same host**

- Date / owner / category: registered 2026-12-19, before the read; agent-run on
  the maintainer's word of the same day; measurement.
- **Binary:** `tools/test_engines/basilisk-d1-head-pext-pgo.exe`, Release PEXT
  final-PGO, Clang 23.1.7, revision `647930d`, `bench 13` 3,175,461, SHA-256
  `60C51E77A77CD095A667BE4B5E521A9C2FDA89AB176D54AE4EF9A9A531EFC339`.
  **Reference:** BAS-R08's Stockfish 19, SHA-256
  `45BC8E4969147DB9C2EB533810637994619BFF0EACC81CCFD9854394901BCBD0`.
- Research question: what does a clocked move cost outside the search, at one
  thread and at four, and does the reserve of two `Move Overhead` (20 ms, and 30
  more with helpers) cover it? BAS-R08 is six weeks old; since then the helpers
  read the stop at every node (BAS-R09) and the clock is new.

#### CONDITIONS

BAS-R08's, unchanged: `tools/diag/wallclock.py`, `go nodes 1000` (500 rounds),
`go movetime` 50, 100 and 300 and a ponderhit on an expired `1000+10` clock (100
rounds each), 50 positions, Threads 1 and 4, Hash 64, CPUs 2, 4, 6 and 8. The
archive is `tools/results/d1-wallclock`. The host check runs before and after.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-19, before the read

- One thread: every median within 0.15 ms of BAS-R08's (0.85).
- Four threads: the `movetime` overshoot 0.70 to 0.90 ms, down from about 0.98
  by BAS-R09's 0.25 (0.7).
- No trial past 10 ms, no early and no missing `bestmove` (0.9).
- Most likely failure: one slow trial from the host.

#### Registered rule

- **The reserve covers it** if no trial at either thread count costs more than
  10 ms, one `Move Overhead`, and no `bestmove` is early or missing.
- A median of Basilisk's over 1.0 ms, at either thread count, is a finding for
  D.2. BAS-R08's line was a gap to Stockfish, whose whole-millisecond clock stops
  it early; the gap is printed here and decides nothing.
- A read whose host check fails before or after is repeated whole.

#### RESULT — append after exposure

#### PREDICTION CALIBRATION — preserve the original prediction above
