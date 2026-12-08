# BAS-O26

**BAS-O26 — C.7.4: the relational forms' static screen on corpora C and D, in the tools alone, with a frozen admission rule**

- Date / owner / category: registered 2026-12-07, before the instrument
  exists; agent-run; evaluation/HCE, fit layer. Zero games, no engine
  code.
- Source revision: the head after C.6, `bench 13` 3,781,256, every value
  held. The tuner is built at the head with C.7.3's dumps; its hash, its
  played hash and `--verify` on both validations are recorded before the
  read.
- Research question: does any of ten relational families, fitted on game
  results as a correction to the head, predict held-out results better
  than the head by enough to be worth building?
- Hypothesis / mechanism, by family, with the interacting terms by file
  and symbol: `analysis/c72_relational_forms_2026-12-07.md` §3 and §5.
- Competing hypotheses: the packet's §3. The leading one is that the
  existing terms hold most of what a pair table can say.
- The families (the packet's §5, which fixes every cell): F1
  `TEMPO_NPM`, F2 `PAWN_PAIR_OWN`, F3 `PAWN_PAIR_ENEMY`, F4
  `KING_PAWN_OWN`, F5 `KING_PAWN_ENEMY`, F6 `MOBILITY_QUEENLESS`, F7
  `PIECE_KING_OWN`, F8 `PIECE_KING_ENEMY`, F9 `OPPOSITION`, F10
  `PASSER_BLOCKER`; and any family the packet's amendment adds after
  BAS-O25. `PSQT_QUEENLESS` is read as a ceiling and cannot be admitted.

#### CONDITIONS

- Rows: corpora C and D (`tools/texel/data/corpusC/rows`,
  `tools/texel/data/corpusD/rows`), train and validation, the rows the
  tuner's model uses. Neither test split is read.
- The unit is the start. C's and D's rows of a start share a fold and a
  bootstrap draw.
- K: linear in the phase, fitted once at the head on the two validations
  together, frozen.
- The model, the fit, the prior, the least count (2,000 train rows and
  1,000 starts a cell), the statistic and the nested control: the
  packet's §8.
- Bootstrap: over starts, 2,000 resamples, seed 720026.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-07

Research's (the packet's §12).

- The three method gates pass: 0.85.
- Families passing: 2 of 10, 80% band 0 to 4. By family: F2 0.45; F3,
  F4 and F5 0.35; F7 and F8 0.3; F1 0.25; F6 0.2; F9 and F10 0.15.
- The joint Δ of the passing families: 5e-5, 80% band 0 to 1.3e-4.
- A cluster is admitted: 0.25. The most likely outcome is one to three
  small passes and `NOT_WORTH_PURSUING`.
- `PSQT_QUEENLESS` reads a ceiling of 1.0e-4 or more: 0.2.
- Falsifier of the leading hypothesis: a joint Δ of 2e-4 or more.
- Most likely failure of the instrument: gate 2, the offset model
  recovering a known term short of its size where winnable's clamps or
  the lazy exits bind.

#### Registered rule

- **Method gates first**, each on the head before any family is read
  (the packet's §8): the tail weights reproduce the tuner's own change
  of the played score (mean absolute error at most 0.25 cp);
  `KingProtector` and `Connected`, removed and offered as families, are
  recovered at 90% and 85% of their cost; a permuted family reads
  nothing (|Δ| under 5e-6, interval across zero). A failed gate returns
  C.7.4 to research.
- **A family passes** when its out-of-fold Δ on the pooled train rows is
  at least 2.0e-5 (4.0e-5 for F4, F5, F7 and F8), and the lower bounds
  of Δ and of its net over the nested control are above zero at
  one-sided 0.025 / m, m the number of families read.
- **The cluster.** The passing families are fitted together and enter in
  order of Δ a nanosecond of the packet's estimate while their sum stays
  within 5 ns a node. It is admitted when the joint Δ of those that
  enter is at least 8.0e-5.
- **Admitted:** C.7.4's close goes to research for the build's handoff.
  **Not admitted:** C.7.2's cluster closes `NOT_WORTH_PURSUING`, C.7.5
  and C.7.6 are dropped, and each passing family goes to H.1's list with
  its table.
- One run, never repeated on the same rows and commit. The screen
  chooses what is built. It accepts no strength.

#### AMENDMENT 1 — 2026-12-08, research, before the instrument exists and before any read

Substantive: five families added. The prediction above stands and is
scored as written, on the ten. Design: the packet's Amendment 2, §A2.2.

- **Families added:** F11 `PAWN_PAIR_OWN_FILES` (nests F2), F12
  `PAWN_PAIR_ENEMY_FILES` (nests F3), F13 `PIECE_WING_OWN`, F14
  `PIECE_WING_ENEMY`, F15 `PSQT_QUEENLESS`. F15 is now a family that
  can be admitted; the ceiling-only reading and its 1.0e-4 retry are
  withdrawn. m is 15 before any family BAS-O25 adds.
- **Lines:** 2.0e-5 for F11 and F12; 4.0e-5 for F13, F14 and F15.
- **Nested pairs.** F11's net over F2 is Δ(F11) less Δ(F2) on the same
  folds, with the bootstrap of the paired difference. F11 takes F2's
  place in the cluster when that net's lower bound is above zero at
  one-sided 0.025 / m; otherwise F2 stands. The same for F12 and F3.
- **Predictions, made 2026-12-08:** F11 passes 0.4 and takes F2's place
  0.2; F12 passes 0.3 and takes F3's place 0.15; F13 0.25; F14 0.25;
  F15 0.3. Families passing of the fifteen: 3, 80% band 0 to 6. A
  cluster is admitted: 0.3.

#### AMENDMENT 2 — 2026-12-08, research, after the independent review and before any read

Substantive: the review (the packet's Amendment 1) found the rule could
admit a refit of old values as a form. The packet's Amendment 3 binds
where it differs from the text above.

- **Every line is read on the net:** the loss with a family's control
  freed alone, less the loss with the control and the family freed. A
  family passes at a net of 2.0e-5 (4.0e-5 for F4, F5, F7, F8, F13, F14
  and F15) with the net's bound above zero. The cluster is admitted at a
  joint net of 8.0e-5 over the union of its families' controls.
- **Controls** are listed in registry groups (§A3.3) and carry one fixed
  prior, the weakest of the grid, in both arms.
- **Anchors:** F4, F5, F9 and each piece's table of F6, F7 and F8 are
  fitted with their free cells summing to zero by train-row count.
- **Counts:** F3 84 slots, F10 44, F12 558, F15 608; 2,919 in all.
- **The bound** is the statistic less z times the bootstrap's standard
  deviation, z at one-sided 0.025 / m. The prior's grid, the folds'
  hash, the time a family and the order of entry are fixed in §A3.4.
- **Gates:** gate 1 is the unexplained share of the tuner's change, at
  most 0.05 by exit class, and `Tempo` apart; gate 2 gains `Tempo`;
  gate 3's known-bad input is `Connected`; gate 4, a duplicate, reads
  |net| under 5e-6 (§A3.5, §A3.3). The implementer saw gate 1's values
  on the three control terms before the limit was set; no family was
  read.
- **Predictions, made 2026-12-08:** families passing on the net: 2 of
  15, 80% band 0 to 4. A cluster is admitted: 0.2. Falsifier of the
  leading hypothesis: a joint net of 8.0e-5 or more; the 2e-4 above is
  withdrawn. All gates and BAS-O25's live control pass: 0.75.

#### AMENDMENT 3 — 2026-12-08, research, after the delta review and before any read

The packet's Amendment 5.

- **F13 and F14 are not read** until the maintainer rules whether a
  square table turned by a king's wing is inside the boundary. z stays
  at m = 15. If the ruling allows one later, it is read once, apart, by
  this rule.
- **Nested pairs.** The difference is the loss with the control and F2
  freed, less the loss with the control and F11 freed, bound at
  one-sided 0.025 / m. F11 enters when it passes and either F2 fails or
  that bound is above zero; otherwise F2 when F2 passes; otherwise
  neither. The same for F12 and F3.
- F15's king table sums to zero by train-row count; F15's control gains
  `KingPawnDistanceEg` and `ShelterStrength`; its level a piece is
  printed. Gate 3's permutation takes seed 720026.
- No gate or read counts before the tools carry the packet's Amendments
  3 and 5.
- Prediction touched: families passing on the net, 2 of 13, 80% band 0
  to 4.

#### AMENDMENT 4 — 2026-12-08, research, answering Return 1, before any read

The packet's Return 1 and Amendment 6. Gate 2's clause "each value
within 2 units or 15% of the head's" is withdrawn for `Connected`, which
is read on its recovery alone; it tested the head's values, not the
model. The prior's grid gains 1e-11 and controls carry it. Both changes
were made after gate 2's result on control terms was seen; no family was
read. A family whose strength is at an edge of the grid is flagged.

#### AMENDMENT 5 — 2026-12-08, research, answering Return 2, before any read

The packet's Return 2 and Amendment 7. The pool holds a constant for
White that the head cannot express (+1.37e-5 out of fold), and a table
whose cells do not average zero can stand in for part of it. Every read
now carries a free constant for White in both arms, as a nuisance and
never a slot. Gate 3 is |statistic| under 5e-6 with its lower limit not
above zero, alone and over F2's control. Gate 2's known-bad input is the
term's own counts shuffled. Changed after the nulls' results were seen;
no family was read.

#### THE METHOD GATES — recorded 2026-12-08, before any family is read

Run by implementation at `aaa78e4`, the tools' final commit, with the
tree clean. Work directory `tools/results/c74-screen/`; the log is
`tools/results/c73/recorded_gates.log`, the script beside it.

- **The tuner** is built at the head (SHA-256 4CDC4C12…1344).
  `--verify` is exact on both validations. Its played hashes,
  9c07138044b351a6 on C and e3d8a1da984f4c9e on D, are the release
  build's, whose `bench 13` is 3,781,256.
- **Rows:** 7,100,032 train rows of 896,228 starts, 394,578 validation
  rows. **K**, on both validations at the head: `K_eg` 3.035776, `K_mg`
  1.140313.
- **The counts** are the engine's own wherever it counts the same thing
  (`relational.py check`, every used row of both validations): 0 rows
  differ. F10's four dropped slots are exact copies of
  `PassedTheirKingEg` at distance 0.
- **Gate 1 passes.** Unexplained share 0.0273, 0.0044 and 0.0015 at
  exits 0, 1 and 2 (at most 0.05); the exit moves on 0.27% of rows (at
  most 1%); `Tempo` is within 1 cp on 99.61% (at least 99%).
- **Gate 2 passes.** `KingProtector` is recovered at 99.9%, `Connected`
  at 99.3% and `Tempo` at 99.8%. The values asked for are close: 4 of 4
  and 1 of 1. `Connected`, printed only, 52 of 70.
- **Gate 3 passes.** F2 shuffled reads −1.1e-8 [−3.0e-8, +7.9e-9] alone
  and −1.1e-8 [−3.0e-8, +7.5e-9] over its control.
- **Gate 4 passes.** A duplicate reads a net of −5.1e-12.
- **Every known-bad input fails its gate:**
  - gate 1: `KingProtector` misplaced reads 6.11 at exit 1, `Connected`
    misplaced 1.00;
  - gate 2: the three terms shuffled are recovered at 0%;
  - gate 3: `Connected`, unpermuted on a base without it, +8.5e-4;
  - gate 4: `KingProtector` on a base without it, over `Tempo`'s
    control, +2.3e-4.

#### RESULT — append after exposure

**The screen, run once, 2026-12-08: a cluster is ADMITTED.** The tools of
`aaa78e4`, the prepared rows and the gates above, 31 minutes.
`tools/results/c74-screen/screen/` holds `report.txt`, `report.json` and
`values.npz`, the fitted tables. 7,100,032 train rows of 896,228 starts,
thirteen families, F13 and F14 held. Every loss is in units of 1e-5. A
family's bound is the net less 2.935 standard deviations, the cluster's
the net less 1.960.

| Family | Free slots | Prior | Net | Bound | Line | Control alone | Family without its control | Validation net | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| F1 tempo by material | 1 | 1e-8 | +1.36 | +1.11 | 2.0 | +0.09 | +0.81 | +1.18 | fails |
| F2 pawn pairs, own | 114 | 1e-11 (edge) | +8.58 | +7.59 | 2.0 | +0.25 | +5.16 | +8.76 | passes |
| F3 pawn pairs, enemy | 82 | 1e-10 | +3.02 | +2.42 | 2.0 | +0.10 | +1.76 | +3.98 | passes |
| F4 king and own pawns | 68 | 1e-11 (edge) | +12.00 | +10.95 | 4.0 | +0.10 | +5.49 | +12.49 | passes |
| F5 king and enemy pawns | 66 | 1e-10 | +6.37 | +5.69 | 4.0 | -0.06 | +4.32 | +5.10 | passes |
| F6 queenless mobility | 76 | 1e-11 (edge) | +2.64 | +2.19 | 2.0 | +0.57 | +1.43 | +3.27 | passes |
| F7 pieces and the own king | 64 | 1e-11 (edge) | +1.21 | +0.81 | 4.0 | -0.05 | +0.53 | +1.09 | fails |
| F8 pieces and the enemy king | 64 | 1e-9 | +3.52 | +3.02 | 4.0 | +0.09 | +2.00 | +3.62 | fails |
| F9 opposition | 59 | 1e-10 | +1.00 | +0.81 | 2.0 | +0.17 | +0.87 | +1.10 | fails |
| F10 passer's blocker | 44 | 1e-11 (edge) | +3.03 | +2.53 | 2.0 | +0.26 | +2.95 | +2.28 | passes |
| F11 pawn pairs, own, by file | 542 | 1e-11 (edge) | +14.98 | +13.57 | 2.0 | +0.25 | +10.72 | +16.33 | passes |
| F12 pawn pairs, enemy, by file | 482 | 1e-11 (edge) | +10.58 | +9.29 | 2.0 | +0.10 | +8.00 | +11.37 | passes |
| F15 queenless square tables | 606 | 1e-11 (edge) | +13.62 | +12.54 | 4.0 | +0.11 | +6.43 | +14.31 | passes |

- **The constant for White**, in both arms of every read: +11.4 and +4.1
  units, worth 1.37.
- **Nested pairs.** F11 over F2 reads +6.40, bound +5.29, and F12 over F3
  +7.56, bound +6.42. Both wider families take the narrower one's place.
- **The cluster** by the registered order: F6 (0 ns), F11, F12, F10, F15,
  which is the whole 5.0 ns. F4 and F5 pass and do not fit.
- **The joint net is +42.84, bound +41.35, against a line of 8.0:
  admitted.** On validation it reads +44.54.
- **At the edge of the grid.** The joint fit and eight of the thirteen
  families take 1e-11, the weakest prior, and are flagged as Amendment 4
  asks.
- **F15's level a piece**, middlegame and endgame: P −3.9, −1.6; N +43.3,
  −11.5; B +14.8, −13.2; R +62.3, −18.8; K 0, 0.

The predictions on the net: nine of the thirteen pass, against 2 with a
band of 0 to 4, missed high. A cluster is admitted, given 0.2. The
joint net is over 8.0e-5, the stated falsifier of the leading
hypothesis.

The screen reads static loss on game results. It accepts no strength.

**F13 and F14, read apart, 2026-12-08: both fail.** The maintainer allowed
both the same day (the packet's Amendment 15), after the cluster was
admitted. They were read once, in no cluster, by the screen's own
functions with its grid, least count, seed, draws and z at m = 15
(`tools/results/c76/wings/read_apart.py`, `report.json`). The same driver
on F10 gives the recorded net, deviation, bound and verdict. Units of
1e-5, columns as above.

| Family | Free slots | Prior | Net | Bound | Line | Control | Alone | Validation | |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| F13 pieces by the own king's wing | 256 | 1e-10 | +1.81 | +1.27 | 4.0 | -0.05 | +0.55 | +1.00 | fails |
| F14 pieces by the enemy king's wing | 256 | 1e-10 | +3.77 | +3.05 | 4.0 | +0.09 | +1.20 | +2.83 | fails |

- Both bounds are above zero, so each holds something. Neither holds
  enough: F14 misses its line by 0.23 and F13 by 2.2.
- Each was given 0.25 to pass.
- Neither is in a candidate of this leaf, whatever it read, and neither
  goes to H.1's list, which takes a pass.
