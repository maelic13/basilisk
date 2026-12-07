# BAS-O25

**BAS-O25 — C.7.4: the network read, the head's evaluation against Stockfish 19's expected score by relational family; locating only**

- Date / owner / category: registered 2026-12-07, before the instrument
  exists; maintainer-run labelling, agent-read; evaluation/HCE,
  observation. Zero games.
- Source revision: the head after C.6, `bench 13` 3,781,256. The tuner is
  built at the head with C.7.3's dumps; its hash is recorded before the
  read.
- Decided by the maintainer on 2026-12-07 (C.7.2's opening): a network
  may serve as a measuring instrument here, to locate forms. It labels
  no corpus and accepts nothing.
- Research question: where, by relational family, does the head's
  evaluation differ from a strong evaluator's reading of the same
  positions, and does that point at a family beyond the ten of
  `analysis/c72_relational_forms_2026-12-07.md` §5?
- Hypothesis, interactions and competing hypotheses: the packet's §3 and
  §6.
- Design, the reading and its limits: the packet's §7, frozen in the
  commit that adds this file.

#### CONDITIONS

- Rows: 200,000 train rows of corpora C and D
  (`tools/texel/data/corpusC/rows`, `tools/texel/data/corpusD/rows`), one
  from each corpus's game for each of 100,000 train starts, drawn by a
  seeded hash of the start (seed 720025). No validation or test row.
- Reference: Stockfish 19's release binary,
  `D:/chess/engines/stockfish/stockfish-19-windows-x86-64-universal.exe`
  (hash recorded by C.7.3), 1T, Hash 16, a new game a position, 200,000
  nodes, `UCI_ShowWDL` on. The label is its expected score from White's
  side at the last iteration.
- The labels are written to `tools/results/c74-netread/` and nowhere
  else. No rows file gains a column, and no fit reads them.
- The reading: r = the reference's expected score less σ(K × the head's
  played score), K as BAS-O26 freezes it. By family, the share of r's
  variance a ridge regression on the family's tail-weighted features
  explains out of fold, five folds by start, with an interval from a
  bootstrap over starts (2,000 resamples, seed 720025). Beside it, r's
  mean square by phase band and by the pre-game check's ending classes.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-07

Research's (the packet's §12).

- The ten families together explain 3% of r's variance out of fold, 80%
  band 1% to 8%.
- The family that explains most is F2 or F4: 0.5.
- The network's order agrees with BAS-O26's Δ, a rank correlation of 0.5
  or more over the ten: 0.5.
- Research proposes at least one family beyond the ten: 0.4.

#### Registered rule

- The read orders the ten families, and the order is recorded before
  BAS-O26 is read.
- Research may name families beyond the ten in one numbered amendment of
  the packet, at most four, before BAS-O26 runs. A proposed family's
  index is written in words first, in whole chess units, and is never
  moved to fit r.
- The read admits no family and drops none, sets no cell limit or
  grouping, and supplies no value.
- One labelling run and one read. Neither is extended or repeated on the
  same sample.

#### RESULT — append after exposure
