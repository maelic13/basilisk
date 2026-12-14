# BAS-M41

**BAS-M41 — D.1: the clock census on the frozen head's games**

- Date / owner / category: 2026-12-14, agent; measurement, zero games (PLAN
  D.1, *A zero-game census before the arms*). Exploratory: no prediction was
  frozen before the read.
- Instrument: `tools/diag/clock_census.py`, with its test. A PGN does not
  record the engine's budget, but the budget follows from the clock, the
  increment, the overhead and the game's ply, so the tool computes it again.
  `check` compares it with the engine's own `TM_Debug` line: 144 of 144 clocks
  agree on the frozen head and on 1.12.0.
- Run: `python tools/diag/clock_census.py read tools/results/c9-frontier`
  (BAS-M36, 3,000 games against Stockfish 16 HCE) and `c9-pool --engine
  Basilisk` (BAS-M38, 1,600 games against the four targets), both `3+0.03`,
  1T. Output in `tools/results/d1/`. Scores are in internal units: both runs
  predate the printed scale.

#### RESULT

The head's moves against its own budget, `frontier`:

| Moves | ms a move | Time past the optimum | Moves at 3x the optimum | Mean time over optimum |
|---|---:|---:|---:|---:|
| all (207,316) | 67.6 | 27.8% | 1.78% | 1.112 |
| own moves 1–10 | 107.8 | 30.7% | 1.92% | 1.337 |
| own moves 11–20 | 105.9 | 31.2% | 2.33% | 1.339 |
| own moves 21–40 | 78.2 | 29.3% | 2.54% | 1.251 |
| own moves 41–60 | 42.1 | 23.1% | 1.75% | 1.011 |
| own moves 61 and later | 25.9 | 11.8% | 0.26% | 0.712 |
| own score even | 77.6 | 27.3% | 1.40% | 1.151 |
| own score won | 54.8 | 28.3% | 2.08% | 1.146 |
| own score lost | 54.3 | 33.8% | 4.01% | 1.215 |

`pool` reads the same: 27.3% of the time past the optimum and 1.69% of moves
at three times it.

Share of the base clock spent after an engine's first moves:

| Engine | 10 moves | 20 | 30 | 40 |
|---|---:|---:|---:|---:|
| the head, `frontier` | 0.359 | 0.713 | 1.006 | 1.238 |
| Stockfish 16 HCE, `frontier` | 0.432 | 0.811 | 1.095 | 1.287 |
| the head, `pool` | 0.353 | 0.702 | 0.985 | 1.214 |
| Rybka 4.1, `pool` | 0.441 | 0.787 | 1.037 | 1.228 |
| Houdini 3, `pool` | 0.385 | 0.739 | 1.032 | 1.258 |

Time by phase (`time_by_phase.py`, BAS-M34's read on this head): 43.3% of the
head's thinking at phase 18–24 against Stockfish's 48.0%, 104.9 ms a move
against 117.4, and 14.07 plies against 16.15.

#### READING

- The head spends less early than Stockfish 16: 0.71 of its base clock in
  twenty moves against 0.81. Rarog read 0.60 against 0.75 for the hybrid
  clock it replaced (RAR-R34).
- The far overrun is small: 1.8% of moves at three times the optimum, against
  6.1% for Rarog's hybrid and under the 3% at which PLAN asks for
  `increaseDepth` on its own.
- 43% of the head's moves are made with under half a second left, at 34.6 ms
  each, about the increment.
- Disposition: COMPLETE, an observation. It accepts nothing.
