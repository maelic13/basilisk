# C.7.2 — Relational forms: does a wider relational surface hold strength?

- State / class: C.7.2 `RESEARCH`, design written; open until an
  independent review is recorded here as Amendment 1, before any read.
  `R3`.
- Owner / date: research, 2026-12-07. Zero games, no engine code.
- Decided by the maintainer at the opening (2026-12-07):
  - a network may serve as a measuring instrument, **to locate forms**:
    residuals against Stockfish 19 may propose families beyond the listed
    six; it labels no corpus and accepts nothing;
  - the static screen moves ahead of the build, as two new leaves
    (C.7.3, C.7.4); the build, the fit and gate, and the further cycles
    become C.7.5, C.7.6 and C.7.7.
- Decision still needed from the maintainer: the gate's instrument (§10),
  before any game.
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
