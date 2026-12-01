# BAS-M32

**BAS-M32 — C.4.4: the frontier pair after the speed pass, at `3+0.03`**

- Date / owner / category: registered 2026-12-01, before any game;
  maintainer-run, agent-read; measurement. Runs only after BAS-P68 accepts
  the pass (the cluster shape's stage 7); the launcher refuses otherwise.
- Arms:
  - The pass: `tools/test_engines/basilisk-c44-pass-pext-pgo.exe`, BAS-P68's
    arm A (`b2584a7`, `bench 13` 3,525,148).
  - Stockfish 16 HCE:
    `D:\chess\engines\stockfish-16-x64-bmi2-classical-pgo.exe`, SHA-256
    041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442
    (BAS-M18's), `Use NNUE=false`, otherwise at its defaults.
- Research question: how much of BAS-M31's deficit does the pass recover
  in games, and how far have its nodes a second and its depth moved against
  BAS-M27's and BAS-M31's figures?
- Conditions: `python tools/run_c44_reads.py --run frontier`; Colosseum CLI,
  a match with an external second arm, 3,000 games at `3+0.03`, UHO
  `UHO_Lichess_4852_v1.epd` in random order, margin 20 ms, 1T, Hash 64,
  concurrency 14, no adjudication, no tablebases, the wrapper's 1% fault
  allowance for the foreign engine. Seed 511002, BAS-M31's `frontier`: the
  same openings in the same order against the head the pass started from.
  One fixed match, never extended or replaced. Dry run accepted 2026-12-01.
- Not run: an odds read. BAS-M31's retry trigger named "both clocks, the
  odds reset to that pair's own ratio"; PLAN C.4.4, as the maintainer set
  it on 2026-11-30, carries this pair and BAS-M33 and no odds read.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-01

- Elo, the pass less Stockfish 16 HCE: −23, 80% band −33 to −13. Basis:
  BAS-M31's −28.4 and BAS-P66's predicted +2.8% at BAS-M31's 129 Elo a
  doubling, +5.
- This read less BAS-M31's `frontier`: +5 ± 11.4 (the two reads' 95%
  half-widths in quadrature).
- The pass's nodes a second from the move comments, over BAS-M31's head:
  1.028, 80% band 1.010 to 1.045. Stockfish's over the pass's: 1.37,
  against 1.388 (BAS-M27) and 1.388 (BAS-M31).
- Mean depth without mate scores: about 18.2 against BAS-M31's 18.14;
  the change under 0.2 plies.
- Falsifiers:
  - The pass's nodes a second in the games at or under BAS-M31's head's:
    the pass's speed does not reach the game, whatever the Elo reads.
  - This read below BAS-M31's −36.5 lower bound.
