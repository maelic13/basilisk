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
