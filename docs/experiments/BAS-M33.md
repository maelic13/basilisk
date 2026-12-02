# BAS-M33

**BAS-M33 — C.4.4: the frontier pair after the speed pass, at `10+0.1`**

- Date / owner / category: registered 2026-12-01, before any game;
  maintainer-run, agent-read; measurement (PLAN C.4.4, added 2026-11-30 from
  `analysis/rarog_import_2026-11-30.md` §7). Runs only after BAS-P68 accepts
  the pass; the launcher refuses otherwise.
- Arms: BAS-M32's two binaries and options.
- Research question: every frontier read so far is `3+0.03`, one thread,
  one host, and the deficit is throughput (BAS-M31). Is §1's meter a
  short-clock figure: does the same pair at a longer clock read a smaller
  deficit?
- Conditions: `python tools/run_c44_reads.py --run frontier10`; BAS-M32's
  conditions at `10+0.1` (`match-fixed-ltc.toml`), seed 511002, so the same
  openings in the same order.
- Size: 3,000 games, BAS-M32's, so the two clocks' difference carries both
  reads' error equally: about ±8 Elo each and ±11.5 on the difference.
  About 2 hours at 14 games at once (BAS-M31's games took 9.5 seconds of
  thinking each; this clock is 3.3 times longer). An eight-game smoke on
  2026-12-01 had no fault and no time loss.
- Registered design: one fixed match, never extended or replaced. It
  accepts nothing and moves no step.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-01

- Elo, the pass less Stockfish 16 HCE: −17, 80% band −32 to −2.
- This read less BAS-M32: +6, 80% band −8 to +20; above 0 with P = 0.7.
- Basis: a throughput deficit is worth less where a doubling buys less,
  and a doubling buys less at a longer clock. The equal-nodes lead (+33.2
  at `3+0.03`, BAS-M31) is not read here and may move either way.
- Falsifier of "the meter is a short-clock figure": this read below
  BAS-M32's by more than the difference's half-width, the deficit wider at
  the longer clock.
- What it does not say: Elo a doubling at this clock. That needs an odds
  read, which is not registered.

#### RESULT — appended 2026-12-02

- Run by the maintainer on 2026-12-02 after BAS-M32;
  `tools/results/c44-frontier10/`, 3,000 games in 1 h 55 min, no fault, no
  time loss.
- **The pass less Stockfish 16 HCE: −18.9 Elo ± 7.2 (−32.7 nElo ± 12.4)**,
  784-1269-947, pentanomial [50, 414, 710, 301, 25].
- From the move comments: the pass 2.11M nodes a second and 468,905 nodes
  a move; Stockfish 2.85M and 640,255. Stockfish searched 1.351 times the
  pass's nodes a second and 1.365 times its nodes a move, against 1.340
  and 1.367 at `3+0.03` (BAS-M32): the throughput deficit is the same at
  both clocks.
- Mean depth without mate scores 23.73 against Stockfish's 22.34, medians
  19 and 20.
- This read less BAS-M32: −6.0 ± 10.7. The falsifier, below BAS-M32 by
  more than the difference's half-width, did not fire.
- Reading: the meter is not a short-clock figure. At 3.3 times the clock
  the same throughput deficit costs as much or a little more, not less.

#### PREDICTION CALIBRATION

- Elo −17 (band −32 to −2): hit, −18.9.
- This read less BAS-M32, +6 (band −8 to +20, P(>0) 0.7): inside the
  band at −6.0, on the wrong side of zero. The basis, that a doubling buys
  less at a longer clock, did not show at this size; the difference is
  within its own noise either way.
- Conditional lesson: from `3+0.03` to `10+0.1` a deficit in throughput
  is not discounted for this pair; price a speed gain at the short clock's
  Elo a doubling until an odds read at the longer clock says otherwise.
- Disposition: COMPLETE, a measurement.
