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

#### RESULT — appended 2026-12-02

- Run by the agent on 2026-12-02,
  `python tools/run_c44_reads.py --run census`, exit 0, on the 3,000
  games of each of `c44-frontier` and `c44-frontier10`.
- Share of thinking time by phase, the pass and Stockfish:

  | Clock | Phase | Pass | Stockfish |
  |---|---|---:|---:|
  | `3+0.03` | 18–24 | 43.0% | 48.9% |
  | `3+0.03` | 10–17 | 22.7% | 21.4% |
  | `3+0.03` | 0–9 | 34.3% | 29.6% |
  | `10+0.1` | 18–24 | 42.8% | 47.3% |
  | `10+0.1` | 10–17 | 23.8% | 22.4% |
  | `10+0.1` | 0–9 | 33.4% | 30.3% |

- Milliseconds a move at 18–24: the pass 101.4 and Stockfish 117.5 at
  `3+0.03`, 340.0 and 379.6 at `10+0.1`; the pass spends 14% and 10% less
  time on each opening move, and more in the endgame.
- Stockfish over the pass, by phase:

  | Clock | Phase | Nodes a second | Nodes a move |
  |---|---|---:|---:|
  | `3+0.03` | 18–24 | 1.391 | 1.612 |
  | `3+0.03` | 10–17 | 1.359 | 1.304 |
  | `3+0.03` | 0–9 | 1.363 | 1.194 |
  | `10+0.1` | 18–24 | 1.371 | 1.530 |
  | `10+0.1` | 10–17 | 1.372 | 1.299 |
  | `10+0.1` | 0–9 | 1.377 | 1.260 |

- Mean depth without mate scores at 18–24: the pass 14.14 against 16.14
  at `3+0.03`, 17.47 against 19.52 at `10+0.1`, two plies behind in the
  opening at both clocks, where time and throughput compound (1.61 and
  1.53 times the nodes a move).

#### PREDICTION CALIBRATION

- Share at 18–24 at `3+0.03`, the pass 43% and Stockfish 48%, each
  ±1.5: hit, 43.0% and 48.9%.
- At `10+0.1` within 3 points of `3+0.03`: hit, 42.8% (−0.2) and 47.3%
  (−1.6).
- Stockfish over the pass at 18–24 in nodes a second, 1.40 (band 1.36 to
  1.44): hit, 1.391.
- Disposition: COMPLETE, a measurement. D.1's candidate in time: Stockfish
  puts about five points more of its clock into the opening, where the
  pass is two plies behind, and the pass about five more into the
  endgame; D.1's arms price it, not this read.
