# BAS-E69

**BAS-E69 — C.6: the nonlinear HCE surface, its activation read and curvature sweep, then one rule-7c tune**

- Date / owner / calibration category: registered 2026-12-04 at C.6.1,
  before any build, read, sweep point or game; agent-run reads and
  sweep (C.6.3), maintainer-run tune (C.6.4); evaluation, parameter fit.
- The frozen rules are `analysis/c61_hce_surface_2026-12-04.md`.
- Subject: the head, `bench 13` 3,525,148 (engine source as master's
  `76dd5f9`), with the surface exposed as tune-build options by C.6.2.
  The release build reads every coordinate as a constant at its seed.
- Research question: which of the rebuilt evaluation's magnitudes that
  no Texel stage fits are wrong for Basilisk, and what one night of rule
  7c SPSA in games reaches for them.
- Hypothesis: 35 structure constants (the phase limits, the lazy
  thresholds, king danger's threshold and endgame scale, the space
  terms, three caps, the complexity and scale-factor numbers, the
  pawnless scaler's steps and the mate drive's weights) ship at the
  donor's values or were never fitted, and the 23 king-danger and space
  knobs were frozen by the first refit cycle; a joint fit in games
  moves some of them.
- Interacting mechanisms: the packet's §5 (the linear surface through
  the phase, the lazy exits' speed, complexity with the scale factors
  and the endgame layer, the caches).
- Competing hypotheses: the surface is flat at `3+0.03` and theta is
  noise (Rarog's nonlinear HCE step closed without a change, C-122);
  the gate reads it.

#### CONDITIONS

- **The surface**, the packet's §2: 58 coordinates, seeds and ranges as
  listed, with §4's exact re-gauges; §3 holds the gauges, definitions,
  categorical masks, the imbalance knobs, the Lucena lift and every
  search coordinate fixed.
- **The activation read**, §7: each coordinate at its range ends,
  `bench 13` and the served scores over C's validation rows; live when
  either moves, inert otherwise. The wire is proved first, by C.6.2's
  tests.
- **The curvature sweep**, §8: 0.5×, 0.75×, 1.5×, 2×; WAC at 100,000
  nodes classified flat, curved or monotone by the frozen rule; the
  static loss at C's frozen K pair beside, with a bootstrap over games.
  It decides only the skip and the rails, as §8 states.
- **The tune**, §9: rule 7c, the tune build at C.6.2's commit with final
  PGO, `3+0.03`, 1T, Hash 64, UHO paired, no adjudication, tablebases
  off, 30 games an iteration on 15 slots, `r_end` 0.00155, seed 69001,
  the production schedule for 6,000 held at 2,000. Idle host.
- **The gate** is registered by C.6.4 before its first game, by
  PROCESS's rule; the standing endgame audit reads its games.
- No coordinate, range, point, threshold or ceiling changes after a read
  is seen, except §8's rails, which are rules fixed here.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-04

The packet's §13: P1 every wire live (0.85); P2 at most two inert
(0.7); P3 at least 30 live coordinates flat on WAC (0.65); P4 a scale or
complexity coordinate improves the loss (0.7); P5 a lazy threshold
improves the loss at 2× (0.5); P6 the tune runs (0.95); P7 quiet at
2,000 (0.55); P8 the gate +6 Elo, 80% band −2 to +15, theta accepted
(0.55).

#### RESULT — append after exposure
