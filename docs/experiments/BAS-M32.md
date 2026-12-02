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

#### RESULT — appended 2026-12-02

- Run by the maintainer on 2026-12-02 after BAS-P68's H1;
  `tools/results/c44-frontier/`, 3,000 games in 33 minutes, no fault, no
  time loss.
- **The pass less Stockfish 16 HCE: −12.9 Elo ± 7.9 (−20.2 nElo ± 12.4)**,
  806-1277-917, pentanomial [75, 385, 672, 312, 56].
- From the move comments: the pass 2.06M nodes a second and 139,994 nodes
  a move; Stockfish 2.76M and 191,395. Stockfish searched 1.340 times the
  pass's nodes a second and 1.367 times its nodes a move, against 1.388
  and 1.408 in BAS-M31.
  - Stockfish itself read 1.5% faster than in BAS-M31 (2.76M against
    2.72M): the host, not either engine. Against Stockfish the pass
    gained 3.6% in nodes a second and 3.0% in nodes a move, against
    BAS-P65's +3.71% on `bench`.
  - Mean depth without mate scores 18.48 against Stockfish's 18.28; in
    BAS-M31 18.14 against 18.19. Against Stockfish the pass gained 0.25
    of a ply.
- This read less BAS-M31's `frontier`: +15.5 ± 11.4.
- Neither falsifier fired: the pass's nodes a second in the games are
  above the head's (2.06M against 1.96M; 1.036 against Stockfish), and
  the read is above BAS-M31's lower bound of −36.5.

#### PREDICTION CALIBRATION

- Elo −23 (band −33 to −13): missed by 0.1, above the band. The
  difference from BAS-M31, +5 predicted, read +15.5 ± 11.4: about 1.8
  standard errors above. At BAS-M31's 129 Elo a doubling, the 3.6% the
  pass gained is worth +6.6; the excess is within two standard errors, and
  BAS-P68's +6.9 against the head is the better measure of the pass.
- Nodes a second over the head's: predicted 1.028 (band 1.010 to 1.045),
  read 1.051 raw and 1.036 against Stockfish. The raw figure is above the
  band because the host read faster; the band did not price drift
  between days. Stockfish over the pass: predicted 1.37, read 1.340.
- Depth: predicted a change under 0.2 plies; the pass gained 0.34 raw and
  0.25 against Stockfish. Missed narrowly; 3.6% more nodes is worth about
  0.05 of a ply at this branching factor, so most of it is between-day
  noise in a mean over a different set of positions.
- Conditional lesson: a frontier read on another day carries a few
  percent of host drift in its raw nodes a second; read the pass against
  Stockfish's figure in the same games, not against the last read's raw
  figure.
- Disposition: COMPLETE, a measurement.
