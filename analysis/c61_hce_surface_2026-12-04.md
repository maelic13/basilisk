# C.6.1 — The nonlinear HCE surface: candidates, activation rule and registration (2026-12-04)

- State / class: design complete; registered as
  [BAS-E69](../docs/experiments/BAS-E69.md) before any read. `R2`.
  **Amended by Amendment 1** (an independent review, before any read):
  the surface is 53 coordinates, and Amendment 1's tables, rules and
  contract replace §2, §4, §6, §8, §10 and §11 where they differ. The
  own-value rule and the sweep's skip rule wait for the maintainer.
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

## Amendment 1 — the independent review (2026-12-04, before any read)

Basilisk Fable reviewed the packet read-only at `e24c9eb`, at the
maintainer's request. No build, read, sweep point or game had run. Every
code claim below was checked against the source before it was applied.

### Why

- **One coordinate was unsafe.** The passer king-proximity cap's 5 is
  the width of three 24-entry tables, indexed `(r - 3) * 6 + d`
  (`passer_distance_index`). A cap of 6 or 7 reads the next rank's
  slots, and past the end of the array on the seventh rank.
- **The room report was not run.** Rule 7c names every coordinate under
  one step at registration. On §2's table 12 of 58 had less than two
  steps of room and three less than one; the knob ranges were the Texel
  stage's, which set a step of 13 on a seed of 10.
- **§4's own criterion was applied to three knobs only.** With the
  generator's minimum step of 2, the small structure weights move by a
  third to a half on their first arm.
- **Four coordinates are staircases**: trapped-rook mobility, the
  king-to-pawn distance, the blocked-pawn cap and the space piece
  offset. Each unit is another rule. BAS-S61's Amendment 2 kept
  staircases off the search's surface by the "resolvable" half of the
  rule whose other half §2 cited; PROCESS's go/no-go item 2 says the
  same. The king-to-pawn 6 is also a cap for every king more than three
  squares from its pawns, so §2's note that it is rare was wrong.
- **Two invariants of §6 were false.** Only the default scale factor
  has a `min(64)`: the OCB-with-pieces factor is 67 at 15 men at the
  seed. The served value is not clamped for an override or a verdict,
  and overrides sit at or above `KNOWN_WIN` by design.
- **§8's rails and skip were not well-posed.** Both columns see only
  the accuracy side of the lazy exits; a loss-driven rail on the knobs
  would widen ranges the way the frozen Texel stage walks; the interval
  had no level or sign; WAC had no chaos floor; and the skip rule
  disagreed with PLAN rule 8 and C.6.3's entry, which also ask for
  `bench 13` per point.
- **§11 left four things to invent**: the re-gauges' knock-ons in the
  vectors and tools, engine processes reused across games under
  different theta, the tune's first iteration with every coordinate off
  its seed, and an incomplete list of the magnitudes held fixed.

### What changes

**A1.1 The surface: 53 coordinates.** The passer cap leaves as a
definition (the tables' width). The four staircases leave as form. The
small weights are re-gauged exactly (A1.3). Seven knob ranges whose
Texel range made a step over 20% of the seed take half to twice the
seed, or a narrower range (B.6.7's Amendment 2, item 4). The room
report by the generator's step, `max(2, (max − min + 8) // 16)`:

| Coordinate | Seed | Range | Step |
|---|---|---|---|
| midgame limit | 15258 | 9000–16604 | 475 |
| endgame limit | 3915 | 1958–7830 | 367 |
| lazy threshold 1, 2 | 1400, 1300 | half to twice | 131, 122 |
| lazy npm divisor | 64 | 32–128 | 6 |
| king danger threshold | 100 | 0–200 | 13 |
| king danger endgame scale, /1024 | 64 | 32–128 | 6 |
| `KingAttackWeight[2..5]` | 51, 23, 10, 42 | half to twice | 5, 2, 2, 4 |
| `SafeCheck[4..11]` | as §2 | 0 to twice | 55–128 |
| `KdWeakRing` | 104 | 52–208 | 10 |
| `KdUnsafeChecks`, `KdBlockers`, `KdKingAttacks` | 163, 0, 100 | 0–300, 0–200, 0–150 | 19, 13, 9 |
| `KdFlankAttack`, /64 | 32 | 0–64 | 4 |
| `KdNoQueen`, `KdKnightDefender` | 1097, 225 | 0–1800, 0–500 | 113, 31 |
| `KdShelter`, /64 | 88 | 0–128 | 8 |
| `KdFlankDefence` | 19 | 0–40 | 3 |
| `KdOffset` | 99 | −100–200 | 19 |
| `SpaceWeight` | 15 | 7–30 | 2 |
| space npm threshold | 12222 | 6111–16604 | 656 |
| complexity, /8: passed, pawns, outflanking | 72, 96, 72 | half to twice | 7, 9, 7 |
| complexity, /8: both flanks, infiltration, pawn ending | 168, 192, 408 | half to twice | 16, 18, 38 |
| complexity, /8: almost unwinnable, offset | 344, 880 | half to twice | 32, 83 |
| complexity middlegame offset | 50 | 25–100 | 5 |
| scale, /8: OCB alone base and passer weight | 144, 32 | half to twice | 14, 3 |
| scale, /8: OCB with pieces base and piece weight | 176, 24 | half to twice | 17, 2 |
| scale: rooks on one flank | 36 | 18–64 | 3 |
| scale, /8: one queen base and minor weight | 296, 24 | 144–512, 12–48 | 23, 2 |
| scale, /8: default base and strong-pawn weight | 288, 56 | 144–512, 28–112 | 23, 5 |
| pawnless scaler, /256: the two steps | 16, 56 | 4–32, 28–112 | 2, 5 |
| mate drive, /8: centre and distance weights | 40, 32 | half to twice | 4, 3 |

Every coordinate has two steps of room except `KdBlockers`, seeded at
its floor of 0: it is named under one step, and rule 7c's rail clause
applies to it as written. A negative weight there has no chess meaning.
The complexity term `51 * !npm` is the pawn-ending bonus (no pieces on
the board), not "pawnless"; its option and the inventory say so.

**A1.2 Held fixed, added to §3.**
- The passer king-proximity cap: the passer tables' width.
- The staircases: trapped-rook mobility, the king-to-pawn distance, the
  blocked-pawn cap, the space piece offset. Their retry is a registered
  exception with a sweep over every integer in the range.
- The endgame layer's other numbers: the rook-ending scales and the
  Lucena lift, the KBNK and KXK drives and tiers, the KPK pawn. Their
  forms carry asserted bounds against the mate band and each other.
- The mate drive's gates (200 cp, phase 6) and its 14: they say where
  the drive acts, not how much.
- Rule-50 damping's 199: a draw-approach semantic, rarely reached at
  `3+0.03`.
- The tempo: a linear slot, fitted by the refit.
- King danger's middlegame 4096 is a gauge, but not an exact one: the
  mobility difference enters the index at a fixed weight of 1, so
  scaling the knobs alone does not span it. It stays fixed.

**A1.3 Re-gauges, all exact.** §4's three stand. Added, each with
every served score unchanged:
- The complexity sum: every weight and the offset ×8, the sum over 8.
  At the seed the numerator is 8k, so the signed truncation agrees.
  The middlegame offset of 50 is added after the division, unchanged.
- The four scale formulas as `(8·base + 8·w·n) / 8`; the default keeps
  its `min(64, …)` outside.
- The mate drive inside its sign: `(40·centre + 32·(14 − distance)) / 8`.
  The bracket is non-negative.
- The pawnless scaler in 256ths: its steps 16 and 56, its normal 256,
  and `score * scale / 256` at its one scaling site; every caller of
  `pawnless_scale`, the equality test beside it and any tuner copy
  included.

**A1.4 Invariants, restated** (replacing §6's last two bullets).
- No scale factor is clamped, and none is added: a clamp moves the
  default. What must hold: `queen_sf` is an `int8_t`, and at the range
  ends with any legal minor count (at most ten) it reaches 124; the
  taper's product stays inside an `int`.
- A value that is neither an override nor a verdict stays below
  `KNOWN_WIN` at every range end. An override or verdict position
  serves its seed value at every range end. If the second fails, that is
  a finding for research, not a test to relax.

**A1.5 The sweep (replacing §8's rules).**
- Per point: WAC at 100,000 nodes and `bench 13`, as PLAN rule 8 and
  C.6.3 ask, with the static loss beside.
- **No pre-tune rails.** Rule 7c's rail clause already stops a tune on a
  coordinate pinned at a bound.
- **The loss column decides nothing.** It is reported as a paired
  difference, the seed's loss less the point's (positive is the point
  better), with a 95% bootstrap interval over games, and the count of
  intervals above 0 is printed beside the number of points read (the
  106 end points of the 53 give about three by chance; corrected from
  116, the count for 58, on the review's clerical note). A slope-type coordinate (the
  phase limits, the default scale's base and weight, the endgame danger
  scale) can improve a loss at a frozen K pair by recalibration alone,
  and its rows are labelled so. The lazy coordinates' rows are labelled
  "accuracy side only".
- **The skip.** The packet's rule (skip only when every live coordinate
  is flat on WAC and no loss point improves) disagreed with PLAN rule 8
  and C.6.3 ("flat or monotone on every coordinate skips the tune").
  Research's recommendation is B.6's form: the sweep reports and skips
  nothing, because WAC is a tactical suite that cannot see most of
  these positional coordinates, and the loss cannot decide. The
  maintainer rules. Until then C.6.3's entry stands as written.

**A1.6 The own-value rule (replacing §10's recommendation).** Three
labels, recorded per coordinate after the tune:
- **fitted**: a z past the familywise line in some window, or the
  vector the gate accepts;
- **tune-held**: on the surface, with no gradient above the stated
  floor;
- **unmeasured**: inert, or off the surface; its donor value is
  disclosed.
No number is moved to look different; gauges and definitions are form.
Theta is baked whole, as rule 7c says. A quiet theta is not evidence
that a value is right (§15). The maintainer rules.

**A1.7 The gate (to §9).** PROCESS's go/no-go item 6 gates theta on the
tune binary, then bakes. For this surface the bake comes first and the
gate is release against release: the lazy coordinates are fitted to the
tune build's evaluation cost (runtime operands, `npm / d` a real
division). C.6.4 registers it as a departure. Item 7 applies at the
bake: every correctness floor under generous limits, because the mate
drive, the pawnless steps and the complexity numbers move conversion
classes.

**A1.8 C.6.2's contract, added to §11.**
- **The re-gauges' knock-ons.** `KdFlankAttack` and `KdShelter` are
  `EvalParams` fields that vectors carry: update
  `tools/texel/surface_rebuild_v1.tsv` (value, min, max, step),
  `tools/texel/surface.py`, `tools/diag/seed_transplant.py` and the
  anchors in `tools/diag/rb_structure_constants.tsv`. A vector in the
  old gauge must not load through `BASILISK_EVAL_FILE` as 4/64: guard it
  (a gauge marker the loader checks).
- **Engine processes are reused.** `tools/colosseum/spsa-tune.toml`
  plays many games per process under different theta (`per-slot`). A
  test: options A, then `bench`; options B and `ucinewgame`, then
  `bench`; equal to a fresh process at B. §5's "options set before the
  first search" is replaced by this.
- **Every coordinate off its seed at once.** The first iteration's
  arms and a few corners of the box (all coordinates at their low ends,
  all at their high ends, alternating) run a short search each and exit
  0, as B.6.7's box read did.
- **The invariant tests of A1.4**, replacing §11's last two test
  bullets.
- **The inventory's names**: the pawn-ending complexity term is named
  so in the option and in `rb_structure_constants.tsv`.

**A1.9 Predictions.** §13's stay frozen and are scored as they stand,
over the surface they were made for. P2's named likeliest inert
coordinate (the king-to-pawn default) left the surface; P2 is scored on
the 53. Added before any read:
- A1. Every re-gauge is exact: the release served and verdict hashes
  over C's validation and `bench 13` unchanged at C.6.2: 0.95.
- A2. At most one of the 53 is inert: 0.7.

### Rulings (maintainer, 2026-12-05, before C.6.3's reads)

- **A1.5's skip:** research's recommendation is taken. The sweep
  reports and skips nothing, B.6's form; PLAN's C.6.3 entry says so.
- **A1.6's labels:** taken. Each coordinate is recorded fitted,
  tune-held or unmeasured after the tune, and theta is baked whole.

### C.6.3's reads (2026-12-05)

BAS-E69's RESULT has the numbers. The reading (inference):
- **WAC cannot rank these coordinates.** At 100,000 nodes it moves
  by up to 15 positions for a change that alters no tactic, so its
  classes describe the tree's chaos more than a coordinate. The
  rulings already took the decision away from it.
- **The loss column points at the complexity term, the pawnless
  steps and the mate drive**, the classes C.5 left unfitted, and at
  none of the scale factors the C.3.6 review suspected. It is a
  static read at a frozen K and a frozen linear surface, so it
  says where the tune may find a gradient, not what one is worth.
- **Every coordinate is live**, so the tune runs on all 53, as §9
  registers.

### Separate findings (not for C.6)

- **The OCB-with-pieces factor amplifies.** `22 + 3 × men` exceeds 64
  from 15 men on the strong side, so it scales the endgame half up where
  the form means to discount it. It is the donor's form; a clamp is a
  form change with its own gate. Reported to the maintainer.
