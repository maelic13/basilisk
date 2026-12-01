# BAS-M34

**BAS-M34 — C.4.4: time by phase on the frontier pair's games at both clocks**

- Date / owner / category: registered 2026-12-01, before BAS-M32 and BAS-M33
  play; agent-run on their returned games; measurement, zero games (PLAN
  C.4.4, added 2026-11-30 from `analysis/rarog_import_2026-11-30.md` §7).
- Instrument: `tools/diag/time_by_phase.py`, committed with its test. It
  reads the move comments: each move is charged to the piece-count phase of
  the board it was played from (knights and bishops 1, rooks 2, queens 4,
  capped at 24), in bands 18–24, 10–17 and 0–9. Per engine and band: the
  share of its thinking time, milliseconds a move, nodes a move, nodes a
  second, and mean depth without mate scores. The test reproduces the
  residual packet's §11.4 table, read once exploratory on BAS-M31's games,
  number for number; a planted fault (mate scores in the depth) fails it.
- Run: `python tools/run_c44_reads.py --run census`, on `c44-frontier` and
  `c44-frontier10`.
- Research question: how each engine spends its clock by phase at both
  clocks. It sizes D.1's candidate in time, not in Elo. Its first reader
  is the maintainer's decision on D.1's place; D.1 takes it again on its
  own entry head.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-01

- At `3+0.03`, the share of thinking time at phase 18–24: the pass 43%
  (the clock is unchanged since BAS-M31), Stockfish 48%; each within 1.5
  points.
- At `10+0.1`: the same two shares within 3 points of their `3+0.03`
  values. The time manager's shape does not depend on the clock's length.
- Stockfish's nodes a second over the pass's at phase 18–24: 1.40 at
  `3+0.03` (BAS-M31's 1.448 over the pass's predicted +2.8%), 80% band
  1.36 to 1.44.
- Not Elo evidence; nothing is accepted on it.
