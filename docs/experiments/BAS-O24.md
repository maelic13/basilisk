# BAS-O24

**BAS-O24 — C.7.1's second cycle: corpus D, played by C.6's head, and the whole surface refitted on it**

- Date / owner / category: registered 2026-12-06, before corpus D
  exists; agent-run with the maintainer's leave (2026-12-06); data and
  tuning, fit layer.
- Source revision: the head after C.6 (`373d3fa`; the engine built at
  `a98869d`, whose source is the same), `bench 13` 3,781,256.
- Corpus D: corpus C's recipe with only the engine changed (BAS-O19).
  `tools/run_c71_corpus.py` runs `tools/datagen.ps1` on corpus A's ten
  book slices (`tools/texel/data/corpusA/books/slice00..09.epd`) at A's
  seeds 20261122 + k: 8,000 nodes a move, Hash 16, 1T, concurrency 28,
  no adjudication, one game per opening. The engine is
  `tools/test_engines/basilisk-c71-corpusD-a98869d-pext-pgo.exe`, a clean
  final-PGO PEXT release build (Clang 23.1.6), SHA-256
  024D6751BD79A3E7641FAB258D0AA1E5B8972A1DC11DC0927374AAC95DBFADF2. Rows
  by `tools/texel/extract_parallel.py` at C's settings and seed (target
  3,770,000 train rows, 5% validation, 5% test, two a phase a game, the
  last six plies skipped, the quiet filter on), with C's audits.
  Asserted before the fit: D's three start sets equal C's, split by
  split.
- The test split. No corpus's test split has been claimed (A, B and C
  carry no claim). D's is claimed once, after the gate, for the vector
  the gate keeps, and for none if it keeps the head.
- Research question: does the head's evaluation, refitted on its own
  games, predict them better, and does that refit play better (BAS-E71)?
- Fit: BAS-O19 as amended (Amendment 1): `tools/texel/fit.py --stages
  linear,polish` from the head's compiled header, `--k-mode phase`, `lr`
  0.5, `epochs` 20,000, `patience` 50, `min_delta` 1e-6, no
  regularisation, `surface_rebuild_v1.tsv`. K is linear in the phase,
  fitted once on D's validation at the seed and frozen. The material
  gauge is re-levelled at the bake. The 59 knobs stay at the head's
  values: the 22 of king danger and `SpaceWeight` at C.6's, the 36 of
  the imbalance pinned at C.3.4's (the parent's 2026-12-04 decision).
  Of C.6's 53 tuned coordinates, 23 are those knobs (stage
  `kingsafety`, which this fit does not run) and 30 are not slots of
  the surface (the phase limits, the lazy thresholds, the complexity and
  scale terms, the pawnless and driving terms); all keep their tuned
  values.
- Reported beside it: the head's loss on D at D's K pair and at C's pair
  (`K_eg` 3.1886, `K_mg` 1.115073); R on D at D's K.
- The pre-game check (`tools/texel/pregame_check.py --run`), proven live
  on 2026-12-06 by reproducing Amendment 2's two tables of
  `analysis/c36_own_forms_2026-11-26.md` line for line from the tuner's
  dumps (`tools/results/c71/proof/amend2/`).
- Interactions: every linear slot; the search's frozen margins and C.6's
  tuned coordinates read the score's scale, which the frozen K and the
  re-levelled gauge protect; the endgame layer is outside the fit.
- Competing hypotheses: the head is already near D's optimum, since R
  was fitted on games of a nearby function and C.6 moved no
  linear slot; or C.6's constants and the head's own
  play move the linear optimum, and the refit gains.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-06

Implementation's (Opus); research may add its own by amendment before
the fit, never after.

- The refit lowers D's validation loss against the head at D's frozen K
  by 0.10%, with an 80% band of 0.03% to 0.40%. R moved 0.134% on C,
  and a second cycle is expected smaller (Rarog's +11.0, then +6.7).
- D's K pair is within 10% of C's in both halves: 0.75.
- Marginal piece values within ±15% of the head's in every phase band:
  0.9.
- The pre-game check passes, no phase band or class losing wholly below
  zero: 0.45. R itself lost at phases 0 and 1.

#### Registered rule

- Stop before games if a piece value leaves the ±15% band in any phase
  band; that is a consultation with research.
- The pre-game check runs on the refit before any game. A phase band or
  ending class that loses with its whole interval below 0 goes to
  research before the SPRT, with the tables.
- Otherwise the refit goes to BAS-E71. One run, never extended or re-run
  on the same corpus and commit.

#### AMENDMENT 1 — 2026-12-06, research (Fable), before D's rows exist

Recorded by implementation from research's ruling; zero games of
research's own. Its read of D's first 4,366 games of slice 00 against C's
and A's games from the same starts (train starts only, 3,952 pairs) is
in `tools/results/c71/research-dependence/` (`SHA256SUMS` there).

- **Measured.** The result correlation by start is C–D 0.266 (SE about
  0.015) and A–C 0.227 on the same starts (0.231 on all 48,299
  validation starts): the start's own value is nearly all of it, the
  engines' closeness adds about 0.03. The games part at once: shared
  prefix median 1 ply, mean 1.5; 1.4% share 10 plies or more; 14 of
  3,952 identical. 3.3% of D's sampled rows were also sampled in C,
  mostly the start itself; 92.4% of D's sampled positions never occur in
  C's game.
- **Books: the reuse stands.** A shared book costs no position
  diversity; its only cost is a label dependence of at most 0.27 between
  the two games of a start, so C and D pooled are worth at least
  2 / 1.27 = 1.57 corpora, not 2.
  - Any read or fit that pools C and D takes the start as its unit (a
    bootstrap over `start_id`, never `game_id`) and counts the pool as
    about 1.6 corpora.
  - The next corpus (C.7.5's, or an extension C.7.2 asks for) uses a
    new disjoint book, which needs the maintainer's leave for `A:`. A
    note for the close, not a PLAN edit now.
- **The test split: not claimed here.** This replaces "D's is claimed
  once, after the gate" above. The verdict is the SPRT, a test loss
  decides nothing, and `claim_test.py` allows one claim a corpus. C.7.4
  needs a test split no selection has read over C and D on these
  starts; C.7.2 registers that claim. "A new untouched test split" is
  met by D's split existing and staying unread.
- **The refit as registered**, and BAS-O19's proofs kept in the record:
  `--verify` exact on D's validation at the seed and at the bake, and the
  played hash identical through the re-level and the bake.
- **Pre-game flags** are not pre-authorised: a flagged band or class
  goes to research with the tables before the SPRT. Research's prior: a
  flag of R's size in R's places does not hold; a second loss at phases
  0–1 on top of R's is a trend to read first.

**Research's prediction, frozen 2026-12-06** (implementation's above
stands beside it):
- The refit lowers D's validation loss by 0.05%, 80% band 0.015% to
  0.15%.
- D's K pair within 6% of C's in both halves: 0.8.
- Marginal piece values within ±5% of the head's in every band: 0.85.
- The pre-game check flags at least one band or class: 0.6, most likely
  phases 0–1.
