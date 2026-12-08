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

#### RESULT — append after exposure
