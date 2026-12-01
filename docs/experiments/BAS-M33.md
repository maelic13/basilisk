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
