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

#### AMENDMENT 1 — 2026-12-08, research, before the instrument exists and before any label

Substantive: a second sample and a second column. The registered sample,
reading, prediction and rule above stand and are scored as written.
Design: the packet's Amendment 2, §A2.3.

- **Rows added:** S2, 800,000 further train rows, two from each corpus's
  game for each of 200,000 other train starts, by the same seeded hash,
  at 25,000 nodes, labelled in the same run. 400,000 rows of 100,000
  starts if the dry run's node rate projects the two samples past 120
  minutes.
- **The label column.** For each of the fifteen families of the packet's
  §5 and §A2.2, and for all together: the family's table fitted to the
  reference's expected score on S1 and S2, then scored out of fold on the
  **game result** with one fitted scale. Δ_teacher is the head's result
  loss less that; interval by a bootstrap over starts, 2,000 resamples,
  seed 720025.
- **Rule added.** After BAS-O26: a family that fails the screen and
  reads Δ_teacher at or above its line, with a lower bound above zero at
  one-sided 0.025 / m, is **label-limited**; one that fails both is
  **empty for results**. The fifteen together are read the same way
  against 8.0e-5. A label-limited family is recorded for the maintainer
  and nothing is built from it.
- **Limits.** The column admits and drops nothing. A teacher-fitted
  table is never a value, a seed, a prior or a start of any fit, and is
  written under `tools/results/c74-netread/` only.
- **Predictions, made 2026-12-08:** the fifteen together read Δ_teacher
  of 8.0e-5 or more: 0.6. At least two families label-limited: 0.5. The
  surface as a whole label-limited: 0.45. Falsifier of the packet's H3:
  a joint Δ_teacher under 4.0e-5.

#### AMENDMENT 2 — 2026-12-08, research, after the independent review and before any label

Substantive; the packet's Amendment 3, §A3.7.

- r is taken over a baseline: a scale on the head's score and a
  side-to-move intercept, each by eight phase bands.
- A joint regression of all families is read beside the one a family.
  The ridge is chosen out of fold from the packet's grid.
- **A live control before any family:** with `KingProtector` set to 0 on
  the head's side, its feature explains a share of r whose bound is
  above zero. If not, the read returns to research.
- The label column's statistic is a net over the family's control,
  fitted to the same label.
- Most likely failure: a difference of scale between a search and a
  static score that the baseline does not remove. Falsifier of the
  instrument: a failed live control.
- No slice of r beyond the registered tables is computed before the
  amendment that names families.

#### AMENDMENT 3 — 2026-12-08, research, after the delta review and before any label

The packet's Amendment 5.

- **Order.** The labelling run; the registered reading of r behind its
  live control; any amendment naming families; BAS-O26's screen and its
  recorded result; only then the label column.
- The column's baseline is by phase band and by sample. Its own live
  control: `KingProtector` removed, fitted to the label and scored on
  results, must read above zero. The joint reading's bound is at
  one-sided 0.025.
- A family that fails both is recorded as **not shown label-limited at
  this sample**, with Δ_teacher and its interval.
- A table's file states its target, and every reader on the result side
  refuses a table whose target is not the game result.
- F13 and F14 are not read until the maintainer rules on them.

#### AMENDMENT 4 — 2026-12-08, research, answering Return 2, before any label

The packet's Amendment 7. r's baseline gains a White intercept in each
phase band; the label column carries a free constant for White in both
arms. The regression's features are multiplied by the slope of the
expected score at the baseline, so the ridge's grid is in slot units.

#### THE LABELLING RUN — started 2026-12-08

- **The sample** (`tools/results/c74-netread/sample.csv`, SHA-256
  4F47F0A8…BB4D): S1 is 200,000 rows of 100,000 starts, S2 800,000 rows
  of 200,000 others. Every row was checked against the corpus files: 0
  mismatches, and no start in both samples.
- **The reference** is Stockfish 19's release binary, SHA-256
  45BC8E4969147DB9C2EB533810637994619BFF0EACC81CCFD9854394901BCBD0.
- **S2 keeps its 800,000 rows.** The registered dry run of 200
  positions is mostly the engines' start-up and projects 289 minutes.
  One of 16,000 positions projects 86 (75 and 318 positions a second),
  under the rule's 120.
- 200 positions searched twice gave the same label each time.

#### RESULT — append after exposure

**The labelling run, 2026-12-08.** Finished in 83 minutes: 1,000,000
labels, `labels.csv` SHA-256
B0B0E1187FA98C8111C1963051127C2D406958D58862BD50EAA8C8F37AE310BD.

**The reading of r, 2026-12-08, before BAS-O26 is read** (the tools at
`79a7060`; `tools/results/c74-netread/read.txt` and `read.json`). 200,000
rows of 100,000 starts. F13 and F14 are held and not read.

- **The live control passes:** with `KingProtector` at 0 its feature
  explains 0.458% of r, 95% interval [0.379%, 0.537%].
- r's mean square is 0.042895 over the head and 0.041076 over the
  baseline.

| Family | Free slots | Prior | Share of r, out of fold | 95% interval |
|---|---:|---:|---:|---|
| F11 pawn pairs, own, by file | 376 | 1e-9 | 0.4396% | [0.3615%, 0.5177%] |
| F12 pawn pairs, enemy, by file | 352 | 1e-9 | 0.3278% | [0.2568%, 0.3988%] |
| F4 king and own pawns | 68 | 1e-9 | 0.2797% | [0.2158%, 0.3436%] |
| F2 pawn pairs, own | 104 | 1e-9 | 0.2779% | [0.2132%, 0.3426%] |
| F3 pawn pairs, enemy | 76 | 1e-9 | 0.1752% | [0.1211%, 0.2292%] |
| F8 pieces and the enemy king | 64 | 1e-9 | 0.0935% | [0.0536%, 0.1333%] |
| F10 passer's blocker | 40 | 1e-10 | 0.0499% | [0.0184%, 0.0814%] |
| F15 queenless square tables | 556 | 1e-8 | 0.0396% | [0.0226%, 0.0566%] |
| F5 king and enemy pawns | 62 | 1e-9 | 0.0262% | [0.0004%, 0.0520%] |
| F7 pieces and the own king | 64 | 1e-8 | 0.0181% | [0.0017%, 0.0345%] |
| F6 queenless mobility | 74 | 1e-11 | 0.0100% | [-0.0196%, 0.0397%] |
| F9 opposition | 50 | 1e-8 | 0.0045% | [-0.0006%, 0.0096%] |
| F1 tempo by material | 1 | 1e-6 | -0.0001% | [-0.0003%, 0.0000%] |
| the thirteen together | 1,887 | 1e-9 | 1.2822% | [1.1401%, 1.4243%] |

r's mean square over the baseline, by phase and by class:

| Phase | Rows | Mean square | Class | Rows | Mean square |
|---|---:|---:|---|---:|---:|
| 20-24 | 40,915 | 0.054035 | pawns only | 8,888 | 0.037320 |
| 15-19 | 30,816 | 0.063268 | one minor | 8,176 | 0.019476 |
| 10-14 | 35,548 | 0.045139 | B v B, opposite | 3,777 | 0.024396 |
| 5-9 | 39,035 | 0.026155 | B v B, same | 2,171 | 0.032915 |
| 2-4 | 36,622 | 0.025618 | minor v minor, other | 8,177 | 0.032173 |
| 0-1 | 17,064 | 0.028771 | phase 2, other | 4,620 | 0.021453 |
| | | | R v R | 8,801 | 0.028259 |
| | | | phase 3-4, other | 9,076 | 0.018033 |
| | | | phase 5-8 | 33,823 | 0.024962 |
| | | | phase 9-14 | 40,760 | 0.043701 |

The classes' last two bands are the phase table's 15-19 and 20-24.

**Rank agreement with BAS-O26**, computed after the screen: the order of
the shares and of the nets correlates at 0.83 over the ten (0.79 over the
thirteen), against the predicted 0.5 or more. On the gains without a
control it is 0.81 and 0.81.

**The label column, 2026-12-08, after BAS-O26's result was recorded**
(`45b38d2`; `tools/results/c74-netread/column.txt` and `column.json`).
1,000,000 labelled rows of 300,000 starts: each family fitted to the
label over its control, and scored on the game result. Every number is
in units of 1e-5. The bound is at one-sided 0.025 / 15, the joint one at
0.025.

- **The live control passes:** `KingProtector` removed reads +23.6
  [+21.1, +26.2].
- **The null reads nothing:** F2 shuffled, −0.002 [−0.004, +0.001].

| Family | Net on results, fitted to the label | 95% interval | Bound | Line | Reading |
|---|---:|---|---:|---:|---|
| F1 tempo by material | +0.34 | [+0.19, +0.48] | +0.12 | 2.0 | not shown label-limited at this sample |
| F2 pawn pairs, own | +5.22 | [+4.15, +6.30] | +3.61 | 2.0 | visible in results |
| F3 pawn pairs, enemy | +1.88 | [+1.26, +2.51] | +0.94 | 2.0 | visible in results |
| F4 king and own pawns | +8.54 | [+7.26, +9.83] | +6.62 | 4.0 | visible in results |
| F5 king and enemy pawns | +3.74 | [+2.97, +4.52] | +2.58 | 4.0 | visible in results |
| F6 queenless mobility | +0.49 | [+0.09, +0.89] | -0.11 | 2.0 | visible in results |
| F7 pieces and the own king | +0.44 | [+0.11, +0.77] | -0.05 | 4.0 | not shown label-limited at this sample |
| F8 pieces and the enemy king | +1.61 | [+1.00, +2.22] | +0.70 | 4.0 | not shown label-limited at this sample |
| F9 opposition | +0.00 | [-0.00, +0.01] | -0.01 | 2.0 | not shown label-limited at this sample |
| F10 passer's blocker | +2.83 | [+2.00, +3.66] | +1.59 | 2.0 | visible in results |
| F11 pawn pairs, own, by file | +9.73 | [+7.91, +11.60] | +7.01 | 2.0 | visible in results |
| F12 pawn pairs, enemy, by file | +6.03 | [+4.67, +7.40] | +3.99 | 2.0 | visible in results |
| F15 queenless square tables | +7.55 | [+6.22, +8.87] | +5.57 | 4.0 | visible in results |
| all thirteen | +6.53 | [+5.52, +7.54] | +5.52 | 8.0 | visible in results |

- **No family is label-limited.** The nine that pass the screen are
  visible in results. The four that fail it, F1, F7, F8 and F9, are not
  shown label-limited at this sample.
- **The predictions.** The fifteen together at 8.0 or more: missed, the
  thirteen read +6.53. At least two families label-limited: missed, none
  is. The surface as a whole label-limited: no, it passes the screen. H3's
  falsifier, a joint reading under 4.0, did not fire.
- The joint reading is under F11's alone. Both are fitted to the label on
  one seventh of the screen's rows, and the joint table has 1,887 slots.
- Nothing is built from a table fitted to the label.

**F13 and F14, read apart, 2026-12-08** (the packet's Amendment 15;
`tools/results/c76/wings/netread/read.json`). The reading of r was run
again with the two families added, on the same sample and labels. The
thirteen recorded shares, the live control and the baseline come out the
same (`shares.py` there). S1, out of fold, as above.

| Family | Free slots | Prior | Share of r, out of fold | 95% interval |
|---|---:|---:|---:|---|
| F14 pieces by the enemy king's wing | 252 | 1e-8 | 0.0504% | [0.0314%, 0.0695%] |
| F13 pieces by the own king's wing | 252 | 1e-8 | 0.0246% | [0.0084%, 0.0409%] |

Both fail BAS-O26's line. Their label column follows.

**Their label column, 2026-12-08, after the net was recorded**
(`tools/results/c76/wings/column_apart.py`, `column.json`): the column's
own functions on the same 1,000,000 rows. The live control, the null and
F10's recorded line come out the same. Units of 1e-5.

| Family | Net on results, fitted to the label | 95% interval | Bound | Line | Reading |
|---|---:|---|---:|---:|---|
| F13 pieces by the own king's wing | +0.12 | [-0.29, +0.53] | -0.49 | 4.0 | not shown label-limited at this sample |
| F14 pieces by the enemy king's wing | +0.82 | [+0.19, +1.45] | -0.13 | 4.0 | not shown label-limited at this sample |
