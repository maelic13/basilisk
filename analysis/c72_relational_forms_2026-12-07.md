# C.7.2 — Relational forms: does a wider relational surface hold strength?

- State / class: C.7.2 closed 2026-12-08, `READY_FOR_IMPLEMENTATION`
  for the instruments (C.7.3). The independent review is Amendments 1
  and 4; research's answers are Amendments 3 and 5, and they bind where
  they differ from §1 to §15. `R3`.
- Owner / date: research, 2026-12-07. Zero games, no engine code.
- Decided by the maintainer at the opening (2026-12-07):
  - a network may serve as a measuring instrument, **to locate forms**:
    residuals against Stockfish 19 may propose families beyond the listed
    six; it labels no corpus and accepts nothing;
  - the static screen moves ahead of the build, as two new leaves
    (C.7.3, C.7.4); the build, the fit and gate, and the further cycles
    become C.7.5, C.7.6 and C.7.7.
- The gate's instrument: §10's option 1, the maintainer's choice of
  2026-12-07.
- Decision still needed from the maintainer: whether F13 and F14 are
  inside the boundary (Amendment 5, D1). They are not read until then.
- Registrations: [BAS-O25](../docs/experiments/BAS-O25.md) (the network
  read), [BAS-O26](../docs/experiments/BAS-O26.md) (the static screen),
  [BAS-E72](../docs/experiments/BAS-E72.md) (the gate).

Labels: **evidence** is measured, **inference** interprets it,
**hypothesis** is prospective, **decision** is the current action.

## 1. The recommendation

**Run the screen, and expect it to close the cluster.** Every family can
be read in the tools alone, on rows that exist, before a line of engine
code. The read costs one instrument leaf and about an hour of host time.
The build, its review, the fit and the gate cost several sessions and
most of a day of the host, and the evidence in hand puts the chance that
they pay at about one in four. So nothing is built until the screen
admits a cluster, and `NOT_WORTH_PURSUING` is then recorded with numbers
of its own, not with an inference from other forms.

The main counter-argument: the screen is a static read, and a static
screen is a weak predictor of games (BAS-O14). It can kill a form that
would have gained in search. That risk is accepted because the opposite
error costs far more, and §13 gives the retry triggers.

## 2. Known evidence

- **Values are exhausted on this surface.** A second pass on corpus C
  moved 0 of 1,244 slots (BAS-O20's null). A new corpus by the head and a
  whole-surface refit lowered D's validation loss by 0.057% (5.0e-5),
  moved 1,021 values and `bench 13` by 8%, and read −0.5 ± 1.9 Elo over
  20,000 pairs (BAS-O24, BAS-E71).
- **The one refit that paid** changed the loss by 0.134% (1.19e-4) on a
  corpus of a new evaluation form and read +14.3 Elo at a first crossing
  (BAS-O19, BAS-E66).
- **Nineteen displaced forms, read on two corpora:** one marginal pass a
  corpus, neither replicated; five worse on both. Two added forms that
  price a relation read small and positive on both, below the line each
  time: `ISLANDS` (+1.5e-5, +1.3e-5) and `ROOK_CLOSED_FILE` (+1.7e-5,
  +1.8e-5), pooled z 2.1 each (BAS-O18, BAS-O20).
- **The tempo:** a tempo that fades to nothing with the phase is worse on
  both corpora (−8.7e-5, −7.0e-5; pooled z −5.9). That form moved the
  offset and the slope together.
- **Values in games:** the reference's king and passer values on the head
  read −5 Elo, intervals including zero (BAS-E68).
- **Static rank is not game rank:** BAS-O14 missed 7 of 11 family meters
  and all four ranked predictions.
- **Where the head stands:** −12.9 ± 7.9 Elo against Stockfish 16 HCE at
  `3+0.03` and −18.9 ± 7.2 at `10+0.1` (BAS-M32, BAS-M33). That is the
  whole distance to the target before the network.
- **The price of time:** 1.5 Elo a percent of nodes a second (BAS-M31).
  The head runs 1.96M nodes a second in gate games: 510 ns a node, so 1%
  is 5.1 ns. An evaluation is 0.472 of a node, and the pawn table hits
  94.45% of probes (`analysis/c42_speed_research_2026-11-28.md`).
- **Dependence:** C and D share their starts. Results correlate 0.27 by
  start; the pool is worth about 1.6 corpora, and its unit is the start
  (BAS-O24, Amendment 1).

**Inference.** Two anchors tie a held-out loss change to games on this
engine: 5.0e-5 bought nothing a gate could see, and 1.19e-4 bought the
first cycle. Both are whole-surface refits, so they are anchors and not an
exchange rate. A form's gain is a different kind of change. The bar in §8
sits between them for want of anything better, and says so.

## 3. Unknowns and hypotheses

- **H1 (leading):** the linear surface has little relational headroom.
  The existing terms (`Connected`, the shelter and storm tables, the
  passers' king tables, `KingProtector`) already hold most of what a
  pair table can say on results of quiet positions, and the families
  below gain under 8e-5 together.
- **H2:** one or two families hold a real gain (pawn pairs and the
  king-pawn offsets are the likeliest), the pool resolves it, and it is
  worth a few Elo.
- **H3:** the gain exists but is invisible to result labels of the
  engine's own games, because both sides misjudge the same thing. The
  network read is the only instrument here that can see H3, and it can
  only point.

## 4. What the older text got wrong, and what replaces it

PLAN's C.7.2 said the gate's base is "the head C.7.1 leaves, fitted on the
same corpora". C.7.1 left no vector. **Decision:**

- **The candidate is the head plus the new slots, and nothing else
  moves.** Every existing value, the 59 knobs and C.6's 30 non-slot
  constants stay at the head's. K is frozen. The engine-stage fit frees
  the new slots only.
- So the two arms of the gate differ by the new forms and by nothing a
  refit on corpus D could have changed. Corpus D enters only through the
  new slots' values. BAS-E71 stays on record as the game-level measure of
  what freeing the surface on D buys: nothing.
- **Why the surface is not freed.** Freed, 1,021 values moved, the search
  moved 8%, and no strength came. A gate on forms plus that movement
  would measure both. If the forms are accepted, the cycle that follows
  (C.7.7) refits the whole surface on a corpus the new head played, which
  is the parent's rule.
- **The remaining confound** is that a new table can absorb a small
  misfit of the terms it overlaps, on the pool, and look like a form. The
  screen separates the two with a nested control (§8): the overlapped
  existing slots are freed alone, then with the new slots, and the form
  must add over the first.

## 5. The families

Notation: `Us` is the side a term is counted for; ranks are relative to
`Us`, 2 to 7 for pawns; every table is White's count less Black's; each
cell has a middlegame and an endgame value unless it says otherwise. All
are indexed by a relation a person names. None is selected by a king's
square or zone.

| Id | Family | Index | Slots | From PLAN's list |
|---|---|---|---:|---|
| F1 | `TEMPO_NPM` | the side to move, times the taper's phase less its middle | 1 | 1, kept |
| F2 | `PAWN_PAIR_OWN` | two own pawns: file distance 0 to 2, both ranks | 114 | 2, kept |
| F3 | `PAWN_PAIR_ENEMY` | an own and an enemy pawn: file distance 0 to 2, both ranks | 90 | 2, kept |
| F4 | `KING_PAWN_OWN` | an own pawn from its own king: file distance (0, 1, 2, 3, 4 or more), rank offset (−2 or less to +4 or more) | 70 | 3, kept |
| F5 | `KING_PAWN_ENEMY` | an own pawn from the enemy king: the same index | 70 | 3, kept |
| F6 | `MOBILITY_QUEENLESS` | the knight, bishop and rook mobility tables, a correction when no queen is on the board | 76 | 4, kept |
| F7 | `PIECE_KING_OWN` | knight, bishop, rook, queen by file distance to its own king, 0 to 7 | 64 | 5, kept as a file distance |
| F8 | `PIECE_KING_ENEMY` | the same pieces by file distance to the enemy king | 64 | added |
| F9 | `OPPOSITION` | for the side to move: the kings' file and rank distances; endgame half only | 60 | added |
| F10 | `PASSER_BLOCKER` | who stands on a passer's block square (enemy knight, bishop, rook, queen, king, or an own piece), by the passer's rank 4 to 7 | 48 | added |

657 slots in all. Details that fix the cells:

- **F1.** `served` gains `TempoNpm × (ph − 64) / 64`, for the side to
  move, under `Tempo`'s own conditions (no override, no verdict), with
  `ph` the taper's phase, 0 to 128. `Tempo` keeps its value.
- **F2.** Unordered pairs. On one file the cell is (rear rank, front
  rank): 15 cells. At file distance 1 and 2 it is (lower rank, higher
  rank), equal ranks included: 21 cells each.
- **F3.** The cell is (distance, own rank r, enemy rank q in `Us`'s view).
  A pair seen from the other side is the cell (9 − q, 9 − r) with the
  opposite sign, so those two cells are one slot, and the cells with
  r + q = 9 are identically zero: 15 free cells a distance.
- **F4, F5.** The rank offset is the pawn's rank less the king's, in
  `Us`'s view, clipped to seven classes. "Pawn pairs on the king's wing"
  from PLAN's item 3 is pruned: a third-order table on sparse cells.
- **F6.** A correction added to each table's value when neither side has
  a queen. Queen mobility has no such cell.
- **F7, F8.** PLAN's "relative to its own king's wing" is read as the
  file distance, which holds the wing and is not a zone.
- **F9.** A symmetric relation scores nothing in a White-less-Black sum,
  so the opposition is priced for the side to move. Cells the kings
  cannot stand in are absent.
- **F10.** Passers as `passer_terms` keeps them. An enemy pawn on the
  block square is not a cell: that is the blocked candidate the term
  already handles.

**Pruned: PLAN's item 6, piece-square corrections by a material regime.**
It is the taper in another form, 768 slots for one regime, and it costs a
third incremental sum at every make. The screen reports it once as a
ceiling (`PSQT_QUEENLESS`, the tables' own coefficient columns times "no
queen on the board"). It cannot be admitted from this registration. Its
retry is a ceiling of 1.0e-4 or more alone, which goes to research with a
costed design.

**Not re-proposed.** `ROOK_BEHIND_PASSER`, `MAJORITY`, `ISLANDS` and
`ROOK_CLOSED_FILE` were read on corpora A and C and their retry (a
re-screen on the refit corpus) is spent (BAS-O18, BAS-O20,
`analysis/c36_own_forms_2026-11-26.md` §9). F2 overlaps `ISLANDS`; it is a
different form and is read as such.

### The four questions, by family

| Id | 1. Mechanism | 2. Interacts with (file, symbol) | 4. Falsifier |
|---|---|---|---|
| F1 | The move is worth a different share of a result with more material on the board. | `Tempo` and `served` (`src/eval_rb.h`); every margin the search compares a static evaluation with; the TT's stored evaluation | §8's rule |
| F2 | Chains, duos, hanging pawns and islands are pair relations; the slots price each pawn's own state. | `pawn_structure`, `connected_index`, `Connected`, `Isolated`, `Backward`, `Doubled`, `WeakUnopposed`, `WeakLever` (`src/eval_rb_pawns.h`) | §8's rule |
| F3 | Rams, levers to come and restrained pawns are relations between the two sides' pawns. | `BlockedPawn`, `WeakLever`, the opposed bit of `Connected`, the passed test (`src/eval_rb_pawns.h`); `cx_pawns` in `winnable` (`src/eval_rb.h`) | §8's rule |
| F4 | A king is safer and later more active by where its own pawns stand around it. | `shelter`, `ShelterStrength`, `king_pawns`, `KingPawnDistanceEg` (`src/eval_rb_pawns.h`); `PawnlessFlank`, `kd_shelter` (`src/eval_rb_king.h`) | §8's rule |
| F5 | Pawns near the enemy king attack it or need its attention. | `UnblockedStorm`, `BlockedStorm` (`src/eval_rb_pawns.h`); `PassedTheirKingEg` (`src/eval_rb_threats.h`) | §8's rule |
| F6 | Mobility without queens is endgame activity, not attack, at a phase the taper still calls a middlegame. | `MobN`, `MobB`, `MobR`, `mobility_area` (`src/eval_rb_pieces.h`); the mobility difference inside king danger (`src/eval_rb_king.h`) | §8's rule |
| F7 | A piece defends its king's wing or is absent from it. | `KingProtector`, `TrappedRook` (`src/eval_rb_pieces.h`); `kd_knight_defender`, `kd_flank_defence` (`src/eval_rb_king.h`) | §8's rule |
| F8 | A piece on the enemy king's files attacks before its attacks reach the ring. | `king_attackers_count`, `RookOnKingRing`, `BishopOnKingRing` (`src/eval_rb_pieces.h`); `kd_flank_attack` (`src/eval_rb_king.h`) | §8's rule |
| F9 | In king and pawn play the side not to move holds the opposition. | `Tempo`; `cx_outflanking` in `winnable` (`src/eval_rb.h`); the endgame layer's verdicts (`src/eval_endgame.h`) | §8's rule |
| F10 | A knight blockades better than a rook; a passer blocked by its own piece is slower. | `passer_terms`, `PassedPath`, `PassedRank` (`src/eval_rb_threats.h`) | §8's rule |

Question 3, the invariants, is the same list for all (`docs/DESIGN.md`
§3) and binds the build: the score is White's until the one conversion;
a colour-mirrored position scores the negative; a static score stays
under the mate band; a cached term is valid for exactly what keys it
(pawns for F2 and F3; pawns and one king square for F4 and F5); nothing
new enters what `kd_shelter` reads; the endgame layer's overrides and
verdicts stand.

### Where each is computed, and its budget

| Id | Computed | Lazy exits | Estimate, ns a node | Budget |
|---|---|---|---:|---:|
| F1, F9 | at `served`; from the two king squares | F9 before the first exit | under 0.5 | 0.5 |
| F2, F3 | `pawn_structure`, into `PawnEntry.score` | before the first exit | 2.6 (about 100 ns on a pawn-table miss, 0.026 misses a node) | 3 |
| F4, F5 | beside `king_pawns`' cache, in fields of their own | after the first exit | 4.5 (the cache's miss rate is not counted today; 30% assumed) | 4 |
| F6 | a table chosen once an evaluation | after the first exit | 0 | 0 |
| F7, F8 | the piece loop, two lookups a piece | after the first exit | 3.8 | 4 |
| F10 | the passers' loop | after the first exit | under 0.5 | 0.5 |

**The cluster's budget is 5 ns a node, 1.0%, 1.5 Elo.** All ten together
are estimated at 11 to 12 ns, so they cannot all enter. §8 orders them by
gain a nanosecond. The estimates are arithmetic; C.7.5 counts the caches'
misses in a Diag build before its review, and C.7.6 prices the built
cluster by pooled nodes a second before any game.

**F1 as a static form or a search coordinate.** The slope is a static
question: whether the move is worth more of a result with more material
is readable from results, and the screen reads it. The level is not: the
search meets the tempo at every margin, and Texel fits it to results of
quiet positions only. `Tempo`'s level is passed to C.8.5 as a candidate
coordinate whatever the screen says of the slope.

## 6. The interaction map

Rows → the head's tuner (played score, tail weights, coefficient
columns) → features from the FEN (tools) → the offset model → admission.
The engine is not changed by either read.

- **Duplicate signals:** every family overlaps existing slots (§5's
  table); §8's nested control prices the overlap.
- **Score population:** terms before the first lazy exit enter the lazy
  sum; the thresholds were fitted to the head's scale. The lazy audit
  runs at the candidate (C.7.6).
- **Search population:** F1 and F9 change the evaluation's parity
  between plies, which the improving test and the stand-pat read. No
  static read sees that; the gate does.
- **Endgame layer:** an override or a verdict serves its own value, so a
  new term has weight 0 there. The tail weights carry it.
- **Promotion and material closure:** no family is keyed by material
  class except F6's regime, which changes when a queen appears. The
  correction is continuous in nothing; C.7.5 tests positions one move
  from a promotion.

## 7. The network read (BAS-O25): locating only

**Decision (maintainer):** Stockfish 19 may point at missing forms.

- **Rows:** 200,000 train rows, one from corpus C's game and one from
  corpus D's for each of 100,000 train starts, drawn by a seeded hash of
  the start. No validation or test row is read.
- **The reference:** Stockfish 19's release binary
  (`D:/chess/engines/stockfish/stockfish-19-windows-x86-64-universal.exe`;
  C.7.3 records its hash), one thread, Hash 16, a new game a position,
  200,000 nodes, `UCI_ShowWDL` on. The label is the expected score from
  White's side at the last iteration. About 4e10 nodes: the maintainer's
  run, well under an hour.
- **Where the labels live:** `tools/results/c74-netread/`, never under
  `tools/texel/data/`. The fit tools refuse a file with a network column,
  and the read's tool refuses to write beside a rows manifest.
- **The reading.** r = Stockfish's expected score less the head's,
  σ(K × served). For each family, a ridge regression of r on the
  family's tail-weighted features, cross-fitted in five folds by start:
  the share of r's variance it explains out of fold, with an interval
  from a bootstrap over starts. Beside it, r's mean square by phase band
  and by the pre-game check's ending classes.
- **What it may do.** Order the ten families, recorded before the screen
  is read. Let research name families beyond the ten, in one numbered
  amendment, at most four, before the screen runs.
- **What it may not do.** Admit or drop a family: all ten go to the
  screen. Set a cell limit, a zone or a grouping: a proposed family's
  index is written in words first, in whole chess units (a file, a rank,
  a wing, a piece type), and never moved to fit r. Supply a value.

## 8. The static screen (BAS-O26): the kill read

Runs in the tools alone, ahead of any engine code.

- **Rows:** corpora C and D, train and validation. The test splits are
  not read.
- **The head:** a tuner built at the head, `--verify` exact on both
  validations, its played hash equal to the release build's.
- **K:** linear in the phase, fitted once at the head on the two
  validations together, frozen.
- **The offset model.** A row's score is the head's played score plus
  Σ θ × weight × count: the count is the cell's White-less-Black count
  from the FEN, and the weight is the tuner's own derivative of the
  played score in that half at that placement (§5): the taper, the
  scale factor, winnable's clamps, the layer and the lazy exits
  included. Loss is the tuner's: the squared error of σ(K × score).
- **The fit:** the new slots only; a ridge prior toward zero whose
  strength is chosen a family on validation, from a grid C.7.3 fixes on
  the controls before a candidate is read; a cell seen in fewer than
  2,000 train rows or 1,000 starts stays at zero.
- **The statistic.** Δ = the head's loss less the model's on the pooled
  train rows, out of fold, five folds by start, so no row is scored by a
  model that saw its start in either corpus. Interval: a bootstrap over
  starts, 2,000 resamples, seed 720026. Validation's Δ at the chosen
  strength is printed beside it.
- **The nested control.** The existing slots a family overlaps (§5),
  freed alone with the same prior, then with the family: the family's
  **net** is the difference.
- **Method gates, before any family is read:**
  1. *The weights are the engine's.* A vector with three existing groups
     moved by 8 units: the model's predicted change of the played score
     against the tuner's own dump at that vector, on 100,000 validation
     rows. Mean absolute error at most 0.25 cp.
  2. *A known term is found at its size.* `KingProtector` set to 0 in
     the base and offered as a family: the model recovers at least 90%
     of the loss the tuner says its removal costs, and each value within
     2 units or 15% of the head's. `Connected` the same, at 85%.
  3. *A null finds nothing.* F2's feature rows permuted within corpus
     and phase: |Δ| under 5e-6 and its interval across zero.
  A failed gate returns the leaf to research.
- **A family passes** when Δ ≥ 2.0e-5 (BAS-O18's line), 4.0e-5 for F4,
  F5, F7 and F8, which cost time; and the lower bounds of Δ and of its
  net are above zero at one-sided 0.025 / m, m the number of families
  read.
- **The cluster.** The passing families are fitted together and enter in
  order of Δ a nanosecond of estimate while the sum stays within 5 ns.
  **Admitted when the joint Δ of those that enter is at least 8.0e-5**:
  above the midpoint between what bought nothing (5.0e-5) and what
  bought the first cycle (1.19e-4).
- **Otherwise `NOT_WORTH_PURSUING`:** C.7.5 and C.7.6 are dropped, and
  each passing family goes to H.1's list with its table.
- One run. Never repeated on the same rows and commit.

## 9. The fit and the test split, if a cluster is admitted (C.7.6)

- **The fit:** the tuner's exact model, the admitted families' slots
  free and everything else fixed in the surface manifest; the tuner's
  `--l2` pulls toward the seed, which is zero for a new slot, at the
  strength the screen chose; the least count as in §8. The fitted values
  are checked against the screen's: a correlation under 0.95 goes to
  research.
- **The pre-game check** (`tools/texel/pregame_check.py`) on the result.
- **The test split, claimed once.** After the vector is baked and before
  any game, `claim_test.py` claims C's and D's test splits for it. The
  read is the pooled loss change against the head, by start. A lower
  bound at or under zero sends the candidate to research before a game.
  It decides nothing else.

## 10. The gate (BAS-E72): three options, for the maintainer

Sized from PLAN §4's drift model (`tools/results/c72/gate_options.py`,
zero games): 1.772 nElo an Elo and 100.3 games a minute, both BAS-E71's.

| Option | Longest | True 0 | +2 Elo | +3 | +4 | +5 | +8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **1. Fixed 8,000 pairs, kept when the 95% lower bound is above 0** | 2.7 h, always | 5% | 37% | 62% | 83% | 95% | 100% |
| 2. SPRT `[0,5]`, cap 10,000 pairs | 3.3 h (1.0 h at +8, 1.8 h at +5) | 2% | 25% | 51% | 76% | 92% | 100% |
| 3. Fixed 6,000 pairs, same rule | 2.0 h, always | 5% | 30% | 52% | 73% | 88% | 100% |
| For reference: SPRT `[0,3]`, cap 20,000 (BAS-E71's) | 6.6 h (6.0 h at 0) | 2% | 41% | 77% | 96% | 100% | 100% |
| Not approved: SPRT `[0,10]`, cap 5,000 | 1.7 h | 4% | 18% | 32% | 50% | 68% | 97% |

The figures are the chance the cluster is kept. An SPRT at its cap keeps
nothing.

**Research's pick: option 1.** At a fixed length a fixed match keeps more
true gains than any capped SPRT, because the cap is where a small gain
ends up: at +3 Elo `[0,5]` reaches its cap 48% of the time. A fixed match
also reports an estimate that was not selected at a boundary. What it
gives up is the early stop: a +8 gain takes the full 2.7 hours where the
SPRT takes one. What every short option misses is a true +2: kept about
one time in three. That is accepted: a cluster worth +2 less its time
cost is Phase H's.

## 11. How the endgame bracket is read at this gate

BAS-E71's hold showed the log is one-sided and counts a search event
three times. For BAS-E72:

- Both arms run all three budgets. A position counts once, for an arm,
  when the arm fails it at two budgets or more.
- **A hold:** an `engine_anomaly` or a `malformed_record` in the
  candidate; or the candidate failing more positions than the base by a
  one-sided sign test under 0.05 on the positions where exactly one arm
  fails.
- A single `new_rule50_failure` is recorded with the game's moves and
  goes to the standing audit's family read. It holds only if the base
  converts that position at all three budgets and the candidate reaches
  the fifty-move rule from a position it never discarded.

This is this gate's reading. C.2.8.4's open tolerance is not settled by
it.

## 12. Prospective prediction — frozen 2026-12-07, before any read

BAS-O25, the network read:
- The ten families together explain 3% of r's variance out of fold, 80%
  band 1% to 8%.
- The family that explains most is F2 or F4: 0.5.
- The network's order agrees with the screen's Δ (rank correlation of
  0.5 or more over the ten): 0.5.
- Research proposes at least one family beyond the ten: 0.4.

BAS-O26, the screen:
- The three method gates pass: 0.85.
- Families passing: 2 of 10, 80% band 0 to 4. By family: F2 0.45; F3,
  F4, F5 0.35; F7, F8 0.3; F1 0.25; F6 0.2; F9, F10 0.15.
- The joint Δ of the passing families: 5e-5, 80% band 0 to 1.3e-4.
- **A cluster is admitted: 0.25.** The most likely outcome is one to
  three small passes and `NOT_WORTH_PURSUING`.
- `PSQT_QUEENLESS` reads a ceiling of 1.0e-4 or more: 0.2.
- Falsifier of H1: a joint Δ of 2e-4 or more.

BAS-E72, the gate, if a cluster is admitted:
- +3.5 Elo net of its time cost, 80% band −1 to +8.
- Kept under option 1: 0.55.
- The standing audit flags a family against the candidate: 0.15.
- Most likely failure: the static gain is real and the search already
  resolved what the table says, as with BAS-E68's values.

Confidence: low on the gate, moderate on the screen. Basis: §2.

## 13. Decision

`READY_FOR_IMPLEMENTATION` for the instruments (C.7.3), once Amendment 1
records the independent review. The engine build stays conditional on
C.7.4.

**Retry triggers if the screen closes the cluster:**
- a corpus on a new disjoint book that takes the pool past three
  corpora' worth;
- a change of evaluation regime that moves what a family measures
  (Phase H);
- for a single family, C.8's joint fit finding one of its overlapped
  terms mis-set in games.

## 14. Implementation handoff — C.7.3, the instruments

- **Goal.** Two tools-only reads on existing rows: §7's and §8's. No file
  under `src/` changes; `bench 13` stays 3,781,256.
- **The tuner** (`tools/texel/tuner.cpp`), two dumps on the rows a fit
  uses, in `--dump-row-lines`' order:
  - the tail weights: the row's line, the played score, the lazy exit
    taken, and the derivative of the played score with respect to a unit
    added to the middlegame and to the endgame sum at each of §5's
    placements (before the first exit; after it; at `served`);
  - named coefficient columns, so a control or `PSQT_QUEENLESS` needs no
    dense matrix.
- **Features** (`tools/texel/relational.py`): the ten families' cell
  counts from a FEN, exactly as §5 defines them. Tests: positions counted
  by hand for every family; a colour-mirrored position gives the negated
  row; F3's paired cells cancel.
- **The screen** (`tools/texel/relational_screen.py`): §8, with its three
  gates as commands that fail on a known-bad input: a wrong placement
  fails gate 1, and an unpermuted "null" fails gate 3.
- **The network read** (`tools/diag/net_read.py`): the sample, the
  labelling run through the UCI protocol, the regressions and the two
  refusals of §7.
- **Cheap qualification:** every gate of §8 passes on the head; the
  tools' tests pass; the labelling run's dry run on 200 positions.
- **For the maintainer:** one command for the labelling run. C.7.4 runs
  the two reads.
- **Non-goals:** no engine term, no tuner slot, no change to `fit.py`'s
  fit, no read of a test split, no family beyond §5's without an
  amendment.

The build's handoff (C.7.5) is written as an amendment here when C.7.4
admits a cluster, for the families it admits.

## 15. What remains before any read

An independent review of this design, from a separate session, recorded
here as Amendment 1. Research does not review its own design.

## Amendment 1 — independent review (2026-12-08)

Reviewer: a separate session that did not write the design and does not
implement it. Reviewed at `ecdfd3e`: the packet, BAS-O25, BAS-O26, BAS-E72,
PLAN's C.7 and C.8.5 text. Zero games. No corpus row was scored, no family
was fitted, Stockfish was not run. Rules read in full: `AGENTS.md`,
`agents/research.md`, `agents/measurement.md`, `agents/records.md`.

### Verdict

**Accept with named changes.** The shape is sound: read every family in the
tools before any engine code, cross-fit by start over both corpora, price the
overlap with a nested control, freeze the rule first. Seven findings are
blocking. Each is a missing or wrong line in the frozen rule or the handoff,
not a new design. They are answered by a research amendment before C.7.3
closes and before any read. The other findings do not hold a read.

The main reason: as written, the size lines are read on the gross Δ, the
controls leave out the directions a new table shares with existing values,
and several inputs of the rule are still free. Together these let a refit of
old values pass as a form, which is the outcome BAS-E71 priced at nothing.

### Blocking findings

**1. The size lines are read on the gross Δ, not on the net.**
- Evidence: §8, "A family passes when Δ ≥ 2.0e-5 … and the lower bounds of Δ
  and of its net are above zero"; the cluster is "admitted when the joint Δ
  … is at least 8.0e-5". The net has to be positive only. The cluster has no
  net at all.
- The screen is strong enough that "positive" is a low bar. BAS-O24's whole
  refit read ±1.76e-5 (sd) on 49,074 starts. Scaled to 896,663 train starts,
  two games a start at correlation 0.27:
  1.76e-5 × √(49,074 / 896,663) × √(1.27 / 2) ≈ 3.3e-6. At one-sided
  0.0025 (z 2.81) a net of about 1e-5 clears zero.
- So a family with a control gain of 6e-5 and a net of 2e-5 passes at a
  gross 8e-5 and can be admitted alone. Three quarters of that is a refit of
  old values through a new table. A whole refit worth 5.0e-5 bought nothing
  in games (BAS-E71). The candidate keeps that absorbed part, because §9
  frees the new slots only.
- Smallest change: read each family line and the cluster line on the net
  (or on the smaller of Δ and the net), and define the cluster's control as
  the union of the entering families' controls.

**2. Most tables contain a direction the surface already holds, and no
control prices it.**
- F4, F5: every own pawn falls in exactly one cell, so a table's cells sum
  to the pawn count difference. F7, F8: every piece falls in one cell, so
  the cells sum to the piece count difference, by type.
- That sum is the material direction. The surface holds it fixed as a gauge
  anchor: `tools/texel/surface_rebuild_v1.tsv` lines 3 to 16, "a piece's
  material and the level of its PST are one direction".
- Consequences:
  - each of the four can carry a piece-value refit on the pool, and §5's
    lists free neither material nor a piece-square table, so the net does
    not remove it;
  - F4 with F5, and F7 with F8, fitted together are exactly collinear in
    that direction (2 and 8 directions). PROCESS, *Texel procedure* rule 3,
    wants full rank under the anchors.
- F9: every row has exactly one cell, signed by the side to move. Its level
  is a tempo in the endgame half: F1's direction, `Tempo`'s, and the form
  BAS-O18 and BAS-O20 read as worse (b01).
- F6: the level of each correction table is "this piece is worth more or
  less without queens". That is PLAN's item 6, which §5 prunes.
- F10: the (enemy king, rank) cells in the endgame half are exact copies of
  `PassedTheirKingEg[(r − 3) × 6 + 0]`. Their king's distance to the block
  square is 0 exactly when it stands on it (`src/eval_rb_threats.h` lines
  124 to 127). Four slots of the 48 are not identified.
- Smallest change: state each table's anchor; put the slots that carry its
  level into its control, or say why not; drop or tie F10's four copies; say
  in §5 that F9's level is F1's and how the two are read together.

**3. The nested control is not defined in slots, and §5's lists are
incomplete against the source.**
- §5's column mixes three kinds of name. Functions (`pawn_structure`,
  `connected_index`, `shelter`, `king_pawns`, `mobility_area`,
  `passer_terms`, `king_attackers_count`, `served`) are not slots. The
  king-danger knobs (`kd_shelter`, `kd_knight_defender`,
  `kd_flank_defence`, `kd_flank_attack`) and C.6's constants (`cx_pawns`,
  `cx_outflanking`) are not linear, so an offset model cannot free them.
- Existing linear slots that overlap and are not listed:
  - F3: `WeakUnopposed`, `Backward`, `Doubled`'s opposed branch
    (`src/eval_rb_pawns.h` lines 54, 76 to 92), `UnblockedStorm` and
    `BlockedStorm` (lines 159 to 162, own against enemy pawns by file),
    `PassedRank` and `PassedFile` (a passer is the absence of such pairs);
  - F4: `PassedOurKingEg`, `PassedOurKingNextEg` (`src/eval_rb_threats.h`
    lines 125 to 132);
  - F5: `PawnlessFlank` (`src/eval_rb_king.h` line 92 counts both sides'
    pawns);
  - F8: `FlankAttacks` (`src/eval_rb_king.h` line 98, a linear slot);
  - F10: `PassedTheirKingEg`, `PassedOurKingEg`;
  - F2, F4, F5: the pawn table; F4, F7, F8: the king's and the pieces'
    tables. With kings mostly on the g and c files, a file distance to the
    king is close to a file profile.
- "The same prior" is not defined for control slots. With one strength on
  both, a direction offered twice pays half the penalty, so a pure
  duplicate reads a positive net, not zero.
- Smallest change: one table in §8 with each family's control as registry
  groups, a line that knobs and constants stay fixed, and the control
  slots' own prior, equal in both arms.

**4. Parts of the admission rule are still free, and each could be set
after exposure.**
- The bound. "One-sided 0.025 / m" from 2,000 resamples is the 0.0025 tail
  at m = 10: five resamples. A percentile bound cannot be read there, and
  the method is not named. BAS-O18 already recorded 2e-6 of Monte Carlo
  error at the 2.5% tail.
  Smallest change: the bound is Δ less z(0.025 / m) times the bootstrap's
  sd, or the resamples rise to 40,000 or more.
- The time estimates. The table gives 2.6 for F2 and F3, 4.5 for F4 and F5,
  3.8 for F7 and F8, "under 0.5" twice and 0 once. The cluster rule divides
  by a family's estimate and sums to 5. If F4 alone is 4.5, F2 and F4
  cannot both enter (2.6 + 4.5); if it is 2.25, they can (1.3 + 2.25). F4
  and F5's estimate is also above their own budget of 4.
  Smallest change: one number a family; F6 at 0 enters first; say whether a
  family that does not fit is skipped or ends the list.
- The joint fit: its ridge strength, its statistic and whether a bound
  applies are not given.
- Not given: how starts are assigned to folds (hash and seed); whether a
  cell is "seen" by its net count or by either side's; the bands of gate
  3's "phase"; the ridge grid, which is left to C.7.3.
- A family added by amendment has no line (2.0e-5 or 4.0e-5) and no
  estimate until the amendment gives both.

**5. Gate 1 can be made to pass or to fail by what it leaves open.**
- "Three existing groups" are not named, and the error is a mean over all
  100,000 rows.
- The played score is a whole number of centipawns after several
  truncating divisions (`src/eval_rb.h` lines 18 and 100, S = 620). A real-valued
  prediction of the change misses by a third of a centipawn on average on
  the rows where a group acts. `Tempo` moved by 8 gives +5 in the engine
  (21 to 26) and +4.84 in the model: 0.16 on every row.
- So 0.25 cp can fail a correct instrument on common groups. On rare groups
  it passes a wrong one: a group on 5% of rows may be 4 cp wrong and read
  0.2.
- It may also test the wrong path. If the prediction is the tuner's own
  coefficient columns times 8, the gate tests a linearisation the tuner
  already has (`tools/texel/tuner.cpp` at `ecdfd3e`, lines 882 to 885 and
  1341 to 1352). The
  families take another path: counts from the FEN times the dumped tail
  weights.
- Smallest change: name the groups, one for each placement; count them
  from the FEN in `relational.py`; take the error over rows where the count
  is not zero; set the line above truncation, or test the mean signed
  error. Say the same of gate 2's controls.

**6. Gate 3's known-bad input reads F2 before the screen.**
- §14: "an unpermuted 'null' fails gate 3". Gate 3 is F2's feature rows.
  Unpermuted, that is F2's Δ on the corpus rows, computed in C.7.3.
- §8 says "One run", and BAS-O26 says the gates come "before any family is
  read".
- Smallest change: the known-bad input is a control, `KingProtector` or
  `Connected`, offered unpermuted.

**7. Two placements are not fixed.**
- F6 is "a correction added to each table's value". The mobility sum is
  read by king danger (`src/eval_rb_king.h` line 78), a squared path that
  none of the three placements carries. §5's invariants name `kd_shelter`
  only. Say whether the correction enters `m.mobility` or stands beside it.
- F9 shares a row with F1 that says "at `served`", its lazy column says
  "before the first exit", and its index says "endgame half only". `served`
  has no halves (`src/eval_rb.h` lines 302 to 305). Say in words that F9 is
  added to the endgame sum before the first exit, if that is meant.

### Findings that do not hold a read

**8. The cluster line's reason is wrong by arithmetic.** The midpoint of
5.0e-5 and 1.19e-4 is 8.45e-5. The line, 8.0e-5, is below it, not above.
Correct the number or the sentence before the read.

**9. Predictions (§12).**
- H1 says the families gain "under 8e-5 together" (§3). Its falsifier is
  2e-4. Between the two H1 is false and not falsified.
- The per-family chances sum to 2.85 passes; the point is 2.
- "The ten families together explain 3%" needs a joint regression. §7's
  reading has one regression a family.
- "Research proposes at least one family" predicts research's own act.
- "Kept under option 1" cannot be scored if another option is chosen.

**10. The offset model and the lazy exits.** Sound, with one limit to
state.
- The tuner's own fit is the same model: the played score plus coefficient
  times the change, linearised at the seed (`tuner.cpp` at `ecdfd3e`,
  lines 737 to 739 and 871 to 876). The tail weights are its `scale_mg`, `scale_eg` and `tempo`.
  They carry the taper, the scale factor, the layer's scale, winnable's two
  clamps, the known-win clamp and the rule-50 slope. Override and verdict
  rows are outside the loss.
- Neither the screen nor C.7.6's fit sees a term change which rows exit, a
  half cross zero, or the strong side change. 17.7% of C's validation rows
  take an exit (34,958 of 197,277, BAS-E71).
- §9's 0.95 correlation compares two fits of one linear model, so it cannot
  catch this. The checks that can are `--verify` at the bake, the pre-game
  check on the baked scores, and the lazy audit. Say so in §9.
- Gate 2 on `Connected` is the only check at full size before the first
  exit. Nothing checks `served` at size.

**11. §9 against the tools.**
- `--l2` is one strength for every active slot (`tuner.cpp` at `ecdfd3e`,
  lines 1770 to 1774), added to the mean squared error. "The strength the screen chose"
  is one a family. Say which one the fit takes, in the tuner's units.
- `pregame_check.py` reads one corpus's validation and resamples
  `game_id` (lines 141 to 152, 250). Say whether it runs once a corpus, and
  how a class that loses on one corpus only is read.
- The test-split read has no tool, and its level, seed and resamples are
  not registered. Freeze the level now.
- Say which screen values the 0.95 correlation uses.

**12. The gate (BAS-E72).**
- Verified. The script reruns to the kept output byte for byte, and both
  hashes match `SHA256SUMS`. 40,000 games in 23,922.9 s is 100.3 a minute
  (`tools/results/c71-gate/run-record.json`). The pentanomial gives 1.772
  nElo an Elo and ±1.92 Elo at 20,000 pairs. The drift is PLAN §4's, and at
  no difference `[0,3]` needs about 39,500 pairs. Every figure in §10's table and
  in BAS-E72's is the script's.
- Not registered: alpha and beta for option 2 (the script uses 0.05); the
  concurrency (the rate is at 15; PLAN rule 7 says 14); the run file for a
  fixed match.
- §10 says "95% lower bound". BAS-E72 and the script mean one-sided
  (z 1.645). Say one-sided in §10.
- All three options leave PLAN rule 5 and §4 ("Registered final-PGO SPRT,
  bracket per rule 5": `[0,3]`, or `[0,10]` for a large prior) and
  `agents/measurement.md` ("a strength claim: the SPRT bracket above").
  The maintainer may grant that. The packet should name it, so the choice
  is recorded as the exception it is.

**13. §11, the endgame bracket.**
- "Fails" is not defined, and the rule speaks of "a single"
  `new_rule50_failure` only.
- The bracket's log is one-sided (BAS-E71), so reading both arms needs a
  tool that no leaf builds yet.
- The sign test can fire: 5 against 0 holds (0.031), 4 against 0 does not
  (0.0625). BAS-E71's 6 against 3 reads 0.25 and would not have held,
  which agrees with research's read then.

**14. The network read (BAS-O25).** It stays an instrument.
- No value, label or cell can reach the engine or a corpus by the
  registered route: the labels live outside `tools/texel/data/`, both
  refusals are mechanical, and the read admits and drops nothing.
- It has no live control. Nothing shows it can find a form that is
  missing, so a read of nothing proves little.
- r is a 200,000-node search at Stockfish's own win-draw-loss scale less a
  static evaluation at Basilisk's K. A family that follows phase or
  material (F1, F6, F9) can explain variance for that reason alone.
- The regression's ridge strength is not given.
- State that no slice of r beyond the registered tables is computed before
  the amendment that names families. "One read" implies it.

**15. Handoff (§14).**
- The dump list omits the taper's phase, which F1's feature needs. C.6
  tuned the phase limits (`src/eval_rb_material.h` line 81), so a tool
  cannot recount it safely.
- F1's unit is not said (as `Tempo`'s, times S / 1024).
- "Every gate of §8 passes on the head" is C.7.3's qualification. Say that
  a gate failing for a reason other than a coding fault is a Return, not
  something to adjust until it passes, and which run BAS-O26 records.
- A permuted null cannot show a start shared across folds. An assertion
  that no start lies in two folds, over both corpora, would.

**16. Records.**
- `check_roadmap.py` exits 0. HISTORY's map holds the renumber (lines 643
  to 654). The three index lines are present and end "registered". PLAN's
  C.7.2 to C.7.7 text agrees with the packet.
- PLAN's C.7 lead still says "the first of the three" of C.7.2 to C.7.6.
- BAS-O25 has no failure mode and no falsifier.
- "1.5 Elo a percent (BAS-M31)" is PLAN's figure. BAS-M31's own 129 Elo a
  doubling is 1.86 a percent at the margin, so the 5 ns budget is nearer
  1.9 Elo.

**17. State of the checkout, seen during the review.**
- C.7.3's instruments were being written while this review ran, and were
  committed before it was recorded: `8b7be60` (the tuner's `--dump-tail`
  and `--dump-columns`) and `394a035` (`tools/texel/relational.py` and its
  tests). PLAN says C.7.3 starts only after this review is recorded. I did
  not review that code. Findings 2, 3, 5 and 7 bear on it.
- The packet was amended at `71e4d94` (five wider families, the network
  read's label column) while I worked. That amendment is not reviewed
  here.

### Checked and found sound

- **Placements.** Before the first exit: `PawnEntry.score` enters the sum
  ahead of the exit's test (`src/eval_rb.h` lines 162 to 193), keyed by
  pawns alone. After it: pieces, king and passers all enter before the
  second exit's test, so the weight is zero only on rows that took exit 1.
  At `served`: the tempo's weight, zero on an override, a verdict or the
  clamp. Beside `king_pawns`: its cache is keyed by pawns, one king square
  and castling rights, so F4 fits under its own king's key and F5 under the
  enemy's. No family sits after the second exit.
- **Slot counts.** F2: 15 + 21 + 21 cells, 114. F3: 36 cells a distance,
  6 with r + q = 9 vanish, 30 pair into 15, 90 in all. F4, F5: 5 × 7 × 2.
  F6: (9 + 14 + 15) × 2. F7, F8: 4 × 8 × 2. F9: 64 less 4 cells no two
  kings can hold. F10: 6 × 4 × 2. The sum is 657.
- **Symmetry.** F3's pairing is right: a pair is (r, q) for White and
  (9 − q, 9 − r) for Black with the other sign. A ram on the middle ranks
  and a lever score nothing, as they must. F9's use of the side to move is
  the only way a symmetric relation scores.
- **The boundary.** No table is selected by a king's square or a zone. F4,
  F5, F7 to F9 are indexed by an offset or a distance, which the boundary
  names. Nothing is derived from a network. No engine label enters a
  corpus.
- **Time.** 0.472 × (1 − 0.9445) is 0.026 misses a node; 510 ns a node and
  5.1 ns a percent agree with BAS-E71's 1.96M nodes a second.
- **The statistic's unit.** Folds and the bootstrap by start, over both
  corpora, answer the 0.27 dependence. The ridge is chosen on validation,
  whose starts are disjoint from train's, and the statistic is read on
  train out of fold. Noise cannot reach a 2e-5 line at this size.
- **Forms against the corpus.** Holding every existing value is the right
  separation after BAS-E71. What remains is finding 1.
- **The evidence in §2.** Every figure checked against its record agrees:
  BAS-O18, O20, O24, E68, E71, O14, and the cited lines of O19, M32, M33
  and the speed packet.
- **No retry rule is broken.** F1 is the slope beside a kept tempo, which
  PLAN lists; the four spent forms are not re-proposed.

### Not checked

- The amendment at `71e4d94` and the instrument code of `8b7be60` and
  `394a035`.
- Any statistic on rows. Nothing was computed on a corpus.
- The time estimates beyond their arithmetic. No code exists to time.
- The layer's internals (`src/eval_endgame.h`) and the mate drive, beyond
  how the tuner's model records them.
- The Brownian model against Colosseum's own likelihood ratio. Only its
  drift, its null length and its inputs were checked.
- `tools/texel/HANDBOOK.md`, `fit.py`, GUIDE beyond the checker's pass, and
  the packets the design cites but does not lean on.

## Amendment 2 — research, 2026-12-08, before any read: the label question, and PLAN's forms as listed

Written while Amendment 1's review ran, from the design as committed.
The same reviewing session reads it as a delta (Amendment 3) before any
read. §1 to §15 stand as written except where this section says so.

Decided with the maintainer, 2026-12-07 and 2026-12-08:

- the gate's instrument is §10's option 1;
- the three forms §5 narrowed are read as PLAN lists them;
- the network read gains a column that tells an empty form from a weak
  label;
- if the label turns out to be the limit, nothing is built from it. A
  label other than the game result is the maintainer's question and a
  change of `docs/DESIGN.md` §2.

### A2.1 Why

- **§3's H3 had no test.** The screen can refuse a family for two
  reasons: the form holds nothing, or results cannot estimate its cells
  on the rows there are. The two have different retries, and §8 cannot
  tell them apart. The network read already labels a sample; one more
  column separates them.
- **§5 narrowed three of PLAN's six items on a prior, not on a read.**
  Pawn pairs lost their files. "Relative to its own king's wing" became
  a file distance. The regime tables became a ceiling that could not be
  admitted. Reading the wider forms costs tool time and multiplicity,
  and no engine code.

### A2.2 Five more families

Notation as §5. A king's **wing** is the kingside when the king stands
on files f to h, the queenside on files a to c, and none on files d and
e. A wing is two values a person names; no table is selected by a king's
square.

| Id | Family | Index | Free cells | Slots |
|---|---|---|---:|---:|
| F11 | `PAWN_PAIR_OWN_FILES` | F2's pairs with the two files kept | 297 | 594 |
| F12 | `PAWN_PAIR_ENEMY_FILES` | F3's pairs with the two files kept | 291 | 582 |
| F13 | `PIECE_WING_OWN` | knight, bishop, rook, queen: the square, by its own king's wing | 32 a piece | 256 |
| F14 | `PIECE_WING_ENEMY` | the same pieces: the square, by the enemy king's wing | 32 a piece | 256 |
| F15 | `PSQT_QUEENLESS` | pawn, knight, bishop, rook, king: the square, when no queen is on the board | the tool's count | the tool's count |

The definitions fix the cells. The counts are research's arithmetic;
C.7.3's tool enumerates them and a difference goes to research.

- **F11.** The cell is (file of each pawn, rank of each pawn). A pair
  and its left-right mirror are one slot. One file: 4 file classes of 15
  cells. Adjacent files: three mirrored classes of 36 cells, and the d-
  and e-files' own class of 21. Two files apart: three classes of 36.
  F2 is F11 summed over files, so F11 nests F2.
- **F12.** The cell is (own pawn's file and rank, enemy pawn's file and
  rank in `Us`'s view). The mirror and F3's side swap both apply. One
  file: 4 classes of 15. Adjacent files: three classes of 36, and the
  d- and e-files' class of 15. Two files apart: three classes of 36. F12
  nests F3.
- **F13.** For a piece whose own king has a wing: mirror the files when
  that wing is the queenside, so the king's wing is always the
  kingside. The piece counts +1 at its square and −1 at the square's
  left-right mirror: 32 free cells a piece. The value is what the piece
  is worth on a square on its king's wing less the mirrored square away
  from it. With the king on the d- or e-file nothing is counted. The
  existing tables keep the part that does not turn with the king.
- **F14.** The same, with the enemy king's wing.
- **F15.** A correction added to a piece's square value when neither
  side has a queen. §5 read it as a ceiling only. It is now a family,
  placed after the first lazy exit and computed only in queenless
  positions, so it adds no incremental sum.

| Id | Computed | Lazy exits | Estimate, ns a node | Budget | Line |
|---|---|---|---:|---:|---:|
| F11, F12 | as F2, F3, in their place | before the first exit | 2.6 | 3 | 2.0e-5 |
| F13, F14 | the piece loop, one lookup a piece and king | after the first exit | 3.8 | 4 | 4.0e-5 |
| F15 | a sum over the pieces, in queenless positions only | after the first exit | 2 | 2.5 | 4.0e-5 |

| Id | 1. Mechanism | 2. Interacts with |
|---|---|---|
| F11 | A duo in the centre is not a duo on the wing; hanging pawns live on the c- and d-files. | as F2, and the pawns' own piece-square values |
| F12 | A ram on the e-file closes the centre; one on the a-file does not. | as F3, and `cx_pawns` in `winnable` |
| F13 | A piece defends from specific squares on its king's wing, not from a distance in files. | as F7, and the piece-square tables |
| F14 | A piece attacks from specific squares on the enemy king's wing. | as F8, and the piece-square tables |
| F15 | A square's worth changes when the queens leave: the king's most of all. | the piece-square tables; the taper; F6 |

Falsifier for each: §8's rule. Invariants: §5's list. A left-right
mirrored position gives the same row for F11 to F14.

**How the nested pairs are read.** F11's **net over F2** is Δ(F11) less
Δ(F2) on the same folds, with the bootstrap of the paired difference.
F11 takes F2's place in the cluster when that net's lower bound is above
zero at the family level; otherwise F2 stands and F11 is recorded. The
same for F12 and F3. F13 and F7, and F14 and F8, are not nested: each is
read alone, and the cluster's joint fit and its budget order price what
they share. m, the number of families read, is 15 before any the
network read adds.

§5's sentence that `PSQT_QUEENLESS` "cannot be admitted from this
registration", and its retry of 1.0e-4, are withdrawn.

### A2.3 The label column of the network read (BAS-O25)

- **Rows.** The registered sample stays as it is and the registered
  reading runs on it alone: S1, 200,000 rows at 200,000 nodes. A second
  sample is labelled in the same run: S2, 800,000 further train rows,
  two from each corpus's game for each of 200,000 other train starts,
  by the same seeded hash, at 25,000 nodes. If the dry run's node rate
  projects the two samples past 120 minutes of the host, S2 is 400,000
  rows of 100,000 starts. Nothing else moves.
- **The teacher fit.** For each family, and for the fifteen together:
  the offset model of §8 with the reference's expected score as its
  target, on S1 and S2. A global scale and a side-to-move intercept are
  fitted beside the table and are the baseline without it, so a table
  cannot absorb the two evaluators' difference of scale. Ridge from
  §8's grid, chosen on the label's out-of-fold loss. A cell seen in
  fewer than 300 rows or 150 starts stays at zero.
- **The statistic.** Five folds by start. Out of fold, the table is
  scored on the **game result**: the loss of σ(K × (score + λ × table))
  against the result, λ one number a family, fitted on the training
  folds on results. Δ_teacher is the head's result loss less that.
  Interval: a bootstrap over starts, 2,000 resamples, seed 720025.
- **Its own null.** Gate 3's permuted family is run through the column
  before any family is: its interval must cross zero.
- **The reading, fixed now and made after BAS-O26:**

  | BAS-O26 says | Δ_teacher | The family is |
  |---|---|---|
  | passes | any | visible in results |
  | fails | at or above its line, lower bound above zero at 0.025 / m | **label-limited** |
  | fails | otherwise | **empty for results** |

  The fifteen together are read the same way against the cluster's line
  of 8.0e-5.
- **What follows.** Label-limited: recorded for the maintainer with the
  label question, and nothing is built from this registration. Empty
  for results: closed, with §13's retries.
- **What the column may not do.** Admit or drop a family. Supply a
  value, a seed, a prior or a start to any fit: the screen's fit starts
  from zero whatever the column says. The teacher-fitted tables are
  written under `tools/results/c74-netread/` and nowhere else.

### A2.4 Predictions — made 2026-12-08, after §12's freeze, before any read

§12 stands and is scored as written, on the ten. Added:

BAS-O26:
- F11 passes: 0.4; takes F2's place: 0.2. F12 passes: 0.3; takes F3's
  place: 0.15. F13: 0.25. F14: 0.25. F15: 0.3.
- Families passing of the fifteen: 3, 80% band 0 to 6.
- A cluster is admitted: 0.3 (§12 said 0.25 on the ten).

BAS-O25's column:
- The fifteen together read Δ_teacher of 8.0e-5 or more: 0.6.
- At least two families are label-limited: 0.5.
- The surface as a whole is label-limited (the joint Δ_teacher at or
  above 8.0e-5 and no cluster admitted): 0.45.
- Falsifier of H3: a joint Δ_teacher under 4.0e-5. The forms are then
  empty for results at any label.

### A2.5 Changes to §14's handoff

- A family is a registry entry: its name, its cell function, its
  placement, its cost class, the existing slots it overlaps, and the
  family it nests if any. The tool prints every family's free cells by
  enumeration.
- Tests added: positions counted by hand for F11 to F15; the left-right
  mirror gives the same row for F11 to F14; F12's paired cells cancel;
  F13 and F14 count nothing with the king on the d- or e-file.
- The screen's optimiser takes its target as a parameter: the game
  result, or an external expected score with the scale and intercept of
  A2.3. One code path.
- The labelling run takes a list of samples, each with its rows and its
  nodes.
- Overlaps for the nested control: F11 as F2 and the pawns' piece-square
  values; F12 as F3; F13 and F14 as F7 and F8 and the four pieces'
  piece-square values; F15 the piece-square values of its five pieces.

## Amendment 3 — research, 2026-12-08, before any read: the review's findings answered

Amendment 1 returned "accept with named changes", seven of them
blocking. Each is answered here. Where this section and an earlier one
differ, this one binds, for the ten families and for Amendment 2's five.
The same reviewing session reads Amendments 2 and 3 as a delta
(Amendment 4) before any read.

**What happened in the checkout (finding 17).** The maintainer cleared
research and implementation to finish C.7 together on 2026-12-07.
Research directed the instruments to be built while the review ran: a
tool is not a read. No family's Δ exists. C.7.3's code is checked by its
own tests and gates, and by this packet's method gates.

### A3.1 The lines are read on the net (finding 1)

- A family's **net** is the out-of-fold loss with its control freed
  alone, less the loss with the control and the family freed.
- **A family passes** when its net is at least its line (2.0e-5 or
  4.0e-5) and the net's bound is above zero. The gross Δ is printed and
  decides nothing.
- **The cluster's control** is the union of the entering families'
  controls. The cluster is admitted when its joint net is at least
  8.0e-5 and that net's bound, at one-sided 0.025, is above zero.
- **The candidate is unchanged** (§4): the head plus the new slots, the
  new slots fitted with every existing value held. It keeps whatever a
  table absorbs of old values. That part is the kind of gain BAS-E71
  priced at nothing, so it is not counted towards admission.
- 8.0e-5 is just under the midpoint of the two anchors, 8.45e-5 (finding
  8). §8's "above the midpoint" was wrong.

### A3.2 Anchors and copies (finding 2)

- **Anchor.** A table in which every counted unit falls in exactly one
  cell is fitted with its free cells, weighted by their train-row
  counts, summing to zero in each half: F4, F5, F9, and each piece's
  table of F6, F7 and F8. Such a table cannot carry a material level or
  a tempo. The pair tables (F2, F3, F11, F12) and F10 have no such
  level. F13 and F14 sum to zero by construction.
- **F9's level is a tempo** in the endgame half. Under the anchor it is
  not in F9: the level is `Tempo`'s and the slope is F1's.
- **F6's level** ("a piece is worth more without queens") belongs to
  F15, which Amendment 2 restored. F15 keeps its level: no existing slot
  holds it.
- **F10 loses four slots.** The endgame half of its (enemy king, rank)
  cells equals `PassedTheirKingEg` at distance 0. F10 is 44 slots.
- **Counts corrected by the tool.** On one file an own and an enemy pawn
  cannot share a rank, so F3 has 42 free cells (84 slots) and F12 279
  (558). F15 is 304 cells (608 slots). The fifteen: 2,919 slots.

### A3.3 The controls, in slots (finding 3)

Registry groups of `tools/texel/surface_rebuild_v1.tsv`, both halves of
each, free slots only. Fixed slots, the king-danger knobs,
`KingAttackWeight`, `SafeCheck`, the imbalance and C.6's constants are
not linear in the score and never move.

| Family | Control |
|---|---|
| F1 | `Tempo` |
| F2, F11 | `Connected`, `Isolated`, `Backward`, `Doubled`, `WeakUnopposed`, `WeakLever`, `PstPawn` |
| F3, F12 | `BlockedPawn`, `WeakLever`, `WeakUnopposed`, `Backward`, `Doubled`, `Connected`, `UnblockedStorm`, `BlockedStorm`, `PassedRank`, `PassedFile`, `PstPawn` |
| F4 | `ShelterStrength`, `KingPawnDistanceEg`, `PawnlessFlank`, `PassedOurKingEg`, `PassedOurKingNextEg`, `PstPawn`, `PstKing` |
| F5 | `UnblockedStorm`, `BlockedStorm`, `PassedTheirKingEg`, `PawnlessFlank`, `PstPawn`, `PstKing` |
| F6 | `MobN`, `MobB`, `MobR` |
| F7, F13 | `KingProtector`, `TrappedRook`, `PstKnight`, `PstBishop`, `PstRook`, `PstQueen`, `PstKing` |
| F8, F14 | `RookOnKingRing`, `BishopOnKingRing`, `FlankAttacks`, `PstKnight`, `PstBishop`, `PstRook`, `PstQueen`, `PstKing` |
| F9 | `Tempo`, `PstEgKing`, `KingPawnDistanceEg` |
| F10 | `PassedPath`, `PassedRank`, `PassedTheirKingEg`, `PassedOurKingEg` |
| F15 | `PstPawn`, `PstKnight`, `PstBishop`, `PstRook`, `PstKing` |

- **The control's prior** is one fixed strength, the weakest of the
  grid, in both arms. So a direction the control already holds gains
  nothing from being offered again.
- **Gate 4, a duplicate reads nothing:** `KingProtector`'s own columns
  offered as a family with `KingProtector` in the control: |net| under
  5e-6.

### A3.4 What was still free (finding 4)

- **The bound.** Every bound is the statistic less z times the
  bootstrap's standard deviation over starts (2,000 resamples), z the
  standard normal's at the stated one-sided level: 2.935 at 0.025 / 15.
  No percentile is read.
- **The prior.** The penalty is the strength times the sum of squared
  values, added to the mean squared error, in the tuner's slot units.
  Grid: 1e-10, 1e-9, 1e-8, 1e-7, 1e-6. A family's strength is chosen on
  the two validations, from a fit on all train rows with its control
  freed. The cross-fit runs at that strength.
- **Folds.** A start's fold is the SHA-256 of "720026:" and its id, the
  first eight bytes, modulo 5. The tool asserts that no start lies in
  two folds over both corpora.
- **"Seen".** A cell is seen in a row when either side's count is not
  zero.
- **Gate 3's phase.** Eight equal bands of the taper's phase; the
  permutation is within corpus and band.
- **Time, one number a family, ns a node:** F1 0.2; F2 1.3; F3 1.3; F4
  2.25; F5 2.25; F6 0; F7 1.9; F8 1.9; F9 0.3; F10 0.4; F11 1.3; F12
  1.3; F13 1.9; F14 1.9; F15 2.0. §5's "Budget" column is withdrawn; the
  cluster's 5 ns stands.
- **The order.** Passing families enter by net a nanosecond. A family
  at 0 ns enters first. One that does not fit the 5 ns is skipped and
  the list goes on.
- **The joint fit** takes one strength for all entering families, chosen
  from the grid on validation. Its statistic is the joint net of A3.1.
- **A family added after the network read** carries its line and its
  estimate in the amendment that names it.

### A3.5 The gates (findings 5, 6, 10 and 15)

- **Gate 1, restated.** `KingProtector` (after the first exit) and
  `Connected` (before it), each moved by 8 units, counted from the FEN
  by `relational.py` and multiplied by the dumped tail weights: the
  families' own path. On rows whose exit is the same at both vectors, by
  exit class, the unexplained share of the tuner's change, Σ error² /
  Σ change², is at most 0.05, and at most 1% of rows change exit. A
  wrong placement must fail it. `Tempo` (at `served`) is read apart:
  the change predicted from the truncated constant, with no weight on
  override, verdict and clamp rows, is within 1 cp on at least 99% of
  rows.
  - The 0.25 cp of §8 could not pass: the played score is truncated four
    times. The implementer saw the new statistic's values on the three
    control terms before proposing 0.05 (0.028, 0.0045 and 0.0014 right;
    1.0 and 6.0 wrong). Research set the limit knowing that. No family
    was read.
- **Gate 2** gains `Tempo`, removed and offered as a one-slot family,
  recovered at 90%: the check of `served` at size. All three controls
  come by the FEN path.
- **Gate 3's known-bad input** is `Connected`, unpermuted, on a base
  where it is 0. No gate reads a candidate family.
- **A gate that fails for a reason other than a coding fault is a
  Return.** BAS-O26 records the gates' run at the tools' final commit.
- **The limit of the offset model.** Neither the screen nor C.7.6's fit
  sees a term change which rows exit, a half cross zero, or the strong
  side change. §9's 0.95 correlation cannot catch that. The checks that
  can are `--verify` at the bake, the pre-game check on the baked
  scores, and the lazy audit.

### A3.6 Placements (finding 7), and the handoff (finding 15)

- **F6** stands beside `m.mobility`: it is added to the score after the
  first exit and never enters the sum king danger reads.
- **F9** is added to the endgame sum before the first exit, signed for
  the side to move.
- **F1**'s feature is the side to move times (ph − 64) / 64, in
  `Tempo`'s unit and with its weight. The dump carries the taper's
  phase.

### A3.7 The network read (finding 14, and Amendment 2's column)

- **Baseline.** r is taken over a scale on the head's score and a
  side-to-move intercept, each by the eight phase bands, fitted first.
  A family cannot then explain r by following phase or scale.
- **A joint regression** of all families is read beside the one a
  family; §12's "together explain 3%" is scored on it.
- **Ridge:** the grid of A3.4, chosen out of fold.
- **A live control, before any family:** with `KingProtector` set to 0
  on the head's side, its feature explains a share of r whose bound is
  above zero. If it does not, the read returns to research.
- **Failure mode and falsifier (finding 16):** the likeliest failure is
  a difference of scale between a search and a static score that the
  baseline does not remove. The read is falsified as an instrument by a
  failed live control.
- **No slice of r** beyond the registered tables is computed before the
  amendment that names families.
- **Amendment 2's label column is a net too:** the family's control is
  fitted to the label alone, then with the family; each is scored on the
  game result with its own fitted scale; Δ_teacher is the difference.

### A3.8 The fit, the test split and the gate (findings 11 to 13)

- **C.7.6's fit** takes `--l2` at the joint fit's one strength. The 0.95
  correlation is against the joint fit's values.
- **The pre-game check** runs once on each corpus's validation. A band
  or class losing with its whole interval below zero on either corpus
  goes to research.
- **The test-split read:** the pooled loss change against the head on
  C's and D's test splits, by start; the bound is the change less 1.645
  bootstrap standard deviations (2,000 resamples, seed 720027). C.7.6
  builds its tool with a test before the claim.
- **The gate is an exception.** A fixed match in place of the SPRT
  bracket departs from PLAN §2 rule 5 and `agents/measurement.md`. The
  maintainer granted it for BAS-E72 on 2026-12-07. Its bound is
  one-sided. Concurrency is PLAN's rule 7; at 14 the match takes about
  2.9 hours. C.7.6 prepares the run file.
- **§11** needs a two-arm reading of the bracket's log and a definition
  of "fails". Both are written as an amendment at C.7.4's close if a
  cluster is admitted, before the candidate is built. No read depends on
  them.
- **The budget in Elo:** 5 ns is 1.5 Elo at PLAN's price and 1.9 at
  BAS-M31's margin.

### A3.9 Predictions (finding 9) — made 2026-12-08, after the review, before any read

§12 and A2.4 stand as written and are scored as written, with these
notes: §12's per-family chances sum to 2.85 passes against a point of 2;
"research proposes a family" predicts research's own act and is not
scored.

On the net, which now decides:
- Families passing of the fifteen: 2, 80% band 0 to 4.
- A cluster is admitted: 0.2.
- **Falsifier of H1:** a joint net of 8.0e-5 or more. §12's 2e-4 is
  withdrawn.
- Gates 1 to 4 and the live control all pass: 0.75.

## Amendment 4 — independent delta review (2026-12-08)

Reviewer: the session that wrote Amendment 1. Reviewed at `3cff1a7`:
Amendments 2 and 3 of this packet and the second amendments of BAS-O25,
BAS-O26 and BAS-E72. Zero games. No corpus row was scored and no family
was fitted. The one tool run was `relational.py cells`, which enumerates
cells and reads no row.

### Verdict

**The reads may run after named changes.** All seven blocking findings
of Amendment 1 are resolved. Four new points hold a read. Each is one
ruling or one line; none changes the design.

- D1: F13 and F14 need the maintainer's ruling against the boundary
  before the screen reads them.
- D2: the rule for the nested pairs is not complete.
- D3: the label column must not be computed before the screen while
  families may still be added.
- D4: the tools do not yet carry Amendment 3.

### The seven blocking findings of Amendment 1

1. **Lines on the net (A3.1): resolved.** A family passes on its net and
   the net's bound. The cluster's control is the union of its families'
   controls, and its joint net has a line and a bound. The gross Δ
   decides nothing.
2. **Anchors and copies (A3.2): resolved.**
   - The count-weighted zero sum removes the level. A level is every
     free cell at one value c; the constraint then reads c times the
     sum of the counts, which is zero only at c = 0.
   - It holds for F4 with F5 and for F7 with F8 together. Each table is
     anchored alone, so neither carries the shared direction and the
     joint fit has no common null from it. The piece-square tables in
     the controls now carry the level in both arms.
   - F9's level goes to `Tempo` and F1. F6's goes to F15, where it is a
     new direction and may stay. F10 drops its four copies.
   - The tool's F3 count is right: on one file the cells (r, r) cannot
     occur, so 12 free cells there and 42 in all. Amendment 1 confirmed
     15 at that distance. That was my error.
3. **Controls in slots (A3.3): resolved.** Every slot group I named as
   missing is now listed, and each group exists in the surface file.
   Knobs and constants are stated fixed. The control's prior is one
   weak strength in both arms, and gate 4 can fail if a duplicate
   still gains. One note is N4.
4. **Free inputs (A3.4): resolved**, except D2 below. The bound's
   method, z (2.935 at 0.025 / 15 is right), the grid, the folds' hash,
   "seen", gate 3's bands, one time a family, the order of entry and
   the joint fit's strength are all fixed.
5. **Gate 1 (A3.5): resolved, and the exposure is harmless.**
   - What was seen is a statistic of three existing terms against the
     tuner's own output. It holds no information on any family's Δ.
   - The limit separates right from wrong placements by a wide margin
     on one side (1.0 and 6.0 against 0.05) and by less than two on the
     other (0.028). The gate can still fail, and a wrong placement must
     fail it.
   - Its price is on the record's side only: gate 1 is now a calibrated
     check, not a prospective test, and its pass carries no surprise.
     BAS-O26 says so. A3.9's 0.75 was made after the values were seen
     and is labelled so.
6. **Gate 3's known-bad input: resolved.** It is `Connected`.
7. **Placements (A3.6): resolved.** F6 stands beside the mobility sum.
   F9 is in the endgame sum before the first exit. F1 has `Tempo`'s
   unit, and the dump carries the phase.

### New findings that hold a read

**D1. F13 and F14 against the boundary. Blocking for these two
families only.**
- The boundary has two clauses (PLAN, C.7.2). One allows a table
  "indexed by a chess relation a person names", and names "the king's
  wing". The other says "no piece-square table is selected by the
  king's square or by a zone of king squares".
- F13 is a table of a piece's square, 32 cells a piece, whose sign is
  chosen by which of two sets of king squares holds the king: files f
  to h, or a to c. That is a piece-square table selected by a zone of
  king squares, in its smallest form. The packet's answer, "a wing is
  two values a person names; no table is selected by a king's square",
  meets the first half of the second clause and not the second half.
- PLAN's item 5 reads "a piece's placement relative to its own king's
  wing". It does not say a square table, and it names the own king
  only. F14, the enemy king's wing, is in no item of PLAN's list.
- A2's header records that the maintainer wants the narrowed forms
  "read as PLAN lists them". That is not a ruling on this form.
- The ruling has to come before the gain is known: "a family that needs
  more than this is refused, whatever it would gain".
- Smallest change: one line recording the maintainer's ruling on a
  square table turned by a king's wing, for the own king and for the
  enemy king. Without it F13 and F14 are left out and m is 13.

**D2. The nested pairs' rule is incomplete. Blocking.**
- A2.2 and BAS-O26's first amendment define F11's net over F2 as
  "Δ(F11) less Δ(F2)". A3.1 moved every line to the net, and does not
  restate this one. F2 and F11 share one control (A3.3), so the two
  readings differ: L(F2) − L(F11) with no control, or L(control + F2) −
  L(control + F11).
- One case has no outcome: F11 passes its line, F2 does not, and the
  difference's bound is not above zero. "Otherwise F2 stands" then
  names a family that failed.
- Smallest change: say the difference is taken with the control freed
  in both, and say what enters in that case. The same for F12 and F3.

**D3. When the label column is computed. Blocking.**
- A2.3 says the three-way reading is "made after BAS-O26". It does not
  say when Δ_teacher is computed.
- Δ_teacher is scored on game results, on a million train rows that
  the screen also reads, for the screen's own families. Computed before
  the screen, it is an early look at a statistic close to the screen's.
- The screen's rule is frozen, so the look cannot move a line. One
  window is still open: the amendment that may add up to four
  families, each with a line and an estimate of research's choosing
  (A3.4).
- Smallest change: the column is computed after BAS-O26's run is
  recorded; or the amendment that names families is written before the
  column is computed. The labelling run itself may come first.

**D4. The tools do not carry Amendment 3 yet. A condition, not a
design finding.**
- `tools/texel/relational.py` at `394a035` still prints F10 at 48
  slots, the paired time estimates (2.6, 4.5, 3.8, 0.5) and a total of
  2,923 slots, against 44, one number a family and 2,919.
- The uncommitted `relational_screen.py` holds a grid of twelve
  strengths from 1e-12 to 3e-7, against A3.4's five from 1e-10 to
  1e-6.
- BAS-O26 records the gates "at the tools' final commit". No gate or
  read counts before the tools match Amendment 3.

### Findings that do not hold a read

**N1. What the label column can and cannot see.**
- §3's H3 is a gain "invisible to result labels … because both sides
  misjudge the same thing". Δ_teacher is scored on results. A gain that
  results cannot see is invisible to it too, whatever the table was
  fitted to.
- What the column does separate is narrower and still useful: a form
  whose cells results cannot estimate on these rows, from a form with
  nothing in it for results. A2.1 says this; A2.4's "falsifier of H3"
  claims more. Re-word it as the falsifier of the noise-limited
  reading.
- My inference, not a measurement: the result fit already takes nearly
  all a family's span can give on results, less what its own variance
  costs. So Δ_teacher can pass the screen's net by about that variance
  only, which is small for the small tables. "Label-limited" is then
  likely only for the large sparse ones (F11, F12, F15). A2.4's 0.5 and
  0.45 look high to me; they are research's to be scored on.

**N2. "Empty for results" says more than the column can support.**
- The column has 300,000 starts where the screen has 897,000, and the
  same z. A family at its line can fail the column's bound for want of
  rows.
- The joint reading of the fifteen has no stated level for its bound.
- The column has a null and no live control. Run A3.7's control through
  it: `KingProtector` removed, fitted to the label, scored on results,
  must read above zero.
- A2.3 fits one scale and one intercept beside the table; A3.7 fits
  them by eight phase bands for r. Say which the column uses. S1 and S2
  are labelled at different node counts and share that scale.
- Smallest change: record the class as "not shown label-limited at this
  sample" with Δ_teacher and its interval, and fix the joint bound's
  level.

**N3. A teacher-fitted table is kept out by prose alone.**
- By the registered rules it reaches no engine, fit or corpus. The
  labels keep their two mechanical refusals.
- The tables have none. A2.5 gives the screen one code path with the
  target as a parameter, so a teacher table and a result table have one
  format. C.7.6 reads "the joint fit's values" for its 0.95 check.
- Smallest change, before C.7.6: the table's file states its target,
  and every reader on the result side refuses a teacher target.

**N4. F15.**
- Its king table has a level that scores nothing, since the two kings
  cancel. The screen's prior pins it. C.7.6's fit needs the anchor the
  existing king table has.
- The king's square without queens overlaps `KingPawnDistanceEg` and
  `ShelterStrength`, which F9's and F4's controls hold and F15's does
  not.
- It can pass on its level alone: five piece values by regime. That is
  PLAN's item 6 as listed, so it is allowed; the report should print
  the level beside the table.

**N5. Small points.**
- Gate 3's permutation has no stated seed.
- Gate 2's three controls have no stated control of their own.
- A2.2's table still shows F12 at 291 cells and the paired estimates.
  A3 binds, and says so.

**N6. Records.**
- `check_roadmap.py` exits 0, but PLAN was not touched by `71e4d94` or
  `3cff1a7`. Its C.7.2 to C.7.4 text and the index lines of BAS-O26 and
  BAS-E72 still say ten families and three gate options.
- Bring them to the packet when C.7.2 closes.

### Checked and found sound

- **Counts.** F11: 4 × 15 on one file, 3 × 36 + 21 on adjacent files,
  3 × 36 two apart: 297. F12: 4 × 12, 3 × 36 + 15, 3 × 36: 279. F13 and
  F14: 32 a piece. F15: 48 + 4 × 64 = 304. The fifteen: 647 + 594 + 558
  + 256 + 256 + 608 = 2,919. The tool's enumeration agrees except for
  F10 (D4).
- **Nesting.** F2 is F11 summed over files and F3 is F12 summed over
  files, so each pair is nested as claimed.
- **The boundary for F11, F12 and F15.** Two pawns by file and rank is a
  relation a person names. Queens on or off is named in the boundary,
  and item 6 is PLAN's own.
- **Controls of the new families.** F11 and F12 take F2's and F3's with
  the pawn table. F13 and F14 take F7's and F8's with the four pieces'
  tables. Complete against the source, with N4 for F15.
- **The label column as an instrument.** It admits and drops nothing,
  supplies no value, seed, prior or start, and a label-limited verdict
  goes to the maintainer as a question about `docs/DESIGN.md` §2.
- **The network read's baseline (A3.7).** A scale and an intercept by
  phase band answer Amendment 1's point on calibration. The live
  control gives the read a way to fail.
- **The gate.** Option 1 is recorded with its exception to PLAN rule 5
  and `agents/measurement.md`. At 14 at once, 16,000 games take about
  2.9 hours.
- **Predictions.** A2.4 and A3.9 are each dated after §12's freeze and
  before any read. H1's falsifier now matches H1.

### Not checked

- The code of `relational.py`, `relational_screen.py` and the tuner's
  two dumps, beyond the tool's printed table and the screen's
  constants. This is not a code review.
- `tools/texel/test_relational.py` and the CI change.
- Any statistic on rows. Gate 1's reported values (0.028, 0.0045,
  0.0014; 1.0 and 6.0) are taken from the packet and were not rerun.
- The time estimates of F11 to F15 beyond their arithmetic.
- Whether the labelling run fits 120 minutes on the host.

## Amendment 5 — research, 2026-12-08, before any read: the delta review's changes made

Amendment 4 said the reads may run after four named changes. They are
made here, each as the review's smallest change. C.7.2 closes with this
amendment.

- **D1, F13 and F14 against the boundary.** They are **left out of the
  screen** until the maintainer rules on a square table turned by a
  king's wing, for the own king and for the enemy king. The question
  goes to the maintainer today. If the ruling allows either before the
  screen runs, one line here records it and the family is read with the
  rest. If it comes later, the family is read once, apart, by the same
  rule. z stays at m = 15 in every case, so no bound depends on the
  ruling.
- **D2, the nested pairs.** The difference is taken with the control
  freed in both: the loss with the control and F2 freed, less the loss
  with the control and F11 freed, with its bound at one-sided
  0.025 / m. Of the pair, at most one enters:
  - F11, when F11 passes and either F2 fails or the difference's bound
    is above zero;
  - otherwise F2, when F2 passes;
  - otherwise neither.
  The same for F12 and F3.
- **D3, the order of the reads.**
  1. The labelling run.
  2. BAS-O25's registered reading of r, behind its live control. The
     families' order is recorded.
  3. The amendment that names further families, if any.
  4. BAS-O26's screen, and its result recorded.
  5. Only then the label column, and the three-way reading.
- **D4, the tools.** No gate and no read counts before the tools carry
  Amendments 3 and 5. BAS-O26 records the gates at the tools' final
  commit.

Not blocking, taken as written:

- **N1.** The label column cannot see a gain that results cannot see.
  It separates a form whose cells results cannot estimate on these rows
  from a form with nothing in it for results. A2.4's "falsifier of H3"
  is the falsifier of that noise-limited reading only.
- **N2.** The class "empty for results" is recorded as **not shown
  label-limited at this sample**, with Δ_teacher and its interval. The
  joint reading's bound is at one-sided 0.025. The column uses A3.7's
  baseline, by phase band and by sample (S1 and S2 are labelled at
  different node counts). The column has a live control of its own:
  `KingProtector` removed, fitted to the label and scored on results,
  must read above zero.
- **N3.** A table's file states its target. Every reader on the result
  side, C.7.6's fit and its 0.95 check included, refuses a table whose
  target is not the game result.
- **N4.** F15's king table is fitted with its cells summing to zero by
  train-row count: its level scores nothing. F15's control gains
  `KingPawnDistanceEg` and `ShelterStrength`. The report prints F15's
  level a piece beside its table.
- **N5.** Gate 3's permutation takes seed 720026. Gate 2's three terms
  are read as recoveries and have no control of their own.
- **N6.** PLAN and the index lines are brought to this packet in the
  commit that closes C.7.2.

Prediction touched: with F13 and F14 out, families passing on the net: 2
of 13, 80% band 0 to 4. A cluster is admitted: 0.2, unchanged.

## Return 1 — implementation, 2026-12-08: gate 2's value clause cannot hold for `Connected`

Reported by the implementer from development runs, before the tools
carried Amendment 5. No family was read. Evidence:
`tools/results/c73/gate2_why.txt`.

- **The premise.** §8's gate 2: a removed term, offered as a family, is
  recovered at its share of the loss, "and each value within 2 units or
  15% of the head's".
- **What was found.** Recovery, out of fold: `KingProtector` 99.9%
  (needs 90%), `Tempo` 99.8% (needs 90%), `Connected` 97.8% (needs
  85%). The value clause holds for `KingProtector` (4 of 4) and `Tempo`
  (1 of 1). For `Connected` 46 of 70 values are within it.
- **Why.** A value's sampling error on the pool is 2.7 units at the
  median and 65 at most. Well-supported cells miss too: one seen in
  1.1M rows reads 19.5 against the head's 16, with a sampling error of
  0.9. The head's values were fitted with the whole surface free, on
  corpus C. Here every other value is held, on C and D. The best value
  of one group alone is not the head's value.
- **A second finding.** `Connected`'s best strength is the grid's
  weakest, and weaker is better still: the validation gain is 6.88e-4
  at 1e-9, 7.68e-4 at 1e-10 and 7.75e-4 at 1e-11. A rare large value is
  held back: 233 at the head reads 85 at 1e-10 and 194 at 1e-11. The
  solver closes at 1e-11 in about 11 passes and not at 1e-12 within 40.
- **Gate 1, for the record:** unexplained share 0.0273, 0.0044 and
  0.0015 by exit (limit 0.05); 0.27% of rows change exit; `Tempo`
  within 1 cp on 99.61% of rows. Both known-bad placements fail.

## Amendment 6 — research, 2026-12-08, before any read: Return 1 answered

- **The value clause tested the head, not the model.** It assumed that
  a term refitted alone, on two corpora, returns the head's values. It
  does not, and need not. The clause is withdrawn for `Connected`,
  whose gate is its recovery, 85%, with its values printed. It stands
  for `KingProtector` and `Tempo`, which meet it.
  - This rule was changed after its result was seen, on a control term.
    Gate 2 is a calibrated check from here, as gate 1 is.
- **The grid gains a weaker strength:** 1e-11, 1e-10, 1e-9, 1e-8, 1e-7,
  1e-6. Controls carry 1e-11 in both arms. A3.4's grid of five is
  replaced. This is §8's first plan, a grid fixed on the controls
  before a candidate is read. The label column takes the same grid.
- **The report flags** any family whose chosen strength is at an edge
  of the grid.
- **Two readings confirmed.** The control frees the surface's free
  linear slots without the surface's own mean anchors, so a control can
  carry a little more and the net is read the more strictly. Gate 3's
  null is read alone and over F2's control, and both must read nothing.

## Return 2 — implementation, 2026-12-08: gate 3's null is not a null

Reported by the implementer from development runs. No family was read
and no gate was adjusted. Evidence: `tools/results/c73/null_spread.txt`,
`null_cause.txt`, `null_white.txt`.

- **What failed.** Gate 3 as registered (F2's rows permuted, seed
  720026): alone +1.2e-7; net over F2's control +1.06e-6, interval
  [+3.6e-7, +1.76e-6]. Under 5e-6, but not across zero. Two further
  shuffles also read positive, at 5.7 and 6.0 standard deviations.
- **Why.** The pool holds a constant for White that the head cannot
  express. One constant for White (a middlegame and an endgame value
  before the first exit, every existing value held) gains +1.37e-5 out
  of fold, 7.3 standard deviations; its values are +11.4 and +4.1
  units. On train, White's results are 0.0035 above the head's expected
  score. F2's cells do not average zero (a mean White-less-Black count
  of up to 0.129 a row), so a shuffled table still carries part of that
  constant. With each shuffled row's colours turned at random the gain
  goes: −1.3e-6, +2.8e-8 and −5e-9 on the three seeds.
- **What it means.** 1.37e-5 is 69% of the 2.0e-5 line. The engine's
  evaluation is colour-symmetric and cannot hold the constant, but a
  family whose cells do not average zero can stand in for part of it,
  and no control removes it.
- **A second point.** The bootstrap resamples starts with the fitted
  tables held. It does not hold the cost of fitting noise, so a true
  null at a weak prior reads a little below zero with a narrow interval
  (−1.26e-6 at −4.7 standard deviations on one turned shuffle). "An
  interval across zero" can fail a sound tool from below.
- **Gate 2's known-bad input.** A misplaced `KingProtector` or
  `Connected` was still recovered at 99%: few rows take the first exit.
  Placement is gate 1's test.
- **Gates in development runs:** gate 2 under Amendment 6 reads 99.9%,
  99.2% and 99.8%; gate 4 reads a net of +1.2e-14, and its known-bad
  input +2.27e-4.

## Amendment 7 — research, 2026-12-08, before any read: Return 2 answered

- **A free constant for White in both arms of every read.** Two columns,
  the middlegame and the endgame tail weights before the first exit,
  with no prior. They are fitted with the control alone and with the
  control and the family, in every fold and in the fit that chooses a
  strength. Every gain is then read over the constant. The constant is a
  nuisance of the corpus: never a slot, a value or part of a candidate.
  - Tried on the null in development, three seeds: nets of −1.1e-8,
    +1.2e-8 and −1.4e-8, every interval across zero.
  - The label column carries the same constant beside its baseline, in
    both arms. BAS-O25's r carries a White intercept in each phase band
    beside the side-to-move one.
- **Gate 3, restated:** |statistic| under 5e-6, and its lower limit not
  above zero, alone and over F2's control. The label column's null the
  same.
- **What a family's bound means.** It is conditional on the fitted
  table: the claim is that this table predicts held-out starts better,
  which is the claim admission needs. It does not hold the fit's own
  noise, which the nulls put at about 1e-6, small against the lines.
- **Gate 2's known-bad input** is the term's own counts shuffled, which
  must fail for each of the three terms.
- **BAS-O25's regression** multiplies each tail-weighted feature by the
  slope of the expected score at the baseline, so its values are in slot
  units and the grid means what it means in the screen.
- **For C.7.6, if a cluster is admitted:** its fit must carry the same
  constant as a nuisance column, or an admitted table will take it up
  again. The build's handoff says how.
- **A finding for C.7.7:** the pool's games favour White by more than
  the head's evaluation says, +11.4 and +4.1 units. The next corpus's
  book is C.7.7's question; this goes with it.
- These rules were changed after the nulls' results were seen. No
  family's gain exists yet.

## Step 3 — research, 2026-12-08, after the reading of r and before the screen: no further family

The reading of r is recorded in BAS-O25 (`c6227f1`), behind a live
control that passes (`KingProtector` at 0 explains 0.458% of r, interval
[0.379%, 0.537%]). No family's gain on results exists yet.

- **The order, recorded before BAS-O26 is read.** By share of r out of
  fold: F11 0.440%, F12 0.328%, F4 0.280%, F2 0.278%, F3 0.175%, F8
  0.094%, F10 0.050%, F15 0.040%, F5 0.026%, F7 0.018%, F6 0.010%, F9
  0.005%, F1 0.000%. The thirteen together 1.282% [1.140%, 1.424%]. F13
  and F14 are held and not read.
- **No amendment names a family.** The registered tables point at none
  in whole chess units.
  - r is largest in the middlegame bands, 0.063 at phase 15-19 and 0.054
    at 20-24, against about 0.026 below phase 10. The candidates there
    are relations to the king's zone, which the leaf's boundary forbids,
    and threats, which the head carries.
  - Among endings the pawn-only class is highest, 0.037. A search of
    200,000 nodes decides a pawn race by calculation; no table of this
    packet would.
  - The thirteen together explain about three times what one existing
    term does. r at this depth is mostly what a search sees and a static
    score cannot, so a family named from its size by phase would be a
    guess.
- **The predictions of BAS-O25, scored.**
  - *The ten together 3%, band 1% to 8%:* missed low. The tool reads the
    thirteen together, 1.28%, and the ten are nested in them. The ten
    alone are not read: the rule allows one read on this sample. Whether
    they clear 1% is left undecided and counted against the prediction.
  - *F2 or F4 explains most:* holds among the ten. F4 leads F2 by 0.002
    points, inside both intervals. F11, which is F2 by file, is above
    both.
  - *Rank agreement with the screen:* waits for BAS-O26.
  - *Research proposes a family beyond the ten:* did not happen after
    the read. F11 to F15 were named before any label, in Amendment 2.
- **Three details of the instruments, confirmed to implementation
  before the labelling run and recorded here.**
  - The 120-minute rule of BAS-O25's Amendment 1 is read on the dry run
    of 16,000 positions. The registered 200 are mostly engine start-up.
  - On the label side the White constant is an intercept by phase band
    and by sample. On the result side the two tail-weight columns are
    fitted with the table's scale, in both arms.
  - The regression on r takes the least count of the label column: 300
    rows and 150 starts.
- **A finding outside this leaf, for the maintainer.** The pawn-only
  class reads the highest r among the ending classes. Whether the head
  misjudges pawn races statically (the rule of the square is the
  classical term) is a question for Phase C's defect list, not for
  C.7. Nothing is built from it here.

## Amendment 8 — research, 2026-12-08, after the screen: the cluster, the build's handoff, the fit and §11's reading

BAS-O26 ran once (`45b38d2`) and admits a cluster. Everything here was
written after that result was seen. It changes no rule of the screen and
reruns nothing. Two points change registered text of §9 and are marked
as such.

### A8.1 What the screen decided

- **Admitted, in the registered order:** F6 `MOBILITY_QUEENLESS`, F11
  `PAWN_PAIR_OWN_FILES`, F12 `PAWN_PAIR_ENEMY_FILES`, F10
  `PASSER_BLOCKER`, F15 `PSQT_QUEENLESS`. Joint net +4.28e-4, bound
  +4.14e-4, line 8.0e-5; +4.45e-4 on validation.
- F11 and F12 take F2's and F3's places by the nested rule.
- **Pass and do not fit the 5 ns:** F4 (+1.20e-4) and F5 (+6.4e-5). They
  go to H.1's list with these nets and are not built here.
- **Fail:** F1, F7, F8, F9. The label column says what kind of failure.
- **H1 is falsified** by its stated falsifier, a joint net of 8.0e-5 or
  more. The prediction of 2 passing families (band 0 to 4) missed high:
  nine pass.
- **What the size does not say.** The screen reads static loss on game
  results. The first cycle's 1.19e-4 was a refit of existing terms and
  came with +14.3 Elo; nothing shows that new forms convert at the same
  rate. BAS-E72's registered prediction stands as written.

### A8.2 The build (C.7.5): contract

The candidate adds the five families to the engine with every new value
at 0. The reference for every cell is the cell function of
`tools/texel/relational.py` at `aaa78e4`; a difference between it and
this text goes to research, and the tool's function is not changed to
fit the engine.

| Family | Computed | Key and placement | Slots, free of all |
|---|---|---|---:|
| F11, F12 | in `pawn_structure`, into `PawnEntry.score` | pawns only; before the first exit | 542 of 594; 482 of 558 |
| F10 | the passers' loop | after the first exit | 44, and 4 fixed at 0 |
| F6 | beside `m.mobility`, table chosen once an evaluation when neither side has a queen | after the first exit; never in the sum king danger reads | 76 of 76 |
| F15 | a sum over pawns, knights, bishops, rooks and the king, only when neither side has a queen | after the first exit; no incremental sum | 606 of 608 |

- **Every cell has a slot.** A cell under the screen's least count is a
  fixed slot at 0, in the surface registry as fixed. F10's four endgame
  cells that equal `PassedTheirKingEg` at distance 0 are fixed at 0.
- **Shared slots are one slot:** a left-right mirrored pair in F11 and
  F12; F12's side-swapped cell with the opposite sign.
- **Invariants** (§5, `docs/DESIGN.md` §3): the score is White's until
  the one conversion; a colour-mirrored position scores the negative;
  the pawn entry is valid for exactly its pawn key; an override or a
  verdict of the endgame layer serves its own value and no new term
  reaches it; nothing new enters what `kd_shelter` or king danger reads.

**What must pass before the build's review.**

1. **Neutral at zero.** With every new slot at 0: `bench 13` is
   3,781,256 and release CTest is green.
2. **The same counts.** The tuner's coefficient columns for the new
   slots equal the screen's prepared columns, tail weights included, on
   every row of both corpora's validation splits: no mismatch. A
   known-bad input (one cell function off by a file) must fail.
3. **Mirrors, with random nonzero values in every new slot:** the
   colour mirror scores the negative over the existing symmetry suite;
   the left-right mirror leaves F11's and F12's sum unchanged.
4. **By hand:** the positions `test_relational.py` counts by hand for
   F6, F10, F11, F12 and F15, counted by the engine.
5. **The pawn entry:** a hit and a recomputation agree, random values.
6. **A queen appears:** positions one move before a promotion to a
   queen and after it. F6 and F15 are off after, on before, in both
   colours.
7. **The slots' rails** are the registry's convention for a table of
   their kind; the static score stays under the mate band at the rails.
8. **Counts in a Diag build:** pawn-table misses a node, queenless
   evaluations a node, passers a node. From them the build's own
   estimate in ns a node, beside §5's 5.0.

The build's review is a separate session's. Research arranges it when
implementation reports items 1 to 8.

### A8.3 The fit (C.7.6)

- **Free slots — a change to §9, made after the result.** §9 freed the
  admitted families' slots and fixed everything else. The screen's
  joint net, which admitted the cluster, frees the cluster's control
  beside it, and A3.8 checks the fit against that joint fit's values.
  The two cannot both hold. C.7.6 frees what the joint fit freed: the
  cluster's free slots and the free slots of the union of its
  families' controls (A3.3). Everything else is fixed.
  - Why this way: admission was of the tables with their overlapping
    terms refitted. With the control fixed the screen reads +3.04e-4,
    and the old terms keep values fitted to carry what the tables now
    carry.
  - What it risks: the candidate moves several hundred existing slots.
    The control freed alone reads about +1e-6, and BAS-E71's refit
    bought nothing, so a kept gate is not credited to a refit.
- **Prior:** `--l2` 1e-11, the joint fit's strength, toward the seed:
  the head's value for a control slot, 0 for a new one. The choice sat
  at the grid's weak edge and is flagged; the grid is not extended.
- **The constant for White** is carried as two nuisance columns, the
  middlegame and endgame tail weights before the first exit, fitted and
  never written to the vector or the engine. The tuner gains this with
  a test: on a pool with a planted White bonus the constant recovers it
  and a slot does not take it up.
- **The check against the screen — the comparison's form is new.** The
  screen fitted F6's tables and F15's king table with their levels
  anchored (A3.2, N4); the tuner fits them free, and a king table's
  level scores nothing. For the comparison only, both vectors are put
  in the anchored form: each anchored table's train-row-weighted mean
  over its free cells is removed in each half, and F6's removed mean a
  piece is added to that piece's free cells of F15. The correlation of
  the cluster's slots is the registered check: under 0.95 goes to
  research. The correlation of the control slots' changes is reported
  beside it. The baked values are the tuner's as fitted.
- **Before the bake**, sent to research: slots at a rail; the twenty
  largest movers among control slots; control slots that change sign;
  the tuner's own validation gain beside the screen's +4.45e-4.
- **Then, in this order, each a hold as BAS-E72 registers it:**
  1. the pre-game check, once on each corpus's validation;
  2. the test splits claimed once for the baked vector; the bound is
     the pooled change less 1.645 bootstrap standard deviations (seed
     720027), by a tool built with its test before the claim;
  3. release CTest, `test_endgames --conversion` 24 of 24, the lazy-exit
     audit beside the head's;
  4. the cost in pooled nodes a second: over 1.0% goes to research;
  5. the endgame bracket, both arms, read as A8.4 says;
  6. the dry run, then 8,000 pairs.

### A8.4 §11's reading, made exact

The cohort is the bracket's 480 won positions at 21,000, 64,000 and
190,000 nodes, both arms from their own runs. The head is BAS-E71's
base; its runs are reused if the 21,000-node replay at the head is
identical family by family, as BAS-E71's provenance rule had it.

- **Fails, at a budget:** the arm's record for the position is not a
  conversion (a clean-win discard or a rule-50 failure).
- **Fails the position:** fails at two budgets or more.
- **A hold**, any one of:
  - an `engine_anomaly` or a `malformed_record` in the candidate at any
    budget;
  - among the positions exactly one arm fails, the candidate's count
    against the base's by a one-sided sign test under 0.05;
  - a rule-50 failure of the candidate at any budget, where the base
    converts that position at all three, and the candidate's game
    holds no discard of the win before the fifty-move draw.
- A rule-50 failure that does not hold is recorded with its moves and
  goes to the standing audit's family read.
- The reader is a tool with tests on made-up reports of both signs: a
  candidate worse by the sign test must hold, a base worse must not.

This is this gate's reading. C.2.8.4's open tolerance is not settled by
it.

### A8.5 What stays open

- F13 and F14 wait for the maintainer's ruling and are in no candidate.
- The pool's White bias goes to C.7.7 with the next corpus's book.
- The pawn-only reading of r (Step 3) goes to Phase C's defect list.

### A8.6 The label column, and two points of the build confirmed — 2026-12-08

- **The label column** (BAS-O25, 1,000,000 rows of 300,000 starts) ran
  after the screen was recorded. Its live control reads +2.36e-4
  [2.11e-4, 2.62e-4] and its null −1.8e-8 across zero.
  - The nine families that pass the screen read as visible in results.
  - F1, F7, F8 and F9 are **not shown label-limited at this sample**:
    nothing says the result labels hid them.
  - The thirteen together read 6.5e-5, bound 5.5e-5, under the line of
    8.0e-5. A2.4's 0.6 for 8.0e-5 or more and 0.5 for two label-limited
    families both missed. H3's falsifier, under 4.0e-5, did not fire.
  - So the labels were not the limit for any family read here, and the
    label question of `docs/DESIGN.md` §2 gets no support from this
    read.
- **The build option.** The five tables sit behind `EVAL_RELATIONAL`,
  off by default. A8.2's item 1 holds on both arms: off is the head, on
  with every slot at 0 gives the head's bench. The gate's candidate is
  the option on with the fitted values; the default flips at a kept
  gate.
- **Rails.** The registry gives a linear table no bound. The mate band
  is proved with every new slot at plus and minus 1,000 units. Before
  the bake research sees the twenty largest new-slot values; any over
  300 units is named.
- **Fixed cells.** F15's one cell under the least count is the knight
  on h8. F11 has 26 and F12 38; F6 and F10 none. The engine's fixed
  slots are exactly `tools/texel/relational_fixed_cells.tsv`, and a
  test says so.

## Amendment 9 — independent review of Amendment 8 (2026-12-08)

Reviewer: the session that wrote Amendments 1 and 4. Reviewed at
`86e77d7`, with A8.6 as it stands at `d43dcce`. Scope: A8.3's two
changes, the screen's result, A8.2's contract and A8.4's reading, and
nothing wider. Zero games. No corpus row was read and nothing was
refitted. I read the screen's stored outputs (`report.txt`,
`report.json`, `values.npz`) and BAS-E71's stored bracket reports, and
summarised the stored tables. The engine and tool files in the working
tree are another session's and were not reviewed.

### Verdict

**The fit may run after named changes. The first is the maintainer's
decision, not research's.**

- B1: A8.3 changes the gate's candidate after the result. The conflict
  it cites was already resolved before the read, the other way. My
  position: keep §9's candidate.
- B2: if the freed control stays, the tuner cannot fit "what the joint
  fit freed", and king danger reads what is freed.
- B3: the fit is not yet one fit: its schedule and what research may do
  with the lists before the bake are open.
- B4: the two checks that see the engine's true function have no line.
- B5: A8.2 states that nothing new reaches king danger, and no item
  tests it. Nothing later would catch a leak.
- B6: A8.4's "fails" has two readings for records that exist, and its
  third hold cannot fire on most games.

The screen's result shows no sign of an instrument artefact (S3).

### Blocking

**B1. The free slots of C.7.6's fit. Blocking before the fit.**
- The texts do conflict. A3.1, §9, PLAN (C.7.2, "Forms and corpus do
  not change together ... every existing value is held (settled
  2026-12-07)") and BAS-E72 ("every existing value held") give a
  candidate with the control held. A3.8 compares it with "the joint
  fit's values", and A3.4's joint fit frees the control.
- But "the two cannot both hold" was settled before the read, in the
  tool. `relational_screen.py` 1101-1103 at `aaa78e4`: "The values a
  later fit is compared with: the families alone, every existing value
  held, at the joint fit's one strength." That fit is stored as
  `cluster` in `values.npz`. So the registered candidate has its
  comparison, and needs no change made after the result.
- The two candidates are different tables, not a nuance. Over the
  cluster's slots the stored fits correlate 0.873 (F15 0.80, F11 0.89,
  F6 0.91, F12 0.95, F10 0.95). In the joint fit the 979 control slots
  move by 30 units rms; 672 move more than 8, 214 more than 32, the
  largest 266 (`PassedPathMg`). The pawn tables' means rise by 25 and
  29 units, so a pawn's worth changes in every position.
- The choice was made knowing both numbers, +4.28e-4 and +3.04e-4, and
  takes the larger. That is the result steering the candidate. The
  game gate and the test split are untouched, so no error rate is
  inflated. What changes is the experiment: BAS-E72 would test the
  forms and a refit of 979 old values on C and D at once. PLAN names
  that and forbids it.
- A8.3's reason is sound as far as it goes. The net is above the gross
  in all thirteen families, so A3.1's premise (a table absorbs part of
  a refit) had the wrong sign: the old values carry what the tables
  now carry. That is a real finding. It does not need this gate.
  C.7.7 runs a cycle from the new head if the cluster is kept, on a
  corpus played with the tables, with its own gate.
- Either candidate clears the cluster's line (3.04e-4 against 8.0e-5).
- **My position: keep §9's candidate.** It is the registered one, it
  keeps the gate's answer about the forms alone, and it avoids B2.
- **Smallest change:** one line reading A3.8's "joint fit's values" as
  the tool does, and A8.3's first bullet withdrawn. If the maintainer
  chooses the freed control instead, record the decision in BAS-E72 as
  a substantive amendment (candidate, question, prediction dated after
  the result) and make B2's changes. PLAN's C.7.6 entry already
  carries A8.3 while its C.7.2 entry and BAS-E72 carry the old text;
  bring them to whichever is chosen.

**B2. "C.7.6 frees what the joint fit freed" cannot be done as written.
Blocking only if the freed control stays.**
- **Anchors.** The tuner holds the mean of 21 sets inside the union
  (`MobN`, `MobB`, `MobR`, `Connected`, both halves; `PstMgKing`,
  `PstEgKing`; `ShelterStrength`; `UnblockedStorm`;
  `PassedOurKingEg`; `PassedTheirKingEg`). The screen's control has no
  anchors (Amendment 6). Its joint fit moved the mobility tables' means
  by +26 to +35 units in the middlegame and −22 to −24 in the endgame,
  and `Connected`'s by +5. Say whether C.7.6 keeps the anchors. If it
  does, it is not the joint fit, and the control's correlation will be
  low by construction.
- **King danger.** `eval_rb_king.h` 78 and 81: king danger reads the
  mobility sum and the shelter. A3.6 kept F6 out of that sum so the
  offset model would hold. The freed control moves the old mobility
  tables by 28 to 60 units rms and `ShelterStrength` by 32 (largest
  126). The tuner holds king danger at its seed value (`RB_REST`), so
  neither the screen's net nor the tuner's loss sees this. Only the
  baked scores do (B4).
- **The option.** A8.6: off is the head, on is the fitted values. With
  old values refitted, "on" must select the whole vector, or "not kept"
  must revert the bake. Say which.

**B3. One fit. Blocking before the fit.**
- The tuner is Adam with a schedule (`--lr`, `--epochs`, `--patience`,
  and `fit.py`'s stages), and it restores the best holdout epoch. At a
  prior of 1e-11 the stopping point shapes the values. `fit.py`'s
  defaults bound a move at 400 units and the tuner exits 3 at 360; the
  stored tables hold values to 380. A8.3 fixes `--l2` only.
- "Before the bake, sent to research" lists four things and no rule.
  With the validation gain in hand, a second fit at another schedule,
  prior or free set is a path for the result to steer the candidate.
- A correlation under 0.95 "goes to research" with the same opening.
- **Smallest change:** write the schedule and the stages before the
  fit. State that
  the fit runs once; on the lists and on the 0.95 check research may
  hold the bake, and a second fit is a Return with an amendment
  written first.

**B4. Two checks see the true function and have no line. Blocking
before the fit, since a line set after is set on the result.**
- Admission stands on a linear model. Gate 1 checked it at 8 units.
  Gate 2 checked one term at full size, and well (`Connected`, 99.3%
  of the tuner's exact cost). The cluster's tables reach 380 units
  (F6) and 373 (F10), all at once, and F15 moves a rook's worth by +62
  and −19.
- The pre-game check scores the baked vector exactly. Its rule is by
  band and class only. A8.3's "tuner's own validation gain" is the
  linear model again and agrees by construction.
- The lazy-exit audit is listed "beside the head's" with no number.
  It is the only check of which rows exit (A3.5).
- **Smallest change:** a line for the pre-game check's "all" row on
  each validation (the cluster's 8.0e-5 is the one already registered),
  with the ratio to the screen's figure printed; and a limit for the
  audit's sign flips and margin crossings against the head's.

**B5. King danger's invariant has no test. Blocking before the build's
review.**
- A8.2: "nothing new enters what `kd_shelter` or king danger reads."
  Items 1 to 8 cannot fail on a leak. At zero the bench is neutral.
  Item 2 compares traced counts, which a leak leaves alone. `--verify`
  takes king danger from the engine's own record, so it passes too,
  at the bake as well.
- **Smallest change:** with random nonzero values in every new slot,
  the recorded king-danger term equals its value with the slots at 0,
  on the symmetry suite or the validation rows.

**B6. A8.4's "fails". Blocking before the candidate's bracket is read.**
- It is decidable from each arm's `truth-<budget>.json`, which holds
  every position's `outcome`, `first_discard_ply` and moves. It is not
  decidable from `bracket.json` (family totals) or from `veto`, which
  lists the candidate's new failures only.
- "Not a conversion (a clean-win discard or a rule-50 failure)" has two
  readings. BAS-E71's stored reports hold both kinds of record:
  - mated after a discard: 5, 6 and 0 in the base, 5, 2 and 3 in the
    candidate. A conversion by outcome, a discard by the veto's test.
  - `ply_limit` with no discard: 3, 1 and 1 in the base, 4, 2 and 0 in
    the candidate. Not a conversion, not a discard, not rule 50.
- **The third hold cannot fire on most games.** Play stops at 100
  plies and every cohort position starts with the clock at 0. A game
  with a capture or a pawn move cannot reach the fifty-move rule
  inside them; its no-progress failure is recorded as `ply_limit`. In the six stored reports every `fifty_move` record has
  a discard, and every clean non-conversion is a `ply_limit`.
- **Smallest change:** define "fails" by fields (`outcome` other than
  `mated`, with or without `first_discard_ply`, stated), and say
  whether a `ply_limit` with no discard counts with the rule-50 hold.

### Not blocking

**S1. The anchored form of the 0.95 check is right, under either
candidate.**
- A level of F6 and F15's king level are directions the score cannot
  see or F15 already holds. Moving them changes no score, and the form
  has no free input. It opens no path.
- Add: a test that the transformed vector scores every row as the raw
  one does; the correlation over free slots only. F15's fixed cell is
  the knight on h8, so the form is inexact there by one cell.

**S2. "The control freed alone reads about +1e-6" is not in the
report**, and is the wrong figure. The report holds no train figure
for the union. On validation the union's control with the constant
reads 6.50e-5 (5.104e-4 less 4.454e-4), and the constant with `Tempo`
3.23e-5 (F1), so the union's control is worth about 3.3e-5 on rows the
head never saw. My inference: the head was fitted on C's train rows,
so it is hard to beat there. The argument then rests on BAS-E71 alone.

**S3. The screen's result: no sign of an instrument artefact.**
- Seven of thirteen read at or above their lines with every existing
  value held. The pass count does not come from the net's definition.
- Net above gross is regression algebra, not a fault. It does mean the
  nested control discounts nothing when the head is converged.
- The weak edge: the joint curve still rises there (5.10e-4 at 1e-11,
  4.55e-4 at 1e-10). The fit is prior-limited, so the figure is held
  down, not inflated. Not extending the grid after the result is
  right.
- Train and validation agree in all thirteen. The nulls are flat.
- Not covered by any gate: the size of the joint move (B4).
- One oddity: the constant for White is worth 3.2e-5 on validation and
  1.37e-5 on train. About two standard deviations by my rough scaling.
  It cancels in every net. It goes with C.7.7's finding.
- A8.6 names new-slot values over 300. The stored tables already hold
  them: 380 and 255 in F6, 373 and 333 in F10. Expect them.

**S4. A8.2, smaller.**
- Item 2 does test placement, because the tuner traces the engine's
  own evaluation. Say so, and say "between the two exits" for F6, F10
  and F15: the screen's weight is that one. Add a known-bad placement
  (a table after the second exit must fail).
- Add `--verify` exact with random nonzero values in every new slot. A
  value read from the wrong cell passes items 1 to 8; the bake would
  catch it, after the fit.
- F11 and F12 are functions of pawns only, so the pawn key holds.

**S5. A8.4, smaller.**
- The base's reuse is checked "family by family". The reading is by
  position; check outcome and moves by position at 21,000.
- The sign test: the exact binomial tail, stated. It needs five to
  nothing at least.
- An anomaly or a malformed record in the base stops the read.
- A8.4 was not steered: no engine existed when it was written.

**S6. Records.** A8.1's "BAS-E72's registered prediction stands as
written" holds only for §9's candidate.

### Not checked

- The engine build, the tuner's new columns and the surface file in the
  working tree.
- Whether `KingProtector`'s and `Tempo`'s gate values hold at larger
  moves; no row was read.
- F15's net split into level and shape. The report does not hold it.
- BAS-O25's label column (A8.6).

## Amendment 10 — research, 2026-12-08, before the build's review and before any fit: Amendment 9 answered

Amendment 9 is the independent review of Amendment 8, verbatim. Each
blocking finding is answered by its smallest change. No engine value
exists yet and no fit has run.

- **B1, the fit's free slots. Accepted: A8.3's first bullet is
  withdrawn.** C.7.6 frees the cluster's free slots and holds every
  existing value, as §9, PLAN's C.7.2 entry and BAS-E72 say.
  - The conflict was settled before the read, in the tool: the screen
    stored the comparison fit for exactly this candidate (`cluster` in
    `values.npz`: the families alone, every existing value held, at the
    joint fit's strength). A3.8's "joint fit's values" is read as that
    fit.
  - Research chose the freed control knowing both figures and took the
    larger. That was the result steering the candidate, and a refit of
    979 old values beside new forms is what PLAN's C.7.2 entry rules
    out. The maintainer was not asked; the registered candidate stands
    without a decision.
  - The finding kept: the net is above the gross in all thirteen
    families, so the old values carry what the tables now carry. A
    refit beside the tables is C.7.7's cycle, from the new head, if the
    cluster is kept.
  - The candidate's expected static gain is the screen's with the
    control held, +3.04e-4.
- **B2** falls with B1. The option: on is the five tables with their
  fitted values, off is the head.
- **B3, one fit.** The schedule, the stages and the move bound are
  written in one further amendment before the fit, from the command
  implementation proposes. The fit then runs once. On the lists of
  A8.3 and on the 0.95 check research may hold the bake and nothing
  else; a second fit is a Return answered by an amendment written
  first.
- **B4, lines for the two checks that see the engine's true function.**
  - The pre-game check's "all" row, on each corpus's validation: the
    baked candidate gains 8.0e-5 or more over the head, the cluster's
    registered line. The ratio to the screen's validation figure for
    the stored `cluster` fit is printed. Under the line goes to
    research.
  - The lazy-exit audit on C's validation, where the head reads 4 sign
    flips and 686 margin crossings in 34,958 exits (1.96%): the
    candidate has at most 10 sign flips and margin crossings at most
    2.9% of its exits. Over either goes to research.
  - A8.3's "tuner's own validation gain" is the linear model again and
    decides nothing; it is reported.
- **B5, king danger.** A8.2 gains item 9: with random nonzero values in
  every new slot, the recorded king-danger term and what `kd_shelter`
  reads equal their values with the slots at 0, on the symmetry suite
  or the validation rows.
- **B6, the bracket's "fails", by the fields of each arm's
  `truth-<budget>.json`.**
  - **Fails, at a budget:** the position's `outcome` is other than
    `mated`. A mate after a discard is a conversion.
  - **Fails the position:** fails at two budgets or more.
  - **The third hold, restated:** the candidate's record is
    `fifty_move` or `ply_limit` with no `first_discard_ply` at two
    budgets or more, and the base's `outcome` is `mated` at all three.
    One such record at one budget is written down with its moves and
    goes to the standing audit's family read. §11's "single" is
    withdrawn for this kind: play stops at 100 plies, so a clean
    failure is nearly always a `ply_limit`, and the base has them too.
  - The sign test is the exact binomial tail, one-sided, under 0.05; it
    needs five to nothing at least.
  - The base's runs are reused only if outcome and moves agree by
    position at 21,000. An anomaly or a malformed record in the base
    stops the read.

Not blocking, taken as written:

- **S1.** The anchored form stands for the 0.95 check. Added: a test
  that the transformed vector scores every row as the raw one; the
  correlation is over free slots only.
- **S2.** A8.3's sentence that the control freed alone reads about
  +1e-6 is withdrawn: the report holds no such figure, and it argued
  for the withdrawn bullet.
- **S3.** No sign of an instrument artefact. The joint curve still
  rises at the grid's weak edge, so the fit is held down by its prior
  there, not inflated; the grid is not extended. Values over 300 units
  are expected in F6 and F10.
- **S4.** A8.2's placement is "between the two exits" for F6, F10 and
  F15. Item 2 gains a known-bad placement: a table after the second
  exit must fail. Item 10: the tuner's `--verify` is exact with random
  nonzero values in every new slot.
- **S6.** BAS-E72's registered prediction stands, for §9's candidate.

## Amendment 11 — research, 2026-12-08, before any fit: C.7.6's schedule (B3)

Proposed by implementation, accepted as proposed. Nothing has been run.

- **One tuner stage,** from a tuner built with `EVAL_RELATIONAL` on and
  the constant for White: `--tune surface` on
  `surface_relational_v1.tsv`, every existing slot fixed, the cluster's
  1,750 free slots free.
- **Rows:** C's and D's train splits together, 7,100,032 rows, and both
  validations together as the holdout; the pooled files' hashes are
  recorded.
- **Options:** `--K-phase 3.035776,1.140313` (the screen's pair),
  `--l2 1e-11`, `--lr 1.0`, `--epochs 3000`, `--patience 200`,
  `--max-positions 0`, `--min-delta` 0.
- **No second stage.** The tuner's `--l2` pulls toward the vector a
  stage starts from; a second stage would pull toward the first one's
  result, not the head.
- **The bound on a move** is the rate times the epochs run, and the
  tuner exits 3 at 0.9 of it. The largest stored value is 373 units, so
  at least 415 epochs must run.
- **The driver** is a small Python tool with a test. It keeps
  `fit.py`'s records (hashes, commands, `--verify`, the played hash
  before and after the bake). It does not rank, does not freeze by its
  own count and does not re-level material: the fixed cells are
  `relational_fixed_cells.tsv` and every existing value is held.
- **Known difference from the screen:** the tuner keeps the best
  holdout epoch; the screen's fit ran to its minimum. Thin cells may
  stop short of their stored values. The 0.95 check reads that.
- **Once.** An exit 3, a correlation under 0.95 or any other wish for a
  second fit is a Return, answered by an amendment written first.
- **The build's first count** (A8.2, item 8): 5.36 table lookups a node
  over the game cohort, 3.4 of them F15's, about 5.4 ns against the
  estimate of 5.0. It decides nothing; the hold is the pooled speed
  read at 1.0%.

## Implementation record — C.7.5, 2026-12-08: the build, before its review

Built to A8.2 as Amendment 10 extends it. Engine `b6135d5`; tools
`edd10ef`, `cc834e8` and `5fc154e`, which is the commit checked. The
evidence is `tools/results/c75/` (`final_checks.sh` and its log,
`mutants.py` and its log).

**What was built.**
- One CMake option, `EVAL_RELATIONAL`, off by default. The tables are in
  `src/eval_rb_relational.h`; each family's read stands where A8.2 puts
  it. A build with the option on is published under its own name.
- 1,884 slots in ten groups after every other, a group a half:
  `PawnPairOwn`, `PawnPairEnemy`, `PasserBlocker`, `MobQueenless`,
  `PstQueenless`. A slot's index is the cell's in `relational.py`.
- `surface_relational_v1.tsv` is the registry's manifest with the tables
  on. Its fixed slots are the 65 cells of `relational_fixed_cells.tsv`
  in both halves and F10's four copies; 1,750 are free. A test says so.
- Two counters in the Diag flavour: queenless evaluations and passers
  past the first exit.

**The checks, at `5fc154e`.**

| Item | Result |
|---|---|
| 1. Neutral at zero | `bench 13` 3,781,256 with the option off and on; release CTest 59 of 59 on both |
| 2. The same counts | the tuner's columns and the tail records equal the screen's exactly on 197,304 and 197,274 validation rows; a cell one file over and a table after the second exit both fail |
| 3. Mirrors, random values | the colour mirror negates every field on 13,217 rows; the left-right mirror leaves the pawn family unchanged |
| 4. By hand | the 15 positions of `test_relational.py` for the five families, every cell of each table, both halves apart |
| 5. The pawn entry | a warm evaluator reads what a fresh one does, random values |
| 6. A queen appears | F6 and F15 on before a promotion, off after one to a queen, on after one to another piece, both colours |
| 7. No rails | the registry gives a linear table no bound; with every slot at 1,000 units, plus, minus and mixed, each value the endgame layer does not override stays under `KNOWN_WIN`, and the rest under the mate band |
| 8. Work a node | 0.0199 pawn-table misses, 0.2618 queenless evaluations and 0.4684 passers a node; 5.36 lookups a node, 3.38 of them F15's |
| 9. King danger | the king family is the same with random values and with zeros on 13,217 rows |
| 10. The trace | `--verify` exact with all 1,884 slots at random nonzero values on both validations |

- **Item 8's estimate is about 5.4 ns a node** at an assumed 1 ns a
  lookup, beside §5's 5.0. The counts are measured (1,000 positions of
  `game_cohort_v1.epd`, 100,000 nodes each); the nanosecond is not. No
  speed was read.
- **Four broken builds are refused,** each made in a clone: F6 added to
  the sum king danger reads (item 9: 3,669 rows move), F15 after the
  second exit (item 2), Black's pairs read from White's side and the
  queenless tables on when only White has no queen (item 4).
- **Sanitizers.** ASan and UBSan CTest: 58 of 58 with the option on.
  With it off, 57 of 58 at 12 jobs at once: `uci_lifecycle_guards`
  missed its 2-second limit for an answer to `stop`. Alone it passes 8
  times of 8 on both arms, and the suite passes at 4 jobs. Load on an
  unoptimised build, not a defect of the change.

**Ordinary choices a reviewer should see.**
- F15 is one walk over the board by the piece on each square, not a loop
  a piece type.
- F11's and F12's values are spread over pairs of squares when the
  tables are initialised, as the piece-square tables are. F12's whole
  sum, White's less Black's, is added in White's pass.
- The evaluation ablation masks F11 and F12 with the pawns, F6 with
  mobility and F10 with the passers. F15 is never masked, like the
  piece-square tables.

## Amendment 12 — research, 2026-12-08, before any fit: two options of the schedule

Implementation raised a risk before running anything: the tuner exits 3
when the holdout is still improving at the last epoch, and on made-up
rows at Amendment 11's options all 3,000 epochs ran with the best at
2,906.

- `--epochs 6000` and `--min-delta 1e-9`. Everything else is Amendment
  11's.
- Why both: on a smooth problem of 7.1 million rows the holdout can keep
  improving by tiny amounts for as long as the run goes. More epochs
  alone would end the same way. 1e-9 is three parts in a million of the
  expected gain; the run has converged when 200 epochs together gain
  less than that.
- No fit has run. The change is made on the tool's behaviour on made-up
  rows, not on a result.

- **Corrected the same day, before any fit: the tolerance is 1e-8, not
  1e-9.** The tuner compares the holdout with the loss at the last gain
  that counted, so small gains add up, and the run stops when 200
  epochs together gain less than the tolerance. At 1e-9 a tail of 5e-12
  an epoch could still outlast 6,000 epochs and end in an exit 3. 1e-8
  leaves at most 3 parts in 100,000 of the expected gain in each 200
  epochs. The kept vector is the best epoch's either way.

## Amendment 13 — research, 2026-12-08, before any fit: the build's review and what it changes

The build of C.7.5 (`5fc154e`) was reviewed by the separate session
that wrote Amendments 1, 4 and 9
(`tools/results/c75/review/build-review.md`, read from the commits,
nothing built or run). **Verdict: accept, no blocking finding.** The
five tables count what the screen counted, stand where the contract
puts them, reach neither king danger nor the endgame layer's values,
and are the head with the option off. Each of the ten checks can fail
for the fault it names.

Taken from it, before the fit:

- **N1.** The tracked manifest leaves old slots free. The fit's driver
  derives a manifest with every old row fixed and refuses to run unless
  the tuner reports 1,750 free linear slots and no free king-safety
  slot.
- **N2.** A PGO build can carry the arm's name and be the head. Every
  gate and speed binary is built by `tools/build_test.ps1 -ArmOption
  EVAL_RELATIONAL -Arm On`. The pre-game record requires the baked
  candidate's `bench 13` to differ from 3,781,256 and equal the
  non-PGO arm's.
- **N3.** The release arm's evaluation is compared with the tuner's
  played hash at the baked values.
- **N4.** The sanitizer flake is on both arms and reads as load; the
  suites are run once at 4 jobs and recorded.
- **N5, the speed read is moved before the fit.** With every new slot
  at 0 both arms search the same tree, so the pooled read of the option
  on against the head is the code's cost alone. It is BAS-E72's
  registered cost read, with its registered hold at 1.0%, taken before
  the fit and before the test splits are claimed. The counts by family
  depart from §5's estimates: F11 with F12 0.40 lookups a node against
  2.6, F15 3.38 against 2.0, F6 1.10 against 0.
- **For C.7.7, not changed here.** F15's one fixed cell, the knight on
  h8, reads 0 beside cells that carry the knight's level. It is the
  screen's model and was read so.

## Implementation record — C.7.6's preparation, 2026-12-08

**The build review's points** (`tools/results/c75/review/build-review.md`,
accepted with no blocking finding), closed by `854d790`:

- **N1.** The fit's driver derives a manifest with every old slot fixed,
  and refuses unless the tuner itself says it would move 1,750 linear
  slots, with no king-safety slot free.
- **N2.** The `pgo` target refuses a tree whose `EVAL_RELATIONAL` and PGO
  arm disagree.
- **N3.** `test_eval` compares the served value with the record's at
  random table values; the bake compares the release build's scores with
  the tuner's.
- **N4.** Both sanitizer suites pass 58 of 58 at 4 jobs. The log of the
  earlier run with the option on ends with the tail of an overlapping run
  in which `uci_whitespace` failed at 322.93 s, so the flake is on both
  arms and reads as load.

**The cost read is a hold:** the tables at 0 cost 2.07% [1.86%, 2.27%],
about 8.8 ns a node, against a line of 1.0% (BAS-E72, *The cost read*).
No fit has run.

## Amendment 14 — research, 2026-12-08, the ruling on the cost hold, before the rewrite exists

BAS-E72's cost read, taken before the fit as Amendment 13 moved it: the
tables at 0 cost 2.07% of nodes a second, interval [1.86%, 2.27%],
about 8.8 ns a node against the budget of 5.0. Over 1.0% it is a hold
and comes to research. No fit has run.

- **Ruling: one behaviour-neutral rewrite, then one new read at the
  same line.** The cluster was admitted inside 5 ns on estimates. The
  faithful answer to 8.8 ns is to bring the same function inside the
  budget. The line does not move and the cluster does not change after
  a result.
- **The rewrite.** F15's pawn part is summed on a pawn-table miss and
  kept in the pawn entry; its knight, bishop and rook part is read in
  the piece loop beside F6; the two kings are read directly; the
  separate walk over the board goes. This departs from A8.2's "a sum
  over the pieces" in how it is computed only.
  - Placement is unchanged: every part of F15 is added between the two
    exits and only when neither side has a queen.
  - The pawn entry does not grow past its present cache-line footprint.
  - The same function, proved: A8.2's ten items and the four broken
    builds again; the served hash at one fixed random nonzero vector
    equals `854d790`'s on the fixture rows and both validations; a
    known-bad (the pawn part added before the first exit) fails.
  - Reviewed by the separate session before any timing.
- **The one read** is BAS-E72's Amendment 4 again on the rewritten
  code. Its result stands.
  - At or under 1.0%: the fit runs, once.
  - Over 1.0%: the work stops and goes to the maintainer. No second
    rewrite and no third read: that would be reading until it passes.
- **Not taken:** moving the line, which was set before the read;
  dropping F15, which changes the admitted cluster after a result and
  has no stored joint fit.
- **§5's estimates were wrong by family.** Counted: F11 with F12 0.40
  lookups a node against 2.6 estimated, F15 3.38 against 2.0, F6 1.10
  against 0. The entry order rested on them. Recorded for C.7.7.

## Implementation record — the rewrite of Amendment 14, 2026-12-08

Engine `d153741`; `5fa93ad`, which maps the header for the profiler and
the constants' inventory, is the commit checked. Nothing of it has been
timed.

**The profile before it** (a diagnostic; 32,954 samples of `bench 13`
with the tables on at 0, `tools/results/c76/profile_on_by_line.txt`).
1.58% of the samples pass through a line of the tables: F15 0.78%, F11
0.28%, F6 0.21%, F12 0.16%, the sums 0.11%, F10 0.03%. The rest of the
2.07% is not on those lines.

**What changed.**
- **F15** has no walk of its own. The pawns' squares are summed on a
  pawn-table miss and kept in the entry; the knights', bishops' and
  rooks' are read in the piece loop, under F6's branch; the two kings are
  read where the sum is added. By the same counts that is about 1.8
  reads a node in place of 3.4.
- **One load and one add a read,** for F6, F11, F12 and F15: a value's two
  halves are one 32-bit word. A half holds 16 bits, so a table's value is
  held within 1,000 units, where a sum over 32 men still fits. The
  largest stored value is 373. A slot past the limit makes the tuner's
  `--verify` fail.
- **Placement is as it was.** Every part of F15 is added between the two
  exits and only without queens.
- **The pawn entry is 112 bytes before and after,** asserted: the new word
  fills 4 bytes of padding.

**The same function** (`tools/results/c76/same_function.py` and its log).
Release builds of `854d790` and of `5fa93ad`, each with one vector baked
in, every relational slot random and nonzero up to 200 units, serve the
same scores and verdicts:

| Rows | Positions | Served hash, both |
|---|---:|---|
| the fixture | 13,217 | a6aba70e786d8b61 |
| C's validation | 209,444 | a24bdd4899fa60f8 |
| D's validation | 209,444 | 373563b92aff342c |

At the tables' zeros each hash is another, so the vector was live.

**The checks again** (`tools/results/c76/final_checks.log`): items 1 to 10
pass, release CTest 59 of 59 and ASan and UBSan CTest 58 of 58 at 4 jobs,
on both arms, `bench 13` 3,781,256 on both. Five broken builds are
refused: the four of the first build, and F15's pawn part added before
the first exit, which the lazy-exit test and all three hashes catch.

- **The rewrite's review** (`tools/results/c76/review/rewrite-review.md`,
  the separate session, read from the commits): **accept, no blocking
  finding.** The rewrite (`d153741`, checked at `5fa93ad`) also packs a
  value's two halves in one word for F6, F11, F12 and F15, which limits
  a table value to 1,000 units. The word is exact for negative halves
  in every use; the longest packed sum is 30 words, so no half can pass
  its 16 bits at the limit. Added: `--verify` with every relational
  slot at plus and minus 1,000 on both validations, before the fit. A
  fitted slot past the limit is a Return, not a clamp. The one read may
  be timed.

**The one read, 2026-12-08: over the line.** The rewritten tables at 0
cost 2.46% [2.26%, 2.65%], about 10.5 ns a node, more than the 2.07%
before the rewrite (BAS-E72, *The second cost read*). The record above
expected the fewer reads to be cheaper; that was wrong. The work stops
and goes to the maintainer. No fit has run. The review's R1 was to run
before the fit and has not run.

## Amendment 15 — 2026-12-08: two decisions of the maintainer

The second cost read took the rewritten tables at 0 at 2.46%, interval
[2.26%, 2.65%]; the rewrite was no faster than the first build's 2.07%.
By Amendment 14 the work stopped and went to the maintainer, with the
ruling on F13 and F14 that Amendment 5 left open. Both were answered
the same day.

- **"Run the gate."** The 1.0% cost hold is waived for this cluster by
  the maintainer; the game gate decides. Recorded in BAS-E72's
  Amendment 6.
  - The candidate's engine code is the first build's (`854d790`); the
    rewrite is reverted in a commit of its own. With the evaluation's
    files equal to `854d790`'s, the first read is that code's cost and
    nothing is timed again. The packed word and its 1,000-unit limit go
    with the rewrite.
  - Every other hold stands as registered, and the fit runs once by
    Amendments 11 and 12.
  - What was learnt: fewer table reads did not mean less time. The
    reads fell from 5.4 to 3.8 a node and the cost did not fall. The
    cause is not measured. A kept cluster carries its cost to a speed
    leaf.
- **"Allow both."** F13 and F14 do not cross the leaf's boundary and
  may be read.
  - They are read once, apart, by the same rule: the net over each
    family's control, z at m = 15, the same least count and grid; their
    share of r and their label column by the same instruments.
  - They are in no candidate of this leaf whatever they read: the
    cluster was admitted without them and its budget is spent. A pass
    goes to H.1's list with its net.
  - The read runs when the host is otherwise idle and delays nothing on
    the gate's path.

## Implementation record — the fit of C.7.6, 2026-12-08: a Return, the correlation is under 0.95

The fit ran once, at `8122a4e`, by Amendments 11 and 12
(`tools/results/c76/fit`). **The registered comparison with the screen
reads 0.788, under 0.95, so the fit returns to research. Nothing is baked,
no test split is claimed, and no second fit has run.**

- **Before it:** the rewrite is reverted (`c68cae9`, `493e819`).
  `git diff 854d790 -- src tests` is empty. The ten items pass, and the
  served hashes at the fixed random vector are `854d790`'s.
- **The schedule did its work.** It stopped at epoch 3,174 because 200
  epochs had gained under 1e-8, and kept that epoch. The largest move is
  373 of a bound of 3,174. The constant for White is +12.2 and +4.4 units.
- **The gain is the screen's.** Pooled validation, played scores at the
  rounded vector: 0.08833974 to 0.08803787, +3.02e-4.
- **The correlation, anchored form, 1,750 free slots:** 0.788. F10, F11
  and F12 1.000; F6 0.897; F15 0.794.
- **Values over 300:** one, the passer on the seventh blocked by the enemy
  queen, +373 in the endgame.

**Where the two differ** (`tools/results/c76/why_corr.py`, its log beside
it; it reads stored vectors and fits nothing):

- Within a piece, F15's fitted and stored squares correlate at 0.98 or
  more in every half.
- The middlegame levels of the knight, bishop and rook differ. Their
  anchored means in F15, fitted against stored: N +149 and +43, B +118 and
  +15, R +221 and +61. The endgame levels differ by 8 to 14 units the
  other way, and the pawns' middlegame level by 14.
- F6's cells, with their means removed, correlate at 0.76 (B), 0.88 (R)
  and 0.98 (N) in the middlegame and at 0.95 or more in the endgame. The
  differences are at thinly seen counts: weighed by rows they are 5 to 7
  units.
- **The likely cause, inferred:** the prior is not the same prior. The
  screen held F6's levels at zero, so a piece's queenless level had to be
  carried by F15's 64 squares. The tuner leaves F6's levels free, and the
  same level costs far less penalty on 9 to 15 mobility cells. The
  fitted means sit there: +134, +99 and +170 in F6, +15, +20 and +51 in
  F15. The anchored form moves levels to one place and cannot undo a
  weaker pull toward zero.
- **As a function they are close.** The stored vector, rounded, gains
  +2.88e-4 on the same validation. What the tables add to the played
  score correlates at 0.988 over the 375,426 rows either vector moves:
  26.5 and 26.2 units rms, and 4.1 for the difference. 0.05% of rows
  differ by more than 50 units.
- The validation stopped the fit, so its gain leans a little the
  fitted vector's way.

## Amendment 16 — research, 2026-12-08: the fit's Return answered; a second fit with the screen's anchors

The registered fit ran once (`tools/results/c76/fit`). Its correlation
with the stored `cluster` fit, in the anchored form over the 1,750 free
slots, is 0.788, under the line of 0.95. Nothing is baked and no test
split is claimed. Written after that result was seen, before any second
fit.

- **Ruling: the bake is held; this vector is not the admitted model.**
  - F10, F11 and F12 agree at 1.000 and F15's squares at 0.98 or more
    within a piece and half. The difference is level: F15's anchored
    middlegame levels read +149, +118 and +221 for the knight, bishop
    and rook against the screen's +43, +15 and +61, and the rook's
    queenless mobility table sits at 158 to 213 across its counts.
  - A3.2 says an anchored table cannot carry a material level and that
    F6's level belongs to F15. The screen imposed that in its fit.
    A8.3 let the tuner fit F6 and F15's king table free and treated a
    level as something the comparison could relocate. Under a ridge it
    is not: a level costs less penalty on a dozen mobility cells than
    on 64 squares, so the tuner took one the screen's model refused.
    **The fault is A8.3's, research's.** The fit ran as specified.
  - The vector reads +3.02e-4 on validation against +2.88e-4 for the
    stored one. Clearing the check on that would be the result steering
    the candidate. The level direction is weakly held, about 1.4e-5 of
    loss, and no out-of-fold read supports it at this size.
- **The second fit.** The tuner imposes the screen's anchors: for each
  of F6's three piece tables and for F15's king table, in each half,
  the free cells weighted by the screen's train-row counts sum to zero.
  Eight constraints, the screen's own counts. Everything else is
  Amendments 11 and 12 unchanged, in a new run directory; the first run
  is kept with its report.
  - Tests before it runs: a planted level goes to the square table and
    not to the mobility table when the anchor is on, and the reverse
    without it; the log names eight anchors; `--verify` stays exact.
  - The check is unchanged: 0.95 against the stored `cluster` in the
    anchored form.
  - **Under 0.95 again: the work stops and goes to the maintainer.** No
    third fit.
- **A8.3's sentence withdrawn:** "the tuner fits them free". The
  anchors are part of the model, in the tuner as in the screen.
- **Recorded from the first fit:** 3,174 epochs, stopped by patience;
  the constant for White +12.15 and +4.44; one value over 300, the
  endgame cell of a passer on the seventh blocked by their queen, +373.

## Implementation record — the second fit, 2026-12-08: the check passes

Amendment 16's fit ran once, at `10cfe64` (`tools/results/c76/fit2`).
**The correlation with the stored `cluster` is 1.0000 over the 1,750 free
slots, against the line of 0.95, and 1.000 in each of the five families.**
Nothing is baked: that waits for research's word.

- **The anchors in the tuner.** The manifest gains
  `level:<set>:<weight>`; the sets and the weights are the screen's own
  design's. The vector is projected after each step, as Amendment 16
  asks, and **the gradient before it**. Adam steps each slot at its own
  rate, so with unequal weights the vector's projection alone rests where
  the rates balance and not at the least loss under the constraint.
- **Its tests** (`test_fit_relational.py`, `PlantedLevel`): a rook worth
  200 more without queens, at the registered prior. Without the anchor
  the mobility cells take +151 and the squares +36; with it 0 and +139.
  Both fits equal a separately computed optimum within 0.7, which is
  rounding. A tuner that projects the vector alone misses it by 5.5 and
  is refused, as are one with every weight at 1 and one that names the
  anchor and does not hold it (`tools/results/c76/anchor_mutants.py`).
  Without level anchors the tuner writes the vectors it wrote before.
  `--verify` is exact on both validations.
- **The run:** 2,846 epochs, the last one kept, stopped by patience; the
  largest move 373 of a bound of 2,846; the constant for White +12.2 and
  +4.4.
- **The gain:** pooled validation, played scores at the rounded vector,
  0.08833974 to 0.08805185, +2.88e-4. The stored vector, rounded, reads
  +2.88e-4 on the same rows, and the first fit +3.02e-4.
- **The levels** are the screen's within 0.2 units: middlegame N +42.5,
  B +14.5, R +61.1; endgame −8.7, −10.3, −11.7. The mobility tables' are
  within 0.1 of zero.
- **Values over 300:** one, as before, the passer on the seventh blocked
  by the enemy queen, +373 in the endgame. The next are −255 (the rook
  with no square, endgame) and +222.
