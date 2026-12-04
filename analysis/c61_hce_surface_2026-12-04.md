# C.6.1 — The nonlinear HCE surface: candidates, activation rule and registration (2026-12-04)

- State / class: design complete; registered as
  [BAS-E69](../docs/experiments/BAS-E69.md) before any read. `R2`.
  §10, the own-value rule, is a recommendation the maintainer rules on
  before C.6.4's bake.
- Owner: agent. Zero games. Written from Basilisk's code at `868432c`
  (engine source as master's `76dd5f9`, last changed in `d74d917`),
  `bench 13` 3,525,148, and from the reads cited.
- Consumers: C.6.2 builds §11; C.6.3 runs §7 and §8; C.6.4 runs §9 and
  registers the gate; C.7's refit cycle starts from C.6's head.

**Recommendation.** Put every magnitude of the rebuilt evaluation that
no Texel stage fits on one rule-7c tune: 58 coordinates, the 35
structure constants of §2 and the 23 king-danger and space knobs. Hold
the gauges and the categorical definitions fixed (§3). Use the zero-game
reads only to prove each wire and to find inert coordinates (§7), and
the curvature sweep only for rails and the leaf's skip rule (§8), not to
pick a surface: B.6.7 found that a chaotic screen cannot separate live
from inert, and that a coordinate with no gradient costs the others
nothing (BAS-S61, Amendment 2).

## 1. The question and what runs

Which of the rebuilt evaluation's unfitted magnitudes are wrong for
Basilisk, and what values one night of rule-7c SPSA in games reaches
for them. These are the values no static fit sets: the phase limits,
the lazy thresholds, king danger's threshold and scale, the complexity
and scale-factor numbers and a few caps, all still the donor's, and the
22 king-danger knobs and `SpaceWeight`, which the first refit cycle
froze (the C.3.6 packet's R8) because its static stage walks flat
directions (Amendment 2 there).

In order:
1. **C.6.2** makes the coordinates tune-build options, with the exact
   re-gauges of §4 and the instrument of §11. Release `bench 13` stays
   3,525,148.
2. **C.6.3** runs the activation read (§7), then the curvature sweep
   (§8). Both are fixed-node or static, so a busy host changes only
   their wall time.
3. **C.6.4** runs the tune (§9) on an idle host, the fitted-constant
   analysis, the bake, and the gate, which it registers on its own.

## 2. The candidates: 58 coordinates

Seeds are the values the head runs. Ranges are half to twice the seed,
clipped where the chess meaning ends; a range that reaches a value
which switches the mechanism off is floored one unit above it (B-64).
The knobs keep the ranges of `tools/texel/surface_rebuild_v1.tsv`.
Option names are C.6.2's to choose; the `Eval` prefix keeps them apart
from the search's `Core` and `Lit` options.

| Group | Coordinate | Site | Seed | Range |
|---|---|---|---|---|
| Phase (2) | midgame limit | `MIDGAME_LIMIT` | 15258 | 9000–16604 |
| | endgame limit | `ENDGAME_LIMIT` | 3915 | 1958–7830 |
| Lazy exits (3) | first threshold | `LAZY_THRESHOLD_1` | 1400 | 700–2800 |
| | second threshold | `LAZY_THRESHOLD_2` | 1300 | 650–2600 |
| | npm divisor | `lazy_skip`'s `npm / 64` | 64 | 32–128 |
| King danger (2) | threshold | `KING_DANGER_THRESHOLD` | 100 | 0–200 |
| | endgame scale | `danger / 16`, re-gauged (§4) | 64 /1024 | 32–128 |
| Knobs (23) | `KingAttackWeight[2..5]` | `eval_rb_params.h` | 51, 23, 10, 42 | 0–200 |
| | `SafeCheck[4..11]` | | 574, 1027, 669, 436, 733, 948, 541, 856 | 0 to twice |
| | `KdWeakRing`, `KdUnsafeChecks`, `KdBlockers`, `KdKingAttacks` | | 104, 163, 0, 100 | 0–400, 0–300, 0–200, 0–150 |
| | `KdFlankAttack`, re-gauged (§4) | | 32 /64 | 0–64 |
| | `KdNoQueen`, `KdKnightDefender` | | 1097, 225 | 0–1800, 0–500 |
| | `KdShelter`, re-gauged (§4) | | 88 /64 | 0–128 |
| | `KdFlankDefence`, `KdOffset` | | 19, 99 | 0–40, −200–200 |
| | `SpaceWeight` | | 15 | 0–64 |
| Space (3) | npm threshold | `SPACE_THRESHOLD` | 12222 | 6111–16604 |
| | piece offset | `- 3` in the weight | 3 | 0–6 |
| | blocked-pawn cap | `min(blocked, 9)` | 9 | 5–18 |
| Caps (3) | passer king proximity | `std::min(distance, 5)` | 5 | 3–7 |
| | trapped-rook mobility | `mob <= 3` | 3 | 1–6 |
| | king-to-pawn distance default | `min_distance = 6` | 6 | 3–7 |
| Complexity (9) | passed, pawns, outflanking | `winnable()` | 9, 12, 9 | half to twice |
| | both flanks, infiltration, pawnless | | 21, 24, 51 | half to twice |
| | almost unwinnable, offset, middlegame offset | | 43, 110, 50 | half to twice |
| Scale factors (9) | OCB alone: base, passer weight | `general_scale_factor` | 18, 4 | 9–36, 2–8 |
| | OCB with pieces: base, piece weight | | 22, 3 | 11–44, 1–6 |
| | rooks, one flank | | 36 | 18–64 |
| | one queen: base, minor weight | `material_entry` | 37, 3 | 18–64, 1–6 |
| | default: base, strong-pawn weight | | 36, 7 | 18–64, 3–14 |
| Pawnless scaler (2) | the two non-draw steps | `pawnless_scale` | 4, 14 | 1–8, 7–28 |
| Mate drive (2) | centre weight, distance weight | `mate_drive_eg` | 5, 4 | 1–10, 1–8 |

Notes on the list:
- **`KdBlockers` is seeded at its floor.** It ships at 0 (BAS-E66's
  pre-game record), where a static knob stage left it. A negative
  weight has no chess meaning
  (a pinned defender does not make a king safer), so the floor stays
  and rule 7c names it as a coordinate under one step of room. If its
  centre pushes outward past the familywise line, rule 7c's rail stops
  the tune for a new range registration, as written.
- **The mate drive is Basilisk's own term**, not the donor's, but it
  is untraced and has never been fitted (C-36). BAS-D26 shows it live:
  shutting it moved `bench 13` by −7.9% with the same answers. Its
  source comment explains why its weights stay small: a weight that
  beats the margin makes the engine chase the king instead of
  converting. The range caps each weight at twice its value for that
  reason.
- **The king-to-pawn default** is the distance charged when a side has
  no pawns. It is rare on quiet rows, and §7 may find it inert.

## 3. Held fixed, with the reason

- **Gauges**, whose scaling another coordinate already spans:
  `CONVERSION_S` and its 1024 (the maintainer's decision of
  2026-12-04); `PHASE_MIDGAME` 128; the taper's and the scale
  factors' 64; the imbalance's 16 (its knobs are pinned, C.7);
  `SPACE_WEIGHT_DIV` 256 (`SpaceWeight` spans it); king danger's
  middlegame 4096 (the knobs span the index); the lazy half-sum's 2
  (the thresholds span it); `SHELTER_BASE` 5, which both sides add and
  which reaches the score only through `KdShelter`, where `KdOffset`
  spans it.
- **Definitions**, which name a material class rather than weigh it:
  the four `NPM_*` piece weights (the phase limits, the space and lazy
  thresholds read them, and the scale factors test them for equality:
  a rook each, a bishop each); the pawnless scaler's 825 and 1276
  limits ("a minor ahead", "at least a rook"); its 0 step (a draw).
- **Categorical masks**: the outpost ranks and the mobility area's
  low ranks. PROCESS: a categorical switch is gated, never tuned.
- **The imbalance's 36 knobs**: pinned at C.3.4's values by decision
  (C.7).
- **The Lucena lift in `krpkr_scale`** (BAS-D26): its join is not
  monotone (a constructed Lucena scores 2,170 against KQ-KR's median of
  448). That is a form question, not a value: tuning its cap would fit
  around the non-monotone join. It stays outside, as BAS-D26 left it.
- **Every search coordinate.** Evaluation and search never share a
  tune (PROCESS *SPSA go/no-go*); the search stays frozen.

## 4. Re-gauges, exact

Three knob-and-divisor pairs resolve too coarsely for a tune: a step of
1 on a seed of 4 is 25%. C.6.2 re-gauges them so that every served
score is unchanged:
- `KdFlankAttack * fa * fa / 8` becomes `KdFlankAttack' * fa * fa / 64`
  with the seed ×8 (4 → 32, range 0–64). The two agree exactly:
  `4x / 8` and `32x / 64` truncate the same.
- `KdShelter * mg / 8` becomes `/ 64` with the seed ×8 (11 → 88,
  range 0–128). It reads a signed `mg`; both truncate toward zero, and
  `11x / 8 = 88x / 64` exactly for every integer `x`.
- King danger's endgame `danger / 16` becomes `danger * S_eg / 1024`
  with `S_eg` 64. It is read only above the threshold, where `danger`
  is positive, and `64x / 1024 = x / 16` exactly.

The proof is mechanical: release `bench 13` 3,525,148, and the served
and verdict hashes of `eval_hash` over C's validation rows unchanged.

## 5. Interactions

- **Phase limits ↔ every tapered slot.** A table's middlegame value is
  read at the phase, so moving the limits shifts every family's blend
  and is partly collinear with the linear surface the refit fitted. The
  tune moves them at the fixed surface; C.7's cycle refits the surface
  to whatever the tune sets (the reason C.6 runs first).
- **Phase limits ↔ lazy exits, space, scale factors.** All read the
  same non-pawn material; the space threshold and the lazy npm term are
  in its units.
- **Lazy thresholds ↔ speed and accuracy.** An exit skips pieces,
  mobility, king safety and passers (the first) or threats and space
  (the second). BAS-E66's lazy audit on C's validation: 36,257 exits,
  702 margin crossings (1.94%), 3 sign flips. Only games price the
  trade, so §8's static loss on them decides nothing.
- **Complexity ↔ scale factors ↔ the endgame layer.** Complexity
  moves both halves before the scale factor scales the endgame half;
  the layer reads the adjusted taper at a factor of 64 and, where it
  speaks, replaces both. The scale factors act only where it is silent.
- **King danger ↔ the king's linear slots.** `KdShelter` reads the
  shelter score, which the refit fits; the attack weights read the
  attack maps the mobility slots read; the threshold and the endgame
  scale set where the knobs act.
- **Mate drive ↔ the endgame layer and search.** It adds to the
  layer's input in pawnless-defender endings that are not bare kings;
  BAS-D26 measured its pull on the tree.
- **The caches.** The pawn and material entries hold values these
  coordinates set (the phase, the scale-factor inputs, the shelter's
  distance default). An option change must clear them (C-42). The
  transposition table holds static evaluations too: a tune game starts
  each engine with its options set before the first search, so no
  stale entry is read.
- **The standing endgame audit** (§2's contract) reads the gate's
  games, both arms. Scale, complexity, pawnless and mate-drive values
  move the endgame families its triggers watch.

## 6. Invariants

- The release build reads every coordinate as a compile-time constant
  at its seed: `bench 13` 3,525,148, instruction-identical code.
- The tune build at its defaults serves exactly the release build's
  scores (the served hash over C's validation rows equal).
- Colour symmetry: every coordinate enters both colours alike, so a
  position and its colour flip score as negatives at any option value.
- The static score never reaches the mate band: the served value is
  clamped below `KNOWN_WIN` after the tempo, at any option value.
- Scale factors stay within 0–64 of the taper's denominator: every
  scale coordinate's range is capped at 64.

## 7. The activation read (C.6.3; frozen)

- **Purpose.** Not selection. It proves each coordinate changes what
  the engine evaluates or searches at a move the tune can make, and
  finds inert ones.
- **Points.** Each coordinate at the two ends of its range (§2),
  every other coordinate at its seed. For `KdBlockers`, seeded at its
  floor, one side only.
- **Measures**, both deterministic, so no chaos floor is needed:
  - `bench 13`'s node total on the tune build;
  - the served scores over C's validation rows
    (`tools/texel/data/corpusC/rows/validation.csv`, 197,304 rows): the
    count of rows whose score differs from the seed's, and the mean
    absolute change.
- **Rule.** A coordinate is **live** when either measure moves at
  either point. It is **inert** when neither does. An inert coordinate
  leaves the surface and is reported with §10's rule.
- **The wire is proved before this read, in C.6.2** (§11): a
  coordinate whose absurd value moves nothing is a wiring defect, which
  C.6.2's tests fail on and which is never read as inert.

## 8. The curvature sweep (C.6.3; frozen)

- **Points.** Each live coordinate at 0.5×, 0.75×, 1.5× and 2× its
  seed, rounded and inside its range (PLAN rule 8). A seed of 0 takes
  one, two, three and four steps up instead.
- **WAC column** (rule 8): solved of 300 at 100,000 nodes by
  `tools/diag/fixed_budget_probe.py`, every record read, with the seed
  point beside. Classification, Rarog's frozen rule (BAS-S61 §6), on
  the solved counts `w` over the five points: **flat** when
  `max(w) − min(w) ≤ 2`; otherwise **curved** when the maximum is at
  an interior point only; otherwise **monotone**.
- **Loss column** (read beside): the static loss on C's validation at
  C's frozen K pair (K_eg 3.188600, K_mg 1.115073, linear in the piece
  phase over 24), each point paired with the seed by row, with a
  bootstrap over games (2,000 resamples, fixed seed) for the
  difference. A point **improves** when its interval lies above 0.
- **What the sweep decides**, and nothing else:
  - **The leaf's skip.** The tune is skipped only when every live
    coordinate is flat on WAC and no point of any of them improves the
    loss. Then §10 records the values as confirmed.
  - **Rails** (B-103). A coordinate whose best point is an end point
    that improves the loss, or the WAC maximum at an end point by more
    than 2, has its range widened by half its width on that side before
    the tune, where the chess meaning allows. The widenings are listed
    with their reasons before the first game.
  - A flat coordinate is **not** dropped: WAC is a tactical suite and
    most of these coordinates are positional, so a flat WAC column says
    little, and a coordinate without a gradient costs the tune nothing
    (BAS-S61, Amendment 2).

## 9. The tune (registered here; C.6.4 starts it)

- Rule 7c's shape: Colosseum through `tools/spsa_colosseum.ps1` on the
  tune build at C.6.2's commit, final PGO, `3+0.03`, 1T, Hash 64, UHO
  paired, no adjudication, tablebases off; 30 games an iteration on 15
  slots; the perturbation twice the generator's step, graded by room;
  `r_end` 0.00155; seed 69001.
- The production schedule for a ceiling of 6,000, held at rule 7c's
  first checkpoint by `-PauseAt 2000`, as B.6.7's Amendment 1. The read
  at 2,000 (`tools/spsa_read.py`) goes to the maintainer; quiet stops
  it with theta at that checkpoint's rounded centres.
- An idle host: nothing else runs, Windows updates paused. The
  maintainer starts it.
- After it: the fitted-constant analysis (rails, full-step movers,
  reversals, units, cohesion), the bake in one engine commit, then the
  gate, registered by C.6.4 before its first game by PROCESS's rule:
  theta against the seeds, a fixed 6,000 games if the tune's own gain
  read is +10 or more (BAS-S56), otherwise SPRT `[0,3]`. The standing
  endgame audit reads the gate's games, both arms.
- No coordinate, range, point, threshold or ceiling changes after a
  read is seen, except §8's rails, which are rules fixed here.

## 10. The own-value rule (recommendation; the maintainer rules)

The lead text says a written skip is not open while a constant is
unfitted, because the constants ship at the donor's values. The rule
proposed:

- **A constant is Basilisk's own when a Basilisk measurement set it or
  confirmed it.** Theta from the tune is that, for every coordinate on
  the surface, whether it moved or not: a coordinate with no gradient
  ends within about a third of a step of its seed, and that is the
  tune's answer about it.
- **An inert coordinate** (§7) changes no evaluation and no search on
  the reads, so its number is not a value of anything Basilisk does. It
  is recorded inert at its value, and a later simplification may remove
  it; it is not moved to look different.
- **Gauges and definitions are form**, and donor forms are kept by
  the standing rule (own values, donor forms).
- **If §8 skips the tune**, every live coordinate is confirmed by the
  sweep: no point of 0.5× to 2× did better on either column.

The counter-argument: a quiet coordinate's theta sits near the donor's
number, so the shipped number may still equal the donor's. Moving it to
a round number of our own would change nothing measurable and would
only disguise the provenance, which the originality record discloses
anyway.

## 11. What C.6.2 must make true

- **The options.** One table (an X-macro, as `src/search_params.h`)
  holds each §2 structure coordinate's name, seed and range. Release
  reads the seed as a constant; `BASILISK_TUNE` reads a runtime value
  and advertises a UCI option. The 23 knobs become options the same way
  (today they load only from `BASILISK_EVAL_FILE`). Setting any option
  clears the pawn and material caches.
- **The re-gauges** of §4, in the release code, exact.
- **The surface generator.** `tools/generate_spsa_surface.py` writes
  this surface from the table, as it does the search's, so the tune file
  cannot drift from the code.
- **The instrument.** `eval_hash` gains option setting and a per-row
  score dump; a Python driver reads the points of §7 and §8 and writes
  their tables. Its loss at the seed must reproduce L_C(R) =
  0.08880492 exactly from the per-row scores (the C.3.6 review's
  figure), which proves the loss column before any point is read.
- **The tests** (CTest):
  - the tune build at its defaults: `bench 13` 3,525,148 and the
    release served hash;
  - every option at its two range ends changes the served hash of a
    fixed position set, or the test names the coordinate (the wire
    proof);
  - colour-flip symmetry at random in-range option values;
  - the served value stays below `KNOWN_WIN` at the range ends.
- **No default moves.** Every change is tune-build machinery or an
  exact re-gauge.

## 12. Instruments, built or planned

- Built: `eval_hash` (served and verdict hashes, the lazy audit),
  `fixed_budget_probe.py` (WAC at fixed nodes), `bench`,
  `generate_spsa_surface.py` and `spsa_colosseum.ps1` (rule 7c, as
  B.6.7 ran it), `spsa_read.py`, `endgame_game_audit.py` (the gate's
  standing read).
- Built in C.6.2: the options, the per-row dump and the screen driver.
- Not used: the Texel tuner's knob stage, which walks flat directions
  (the C.3.6 packet, Amendment 2); the relevance read on search
  counters, which B.6.7 found too chaotic to decide anything.

## 13. Predictions (frozen 2026-12-04, before any read)

- P1. Every wire is live at C.6.2 (no coordinate fails the absurd-value
  test): 0.85.
- P2. At most two coordinates are inert in §7: 0.7. The likeliest are
  the king-to-pawn default and the pawnless scaler's steps.
- P3. At least 30 of the live coordinates read flat on WAC: 0.65.
- P4. At least one scale-factor or complexity coordinate improves the
  loss at some point: 0.7 (the C.3.6 review's class misfit).
- P5. A lazy threshold improves the loss at 2×: 0.5. Margin crossings
  are 1.94% of the exits, which may be too few to show.
- P6. The tune is not skipped: 0.95.
- P7. The tune reads quiet at 2,000 and stops there: 0.55.
- P8. The gate: +6 Elo, 80% band −2 to +15; it accepts theta: 0.55.
  Basis: a joint SPSA over the search's unfitted literals after its
  cluster fits read +28.2 at its gate (BAS-S62), but these are fewer
  coordinates, most act on fewer positions, and Rarog's nonlinear HCE
  step closed without a change (C-122).

## 14. Cost and the busy host

- C.6.2: one implementation session.
- C.6.3: about 120 activation points (seconds each) and 220 sweep
  points of WAC at 100,000 nodes (about half a minute each on one core).
  Every number is a fixed-node count or a static score, so a busy host
  only slows them; they may run in parallel processes.
- C.6.4: one night of games on an idle host (60,000 games to the first
  checkpoint), then the gate. Both are the maintainer's.

## 15. Unknowns and retry

- Whether the tune can see the rare-class coordinates (OCB, rooks on
  one flank, pawnless, mate drive) at `3+0.03`: few games reach them,
  so their gradients may stay under the floor. A quiet theta for them
  is §10's confirmation, not evidence they are right. Their retry is
  a class-targeted tune from the standing audit's triggers.
- Whether the phase limits' best values hold after C.7 refits the
  linear surface. C.7's cycle reads that; a second tune is not planned.
