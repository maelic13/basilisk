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

#### AMENDMENT 1 — 2026-12-04, before any read

An independent review (the packet's Amendment 1) changed the
registration before any build, read, sweep point or game:
- **The surface is 53 coordinates.** The passer king-proximity cap left
  as a definition (it is the passer tables' width; a cap of 6 or 7
  indexes past them). Four staircases left as form: trapped-rook
  mobility, the king-to-pawn distance, the blocked-pawn cap and the
  space piece offset.
- **Exact re-gauges** of the complexity sum, the four scale formulas,
  the mate drive and the pawnless scaler, so a tune step resolves; seven
  knob ranges narrowed so the step suits the seed. The room report is
  in the packet: only `KdBlockers` (seed 0, its floor) is under one step.
- **Invariants restated:** scale factors are not bounded by 64 and gain
  no clamp; an override or verdict serves its seed value at every range
  end, and every other value stays below `KNOWN_WIN`.
- **The sweep** reads WAC and `bench 13` per point, with the static loss
  beside and deciding nothing; no pre-tune rails. The skip rule waits
  for the maintainer; until then C.6.3's entry stands.
- **The own-value rule** becomes three labels (fitted, tune-held,
  unmeasured); the maintainer rules.
- **The gate** is release against release after the bake, a departure
  C.6.4 registers.
- **Predictions:** the frozen ones stand; A1 every re-gauge exact (0.95);
  A2 at most one of the 53 inert (0.7).

#### RULINGS — 2026-12-05, before C.6.3's reads

The maintainer took both of research's recommendations: the sweep
reports and skips nothing (B.6's form), and the own-value rule is the
three labels (fitted, tune-held, unmeasured), theta baked whole. The
registered skip rule of the packet's section 8 no longer applies.

#### PRE-RUN RECORD — the tune, 2026-12-05, before its first game

- **Binary:** `tools/test_engines/basilisk-c64-pext-tune-pgo.exe`, final
  PGO PEXT Tune build by `tools/build_test.ps1 -Suffix c64 -Flavor Tune`
  at `174da1a`, manifest clean, Clang 23.1.6, SHA-256
  2A22578218195992DF6535E778A8CBEE91F6343820EE5218EE8FD0E0A85DEB90,
  `bench 13` 3,525,148 (its manifest; the seed's fingerprint).
- **Tune file:** `tools/spsa_configs/colosseum/c6.rule7c.tune.toml`,
  generated by `generate_spsa_surface.py --rule7c c6 --ceiling 6000`,
  53 coordinates, SHA-256
  6dcb1217a6c30f28297b1505d16d450b23940626c5e734a6aecd1033130a3f93;
  `EvalKdBlockers` named under one step of room (seed 0, its floor).
- **On this binary:** the reuse check (a process reused across two
  random settings searches as a fresh one) and the box check (all low,
  all high, alternating, two first-iteration arms: legal moves, exit
  0) pass.
- **The dry run** is accepted
  (`tools/results/colosseum_spsa_c64-spsa_20261205_121225.manifest.txt`):
  checkpoints 2,000 to 6,000, held at 2,000 by `-PauseAt 2000`.
- **The run:** seed 69001, `tools/results/c64-spsa`, the conditions
  above; about twelve hours to 2,000 (B.6.7's 60,000 games took 12.2).
  An idle host; nothing else, Rarog's harness included, plays beside
  it; Windows updates paused for the night.
- **Independent check** (Basilisk Fable, read-only at `61ffe70`): no change
  required. The tune file regenerates byte-identical; all 53 seeds, ranges,
  steps and c_end values match Amendment 1; the binary advertises exactly
  the 53 options with the file's defaults and ranges; its wires move
  `bench 13` on this binary (`EvalKdBlockers` 13: 3,808,986, and back to
  3,525,148 at 0); Colosseum's engine refresh (options, `isready`,
  `ucinewgame`) is the order the reuse test plays.
- **Accepted risk:** `EvalKdBlockers` sits on its floor, so a z past the
  familywise line against it would end the night as STOP_RAIL with no
  theta. It stays on the surface: one blocker's weight against an index
  of hundreds is far below the gradient that line needs, so the chance is
  well under one in a hundred.

#### RESULT — append after exposure

- **C.6.2, the instrument** (2026-12-04, `73ae43b`, `7f851df`; not a
  read). A1 hit: every re-gauge is exact (release `bench 13`
  3,525,148; served and verdict hashes over C's validation equal in the
  base, release and Tune builds). The screen reproduces L_C(R) =
  0.08880492 on 197,304 rows. Instrument dry runs, kept in
  `tools/results/c62/dryrun/`: the activation of `EvalKdEgScale` and
  `EvalPawnlessLow`, and the sweep of `EvalPawnlessLow`. C.6.3 reads
  every point in its own run.
- **C.6.3, the activation read and the sweep** (2026-12-05, agent-run,
  zero games). Binaries: the Tune build of `73ae43b`, archived in
  `tools/results/c63/bin/` with SHA-256 (engine ab70c3af...,
  eval_hash 383d18e8...), `bench 13` 3,525,148 at its defaults and the
  validation hashes unchanged. Tables `tools/results/c63/screen/`
  (`activation.tsv` f97f1cc3..., `sweep.tsv` 26b965b3...).
  - Activation: 53 of 53 live, 0 inert; all 105 range ends move
    `bench 13`.
  - Sweep, 208 points: WAC solved 254 to 272 (seed 269), spreads 0 to
    15 a coordinate; the frozen rule's classes 7 flat, 34 curved, 12
    monotone, with the seed at or above every point on 43 of 53.
    `bench 13` moves by a median 5.4% (largest 26.4%).
  - Loss column: 17 of 208 intervals above 0 (about 5 by chance), in
    the complexity weights (passed, outflanking, infiltration, the
    middlegame offset), both pawnless steps, both mate-drive weights
    and the first lazy threshold; none in a scale factor.
  - Decides: nothing (no skip, no rail, by the rulings).
- **Calibration so far** (frozen predictions, the rest at C.6.4):
  - P1 every wire live (0.85): hit. C.6.2's wire test first missed two
    coordinates for want of positions, not wiring.
  - P2 at most two inert (0.7): hit, none; scored on the 53.
  - P3 at least 30 flat on WAC (0.65): miss, 7. WAC at fixed nodes
    moves with any change to the evaluation, so the flatness the
    prediction expected was swamped by the tree's chaos (BAS-S61's
    lesson, met on the evaluation's side).
  - P4 a scale or complexity coordinate improves the loss (0.7): hit,
    through the complexity weights; no scale factor did.
  - P5 a lazy threshold improves the loss at 2x (0.5): hit, the first.
  - A2 at most one of the 53 inert (0.7): hit.
- **C.6.4, the tune** (maintainer-run 2026-12-05 20:46 to 2026-12-06,
  `tools/results/c64-spsa/`, 12 h 16 min): **STOP_QUIET at 2,000**,
  60,000 games, no engine, time or infrastructure fault.
  - Window 1,000 to 2,000: largest |z| 2.99 (`EvalSafeCheck8`; the line
    3.30), none over it; sum z^2 - n +13.7 (+1.3 SD; line 20.6). No rail
    and no rail candidate. `EvalKdBlockers`'s low arm clamped on over 1%
    of iterations, as its floor makes it.
  - The tune's own read of its gain: +3.8 Elo (null SD 4.0), not a gate.
    Floor: no coordinate above 3.7 Elo across a perturbation. Forecast
    for 2,000 to 4,000: at most +2.5 +/- 1.9 Elo.
  - Theta: the 2,000 checkpoint's rounded centres (`theta-2000.toml`).
    46 of 53 moved, none by a whole step and none to a bound; the
    largest are `EvalKdNoQueen` 1097 to 1002, `EvalSpaceThreshold`
    12222 to 11678, `EvalSfOcbPiecesBase` 176 to 190 and
    `EvalEndgameLimit` 3915 to 3645 (0.74 to 0.84 of a step).
  - Labels before the gate: all 53 tune-held (no z past the line). If
    the gate accepts theta, they become fitted by that clause.
  - The gate's instrument: the gain read is under +10, so SPRT `[0,3]`
    (PROCESS item 6), release against release after the bake.
  - P6 the tune runs (0.95): hit. P7 quiet at 2,000 (0.55): hit.
- **C.6.4, the gate** (BAS-E70, 2026-12-06): H1 at 8,162 pairs, +4.9 ±
  3.0 Elo (a first-crossing estimate). The standing audit's KRPP-KR
  line and C.5.3's trigger went to research and hold nothing. Theta is
  kept, and `bench 13` is 3,781,256.
  - Labels after the gate: all 53 fitted, as the vector the gate
    accepts (A1.6).
  - P8 the gate +6 Elo, 80% band −2 to +15, theta accepted (0.55): hit.
