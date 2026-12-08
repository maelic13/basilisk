# BAS-E72

**BAS-E72 — C.7.6's gate: the head with the admitted relational forms against the head, release against release; the instrument is the maintainer's choice of three**

- Date / owner / category: registered 2026-12-07 as a design, before any
  instrument, fit or candidate exists; maintainer-run; evaluation, new
  forms. **It runs only if BAS-O26 admits a cluster**, and not before
  the maintainer has chosen its instrument below.
- Base: the head after C.6, `bench 13` 3,781,256.
- Candidate: the head with the admitted families' slots at the values
  C.7.6 fits on corpora C and D, every existing value held
  (`analysis/c72_relational_forms_2026-12-07.md` §4 and §9). Its hash and
  `bench 13` are recorded in the pre-game record.
- Both: clean final-PGO PEXT release builds, one compiler, manifests
  clean.
- Research question: do the admitted relational forms, at their fitted
  values and their cost in time, play better than the head?
- Interacting mechanisms: the terms each family overlaps (the packet's
  §5); the lazy thresholds, fitted to the head's scale; for F1 and F9,
  every margin the search compares a static evaluation with.
- Competing hypotheses: the static gain is real and the search already
  resolves what the table says (BAS-E68's lesson); or the cost in time
  eats a real gain.

#### CONDITIONS

- Colosseum CLI through `tools/colosseum.ps1`, `3+0.03`, margin 20 ms,
  1T, Hash 64, `UHO_Lichess_4852_v1.epd` in random order, paired and
  colour-reversed, no adjudication, no tablebases, seed 720072, the run
  file's fault policy. Nothing else runs on the host.
- **The instrument, one of three, chosen by the maintainer before any
  game** (the packet's §10; the chance each keeps a cluster of a given
  true worth, from `tools/results/c72/gate_options.py`):

  | Option | Longest | True 0 | +2 Elo | +3 | +5 |
  |---|---:|---:|---:|---:|---:|
  | 1. Fixed 8,000 pairs, kept when the 95% lower bound is above 0 | 2.7 h | 5% | 37% | 62% | 95% |
  | 2. SPRT `[0,5]` nElo, cap 10,000 pairs | 3.3 h | 2% | 25% | 51% | 92% |
  | 3. Fixed 6,000 pairs, same rule as 1 | 2.0 h | 5% | 30% | 52% | 88% |

  Research's pick is option 1. `[0,10]` with a cap of 5,000 pairs was
  offered earlier and is not approved. The choice is recorded here as an
  amendment before the candidate is built; no option changes after a
  game.
- **Pre-game checks**, each a hold if it fails:
  - C.7.6's test-split read (the packet's §9): a lower bound at or under
    zero goes to research;
  - `tools/texel/pregame_check.py` on the fit: a band or class losing
    with its whole interval below 0 goes to research;
  - release CTest green at the candidate; `test_endgames --conversion`
    24 of 24; the lazy-exit audit beside the head's;
  - the cost in pooled nodes a second, read with the maintainer's leave:
    over 1.0% goes to research;
  - the C.2.7 endgame bracket, both arms at 21,000, 64,000 and 190,000
    nodes, read as the packet's §11 says.
- **The standing endgame audit** (PLAN §2): both arms' games, before the
  verdict is recorded.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-07

Research's, conditional on an admitted cluster (the packet's §12).

- +3.5 Elo net of its time cost, 80% band −1 to +8.
- Kept under option 1: 0.55.
- The standing audit flags a family against the candidate: 0.15.
- Most likely failure mode: the static gain is real and the search
  already resolved what the table says.

#### Registered rule

- **Fixed match (options 1 and 3):** kept when the one-sided 95% lower
  bound of the Elo estimate, from the match's own pentanomial, is above
  0, with no hold. Otherwise not kept.
- **SPRT (option 2):** kept at H1 with no hold. H0 or the cap: not kept.
- **Kept:** the switch's default flips, the bake stays, its `bench 13`
  becomes the fingerprint, and C.7.7 runs a cycle from the new head.
- **Not kept:** the switch stays off, the head's fingerprint stands, and
  C.7.7 closes without a run.
- A flagged family, or a retry trigger that fires, goes to research
  before the verdict is recorded.
- One run. Never extended, replaced or re-scored.

#### AMENDMENT 1 — 2026-12-08, clerical, before any instrument, fit or candidate

The maintainer chose the instrument on 2026-12-07: **option 1**, a fixed
8,000 pairs, kept when the one-sided 95% lower bound of the Elo estimate
is above 0 with no hold. Options 2 and 3 are not used. The candidate's
families may include F11 to F15 of the packet's Amendment 2.

#### AMENDMENT 2 — 2026-12-08, clerical, after the independent review

- A fixed match in place of the SPRT bracket departs from PLAN §2 rule 5
  and `agents/measurement.md`. The maintainer granted it for this gate
  on 2026-12-07.
- The bound is one-sided 95%. Concurrency is PLAN's rule 7; at 14 the
  match takes about 2.9 hours. C.7.6 prepares the run file.
- The test-split read's bound is the change less 1.645 bootstrap
  standard deviations over starts (2,000 resamples, seed 720027).
- The pre-game check runs once on each corpus's validation.
- The bracket's two-arm reading and its definition of a failure are
  written as an amendment at C.7.4's close if a cluster is admitted.

#### AMENDMENT 3 — 2026-12-08, research, after BAS-O26's screen and its review, before the candidate is built

The packet's Amendments 8 to 10. Substantive only where a hold gains a
line; the gate, its length and its rule do not change.

- **The candidate:** the five admitted tables (F6, F10, F11, F12, F15)
  behind `EVAL_RELATIONAL`, fitted on game results with every existing
  value held, against the head with the option off.
- **The pre-game check's line:** on each corpus's validation the
  candidate's "all" row gains 8.0e-5 or more over the head. Under it
  goes to research.
- **The lazy-exit audit's limit**, on C's validation, where the head
  reads 4 sign flips and 686 margin crossings in 34,958 exits: at most
  10 sign flips, and margin crossings at most 2.9% of the candidate's
  exits. Over either goes to research.
- **The bracket's reading** is the packet's A8.4 as Amendment 10
  restates it: a failure is an `outcome` other than `mated`; a position
  fails at two budgets or more; the holds are an anomaly or a malformed
  record in the candidate, the exact one-sided sign test under 0.05,
  and a clean `fifty_move` or `ply_limit` at two budgets or more where
  the base mates at all three.
- The registered prediction stands as written.

#### AMENDMENT 4 — 2026-12-08, implementation, the cost read made exact, before any timing

The hold is unchanged: a cost over 1.0% goes to research. Research ruled
on 2026-12-08 that it is read before the fit, on the tables at 0, where
both arms search the same tree and the difference is the code's cost
alone. The maintainer's leave for the speed read is from 2026-12-07.

- **Arms:** one source, `854d790`, `EVAL_RELATIONAL` off (the head) and
  on, a pool of four final-PGO PEXT builds each (`tools/nps_pool.ps1`),
  every build at `bench 13` 3,781,256.
- **Read:** `tools/nps_read.ps1 -NoRegression`, all six cycles whatever
  step 1 says (`-Extend -Force`), so that the figure held against 1.0%
  is the six-cycle one. Nothing else runs on the host.
- **The figure** is the estimate of the change over the six cycles; its
  interval is printed beside it and decides nothing. A loss over 1.0% is
  the hold.
- A disturbed read by PROCESS's own rule is repeated once, and that is
  recorded. A read is not repeated for its value.

#### THE COST READ — 2026-12-08: a hold

**The tables at 0 cost 2.07%, 95% interval [1.86%, 2.27%], over the 1.0%.
The work goes to research, and no fit has run.** Read as Amendment 4 says
(`tools/results/c76/nps`, `nps_read.log` beside it).

| Arm | Mean of build medians | The four builds |
|---|---:|---|
| the head, the option off | 2.4090M nodes a second | 2.413, 2.408, 2.408, 2.406 |
| the tables on, every value 0 | 2.3592M | 2.358, 2.357, 2.363, 2.359 |

- About 8.8 ns a node, against A3.4's budget of 5.0 and the build's
  own estimate of 5.4.
- Six cycles, none disturbed; step 1 read the same, 2.04%. The builds of
  an arm agree within 0.3%, and the arms' ranges do not meet.
- Every build benches 3,781,256, so both arms searched the same tree.

#### AMENDMENT 5 — 2026-12-08, research, the ruling on the cost hold, before the rewrite exists

The packet's Amendment 14. The 1.0% line and the candidate's function
do not change.

- **One behaviour-neutral rewrite** of how the tables are summed, with
  the same function proved (the build's ten items, its four broken
  builds, and the served hash at one fixed random vector equal to
  `854d790`'s), and reviewed by the separate session before any timing.
- **One new read** of the rewritten code: the method of Amendment 4,
  the tables at 0 against the head. Its result stands.
- At or under 1.0% the fit runs. Over 1.0% the work stops and goes to
  the maintainer: no second rewrite and no third read.

#### THE SECOND COST READ — 2026-12-08: over the line, and the work stops

**The rewritten tables at 0 cost 2.46%, 95% interval [2.26%, 2.65%], over
the 1.0%.** By Amendment 5 the work stops and goes to the maintainer: no
second rewrite, no third read, and no fit has run. Read as Amendment 4
says (`tools/results/c76/nps-rewrite`, `nps_read_rewrite.log` beside it).

| Arm, `5fa93ad` | Mean of build medians | The four builds |
|---|---:|---|
| the head, the option off | 2.4098M nodes a second | 2.411, 2.411, 2.410, 2.408 |
| the tables on, every value 0 | 2.3506M | 2.348, 2.353, 2.348, 2.354 |

- About 10.5 ns a node, against a budget of 5.0 and 8.8 before the
  rewrite. Six cycles, none disturbed.
- **The rewrite did not help, and the reading is worse than the first.**
  The intervals of the two reads, [1.86%, 2.27%] and [2.26%, 2.65%],
  barely touch. The arms without the tables read alike in both, 2.4090M
  and 2.4098M.
- Fewer table reads a node (5.4 to about 3.8, by the counts) did not buy
  speed, so the count of reads does not explain the cost. What does has
  not been measured: no profile of the rewritten code was taken, by the
  ruling's order.

#### AMENDMENT 6 — 2026-12-08, the maintainer's decision on the cost hold, before any fit or game

Substantive. Both cost reads are over the registered 1.0% (2.07% and,
after one rewrite, 2.46%), and by Amendment 5 the work went to the
maintainer. Asked the same day whether to waive the line for this
cluster and let the gate decide, the maintainer answered **"Run the
gate"**.

- **The cost hold is waived for this cluster, by the maintainer.** No
  other hold changes, and the gate's length and rule do not change.
- **The candidate's code** is the first build's (`854d790`), which read
  2.07%; the rewrite is reverted. Research's ruling: the rewrite was no
  faster.
- **What the waiver costs the gate:** at PLAN's price 2.07% is about 3
  Elo the tables must earn back, against the 1.5 the registered
  prediction assumed. The prediction is not rewritten; on its own
  figures the expected net falls to about +2.
- A kept cluster carries its cost to a speed leaf afterwards.

#### RESULT — append after exposure
