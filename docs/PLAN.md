# Basilisk development plan

This is the forward roadmap. It says what will be done, in what order, why,
and what decides each step. It does not record history: completed work lives
in [HISTORY.md](HISTORY.md), measured evidence in
[EXPERIMENTS.md](EXPERIMENTS.md), procedures in [PROCESS.md](PROCESS.md),
engine invariants in [DESIGN.md](DESIGN.md), and a one-page overview,
whose step list is generated from this file, in [GUIDE.md](../GUIDE.md). The Phase-15 roadmap this replaces is
archived verbatim at
[docs/archive/PLAN-2026-09-28.md](archive/PLAN-2026-09-28.md), and the
Phases 5–14 roadmap before it at
[docs/archive/PLAN-2026-09-09.md](archive/PLAN-2026-09-09.md);
HISTORY's number map resolves every retired identifier.

Rewritten 2026-09-28 on the model of Rarog's roadmap. Rarog rebuilt its
search as a donor-shaped architecture, cluster by cluster, and moved from
3001 to 3233 in the maintainer's pool in the fifteen days from its B.0
investigation (2026-09-13) to RAR-M63 (2026-09-28). This plan adopts that
method and its order of steps, with Stockfish as the donor. Phases are
lettered (A–G) so that no new identifier collides with a retired number, and
a step that is the same step as Rarog's carries the same identifier: Basilisk
B.3 is the analogue of Rarog B.3.

**The plan depends on no later state of the Rarog repository.** Everything it
uses from Rarog is pinned at Rarog commit `015bccae`
([docs/reference/README.md](reference/README.md) says where the commit is and
how to read it): the documents, the evidence cited as `RAR-*`, the tools to
port and the worked examples. The evidence the plan relies on is also
imported into Basilisk's own ledger (BAS-X30–BAS-X34). "The snapshot" below
means Rarog at that commit; a verbatim copy of it was kept under
`docs/reference/rarog/` until 2026-11-25.

## 1. Objective and gates

**Objective.** Make Basilisk the strongest engine we can build, in two
stages (maintainer decision 2026-09-28: Rarog's targets):

1. **Classical stage.** With the hand-crafted evaluation, beat the strongest
   HCE-era engines in the maintainer's own pool: **Critter 1.6a, Houdini 3,
   Rybka 4.1 and Fritz 16**.
   - The aim, beyond that gate (maintainer, 2026-11-17, after B.11.1 beat
     all four): Basilisk is to become the **strongest hand-crafted-evaluation
     engine in the world** before the NNUE stage. That may not work out,
     and the E.2 gate stays the requirement.
   - The aim is read in the HCE frontier field (B.11.5). Its likely leader
     is Stockfish 16 with `Use NNUE=false`, the last Stockfish release
     with a classical evaluation, which no rating list carries; so the
     field is measured, not looked up.
   - **The target before NNUE** (maintainer, 2026-11-18; the maintainer may
     change it later): Stockfish 16 with `Use NNUE=false`. BAS-M18
     measured it as the field's leader, at 3604 on the pool's scale.
     - Basilisk is to get as close to it as possible, and to beat it if it
       can.
     - The meter is the gap to it, read head to head and in the field. At
       B.11.1's head that gap is 202, and −193 head to head.
       After C.2.8's refit it is −120.0 head to head (BAS-M24); after
       C.3.5's rebuild flip it is −39.8 head to head (BAS-M27); after
       C.3.6's refit it is −28.4 (BAS-M31), and +33.2 when both engines
       search the same nodes a move. With the evaluation frozen (C.9) it is
       −15.6 head to head (BAS-M36) and 2.5 in the field (BAS-M37).
   - **First place is read against two engines** (maintainer, 2026-12-19):
     Rarog's strongest build of the day and Stockfish 16 HCE, head to head.
     BAS-M44 reads the other nine of the field beaten, each with its
     interval above zero: Sirius, Stockfish 11, Berserk 4.7.0, Weiss,
     Houdini 6.03, Ethereal 14.40, Komodo 14.1, Lynx and Clockwork. One
     returns only with a newer hand-crafted version shown to stand near
     the first three.
     - Where it stands: Rarog leads 1.12.0 by 20.0 ± 9.6 in 2,000 games
       (RAR-M99), and 1.12.0 reads 11.3 [+0.9, +22.4] above Stockfish 16
       HCE in the field (BAS-M44). Neither is settled for the head, which
       has D.1's clock.
     - A claim needs both matches at `3+0.03` and `10+0.1`, and at four
       threads, and one match against the last classical Stockfish master
       (E.1).
2. **NNUE stage.** Train networks on Basilisk's own data only, then reach the
   **CCRL top 100**, and later the top 50.

**The classical target gate (E.2).** Colosseum rating tournament, the
maintainer's fixed pool with Houdini 3 added, `3+0.03`, UHO book, no
adjudication, at least 400 games per pair, measured **both at 1 thread and at
4 threads**. The gate is met when Basilisk's head-to-head score against each
of the four named engines is at or above 50% at 1T and at 4T, with the 95%
interval of the pooled four-engine score excluding a loss. Ratings inside
that pool are relative; CCRL numbers do not transfer to this control.

**The NNUE target gate (F.10).** A CCRL 40/15 or Blitz list rating inside the
top 100, established by CCRL's own testing after a public release.

### Where we start (measured)

| Fact | Value | Source |
|---|---|---|
| Release | **1.10.1** (2026-09-27), bench-identical to 1.10.0: `bench 13` **14,978,465**, CTest 12/12 release and sanitizer. 1.10.0 was accepted at **+19.18 ± 6.76 Elo** over 1.9.3 at `3+0.03` 1T | BAS-E55; HISTORY |
| Pool, `3+0.03` 1T | On the Super Rating Tournament's scale (42 engines, 200 games per pair, no adjudication, 2026-09-15), 1.10.0 rates **2994**, which 1.10.1 carries, against Houdini 3 3287, Critter 1.6a 3192, Fritz 16 3173 and Rybka 4.1 3111: rating gaps of **−293, −198, −179 and −117**. Direct 1.10.0 records are **15-26-159, 25-35-140, 25-45-130 and 44-38-118** respectively, 200 games per pair. Rarog's twelve-engine pool of 2026-09-11 (600 games per pair) read the same order: 1.10.0 at 3012 against Houdini 3 3277, Critter 1.6a 3197, Fritz 16 3165 and Rybka 4 3102 | BAS-X34; BAS-M08 |
| Pool, 4T | 1.10.1 performs at **3040** [3026, 3054] at 4T against the same four targets and Rarog 2.4.0, priced at their 1T ratings (400 games each, no adjudication): Houdini 3 **−203**, Critter 1.6a **−129**, Fritz 16 **−177**, Rybka 4.1 **−56**, Rarog 2.4.0 **+14**. Rarog 2.5.0 scores **+312** against it. Played unpinned: a four-thread read now is sibling-free, one logical CPU per physical core (BAS-X41) | BAS-M11; BAS-M12 |
| Sibling | Rarog 2.5.0-dev, after its search clusters 1 and 2, rates **3233** and scores **+200** against Basilisk 1.10.1 | BAS-X34 |
| Search deficit | On 1.10.1, the same search driving Basilisk's 1.10.1 HCE beats native 1.10.1 by **+312.6 ± 17.8** (paired, 3,000 games, equal time, no adjudication; BAS-O05). Earlier, classical Stockfish `9587eeeb`'s search driving Basilisk's own 1.9.3 HCE beat native 1.9.3 by **+322.7 ± 36**, while searching fewer nodes per move at lower NPS (round robin, 400 games per pair, logistic estimate, no adjudication). At equal time the oracle completes 25.2 plies at EBF 1.61 against Basilisk's 15.6 at 2.20; at 300k nodes 32.88 plies against 21.47, **98.4%** of that width attributable to search | BAS-O05, BAS-O01, BAS-O03, BAS-O04 |
| Evaluation deficit | Classical Stockfish's HCE beats Basilisk's by **+232.8 ± 32** under the identical search; full classical Stockfish beat 1.9.3 by +516 | BAS-O02 |
| How the search was attacked before | One mechanism at a time against a tuned optimum: reduction magnitude (BAS-S13–S15, all refuted before games), check-move depth (BAS-S16, −3.48 ± 3.32), check-extension removal (BAS-S08, −10.17 ± 6.52) | EXPERIMENTS §3 |
| Speed | Basilisk's own pooled-PGO baseline for 1.10.1 is **4.127M NPS** at `bench 13` on one pinned 5950X core (four builds; self pair +0.11%). Board microbenchmarks 22–46% ahead of Rarog's (BAS-X16); **3.71 MNPS** against Rarog's 3.19 in Rarog's own pooled-PGO measurement | BAS-P12; BAS-X16; BAS-X34 |
| Conversion | After a persistent piece-up advantage against six HCE-era anchors, 1.10.0 records **16.67 draws and 6.67 losses per 1,000 games** (20 and 8 in 1,200); the imported 1.9.3 result was 17.5 / 5.0 and Rarog 2.4.0 24.2 / 3.3 | BAS-M08; BAS-X34 |
| Endgame truth | **361/480** clean tablebase wins converted at 60k nodes, against the Stockfish reference's 466/480 | BAS-E47 |

The evaluation deficit is older than 1.10.x and comes from a coarser estimator
than a paired run; the search deficit was re-measured on 1.10.1 at A.7.3.

### Where we stand (1.11.0, 2026-11-18)

The table above stays the starting point. Phase B rebuilt the search and
released it as **1.11.0**, `bench 13` **4,777,412**:
- **+406.9 ± 39.2** Elo over 1.10.2 at `3+0.03` 1T (BAS-S67), +371.3 at
  `10+0.1` and +386.6 at 4T (BAS-M19).
- On the four targets' scale the head rates **3416.3** at 1T, past all four:
  Houdini 3 by +161.9, Critter 1.6a by +207.5, Fritz 16 by +238.1 and Rybka
  4.1 by +289.7 (BAS-M16). E.2's 4T read is unplayed.
- In the HCE frontier field it is ninth of fourteen, **202 below Stockfish 16
  HCE**, the target before NNUE (BAS-M18).
- G(0) recovered 383 and ended 70.7 past the classical oracle's search
  (B.11.1).

The search came first: it was the larger measured deficit, and the one where
increments to the co-adapted optimum had measured zero or less
(BAS-S13–S16). The evaluation programme then did the same for the evaluation
with the search frozen (Phase C, below).

### The frozen classical head (C.9, 2026-12-13)

Phase C rebuilt the evaluation; `bench 13` 3,450,032 at the freeze and
**3,175,461** since C.10.9's board, released as **1.12.0**:
- **+207.0 ± 20.7** Elo over 1.11.0 at `3+0.03` 1T (BAS-S72), +223.7 at
  `10+0.1` and +208.7 at 4T (BAS-M40).
- **3602.5** in the HCE frontier field, +199 since 1.11.0's head: second, 2.5
  below Stockfish 16 HCE (BAS-M37), and −15.6 ± 8.0 head to head (BAS-M36).
- **3607.0** on the four targets' scale at 1T, +191 (BAS-M38).
- The same-search evaluation deficit is +27.7 ± 8.0 at equal nodes
  (BAS-O27), from +217.3 at C.0.

### Elo budget, stated so it can be wrong

| Programme | Measured deficit | Planned recovery | Basis |
|---|---:|---:|---|
| B search | 322.7 (1.9.3; re-measured at A.7.3) | 150–250 | Rarog's clusters 1 and 2 recovered about 230 pool Elo against a 248 equal-time deficit; Basilisk's deficit is larger and its estimator coarser |
| C evaluation | 217.3 (232.8 before C.0) | 80–140 | A bounded refit closes 56% of the static gap and five donor families add outcome information (BAS-E58); two thirds of the deficit is realised on the full board (BAS-O08); Rarog's units recovered 32% of its deficit (C-124) |
| D clock, SMP, robustness | unmeasured | 15–40 | Stockfish-shaped time management; 4T quality |
| D.4 evaluation forms | 27.7 at equal nodes to Stockfish 16's evaluation (BAS-O27) | 0–10 | The field survey's forms past Stockfish's classical evaluation, each behind a zero-game kill read (`analysis/hce_survey_placement_2026-12-16.md`) |
| Speed inside B and C | — | 10–30 | Per-node cost of the new search and evaluation modules |

If those bands are right, the classical head closes the rating gaps to
Rybka 4.1 (117), Fritz 16 (179) and Critter 1.6a (198) at 1T after B, and
Houdini 3 (293) falls, if at all, only with C. Each
programme's checkpoint re-measures its deficit meter, so a miss is seen as a
miss and this table is corrected rather than defended.

**Corrected at B's checkpoint (B.11.1, 2026-11-18).**

- B's band was low by about a factor of two. Its clusters and fits
  delivered about +387 by their gates, and G(0) recovered 383, ending
  70.7 past the oracle's search.
- All four targets fell at 1T after B, Houdini 3 by +161.9.
- C's band stands until C.0 re-reads it against the donor its
  comparison picks (`analysis/b111_checkpoint_2026-11-18.md`).

**Corrected at C.0 (2026-11-18).**

- The same-search deficit reads **217.3** [207.1, 228.0] on the 1.11.0
  head (BAS-O08, 3,000 games), and 215.7 against the donor C.0 kept,
  `sf_16`'s classical evaluation (BAS-O09).
- C's band moves from 60–120 to **80–140**. BAS-E07's reading, on which
  the old band rested, does not hold on this head (BAS-E58). The first
  two gates test the new one: a C.2.8 gate or a first family under +10
  puts the expectation in its lower half.
- The target, Stockfish 16 HCE, is 193 ahead head to head, which is more
  than the band holds. Phase C was reworked for it on 2026-11-18
  (maintainer): the families are ordered by where the deficit is and
  the order is re-decided from games (C.2.10), each donor form is checked
  against a donor fixture, Basilisk's own terms stay where they add
  information, and the residual is investigated before the closing fits
  (C.4.1).

**Corrected at C's close (C.9, 2026-12-13).**

- C's band was low. The same-search deficit fell from 217.3 to 27.7 at equal
  nodes and to 52.9 at equal time, which overstates it (BAS-O27), so the
  programme recovered at least 164.
- The target is 15.6 ahead head to head (BAS-M36), from 193. What is left is
  nodes a second and time use rather than evaluation (C.4.1, C.4.5), and the
  new board, +9.20% at one tree (BAS-P72), came after that read.

## 2. Operating rules

`AGENTS.md` and its `agents/` task files are authoritative for how agents work and `DESIGN.md` for what must
stay true of the engine. The rules below decide order and acceptance in this
roadmap.

1. **Donor architecture, own implementation.** The donors, by maintainer
   decision 2026-09-28:
   - **modern Stockfish** is the architecture donor for search, TT,
     histories, move ordering, time management, threads and later the NNUE
     runtime (the role Reckless plays for Rarog);
   - **classical Stockfish `9587eeeb`** (2020-07-30, the last classical
     master) is the donor for the evaluation families, the deficit oracle
     (tag `oracle/hybrid`), and a seed column for eval-coupled margins;
   - **Triumviratus** (maintainer decision 2026-11-03) is the third donor,
     for mechanisms only: a GPL-3 engine first on CCRL 40/15 (2026-10-30)
     whose search was rebuilt on Stockfish 19's base and whose every change
     is measured and recorded. It gives measured priors for that search,
     board and infrastructure mechanisms, time-management rules, NNUE
     architecture and training lessons, and the failure modes it found in
     its own measurement. Its verdicts are priors, never acceptance; it is
     read at its pinned commits, in the local copies
     `docs/reference/README.md` describes, and
     `analysis/triumviratus_review_2026-11-03.md` maps each finding to its
     leaf.

   PROCESS's *Independence boundary* says what may cross and how the code is
   written. Similarity to a donor is never an acceptance criterion; games
   are.
2. **Constants are seeds.** A ported constant sits on the donor's score scale
   and node population. It is converted through the measured scale ratio
   (B.0), seeded by B.0's three-column rule, fitted by SPSA over the cluster's
   live coordinates, and only then gated. The three columns are the modern
   donor's value converted, the classical oracle's value converted, and
   Basilisk's own fitted value where one exists. Search and evaluation
   coordinates never share a tune; Texel fits linear evaluation terms, and
   SPSA prices only what Texel cannot.
3. **Clusters, not features.** The unit of implementation and of strength
   acceptance is one dependency-complete, co-adapted cluster: every mechanism
   that consumes or produces a shared signal moves together. Internal
   sub-steps are compiled and diagnosed separately but are not expected to
   win standalone and do not get their own gates.
4. **Compatibility over completeness.** Before adding a mechanism, audit the
   ones it will feed or be fed by. Re-implement an existing feature when the
   donor's form composes better with its neighbours; keep ours when the
   evidence says ours is better. Candidates on record: the TT-bound pruning
   evaluation (BAS-S01), the exact/PV history reward (BAS-S03),
   surprise-scaled history (BAS-S04) and root-instability time (BAS-R03).
   Ordering-to-pruning feedback, evaluation-to-margin coupling, TT masking
   and history gravity are the interactions to name in every handoff.
5. **Each cluster: audit, register, implement, prove, explain, fit, gate,
   record.** Registration in `EXPERIMENTS.md` comes before any game:
   hypothesis, baseline revision, bracket, cap, stop rule and the frozen
   prediction. Brackets:
   - `[0,3]` nElo is the default;
   - a large prior uses `[0,10]` and says why;
   - a removal or simplification uses `[-5,0]` (`colosseum.ps1 -Bracket removal`);
   - an unknown-sign repair uses a symmetric bracket.

   Never change a gate after seeing games. Accepting H1 is a decision, not
   an effect size: report the estimate and interval beside the verdict.
6. **Two rejected clusters in one programme stop it** and force a new
   evidence audit before a third is built.
7. **Every strength A/B runs with adjudication off**, at `3+0.03`, 1T,
   Hash 64, paired UHO (`tools/books/UHO_Lichess_4852_v1.epd`), normalized
   Elo, pinned physical cores, 14 concurrent games (15 slots for a tune),
   tablebases off, unless the registration states otherwise and why.
   Multi-thread Colosseum gates allocate one shared physical core per engine
   thread in each non-ponder game, one logical CPU per physical core
   (sibling-free: an SMT sibling packs the threads, BAS-X41), and calibrate
   a null pair first.

   7b. **A cluster may be fitted before its gate, with an argument.** Rarog's
   first cluster read +65.09 ± 23.26 unfitted and +138.60 ± 30.66 fitted
   (RAR-S73), so donor constants can understate a mechanism by more than its
   whole margin. That is a reason to fit *some* clusters first, never a
   routine step: a fit costs tens of hours. A pre-gate tune is registered
   case by case with the argument, the horizon and what the gate would
   otherwise measure.

   7c. **A tune is one run, read at checkpoints, and stopped when its
   gradients are gone.**
   - *Shape.* 30 games an iteration on 15 slots, with a registered ceiling:
     6,000 iterations (180,000 games) unless the registration argues
     another. The perturbation is twice the generator's step schedule and
     `r_end` is 0.00155, half the earlier 0.0031: the move per result is
     unchanged and each gradient's signal doubles. A coordinate without
     two steps of room at its seed takes the largest perturbation from one
     to two steps that stays inside its range; one with under a step of
     room is named at registration (BAS-S57: 10 of the head's 74
     coordinates, 3 of them under a step).
   - *Checkpoints.* Iteration 2,000, then every 1,000. At each,
     `tools/spsa_read.py` reads the last 1,000 iterations.
   - *The test.* For each coordinate, `z = Σ δ·D / √(Σ D²)`: δ is its
     perturbation's sign at an iteration and D the plus side's wins less
     its losses. For a coordinate with no gradient z has mean 0 and
     variance 1 exactly, because the tuner drew the signs. The window is
     **live** if any |z| passes the familywise 5% line for the surface's
     coordinate count, or if `Σ z² − n` is at least `2·√(2n)`; otherwise
     it is **quiet**.
   - *The rule.* Quiet: the tune stops, and theta is that checkpoint's
     rounded centres. Live: the next 1,000 iterations may run. The
     maintainer may stop at any checkpoint, and theta is then that
     checkpoint's centres. A run stopped between checkpoints is not
     theta; it resumes.
   - *Rails.* A centre within one perturbation of a bound, its z pointing
     outward past the familywise line, stops the tune for a new
     registration of the range. A weaker outward push (z of 2 or more) is
     reported as a candidate and stops nothing (maintainer, 2026-11-12:
     the clause exists for a coordinate that cannot move keeping every
     window live, which is an outward z past that line).
   - *The record.* Each read appends every coordinate's z, the tune's own
     read of its gain, the stop's floor in Elo and a frozen forecast for
     the next 2,000 iterations. The forecast decides nothing until three
     scored forecasts have each fallen within twice the combined SD of the
     forecast and of the gain read it is scored against (the gain read is
     the noisier of the two, so the forecast's own SD alone would fail a
     perfect forecast more often than not).

   Quiet means no gradient above the stated floor, not convergence. A
   tune is judged by its gate, not by its read, and movement is never read
   by net travel or by a count of movers. The derivation and the evidence
   are `analysis/b56_spsa_method_2026-11-12.md` (B.5.6, maintainer's
   sign-off 2026-11-12). The rule replaces the blocks of Rarog rule 7c
   (RAR-S75, RAR-S78, RAR-S82–S83; BAS-X31) and keeps Rarog's later
   shape, twice the perturbation at half the ratio (RAR-S104, RAR-S105;
   BAS-X36).
8. **State the measurement layer.** Theory truth, move quality, conversion,
   fixed-node tree shape, NPS and game strength are different units with no
   exchange rate. Counters, node counts, EBF, tactical suites and fit loss
   explain or screen; only a registered final-PGO SPRT or the target gate
   accepts. Every endgame number carries its layer, position set and node
   budget. **Cluster screens** (Rarog's ladder, adopted before any cluster is
   built):
   - **The paired run governs.** The unfitted 2,000-game paired run against
     the accepted head is the only screen that clears a cluster for its fit.
     Zero-game floors are diagnostics. A floor failure needs a written
     cause; it never holds a candidate the paired run cleared, and a floor
     passed never accepts one it failed. Basilisk's ablation flavour was
     removed when the search froze; a decomposition rebuilds it (PROCESS
     *Matched ablation*).
   - **Speed:** time-to-depth on `bench 13` replaces a pooled-NPS floor,
     because a tree-shape change makes nodes incomparable. Each arm's time is
     its bench nodes over its pooled-PGO median NPS from interleaved runs;
     pooled NPS is reported beside it as a diagnostic.
   - **Fixed-node quality:** WAC solved at 100k and 400k nodes, plus a
     positional screen at 100k nodes. Until a Strategic Test Suite fixture
     is placed, that screen is oracle best-move agreement on
     `tools/diag/suite_v1.epd`.
   - **Canaries:** a regression rule. No oracle-anchored canary the baseline
     solves may be lost, where solving means stable at no more than the
     anchor plus two plies and solved at 100k nodes. New passes are recorded,
     not required. The deterministic CTest floors (KBNK, KQK, KRK and KBBK
     conversion, the mate band) are correctness, not canaries: they bind
     every arm, and a failure is a false premise returned to research, never
     a test to relax.
   - **Curvature sweep before any SPSA.** Five registered coordinates, each
     at 0.5×, 0.75×, 1×, 1.5× and 2×, with `bench 13` and WAC at 100k per
     point. The classification is frozen before the first point. Flat or
     monotone on all five skips the cluster's SPSA.
9. **Freeze the prediction before exposure, append the calibration after.** A
   miss is recorded as sign, magnitude, mechanism, interaction, confidence or
   instrument. `NO_CHANGE`, refuted and too-sparse are successful outcomes.
10. **Deficit meters are re-measured at every programme checkpoint:**
    - the equal-time G(0) against the classical-Stockfish search oracle (B);
    - the same-search gap against classical Stockfish's HCE (C);
    - the conversion instrument;
    - the endgame truth cohort;
    - pooled-PGO NPS;
    - the pool score against the four target engines.
11. **Engine, tooling and documentation changes are separate commits.** A
    PLAN change is committed with GUIDE regenerated by
    `python tools/diag/check_roadmap.py --write-guide`, and the checker
    passes. Completed IDs never change; open IDs may be renumbered with a map
    in HISTORY.
12. **Expensive jobs are the maintainer's:** SPRTs, SPSA, datagen,
    tournaments, PGO campaigns, long profiles. The agent prepares and
    verifies them and hands over one runnable command. **The host is shared
    with Rarog:** one pinned harness at a time, never two (both compute the
    same core list). Basilisk's jobs queue with Rarog's in one budget of
    about three SPRT-sized runs per day, with SPSA overnight.

### Workflow states and capability classes

`RESEARCH -> READY_FOR_IMPLEMENTATION -> IMPLEMENTED -> LOCAL_QUALIFIED -> GAME_GATE -> CLOSED`

`READY_FOR_IMPLEMENTATION` is the boundary at which the mechanism, semantics,
evidence, interactions, invariants, falsifier and accept/reject rule are
frozen. Implementation owns ordinary engineering inside that contract, and
returns a false premise to `RESEARCH` instead of rescuing it.

| Class | Required capability | Typical use here |
|---|---|---|
| `R3` | Frontier causal/architecture research | programme investigations (B.0, C.0, F.0), cluster research |
| `R2` | Bounded correctness-sensitive reasoning | audits with a known question, reviews, registrations, contract definition |
| `I2` | Difficult implementation | cluster implementation in search, evaluation, NNUE runtime |
| `I1` | Well-specified implementation | tooling, instruments, behaviour-neutral restructures from a written handoff |
| `M` | Mechanical documentation/provenance | ledger rows, archives, inventories, changelogs |
| `V` | Verification/measurement | qualification runs, gate preparation, sweeps, re-measurements |

GUIDE maps classes to models. Investigation leaves spawn the implementation
and measurement sub-steps under their own step. The sub-steps listed below
under an investigation are the expected shape, and the investigation's
handoff confirms, splits or replaces them.

### The research–implementation loop

This is the working method the roadmap is built around. It is what carried
Rarog's search programme, and the capability classes exist to route it: the
frontier model researches, the mid-tier model implements, a separate session
reviews.

1. **Investigate (`R3`).** A programme or cluster opens with an investigation
   that measures before it designs. It covers:
   - the local defect and its population;
   - the donor's mechanism, read for population and interaction (read it,
     close the file, design from Basilisk's own code);
   - competing explanations and the interaction map;
   - the seeds and their scale;
   - the screens, with registered numbers, and frozen predictions.

   The deliverable is an `analysis/` packet that ends
   `READY_FOR_IMPLEMENTATION` handoffs or `NO_CHANGE`. No engine source
   changes during an investigation.
2. **Prepare (`R2`).** The EXPERIMENTS registration, the tooling the handoff
   needs, and an architecture review of the code the cluster will land in.
3. **Implement (`I2`, `I1`).** The cluster lands as ordered tickets behind one
   umbrella build switch; with the switch off, every ticket keeps the
   accepted fingerprint exactly. Ordinary engineering belongs to the
   implementer; the mechanism, semantics and experiment do not.
4. **Return on a false premise.** When a premise of the handoff fails in
   implementation, the implementer:
   - stops the mechanism and keeps the instrumentation;
   - records the contradiction, its evidence and the options in the packet;
   - returns the leaf to `RESEARCH`.

   The researcher answers with a numbered research amendment in the same
   packet, and implementation resumes on the amended contract. Rarog's
   cluster 2 returned to research five times and reached its gate through
   research amendment 7, then passed at +50.5 ± 10.9. The returns are the
   method working, not failing.
5. **Review (`R2`, a separate session).** A reviewer who did not implement
   reproduces the fingerprints and tests and checks the code against the
   handoff. Acceptance is recorded before diagnostics start.
6. **Measure (`V`) and gate (maintainer).** Screens, the paired run, sweeps
   and SPSA runs are prepared and verified by the agent and run by the
   maintainer; the registered gate decides.
7. **Calibrate.** The result is appended to the frozen prediction, and the
   next cluster's research starts from what the last one got wrong.

### Standing contracts

Live invariants that every change must keep. This table is the index; the
derivations are in the linked records.

| Contract | Where it is written down |
|---|---|
| Score perspective, mate band (`MATE_SCORE − MAX_PLY` = 31,872, duplicated in `search.h` and `tt.h`), endgame scale floor, lazy-eval path | `DESIGN.md` §3; `tests/test_endgames.cpp` static assert |
| TT publication incoherence is a known defect, tolerated until D.2 repairs it without an NPS cost; every consumer validates the stored move | `DESIGN.md` §3; BAS-C05 |
| SEE king legality, created pins and promotion recaptures repaired, the last two in B.4.2 before quiescence's fit; a check on the exchange stays unmodelled | BAS-C08, BAS-C09; `tests/test_board.cpp` |
| Draw, rule-50, null-move clock and legal-EP hashing semantics | BAS-C02; `tests/test_invariants.cpp` |
| One mutation authority for redundant board state | BAS-C07; `src/board.h` |
| Protocol: `ponderhit` owned by the UCI thread; setup work done before `readyok`, never on the clock; a rejected `position` exits with status 1; tablebase PV lines time-boxed the Stockfish way | BAS-C10–BAS-C13; `tests/test_engine_ponder.cpp`, `tests/test_uci_protocol.cpp` |
| Search parameters have one source (the X-macro table) | `src/search_params.h` |
| Endgame measurement layers (truth, move quality, conversion, strength) | `analysis/endgame_measurement_layers_v1.md`; `DESIGN.md` §4 |
| Every later evaluation gate's games, both arms, and every frontier or field read's are audited against Syzygy by family, beside the truth bracket; a family the tool flags against the candidate (it discards more half points there than the base arm, at a swap probability under 0.05), or a retry trigger that fires, goes to research before the verdict is recorded | `tools/diag/endgame_game_audit.py --candidate`; BAS-D25; C.5.7; BAS-E70 |
| Behaviour-neutral change = exact fingerprint plus targeted checks plus pooled NPS | `agents/implementation.md`, *Qualifying a change* |
| Diagnostic counters: one table, each counter with its unit and denominator; names and units are the cross-engine contract, extended at the end and never renamed | `src/search_diagnostics.h`; `tools/diag/run_suite.py` |
| Cross-engine board timings are compared only on the `cross-engine-board-v1` profile and its five-position corpus | `tests/board_performance.cpp` |
| Per-node search code does not allocate or lock: allocations grow per iteration, never per node, at Threads 1 and 4; every allocator, copy or lock call the shipped code can reach from `negamax`, quiescence and the evaluation is a known guarded path | `tests/test_allocation_guard.cpp`; `tools/diag/hot_path_calls.py` on a `PROFILE_SYMBOLS` PGO build; `agents/implementation.md` *Per-node code* |
| Texel fits: game-result labels from rules endings, splits by start, a test split claimed once; every coordinate classed in the surface manifest with full rank under its anchors; the played score modelled and verified row by row; K fitted once; complete vectors chained between stages and baked whole, with provenance; the tree restored after every run | `tools/texel/HANDBOOK.md` §3; the contracts `basilisk-texel-rows-v1`, `-surface-v1`, `-vector-v1`, `-fit-v1`; PROCESS *Texel procedure* |

### Known defects

A defect is a mechanism that computes something other than what it claims:
a wrong value, a wrong rule, a check that cannot fail. Each is fixed in its
owner leaf and none is kept: a correct repair that loses Elo is reworked,
with the neighbours that were tuned around the defect refitted, rather
than reverted to the wrong form (maintainer decision 2026-10-26). A gap (a
missing mechanism, a coupling Basilisk shares with Stockfish, an unfitted
coordinate) is not a defect; its owner decides. One defect is kept, the
only exception: B.9.3's V5 (maintainer decision 2026-12-04, on
`analysis/b93_hard_verdicts_2026-11-16.md` §10). Its retry trigger is read
by the standing game audit, and the exception lapses when the trigger is
met. IDs are the Rarog audit's
(`analysis/rarog_audit_2026-10-24.md`) unless named; F-numbers are §3 of
`analysis/rarog_import_2026-11-11.md`. Phase B's defects were repaired in
their leaves or are carried below; B.9.4 read each one before the release.
C.3's rebuild repaired C-10 to C-13, the evaluation's four: outpost ranks, the
rear doubled passer, "opposed" and the king's blockers. C.9 asked whether the
head misjudges pawn races statically, and no defect shows (BAS-O28).

| Owner | Defects |
|---|---|
| None, kept | B.9.3's V5, KBN-K's known win (C.5.5): an override that states a win, false in 0.69% of quiet positions, where the bare king forks or traps a minor. Kept as the one exception above: no static narrowing is exact, the known win drives the conversion, and 42 of 42 KBN-K games were won (BAS-D25). Retry trigger: a KBN-K game lost to a fork or trap in any gate's conversion read. V3, V4 and V6 stood in this row until 2026-12-04. They are gaps, discounts that claim no verdict, and C.5.4 decided them: not built, each with its retry trigger |
| D.1 | A-47 the fail-high stop's hole: a window that never returns is never checked (`analysis/b5_failhigh_stop_2026-10-25.md` §2.3); A-46 reserve arithmetic; A-45 no sub-second horizon (both kept by B.9.4) |
| D.3 | A-59 the tablebase root's DTZ ranking; A-57 cold root reads on the clock, a known limitation (both kept by B.9.4) |
| D.2 | BAS-C05 the TT key and payload published separately; A-46's join before `bestmove` and DRIVER-15, a join behind a table read, a known limitation (kept by B.9.4) |

## 3. Required evidence

| Change | Minimum gate |
|---|---|
| Tool, docs or refactor | Syntax/static checks; focused tests; full CTest and bench when execution semantics can change |
| Behaviour-neutral hot path | Exact immediate fingerprint, targeted parity, pooled/interleaved PGO NPS on an idle host |
| Correctness repair | An independent invariant that fails on the old behaviour; a strength gate when deployed play changes materially |
| Search cluster | Umbrella-off exact fingerprint at every commit; release and sanitizer CTest on both arms; the rule-8 screen ladder; the unfitted 2,000-game paired run; a registered SPRT on the fitted final-PGO build |
| Evaluation cluster | `EvalTrace` coverage and reconstruction; a whole-surface refit on a frozen corpus with an untouched test split; clean-PGO SPRT; endgame truth vetoes |
| Endgame evaluator | Deterministic truth cohort, paired WDL/DTZ, conversion floors, promotion/material-shed closure, an occurrence-tiered game gate |
| Time, root, SMP | 1T STC, 1T `10+0.1`, 4T `10+0.1`, zero forfeits, sibling-free placement, topology and hash recorded |
| SPSA | Curvature sweep; registered surface, run shape, checkpoints and estimator; perturbation proof on every coordinate; fresh PGO bake; independent SPRT |
| Release | Reproducible PGO assets, correctness matrix, prior-release STC, LTC and 4T games |

## Phase A — Reset: documents, harness, instruments, baselines (EXTENDED)

**Goal:** put the documents, harness and instruments of the method in place
on the released 1.10.1 head, and measure the starting point with them. No
engine behaviour changes in A.1–A.7; A.8, added 2026-10-06, carries repairs
that do. A.9–A.12, added 2026-10-24 from the Rarog audit
(`analysis/rarog_audit_2026-10-24.md`), carry the instruments, delivery
fixes, correctness repairs and rules no other phase owns. They were added
after B.2 and B.10 closed, so the phase is marked `(EXTENDED)`. They run in
order, and all of Phase A closes before B.3 opens (maintainer decision
2026-10-24, which also renumbered them; HISTORY's *Number map* resolves the
first numbering). A.13–A.15, added 2026-10-27 from the code audit of the
engine's crucial paths (`analysis/code_audit_2026-10-27.md`), follow them
in the same order and under the same rule, as do A.16 (2026-10-28) and A.17
(2026-10-29, at the maintainer's request after A.15). Each step is reviewed with the maintainer when it is
reached; its resolution may be a fix, an improvement or a skip. Rarog's
Phase A also cut a release; 1.10.1 was cut the day before this plan, so
Phase A has no release step.

**Closed 2026-10-30** with A.17, its last leaf; B.3 is next.

A.1–A.7 closed between 2026-09-28 and 2026-10-06; their text is in
[`docs/archive/PLAN-closed-2026-10-07.md`](archive/PLAN-closed-2026-10-07.md).

They reset the documents (A.1); cleaned the repository, branches and tags and
inventoried features, options and parameters (A.2); made the Colosseum CLI
the main harness with its SPSA path (A.3); refreshed and froze the toolchain
with build flavours for arms (A.4); built the search programme's
instruments: fixed-budget probe, reference-anchored branching profile,
counter summation and decision trace, matched ablation mask, PGN conversion
instrument and canaries (A.5); mapped the codebase consolidation (A.6); and
measured the 1.10.1 baselines (A.7): the 1T pool census (BAS-M08), 4T
performance **3040** [3026, 3054] (BAS-M11), G(0) **+312.6 ± 17.8**
(BAS-O05) and pooled-PGO NPS **4.127M** (BAS-P12).

A.8–A.17 closed between 2026-10-07 and 2026-10-30; their text is in
[`docs/archive/PLAN-closed-2026-10-30.md`](archive/PLAN-closed-2026-10-30.md).

They brought Basilisk to Rarog's parity: the last Rarog import, CI on pull
requests, the tag-driven release, UCI and MultiPV conformance, tablebase
score bands and probes, the won-endgame time sink and the 1.10.2 patch
release (A.8); rebuilt the harness and the instruments, among them the
pooled-build NPS read and the inline-attributing profiler (A.9); repaired
delivery and the repository (A.10); fixed the correctness defects of the
Rarog audit (A.11) and of the code audit (A.13), with the roadmap rules
(A.12) and one simplification (A.14) the audits asked for; shipped one
universal x86-64 binary per OS, four PGO tiers behind a CPU dispatcher,
buildable with Clang or GCC by Stockfish's assembly route, every trap
guarded (A.15); deleted the evaluation's zero-weight terms and their
parameters, **+2.35%** NPS (BAS-P25, A.16); and found no instruction-specific code that
makes the engine faster, the native build's 1% loss being Zen 3's tuning
model (BAS-P26, A.17).

## Phase B — Search programme (evaluation frozen)

**Goal:** recover the measured search deficit, with the evaluation frozen at
the 1.10.1 HCE, by rebuilding Basilisk's search as a Stockfish-shaped
architecture implemented in Basilisk's own code, seeded, fitted and gated
cluster by cluster.

**Closed 2026-11-18** with B.11.4, the 1.11.0 release; C.0 is next.

B.0–B.2 and B.10 closed between 2026-10-06 and 2026-10-24; their text is
in [`docs/archive/PLAN-closed-2026-10-30.md`](archive/PLAN-closed-2026-10-30.md).

B.0 pinned the donor (`sf_19`, `edb0d9db`), measured the deficit and fixed
the cluster order: razoring's depth reach read +2.4 Elo [−7.5, +12.3]
(B.0.1), and the oracle's move-loop pruning family is about two thirds of
its lead, G(0) − G(32) = 210.3 ± 23.9 of 312.6 (B.0.2). B.1 restructured the
search behaviour-neutrally, +1.21% NPS (BAS-P16). B.2, Cluster 1, rebuilt
the selectivity core in the donor's shape behind `B2_CORE` and fitted it:
+136.2 ± 33.6 Elo unfitted and +58.7 ± 20.9 fitted, about +195 over the
B.1 head (BAS-S23); the legacy kernel and the switch were later deleted
(B.8.1). B.10 repaired seven rank-mirrored piece-square
tables, +18.3 ± 12.9 Elo (BAS-S26).

B.3–B.16 closed by 2026-11-18; their text, and the phase's design notes
(why this shape, what "Stockfish-shaped" means, the scale conversion and
the six-stage gating shape), are in
[`docs/archive/PLAN-closed-2026-11-18.md`](archive/PLAN-closed-2026-11-18.md).

B.16 built the search programme's instruments. Clusters 2 to 4 rebuilt the
proof searches and extensions (B.3, +92.8 ± 14.1 Elo fitted, BAS-S43, and
colour-indexed histories +4.7 ± 3.0, BAS-S46), quiescence (B.4,
+31.7 ± 8.6, BAS-S52) and the root and aspiration (B.5, +15.6 ± 5.9,
BAS-S55). B.6 audited and reconciled the engine and ran the joint search
SPSA, +28.2 ± 7.9 (BAS-S62). B.7 reviewed and rebuilt the board. B.8
deleted the arms and switches and made the speed pass, +19.1 ± 6.5 against
B.7's head (BAS-S65). B.9 repaired robustness, verdicts and protocol before
the release (BAS-S66). B.12 and B.14 repaired a false win in drawn KBP-K
and the correction added to recognised draws (+7.4 ± 6.9), and B.13
re-pinned Colosseum to 0.5.0. B.11 closed the programme:
- B.11.1's checkpoint attributed +441.4 Elo of gates since 1.10.2 against
  +422 measured on the four targets, where the head rated 3416.3
  (`analysis/b111_checkpoint_2026-11-18.md`).
- B.11.3 disclosed the donor data and shipped the licences with every
  release (`analysis/b113_originality_2026-11-18.md`).
- B.11.5 rated the head in the HCE frontier field, 202 below Stockfish 16
  HCE, the target before NNUE (BAS-M18).
- B.11.4 released 1.11.0: +406.9 ± 39.2 over 1.10.2 at `3+0.03`
  (BAS-S67), +371.3 at `10+0.1` and +386.6 at 4T (BAS-M19). `bench 13`
  is 4,777,412.

## Phase C — Evaluation programme (search frozen)

**Goal (maintainer, 2026-11-18): a frontier-class hand-crafted
evaluation.** The target before NNUE is Stockfish 16 with `Use NNUE=false`
(§1). It led the head by 193 when the phase opened (BAS-M18), and the
same-search evaluation deficit, 217.3 (BAS-O08), was about as large.

**Closed 2026-12-14** with C.10.12, the 1.12.0 release; D.1 is next.

C.0–C.10 closed between 2026-11-18 and 2026-12-14; their text, and the
phase's design notes (why classical Stockfish, the donor choice and the
eight-stage cluster shape), are in
[`docs/archive/PLAN-closed-2026-12-14.md`](archive/PLAN-closed-2026-12-14.md).

C.0 found wrong values and missing forms both behind the deficit (BAS-E58).
C.1 restructured the evaluation without changing a move. The gates that
followed, each an SPRT's estimate at its stop:

| Step | What was accepted | Elo | Gate |
|---|---|---:|---|
| C.2.8 | The old evaluation refitted whole on a new corpus | +85.2 ± 14.9 | BAS-E59 |
| C.3.5 | The evaluation rebuilt whole in classical Stockfish's form | +85.3 [+71.9, +99.0] | BAS-E65 |
| C.3.6 | Its refit on its own games | +14.3 [+8.8, +19.8] | BAS-E66 |
| C.4.4 | The speed pass, +3.71% nodes a second | +6.9 ± 3.5 | BAS-P68 |
| C.6.4 | Fifty-three structure constants tuned in games | +4.9 ± 3.0 | BAS-E70 |
| C.8.6 | The joint search fit on the new evaluation | +13.1 ± 5.2 | BAS-S70 |
| C.10.11 | The new board and Stockfish's move order | +11.9 ± 4.9 | BAS-S71 |

- **Closed without a change to the engine:** the endgame cluster (C.5, which
  left the standing game audit of §2), the second refit cycle (BAS-E71), the
  relational tables (BAS-E72), the refutation stage (BAS-S68) and the even
  share under `movestogo` (BAS-R13). The retry records are in H.1 and H.2.
- **C.9 froze the evaluation** at `85b0aab`, until the NNUE stage. A wrong
  result or a legality defect still reopens it; a strength idea goes to
  Phase H. §1 holds the freeze's meters: the aim is close and not met.
  *Reopened for D.4 only* (maintainer, 2026-12-16): the hand-crafted field
  survey's forms and their fit, to get above Stockfish 16 HCE. Any other
  strength idea for the evaluation still goes to Phase H.
- **C.10 released 1.12.0:** the printed score on a fitted scale with the
  win, draw and loss chances (C.10.1), the remote cleaned (C.10.4), the board
  rewritten (C.10.8 to C.10.11). +207.0 ± 20.7 over 1.11.0 at `3+0.03`
  (BAS-S72), +223.7 at `10+0.1` and +208.7 at 4T (BAS-M40). `bench 13` is
  3,175,461.

### Active workflow register

The [cross-engine review](../analysis/cross_engine_review_2026-12-10.md)
was read with the maintainer on 2026-12-14. Adopted, as tooling before
D.1: the 200-position set Rarog and Manta share as a second speed
workload, and a reader of one leaf of this file. Not scheduled: a second
king-shelter cache slot. Nothing to schedule: the shared check
information came with C.10.9's board, and shared correction tables are
D.2's.

One row per open leaf of the current phase. The checker requires every open
leaf of the current phase to have a row, and each row's class to match the
leaf's tag. Later phases carry only a class until they open.

| Leaf | Workflow state | Class | Current decision |
|---|---|---|---|
| D.2 | RESEARCH | R2 | Reads registered and prepared 2026-12-21, none taken: BAS-R15 (no games), then BAS-M45 (about five hours); the maintainer runs both |
| D.3 | RESEARCH | R2 | Not started |
| D.4.1 | RESEARCH | R3 | Added 2026-12-16 (maintainer). Not started. Zero games and no engine code, so the maintainer may start it out of its order |
| D.4.2 | RESEARCH | I2 | Opens on D.4.1's handoff |
| D.4.3 | RESEARCH | V | Opens on D.4.2's instruments |
| D.4.4 | RESEARCH | I2 | Opens only on a cluster D.4.3 admits |
| D.4.5 | RESEARCH | R2 | Opens on D.4.4's build |
| D.4.6 | RESEARCH | V | Opens on D.4.5's acceptance |
| D.5 | RESEARCH | V | Added 2026-12-17 (maintainer). Waits for colosseum-cli's steps 23 to 25, probably 0.7.0; the current reads stay until then |

## Phase D — Clock, threads, tablebases, evaluation forms

- [x] **D.0** `[I1]` Colosseum CLI 0.6.0 adopted, fastchess removed
  Added 2026-12-16 (maintainer): D.1's tune waits for 0.6.0's overlapped
  `spsa`. The maintainer's direction: every tool that colosseum-cli can serve
  moves onto it, fastchess and weather-factory leave completely, and a tool
  stays only for what the runner still cannot do. The runner was verified in
  Rarog, so this step checks Basilisk's tooling only; no null pair
  (maintainer).
  - **The pin:** `v0.6.0` (`3ae2fd2d0b43`), archive SHA-256 `5723F8D4…`, as
    GitHub records it, executable `8D24E00E…`, and the full `--version` line,
    which now carries the revision. `setup_tools.ps1` refused 0.5.0 and staged
    it.
  - **Moved onto the runner:** the wrappers' sibling-free placement (the
    runner's own since 0.6.0) and their idle-host reading (`host-load`); the
    SPSA reader's figures (`spsa read --json`: the verdict on all six recorded
    checkpoints of four tunes as recorded, every figure off the null exact);
    datagen's self-play (`tournament run`, one game per opening, fixed nodes,
    unpinned); cyclic controls and pondering in `colosseum.ps1`; the readers
    of game clocks take the PGN's `c=` and the standard `TimeControl` forms;
    `nodes_per_move.py` reads a Colosseum run in place of its own referee.
  - **Removed:** fastchess, its wrappers and staging, `colosseum_parity.py`,
    the C.10.6 cyclic launcher and `nps_ab.ps1` (HISTORY *Files removed from
    the tree*); weather-factory's last traces.
  - **Kept, each for a named gap:** the pooled NPS read (`nps_read.ps1`) times
    the engine's own `bench`, which the runner cannot run; the loaded cohort
    read waits for the runner's step 25, three-engine rates for step 24, the
    host sampler for step 23; `ponder_match.py`, because the runner neither
    faults a bestmove sent while pondering nor counts how often an instant
    reply was offered (requests P1 and P2 to the CLI); profiling and the
    wall-clock trials, outside its scope. D.5 moves the speed and host
    reads once the runner ships those steps.
  - **For D.1:** 0.6.0 sends the book's move counters, and the clock reads
    the game ply from them, so clock and spending figures read on 0.5.0's
    games are not comparable with 0.6.0's; D.1's tune and gate run on 0.6.0.
    `clock_census.py`, on D.1's branch, moves to `replay_games.game_control`
    when that branch takes `master`.
  - **Closed 2026-12-17.** The guard suite passed 62/62 and every touched
    tool's tests passed. Every live smoke on 0.6.0 ran through its wrapper,
    with zero faults and an agreeing independent recount or census:
    - a 50-pair SPRT, which reached its cap;
    - a 40-game null pair;
    - a 1T-against-4T match, in-game thread ratio R = 4.125, which checks
      the placement;
    - a 40/10 match;
    - a ponder match, per-engine cores;
    - two three-engine gauntlets of 40 games each;
    - a 60-iteration overlapped tune, which stopped quiet at its checkpoint
      and was read by `spsa read` and by `spsa_read.py`;
    - a 200-game datagen run, which the extractor's preflight read with no
      rejected game.

    The time census, the cyclic clock read, `nodes_per_move.py` and
    `smp_read.py sides` read those games. The smokes found three faults,
    each fixed:
    - `smp_read.py` did not know 0.6.0's `c=` field; it now refuses comments
      it cannot match;
    - the wrappers ran their census and recount on a bare `python` without
      python-chess; they now resolve the `.venv` themselves;
    - datagen now fails a run in which a side searched past its node budget,
      read from the runner's telemetry (Rarog's suggestion).

    Basilisk kept to the 8,000-node budget, at most 7,999 nodes on any move.
    Evidence: `tools/results/d0/`, local.
- [x] **D.1** `[R2]` Time management
  Contract written 2026-12-14 (`analysis/d1_clock_research_2026-12-14.md`:
  the audit, then §8 to §11 for the implementation, its checks and games).
  - **The direction** (maintainer, 2026-12-14): one candidate, the clock of
    Stockfish's master at `84eda064`, whole, under Basilisk's guards.
    Stockfish 16's budget is not a source.
  - **Built 2026-12-14** behind `TmForm`, off by default; `bench 13` is the
    same at both forms. A replay of 60 stored games set its level at the
    donor's own and changed the fail-high stop under it (packet §12,
    amendment 1).
  - **The unfitted form is cleared** (BAS-S73, 2026-12-14): +5.7 [−2.9,
    +14.4] Elo over the head's clock in 2,000 games, with 6% less time a
    move. The wall-clock re-read is still owed.
  - **The fit is decided** (maintainer 2026-12-15; packet §13, amendment
    2). It replaces the packet's §10 from its step 2 on:
    - four literals opened, ten constants on the surface, the level among
      them;
    - two factors re-seeded first from recordings of Stockfish 19 and of
      Basilisk playing themselves (about 15 minutes, no strength games);
    - one tune in self-play at `3+0.03`, about a night. It is run on the
      next colosseum-cli, whose `spsa` mode is to be faster; its shape and
      launchers are written after that runner is adopted (packet §13.11);
    - the gate asks "not worse": SPRT `[−10, 0]` nElo, cap 6,000 pairs,
      against the head's clock. Beside it: both clocks against Stockfish 16
      HCE, 2,000 games at `10+0.1`, and the two safety runs;
    - then the bake, and the head's clock with `TmForm` and its eight
      parameters is deleted in its own commit.
  - **Prepared in part** (2026-12-17; packet §13.14): the four literals are
    opened at bench 3,175,461 and the recorder `clock_signals.py` is built
    and smoked. Its four recordings and §13.7's replays wait for an idle
    host. Rarog's fit of the same clock (RAR-R51, RAR-R52) was read beside
    it; §13.14 lists what carries over, two items of it for §13.11.
  - **Step 1 stopped, back to research** (2026-12-17; packet §13.15). The
    four recordings ran clean (540 games, no time loss). The stand-in for
    the last move's average agreed with Basilisk's printed factor on 89.8%,
    under the frozen 90%, so no seed moves. Rule F's `c` reads 0.52 to 0.62
    at every pairing; rule S's verdict reverses at one control. §13.15 lists
    four options for the amendment.
  - **Step 1 settled** (2026-12-17; packet §13.16, amendment 3), zero
    games, on the same four recordings. Both rules are read with both
    engines at one control, and Basilisk's drop is taken from the factor
    it printed, not from a stand-in. Frozen before it was computed; no
    stop fired.
    - Seeds: `TmFallAverage` 301, `TmFallScore` 144, `TmFallBase` 2165,
      about two steps each. `TmSettleFrom` and `TmSettleTo` stay: at one
      control the engines do not differ.
    - The gain is firm: `c` 0.59 [0.53, 0.65], and 0.63 at `10+0.1`. The
      base is not: two readings of it are 1.8 steps apart, against a
      line of 2, and the seed is their mean.
    - The 90% line was the wrong check, and it did not fire falsely: the
      stand-in mis-places Basilisk's own onset by two steps of the base.
    - Next: §13.7's two replays on an idle host (the level is owed, since
      a seed moved), then §13.11.
  - **Step 2 prepared** (2026-12-17; packet §13.17): the replays use the
    Tune build of `fc81bba` (9bba3c8b…), and `clock_replay.py` reads L and
    what acts.
  - **Step 2 read: L is 110** (2026-12-17; packet §13.17). The new seeds
    spend 0.901 of the cleared vector's time on own moves 1–20 at
    `TmOptMult` 100, 1.027 at 115 and 1.092 at 130; no stop. Step 3's 23
    runs do not fit the host at once: the dry run's engines ran at 1.03 to
    1.60 Mnps, with both seed runs among the slowest, which would make
    every coordinate act by depth. It ran instead as two waves, each run
    pinned to its own core (maintainer).
  - **Step 3 read** (2026-12-17; packet §13.17). Both checks held. Seven
    coordinates act and stay on the surface: `TmOptMult` (seed 110),
    `TmFallAverage`, `TmFallMost`, `TmSettleTo`, `TmChanges`, `TmBehind`
    and `TmDeepen`. `TmFallScore` 144, `TmFallBase` 2165 and
    `TmSettleFrom` 496 act at neither end and leave it at their seeds.
    `TmSettleTo`, `TmChanges` and `TmBehind` act only across the waves,
    the second of which ran 6% faster, so they are unproven, not dead.
    Next: §13.11.
  - **The tune is specified** (2026-12-18; packet §13.18, amendment 4), zero
    games. Ready for implementation; no engine source changes before the
    bake, and the tune's binary is the replays'.
    - *The runner:* colosseum-cli 0.6.0's overlapped `spsa` is the faster
      one §13.1 waited for: 5,767 games an hour in D.0's smoke against
      4,886 on 0.5.0, 1.18 times.
    - *The shape:* rule 7c's, unchanged. Ceiling 6,000, 30 games an
      iteration on 15 slots, first read at 2,000 (60,000 games, about 10.4
      hours). A live read runs on by the rule (maintainer 2026-12-18).
    - *The surface:* the seven at their seeds and ranges, with `TmBehind`
      ending at 100, where the cut cannot pass the whole optimum. The three
      unproven coordinates stay. `TmOptMult` alone carries the level, and
      every budget constant is named fixed with its reason.
    - *The start is not measured in games* (maintainer 2026-12-18).
    - *Specified:* the surface file and its generator, which
      fails unless every clock option is on the surface or named fixed; the
      `[−10, 0]` run file; `run_d1_fit.py` with three smokes and one queue
      (the tune, the gate, the seeds' gate after an H0), its guards tested
      on synthetic results of both signs.
    - *Found beside it, both in the specification:* `colosseum.ps1` does
      not check an SPRT's resolved bounds, and `test_spsa_surface.py`'s
      test of the clock table has failed since §13.4 added four lines.
  - **The tune's tooling is built** (2026-12-18; packet §13.19), zero games,
    no file under `src/` changed. BAS-S74 (the tune) and BAS-S75 (its gate)
    are registered.
    - `d1_surface.txt` classes all 20 clock options; the tune wrapper takes
      `-RunFile`; `colosseum.ps1` has `-Bracket notworse` and checks every
      SPRT's bounds; `run_d1_fit.py` holds the smokes, the queue and the
      reads beside an adoption.
    - The queue's guards pass 34 synthetic outcomes of both signs and catch
      20 planted faults. Every launcher mode is dry-run.
    - The three smokes passed (2026-12-18, maintainer-run; BAS-S74): no
      fault in 620 games at the ranges' ends and 1,800 of a short tune, and
      both paths proved live.
  - **The tune and the gate are read** (2026-12-19; BAS-S74, BAS-S75): theta
    is adopted by its rule.
    - The tune stopped quiet at 2,000 iterations. Its own gain read is +0.2
      Elo (null SD 1.1), and no coordinate moved a full step: it confirms
      the converted seeds.
    - The gate took H1 at 1,208 games, first-crossing +13.8 ± 10.7 Elo, with
      no fault and 6% less time a move. It shows no harm, not a gain.
    - The runs beside the adoption are cut to one (maintainer 2026-12-19;
      BAS-M43, amendment 1): 2,000 games at `10+0.1`, which can only hold
      the adoption. Those against Stockfish 16, at 4T and at `40/10` are
      dropped, so this leaf's 4T check is D.2's, whose games play this clock.
    - Added the same day (maintainer; amendment 2): 1,000 games at `40/1`,
      read for time losses alone, since the clock had played no
      `movestogo` game.
    - **Both are read** (2026-12-19; BAS-M43) and nothing holds the
      adoption: +12.2 ± 7.9 Elo at `10+0.1`, no fault, 1% less time a move;
      no time loss at `40/1`. At `10+0.1` the second clock takes half its
      clock on 4.4% of moves, the head's on 1.3%; at `3+0.03` it never did.
  - **The clock is the default and the head's is removed** (2026-12-19; packet
    §13.20): `TmForm` and eight settings are gone, `bench 13` is unchanged.
    Compared from stored games with Rarog's port of the same clock, theirs
    fitted spends 4 to 5% more of the base over the first twenty moves.
    Rarog gained by spending earlier at `3+0.03` and not at `10+0.1`, so it
    gives no reason to move this one.
  - **The wall-clock re-read passes** (BAS-R14): the slowest trial costs
    1.76 ms against a reserve of 20, and every median is under 1 ms at one
    thread and at four.
  - **Closed 2026-12-19.** The clock is the donor's whole, so the only test
    inside an iteration stays the maximum and the fail-high stop (A-47). At
    `3+0.03` no move took half its clock; at `10+0.1` 4.4% did, as in
    Rarog's port. The four-thread check is D.2's.
  - **Overridden for this fit** (maintainer 2026-12-15): PROCESS's SPSA
    item 1 (the gain expected, about +2 Elo, is inside any gate's dead zone;
    the purpose is that the values are Basilisk's); BAS-R02's retry
    condition (it read the head's clock, which is not fitted again); and the
    tune against an external engine asked for below (TT-3), which costs at
    least four times the games and has no runner. Stockfish 16 checks the
    result instead.
  - **The donor's fail-high pair is H.3's** (maintainer 2026-12-15), not
    this leaf's.
  - **Score limits settled.** 1.12.0 prints the win-rate scale. The readers
    turn it back to internal units by the position's material
    (`tools/diag/score_unit.py`), so 300, 800 and 1,500 mean what they did
    in B.5 and B.16. `won_battery.py` draws only from its registered PGN,
    which is in internal units.
  - **The census is read** (BAS-M41): 27.8% of the time past the optimum,
    1.8% of moves at three times it, and 0.71 of the base clock spent in
    twenty moves against Stockfish 16's 0.81.
  - **The loss read is withdrawn** unrun (BAS-M42, maintainer 2026-12-14): it
    was to order two candidates, and there is one.
  From C.4.1 (2026-11-28; `analysis/c511_residual_2026-11-27.md` §11.4;
  BAS-M31), a candidate with its own read here: against Stockfish 16
  HCE at `3+0.03` the head spends 43% of its thinking time at phase
  18–24 and Stockfish 48% (102.3 ms a move against 117.6), and the
  whole frontier deficit is realised in that phase. With 1.45 times
  the nodes a second Stockfish searches 1.66 times the nodes a move
  there. Exploratory, from move comments; not a registered read.
  Basilisk's clock (optimum and maximum, `Move Overhead` 10, BAS-R03's
  instability extension, helper handling) audited against Stockfish's shape
  and against Manta's ADR-0065 checklist; SPRT `[0,3]` at STC, a `10+0.1`
  direction check and a 4T zero-forfeit run (archived 9.7).
  The fail-high depth reduction (`B5FailHighReduce`, B.6.6 row 17) was
  this leaf's and is H.3's since 2026-12-15. Its switch left in B.8.2 and
  is rebuilt there from `55e3010` (`search_worker.cpp:608`;
  `analysis/b82_switch_inventory_2026-11-14.md` §3).
  Stockfish's shape: optimum and maximum from clock and increment, with the
  total scaled by falling eval, best-move stability, best-move instability
  across threads and best-move node effort.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Sub-second horizon contraction: assuming fifty moves to go drifts a
    `3+0.03` game to about 155 ms of clock (A-45); hold and reserve (A-46);
    the long-clock stall probe on the PGO build at `180000+2000` (A-47; the
    2026-10-24 probe in `tools/results/stall-probe-20261024/` passed, but
    BAS-R07's tree variants run 2.8–4.1× the optimum there through the
    give-up window, which the fail-high stop cannot reach); a mate
    stop beyond mate in 1 (A-49, B-78); ponder credit (A-42); time changes
    read by the opening's time a move and the clock left (A-54); the
    fail-high stop's threshold if B.5's read calls for it (A-48).
  B.5 inputs (2026-11-09; `analysis/b5_cluster4_research_2026-11-08.md`,
  *Review — B.5.2 accepted with named follow-ups* §1 and §6, and
  research amendment 2):
  - The hole on Cluster 4's arm (A-47). Half of its long root searches
    begin after the optimum: the end-of-iteration test lets an
    iteration start there while the root's best move keeps changing,
    and that iteration does not return. The stop packet's definition
    assumed a window starting before the optimum. On 60 decided endings
    the arm changes its root move 1.7 to 1.8 times as often as the head
    and spends a third more clock, and no stop setting reaches those
    searches. B.5.3's M1 reads the rate by score band on both arms.
  - The effort share divides the last search's best-move nodes by every
    window's nodes of the iteration. With the arm's re-searches the
    share of iterations at or under `TmEffortLo` rises 12 points at
    fixed depth (44.5% to 56.6%); the share at or over `TmEffortHi`
    does not move.
  - The window's width sets these inputs (2026-11-10; BAS-S54 *AUDIT
    READ*, 60 replayed games). From `B5AspBase` 1410 to 19000 the
    fail-high stop ends 27% of searches against 10%, the share at or
    under `TmEffortLo` falls from 36% to 18% (the OFF arm 22%) and the
    share at or over `TmEffortHi` rises from 21% to 32%. B.5.4 fits
    the window under today's measure and the stop BAS-S55 (c) leaves,
    so a change here to the measure or the stop re-reads `B5AspBase`
    and `B5AspGrowth`.
  - The stop is at 2× on the arm (2026-11-10; BAS-S55 *RESULT*): H1,
    +9.3 ± 4.4 Elo over 8,260 games against 1×. The census on that
    PGN reads 1× spending less a move on even positions (78.3 ms
    against 81.7) and more on won and lost ones; 2× leaves more won
    moves at half the clock or more (2.32% against 1.85%), the hole.
    Unexplained and read here: the runner's summary gives 10% more
    nodes a move at 2× for 1.6% more time, from one binary.
  - Cluster 3's arm spends 7 to 8% more time a move in the won band
    than its base at both clocks (the B.4.7 runs, by amendment 2's
    census). A side whose own score reached 1,500 won all 2,260 such
    games there.
  - The clock test inside an iteration stays in this leaf (maintainer
    2026-11-09). It is pulled into Phase B only if B.5.5's long-clock
    condition fails with `B5NegExtMax` 1 unavailable.

  The ADR-0065 checklist:
  - distinct optimum and maximum budgets;
  - the maximum rooted at `go` receipt and never extended;
  - ponder credit used once;
  - the optimum adjusted only by completed iterations;
  - an easy root spends less;
  - a minimum completed depth;
  - helper contributions normalised by helper count.

  Each item is ticked present, absent or different before the donor shape
  is chosen. Read 2026-11-11 (F8 of `analysis/rarog_import_2026-11-11.md`):
  the easy-root item is absent. A root with one legal move, or a one-move
  `searchmoves`, is searched for its whole budget; Rarog's lesson is that
  a forced-move rule must not fire for a one-move `searchmoves` (its
  D.3.8). The forfeit margin is sized on a null pair: BAS-E57's reserve
  sweep lost −64.81. The won-endgame time sink is A.8.16's, not this leaf's.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - Instruments, built in B.16 and read here first: the loss analysis by
    cell (B.16.3, TT-1; `tools/diag/loss_by_cell.py`, BAS-M14's method)
    says which clock situations lose games. Withdrawn unrun, 2026-12-14
    (BAS-M42). It was to be run here, first, on the
    clock- and node-annotated games of C.9's pool gauntlet, the play of
    this leaf's entry head against stronger engines (nothing after the
    freeze changes a move or the speed);
    the wall-clock read (B.16.1, TT-2; `tools/diag/wallclock.py`) is
    re-read on this leaf's head, about seven minutes on an idle host, and
    sizes the overhead the budget must leave, B.16.1's numbers its prior.
  - Method: time levers are measured at the time control they act at and
    tuned against an external engine at release speed, since self-play
    rewards the side that spends more (TT-3); a fitted moves-left horizon
    and a game-time ramp between fitted and tuned values (TT-6).
  - The defects to test for (TT-4) and the first-iteration stop guard
    (A-50) are B.9.1's since 2026-11-05.
  - Negative priors: a lower cap on the longest thinks (−27.1 ± 17.0 at
    40+0.4) and an expected-reply depth floor (TT-5).
  - Its rules on top of a Stockfish-shaped clock (surprise, behind on the
    clock, defence window, early saving, the jump guard; each +5 to +7 at
    40+0.4 and about zero at short controls) wait in H.3.
  Restructure and Rarog sweep inputs (2026-11-05,
  `analysis/rarog_sweep_2026-11-04.md`):
  - The total scaled by best-move instability across threads is D.2's:
    it depends on the helper design D.2 settles, so it is fitted there.
    This leaf fits the clock at one thread and runs the 4T zero-forfeit
    check on the current helpers.
  - A negative prior for that factor: Rarog's pool-view instability lost
    −5.54 (RAR-R05); its retry condition is instability as one input to
    a completed-root confidence, and root instability from a completed
    root snapshot read +6.46 (RAR-X06).
  Node-count and effort inputs (2026-11-15, after B.8.7; maintainer: add
  what the count change showed):
  - The effort term is not the donor's form. Basilisk's is the best
    move's nodes in the iteration's last search over every window's nodes
    of that iteration (`search_worker.cpp:705-707` at `dfa922c`), read as
    a step: at or over `TmEffortHi` 80 the total is ×0.80, at or under
    `TmEffortLo` 25 ×1.20 (`:881-883`). The donor's
    (`search.cpp:571` and `:588-589` at `sf_19`) is the best root move's
    effort over the whole search against every node searched,
    interpolated from 75.8% to 104.5% onto ×0.969 to ×0.714 and clamped
    to [0.693, 0.838]: it only ever shortens a think.
  - So Basilisk's low step is in force most of the time: 55.1% of the
    iterations with a window on `suite_v2` at depth 12 before B.8.7,
    56.7% after it (the high step 10.5% and 11.1%); B.5's input above
    read 56.6%. The ×1.20 is close to a constant, not an easy-or-hard
    signal, and it extends where the donor's term never does.
  - B.8.7 moved the term's input to the donor's unit (once per move
    made) and its firing by about a point. The donor's form is now
    portable exactly: its effort is the root move's own count, summed
    over iterations.
  - The audit ticks each of the donor's factors present, absent or
    different beside Basilisk's: falling eval (Basilisk's score-drop
    extension, `TmScoredropThr`, `TmScoredropDiv`), the best move's
    stability over depths (`TmStability`), the previous move's time
    reduction (absent), instability across threads (D.2's), and node
    effort (above). The donor's shape is built whole as one arm, then
    both arms are fitted, as H.6's rule says for a form a fitted arm
    cannot clear.
  - Then one SPSA of the clock's coordinates on the chosen form (the
    default surface's `Tm*` lines and whatever the donor's shape adds),
    at the control it acts at and against an external engine (TT-3),
    not in self-play. A change to the effort measure re-reads
    `B5AspBase` and `B5AspGrowth` (above).
  Rarog import inputs (2026-11-21, `analysis/rarog_import_2026-11-21.md`
  §2.2; Rarog's D.7.9.1, RAR-R34):
  - **The whole form is the prior.** Rarog's hybrid clock was replaced by
    one donor's time manager whole (Reckless's budget, horizon and five
    factors; its guards kept with their tests). It read **+30.0 ± 8.8 Elo**
    at `3+0.03` and **+18.6 ± 8.2** at `10+0.1`, predicted +4 and +3.
    The hybrid's early under-spend (0.60 of the base in the first twenty
    moves against 0.75) cost far more than a null horizon read suggested.
  - **The pieces a partial port misses** are the ones Rarog's hybrid
    lacked: Stockfish's per-control scale, its cut when behind on the
    clock, and `increaseDepth`. The audit ticks them beside the factors.
    The cut is not in `sf_19`: Stockfish added it later, and it is in
    `84eda064`, this leaf's donor (packet §1).
  - **A zero-game census before the arms:** the share of time spent past
    the optimum and the share of moves at three times the optimum or more,
    on the entry head's games. Rarog's hybrid read 30% and 6.1%, past D.1's
    3% trigger for `increaseDepth`.
  - **Guards against shape:** every piece of the clock is classed as a
    guard, kept with its tests, or shape, replaced by the donor's, before
    the port. The guards are the reserve under `Move Overhead`, the
    proved-mate stop, the first-iteration guard, the tablebase box, the
    single-move rule and the `go` semantics.
  Rarog import inputs (2026-11-30, `analysis/rarog_import_2026-11-30.md`
  §3.6, §3.7 and §7; Rarog's D.20 and D.22):
  - **The cyclic branch** (`movestogo`) is Stockfish's with its
    constants, under Basilisk's reserve. The donor's cut when behind on
    the clock is absent beside it. C.10.6 reads the branch for time
    losses before the 1.12.0 cut; its result, and the joint test's (one
    field at `3+0.03` and at a cyclic control of like length), are read
    here first.
    **Read 2026-12-02, kept** (C.10.6, C.10.7, BAS-X42): no time loss in
    1,400 self-play games at `40/1` and `40/10` (BAS-R11) or in 8,000
    against a field of five (RAR-R40); the even share lost −10.1 ± 4.7 at
    `40/3` (BAS-R13); against the field Basilisk rated Δ +14.7
    [+4.1, +25.2] higher at `40/3` than at `3+0.03`, most of it against
    Berserk. The branch reopens only on a time loss under `movestogo` on
    an idle host, or a longer cyclic read with Δ below about −10 and its
    interval clear of zero.
  - **Negative priors.** Rarog's cap on long thinks under `movestogo`
    read −32 nElo at `40/10` and −279 at `40/1`, a second repair read
    level, and its old budget stayed. A budget that ends a period with
    little clock forfeits on a host stall, not by itself.
  - **Time by phase, sized.** C.4.4 takes the first paragraph's census
    as a registered read on the pass's frontier pair, at `3+0.03` and at
    `10+0.1`. That is the candidate's size in time. The arms here price
    it, on this leaf's entry head, where the census is taken again.
  - **Its place among the levers.** After the speed pass no measured
    lever closes the gap to Stockfish 16 HCE. This candidate is one of
    three unpriced ones, with C.6's fit in games and C.8's.
- [ ] **D.2** `[R2]` Lazy SMP quality
  **State 2026-12-21:** the packet, `analysis/d2_smp_research_2026-12-21.md`,
  maps every question below to the read that settles it. The reads are BAS-R15
  (no games) and BAS-M45 (the scaling legs, the control and the clock's
  check), by `tools/run_d2_reads.py`. Nothing is designed until BAS-M45 reads
  DEFICIENT; the table's layout is the exception, with its own reason. The
  packet's §4 corrects this entry where it no longer holds:
  - the control compares the two estimates by their difference and adds the
    thread speedup, because 200 games miss the imported ±8.7 on an unchanged
    host 42% of the time;
  - S6 has no reader left (the root's first move comes from the record since
    B.5), and Basilisk has no stop vote for D.14's counter to count;
  - the pool compares iteration labels, and D.1's clock lets the main thread's
    run past the depth it searched. BAS-R15 (c) counts how often that decides.
  From D.1 (2026-12-19; BAS-M43, amendment 1): the new clock's 4T
  zero-forfeit check is this leaf's, read on its first 4T games.
  Self-relative scaling before any design: each engine against itself at
  4T against 1T, and against twice its time at 1T, so that four threads
  are priced in the engine's own doublings. Stockfish 18's and Reckless's
  legs are imported, sibling-free, from Rarog (BAS-X41: Stockfish 18 D
  1.54, Reckless 1.49, Rarog 1.36); Basilisk plays its own threads and
  time-odds legs (and 8T, without an imported reference) with the host
  sampler beside them (`colosseum.ps1 -ThreadsB` and `-BaseMsB`,
  `tools/host_sampler.ps1`, `tools/diag/smp_read.py`), plus a 200-game
  control of Stockfish 18's threads leg that must land inside the imported
  interval, or the host has changed and the references are re-played.
  Stockfish 18 is a reference; the donor stays Stockfish 19 (maintainer
  2026-11-05).
  Before those games, the zero-game reads (about fifty minutes in Rarog):
  time-to-depth at fixed depth, 4T against 1T (RAR-R29: four threads
  reached a fixed depth with about four times one thread's nodes, X
  0.87); the main thread's TT hit rate at 4T against 1T (RAR-R33); B.5's
  S6 counter (the root TT move against the last iteration's best) at 4T.
  The design questions: helper diversity, shared TT, shared correction,
  pawn and continuation histories (Stockfish shares them per NUMA node) and
  soft-stop voting. The gate is a 4T SPRT `[0,5]` with a null pair first,
  and only against a measured defect (archived 9.10.b; BAS-R04–R06).
  BAS-C05's TT publication incoherence is a known defect owned here: a
  coherent layout that costs no measured NPS replaces it (both earlier
  repairs cost 3.91% and 1.22%).
  Speed pass input (2026-11-16, B.8.10, `analysis/b88_speed_packet_2026-11-15.md`
  §13): the table prefetch across the make (X0, kept) predicts the child's
  key at every make and costs about 1% of a node where it buys nothing
  (−1.02% at Hash 1, +0.56% at Hash 64, +1.13% at Hash 256, one engine;
  +1.32% with fourteen engines). A form that keeps the lead and pays less
  (the key or the prefetch only where the probe is likely to miss the
  cache) is a question for the table's redesign, read by PROCESS *NPS*'s
  rule for a memory item; a new layout moves the cost and the payoff both.
  Rarog import inputs (2026-11-21, `analysis/rarog_import_2026-11-21.md`
  §2.3; priors only):
  - **Shared correction** (Rarog's D.13 card, Reckless's form): the pawn
    and non-pawn correction tables shared per NUMA node.
    - A read is a relaxed 16-bit load and an update a relaxed load and
      store, so a racing update may be lost, never torn.
    - One thread plays the same, bench exact, for a pointer load a node.
    - The four-thread acceptance is costed at 13 to 18 hours for an SPRT
      `[0,5]`, or 1 hour 45 minutes for a no-harm read.
    - Stockfish shares correction, pawn and continuation histories per
      NUMA node (`SharedHistories`).
  - **Soft-stop voting, at zero games first** (Rarog's D.14): a `diag`
    counter at 4T, on 300 positions at `3000+30`, counts the searches in
    which a thread that voted to stop would have withdrawn its vote before
    the pool stopped. Under 2% of searches, withdrawal is `NO_CHANGE`.
  - **The prefetch's place** (Rarog's D.7.8.12, pooled PGO NPS):
    - prefetching the child's cluster before the make, from the key the
      move will produce, read +1.09%;
    - moving it up to where the move is picked, before the pruning
      rules, read a further +1.12%;
    - prefetching the correction and pawn entries as well read nothing
      once the table's line was hidden.

    A candidate for the cheaper form asked above, read by the same rule.
  Engine audit inputs (2026-11-12,
  `analysis/b64_engine_audit_2026-11-12.md` §6): the table's rules
  where they differ from the donor's and no record says why, read at
  the hash and control this leaf measures at:
  - Replacement ages an entry by 2 a search (plus 2 for an exact
    bound); the donor by 64. A current entry was evicted beside a
    stale one in 0.02% of live evictions at Hash 64 over 610 self-play
    searches and in 1.9% at Hash 16 in `bench 17`: nothing at the
    gate's conditions, something when the search outgrows the table.
  - A declined same-key store drops its move (the donor writes the
    move first): 0.28 to 0.36% of same-key stores.
  - No PV bonus in the overwrite test and no secondary aging of a
    decisive inexact entry; nothing stored at a node without moves
    (the donor stores at `depth + 6`).
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Self-relative 1/2/4/8T scaling and hash adequacy (D-44, D-45); the first
    touch of per-thread tables before the first `go` (D-21).
  - Code audit 2026-10-27 (S6's helper side): helpers overwrite the root
    key the main thread reads its first move from; read with B.5's S6
    counter at 4T.
  - From B.5.2's review (2026-11-09; the B.5 packet, *Review* §3): on
    Cluster 4's arm the helper's root filter numbers the moves that
    pass `searchmoves` and the tablebase filter, in generation order;
    the old root numbers them in the picker's order, before the
    tablebase filter. `multipv_lines` is counted without the filter, so
    a filtered main thread with more lines than its record would index
    past it. The pool sets no filter today, so neither is reachable;
    the helper design this leaf settles takes one form.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - A candidate for BAS-C05's coherent layout (TP-1): 16-byte entries, four
    per 64-byte bucket, each verified by XOR (a 48-bit key tag and the
    static eval in one word, XORed with the data word, so a torn write
    fails the check), the bucket chosen by multiply-high so a Hash that is
    not a power of two is used whole. It read +6.30 ± 5.06 at Hash 16
    against its own 24-byte layout. Here it trades about a third of the
    entries per MB for coherence; BAS-C05's retry trigger names exactly
    such a redesign, priced against the −3.91% and −1.22% repairs.
  - The store race (TP-2): reusing an entry's old move and eval after
    another thread rewrote it; re-check the tag first.
  - Per-thread state aligned against false sharing at every make and
    unmake (TP-3).
  - Priors (TP-4): a fine-grained helper LMR bias +4.91 ± 7.97 at 8
    threads (from Reckless); thread vote −3.5 and optimism per thread
    +0.9; a helper one iteration ahead on the PV, no gain.
  - Contracts (TP-5): tested in B.9.1 since 2026-11-05.
  - Tests that land with the layout decision (2026-11-11; Rarog's
    D.5.17, TT-12): a deterministic torn pair the validation must
    reject; a false-hit bound from a seeded key set on a small filled
    table (at 5,000 entries in 16 MiB an 8-bit tag would pass unseen);
    a four-thread hammer on one cluster. B.9.1's ThreadSanitizer cell
    drops its one suppression if the layout becomes coherent.
  Restructure and Rarog sweep inputs (2026-11-05,
  `analysis/rarog_sweep_2026-11-04.md`):
  - The total time scaled by best-move instability across threads, from
    D.1, fitted after the helper design, with D.1's RAR-R05 prior.
  - The thread-result choice: Basilisk takes the deepest thread, then the
    higher score (`search_thread_pool.cpp`, `merge_results`); Rarog keeps
    a score- and depth-weighted vote it judged stronger, unmeasured;
    Triumviratus's thread vote read −3.5 (TP-4). Read, not assumed.
  - Rarog's legacy SMP negatives, not in this leaf until now (the
    2026-10-24 audit read them; the mapping was lost): a symmetric early
    stop vote at 2T lost −15.85, because taking the first of the votes'
    expiry estimates biases time downward, so the soft target is an
    estimate and the maximum is the budget (RAR-R04); helper-history
    blending read −0.52 and its ordering jitter was reverted, with the
    advice not to escalate to sharing continuation or pawn histories on
    that prior (RAR-R06); helper iteration staggering showed nothing once
    read with enough samples, NPS scaling 1.81/3.95/7.88/12.31 at
    2/4/8/16T beside a depth at fixed time 0.8 to 1.0 ply shallower and
    usable TT cutoffs per probe +76% from 1T to 16T (RAR-R07 to RAR-R10).
  - The method those reads taught: one engine process per cell, arms
    alternating, 40 to 80 pairs, and a null run under the identical
    protocol; an n = 6 cross-process time-to-depth read swung 21.6%.
- [ ] **D.3** `[R2]` Tablebase policy
  It was D.4 until 2026-11-05, when the lifecycle step D.3.2 moved to B.9.
  Probe depth and limits, WDL and DTZ in conversion, interaction with C.5's
  recognizers; the root and PV lines already follow Stockfish (BAS-C13), and
  in-search probing does from A.8.14.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - DTZ ranking (A-59). The cold root reads on the clock (A-57) and the
    root ranking that ignores the game's repetitions (A-58, which cost
    BAS-S39's game 4965 a clean tablebase win; `tools/results/a1134-tb-gate/`)
    are B.9.1's since 2026-11-05, repairs before the release.
  - Code audit 2026-10-27 (S11): A.13.4 moves the in-search WDL probe
    after the TT probe and cutoff, the donor's order; probe depth and
    limits stay here.
  - To read against Basilisk (2026-11-11, `analysis/rarog_import_2026-11-11.md`;
    Rarog's PROTO-9 and PROTO-14, found in itself): whether the PV
    extension and the root gate on the loaded tables' size or on
    `SyzygyProbeLimit`; whether `SyzygyProbeDepth` gates every probe
    where the donor gates only the largest loaded size.
  - Added 2026-11-18 (maintainer): **Stockfish's probing code as an
    option, not a plan.**
    - Fathom stays the prober while it works. Fathom is the MIT-licensed
      standalone form of Ronald de Man's code, from which Stockfish's
      `tbprobe.cpp` also grew.
    - It is replaced only if this leaf measures a reason:
      - a probe cost that shows in NPS or time to depth with tables
        loaded;
      - or Fathom causing thread or integration defects again, after
        B.9's repairs (its `exit()` on a failed map, non-ASCII paths, its
        root buffer).
    - The replacement would port `sf_16`'s or `sf_19`'s `tbprobe.cpp`
      (GPL-3) onto Basilisk's board, under Stockfish's existing
      attribution, with B.9.3's hard-verdict tests and the truth cohort as
      its correctness bar.
    - It removes only Fathom's MIT notice: the GPL text ships regardless.
- [ ] **D.4** The hand-crafted field survey's evaluation forms
  Added 2026-12-16 (maintainer: Basilisk tries the hand-crafted field's
  ideas too, to get above Stockfish 16 HCE). The source is Rarog's survey
  of TCEC Season 30's hand-crafted division, read at `6674023bea` by the
  import exception; `analysis/hce_survey_placement_2026-12-16.md` restates
  it, sets Basilisk's evidence beside each finding and places it, so no
  leaf here reads Rarog. It reopens C.9's freeze for its own forms and their
  fit only.
  - **The boundary.** Weiss (GPL-3.0), Lynx (MIT), Clockwork (AGPL-3.0) and
    Sirius (no licence) give ideas only: no code, formula, table or
    constant from any of them. Values are Basilisk's own, fitted on game
    results in its own corpora; C.7.2's boundary binds every form. Their
    Elo figures are their own self-tests, priors that order reads and accept
    nothing. A form that lands names its source in `README.md`'s
    acknowledgements at E.3.
  - **What is placed here** (the packet's §5): the joint fit (F1); a bounded
    curve for king danger (F3); and from F4, threats by attacker, victim and
    whether the victim is defended, a fitted imbalance table (the C.3.6
    pin's retry), and a second mobility table for rooks and queens. Typed
    pins inside king danger and threats by the side to move read under
    Phase H's line: each enters only as part of a form this step chooses
    anyway (king danger's inputs, the threat table's index), and otherwise
    goes to H.1. Incremental attack tables (F6) are read only if the
    admitted forms cost more than their budget.
  - **Not placed:** the fitting recipe (F2) and passers graded by their
    path (F4), which Basilisk already has; king-bucketed piece-square
    tables (F5), refused by C.7.2's boundary; their searches, Weiss's
    trend term and Lynx's speed work (F7). The four engines (F8) go to
    E.1.
  - **Order.** After D.3 and before Phase E's checkpoint, so that E reads
    the head the forms leave. D.4.1 loads no host, so the maintainer may
    start it out of its order.
  - **Prior.** Planning prior +4 Elo, 80% band −1 to +10, net of cost.
    Against it: BAS-E71 (−0.5 ± 1.9), BAS-E72 (+1.5 ± 3.1, not kept for
    its cost) and BAS-E68. For it: Stockfish 16's evaluation leads the
    head's by +27.7 ± 8.0 at equal nodes (BAS-O27).
    - [ ] **D.4.1** `[R3]` The survey's forms: card and registration
      Zero games, no engine code. For each family: the four questions with
      file and symbol; where it is computed, its place against the two lazy
      exits and its budget in ns a node at 1.5 Elo a percent (BAS-M31); its
      kill read and that read's line, frozen before it runs (the packet's
      §5). The joint fit's treatment of every clamp, override and endgame
      scale, and whether C.6.4's game-tuned king-danger knobs are freed
      or held (a categorical switch if this card cannot settle it). The
      cluster's prediction, frozen. Closes with a handoff or `NO_CHANGE`,
      which drops D.4.2 to D.4.6.
    - [ ] **D.4.2** `[I2]` Instruments: the joint fit and features
      Tools only, `src/` unchanged and `bench 13` exact: the tuner's joint
      mode, one gradient over the linear surface, king danger's inputs and
      curve, the imbalance and the traced winnable and scale numbers, its
      wire check the derivative against finite differences on the
      engine's integer arithmetic; the new families' features from a FEN
      in BAS-O26's screen; the king-danger sum in the tuner's dumps and
      the curve's fit on it. Each method gate fails on a known-bad input.
    - [ ] **D.4.3** `[V]` The kill reads, zero games
      Each family by its registered read and line, on Basilisk's own
      corpus, with a bootstrap over games:
      - the joint fit against the alternating stages from one start (F1);
      - the bounded curve against the square on the dumps, every other
        value held, then its inputs restated (F3), typed pins among them;
      - the threat table by BAS-O26's static screen, the side to move as
        its second arm;
      - the imbalance by the C.3.6 pin's retry trigger, the head's form
        and the reparametrised table;
      - the rooks' and queens' second mobility table by the same screen.
      Admits a cluster or closes D.4 `NO_CHANGE`.
    - [ ] **D.4.4** `[I2]` The admitted forms behind one switch
      PROCESS's cluster shape: one umbrella switch, off by default with
      the fingerprint exact at every commit. The cost in pooled nodes a
      second, read with the maintainer's leave. Past its budget, the
      attack tables' share of node time from one profile (F6), which
      opens a speed sub-step by amendment only if it clears its line.
    - [ ] **D.4.5** `[R2]` Independent review
      In a separate session: the fingerprints and tests reproduced and the
      code held against the handoff, its acceptance recorded before any
      fit.
    - [ ] **D.4.6** `[V]` The joint fit, the gate and the aim's meter
      The joint fit on Basilisk's own corpus, values its own; the
      pre-game check (`tools/texel/pregame_check.py`); then the gate,
      registered before any game: an SPRT, release against release,
      `3+0.03` 1T, `[0,3]` by default, its bracket, cap and length at
      zero put to the maintainer first. The standing endgame audit reads
      both arms. Then BAS-M36's recipe against Stockfish 16 HCE, the
      aim's meter, which accepts nothing. The maintainer runs the games.

- [ ] **D.5** `[V]` Speed reads on colosseum-cli (ANY TIME) — after its steps 23–25
  Added 2026-12-17 (maintainer). The reads D.0 kept outside the runner move
  onto it once it can serve them all, probably with 0.7.0. Until then they
  stay as they are, and every speed read in between uses the current
  method.
  - **Waits for** these steps of the runner's plan:
    - step 24, more than two NPS arms;
    - step 25, a read on a loaded host with process CPU time;
    - step 23, busy cores per engine.

    Step 26, raised priority, is not needed (maintainer).
  - **Moves:**
    - **The pooled NPS read** (`nps_read.ps1`, `nps_pool.ps1`,
      `diag/nps_read.py`) moves onto `colosseum-cli nps`: pooled builds,
      the bench positions, a fixed node count. Its gain, no-regression and
      extend decision is kept over the runner's JSON, as `spsa_read.py`
      keeps its verdict over `spsa read`.
    - **The loaded cohort read** (`cohort_read.py`) moves onto step 25.
    - **The host sampler** and `smp_read.py placement` move onto step 23.
    - **The three-engine rates** move onto step 24.
  - **Qualifies** by reading both methods on the same pools:
    - a null read, one pool on both arms, inside its intervals;
    - on the next real speed read, the runner's ratio and verdict against
      `bench`'s, inside the reads' intervals.

    Where they disagree, the bench read stays and the difference goes to
    the runner's maintainer as a request with its numbers. The first
    suspect is the runner's timing from outside the engine (the command to
    `bestmove`). The reads wait for an idle PC the maintainer grants.
  - **Adopts** the colosseum-cli release that carries those steps, with
    D.0's checks: the two digests, the guard suite, a dry run of every mode
    and the live smokes.
  - **Not in it:** the ponder referee (`ponder_match.py`), which waits on
    the runner's requests P1 and P2.
  - **Closes** when the moved reads pass their tests and that
    qualification, and the tools they replace are removed with a HISTORY
    note.

## Phase E — Classical checkpoint and release

- [ ] **E.1** `[V]` Attribution checkpoint
  Attribution checkpoint (archived 9.9): the final head against 1.10.1 and the
  B.11.1 and C.9 heads at STC, `10+0.1` and 4T; attributed Elo per programme
  from the accepted SPRTs; every deficit meter; NPS; the maturity checklist.
  - The architecture counts of the 2026-10-27 audit (§3) are measured
    again on the release head with `tools/diag/source_census.py`
    (Rarog's E.1 re-runs its architecture review the same way).
  - With tables (Rarog H30, `analysis/rarog_sweep_2026-11-04.md`): a read of
    the head against the last release with Syzygy loaded at STC, because
    the search probes on its own (A.8.14, A.13.4, D.3's policy) and CCRL's
    testers use tables; conversion and threefold counts beside it (BAS-S39's
    game 4965).
  - The aim's meter (§1, maintainer 2026-12-19): the head against Rarog's
    strongest build and against Stockfish 16 HCE, head to head, at
    `3+0.03`, `10+0.1` and four threads, its sizes set at the registration.
    It replaces the field read of 2026-12-16 (the survey's F8), whose four
    added engines BAS-M44 has rated and read beaten, without a fault or a
    time loss.
  - One match against the last classical Stockfish master (maintainer
    2026-12-19): tag `SF_classical`, `9587eeeb`, which has played in no
    field as an engine. The head plays it once, 2,000 games at `3+0.03`,
    1T (about ±9.6), registered with the meter above. Its interval above
    zero, the engine is beaten and leaves; otherwise it joins the two of
    §1. It is built locally first, by the recipe of the Stockfish 16 HCE
    file, its evaluation checked to be the classical one.
- [ ] **E.2** `[V]` Classical target gate
  Target gate: the pool measurement of section 1 at 1T and 4T. Met, or not met
  with the measured shortfall per engine recorded. The 4T arm is
  sibling-free (PROCESS *Harness*, BAS-X41); BAS-M11's 4T baseline was
  played unpinned.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Pools on ARM hosts record native or emulated per engine and do not count
    for E.2 (D-35); opponents at 10 ms overhead (D-41); a field that brackets
    the engine, with Rarog's CCRL map (D-42); the hash rationale at 4T (D-45);
    contempt as the registered lever, as in Rarog's E.2 (C-121); 1.9.3's clock
    reached -22 ms in one M4 game under a 2,000 ms margin (audit,
    tournaments).
- [ ] **E.3** `[M]` Classical release 1.13.0 after Phase E
  Release (archived 9.10): **1.13.0**, whatever E.2 reads; E.2's result is
  recorded, not encoded in the version (maintainer decision 2026-10-24,
  replacing "2.0.0 if E.2 is met, else 1.11.0"; 2.0.0 is the first NNUE
  release, F.9):
  changelog, CTest and sanitizers, target-native ISA checks, reproducible PGO
  assets, prior-release STC, LTC and 4T gates, cut through A.8.6's flow on
  maintainer instruction. (E.3.1 moved to A.8.6 on 2026-10-06.)
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Originality and licence disclosure before the cut (D-69; Rarog's E.3.0):
    B.11.3's scans repeated on the candidate and its disclosure brought up
    to date (Stockfish 19's time-manager constants as D.1 leaves them); short
    user-facing text (D-71); E.2's 4T pool read beside the head-to-head
    (D-43).
  The reported score (2026-11-21): `tools/wdl_fit.py`'s check is run on
  the candidate against C.10.1's constants. Phase D moves neither the
  evaluation nor its scale, so a failed check is investigated before any
  refit.

## Phase F — NNUE (own data only)

**Rules.** Networks train only on data generated by Basilisk's classical head
and later its NNUE heads. Stockfish is the runtime donor. The trainer
(`D:/code/net_trainer`, whose `.mnn` format is the cross-engine contract,
against Bullet) is chosen at F.0. The architecture ladder is ours. The
classical evaluation stays in the tree as the datagen baseline and the
fallback, which is why the archived "optional HCE fallback" phase is dropped.
The classical evaluator in releases (Rarog's Phase F rule of 2026-10-22,
adopted 2026-11-05; `analysis/rarog_sweep_2026-11-04.md`): the HCE ships as
a selectable evaluator in the one binary only while it is the strongest
classical version. Each release whose search changed reads its classical
arm against the strongest classical release (2,000 games at STC), and a
loss whose interval excludes zero drops the option. The scale-sensitive
search constants carry one overlay per evaluator, fixed at F.6, so that a
fallback never plays with network-fitted margins.

**Order** (2026-11-11, Rarog's of 2026-11-05;
`analysis/rarog_import_2026-11-11.md` §4): no step waits for a later one.
The engine reads a network exactly
before any is trained (F.1, F.2.3); the trainer is proved on a pilot
slice and sizes the corpus (F.2.4) before the corpus is generated
(F.2.5); the first nets are judged in games only once inference runs at
speed (F.5, F.6). F.2.1, F.2.2, F.3 and F.4 are retired numbers
(HISTORY's number map).

- [ ] **F.0** `[R3]` NNUE investigation
  Investigation (archived 10.0–10.3): board events and accumulator ownership,
  the trainer and its quantisation and export contracts, data format and
  splits, the first architecture (at least Gyatso's single-bucket 768×1024
  perspective net, CCRL 3258 at 40/15) and the cost ledger; frozen handoffs
  for F.1 and F.2's sub-steps.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - Triumviratus trains on public Leela and Stockfish data, which this
    phase's rule excludes; its architecture, inference and training method
    transfer, its data recipe does not.
  - Cost ledger points measured there (TN-1, TN-3): L1 2048 −20% NPS, L1
    1536 −11.2%, four input-layer experts at L1 1024 −7.5%; a mobility
    input block −16.2% untrained; the network on large pages +6.7% at
    250 MB.
  - A refusal prior (TN-6): a policy network inside alpha-beta lost in four
    forms (−85 to −22.8); ordering already reached 79.2% first-move cutoffs
    without a hash move, and a static prior computed at the parent loses to
    histories that adapt to the subtree.
  - Triumviratus's seven networks, with what each cost and taught, are the
    review's §4.12 (TD-9 to TD-16); F.0 reads them before choosing the
    first architecture and recipe. Its next-network design is the model
    for every network step here: CPU-only gates first (speed of the shape
    with a random net, bucket-change rate in the tree, occupancy per
    bucket on the training data, engine against trainer), then small proxy
    trainings each judged by an SPRT, then one full run; close calls take
    the conservative choice (TD-16).
  - The state of Stockfish's networks as of October 2026, a free survey
    for F.7: PSQT removed (SFNNv17), int8 first-layer weights trained by
    clamping, king × opponent-queen buckets and 32 layer stacks (SFNNv18,
    about +4 at STC and LTC together, every single change failing alone),
    row pairing in the update (+5 to +7% NPS), learned routers for the
    layer stacks, pawn input blocks in test (TD-16).
- [ ] **F.1** `[I2]` Board events and accumulator scaffolding
  Board events and accumulator scaffolding, behaviour-neutral for the HCE:
  factual per-ply dirty-piece deltas, evaluator-owned per-thread stacks,
  refresh and unwind semantics, randomized differential tests, exact
  fingerprint, cost recorded (archived 10.1–10.2).
  Contract fixed 2026-11-14 (`analysis/b7_frontier_review_2026-11-14.md`
  §5, research amendment 1 to B.7.2's packet): make writes nothing for
  the network and `UndoInfo` gains no field. The delta of a ply is the
  triple the search holds at every make (the move, the piece that moves,
  the piece captured), stored at the make call site in the evaluator's
  stack. A null move stores an empty entry, and unmake does nothing. The
  triple is complete (at most four piece changes) and reversible, so a
  lazy update walks it back to the last computed ply, and a king-bucket
  refresh is taken at the current ply from the twelve piece bitboards.
  The board keeps those bitboards, the king squares and the occupancy
  directly readable and carries no evaluator state. F.1's cost target is
  zero on the pooled read.
- [ ] **F.2** Network contract, trainer and corpus
  Four sub-steps in the order of work (2026-11-11): the engine reads a
  network exactly, the trainer is proved and sizes the corpus, the corpus
  is generated, and the classical evaluation is refitted on it.
    - [ ] **F.2.3** `[I2]` Scalar integration, integer-exact conformance
      It was F.4 until 2026-11-11.
      Scalar integration: the network file contract and integer-exact
      trainer/engine conformance; clean HCE fallback (archived 11.2).
      It is proved on nets the trainer exports untrained, random and with
      perturbed parts, so it needs no trained net and comes before every
      training run.
      Prior: tag `archive/nnue-local` holds the 2026-07 scalar `.mnn` loader
      and its conformance test; F.2.3 decides whether any of it is reused.
      Embedding (code audit 2026-10-27): `#embed` puts the network file in
      the binary without a generated object or a resource step; it is
      C++26 but available as an extension in C++23 mode from GCC 15 and
      Clang 19, below the release matrix's floor (G.2's C++26 note).
      Triumviratus review inputs (2026-11-03,
      `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
      - Conformance gates before any training run (TN-9): an integer
        evaluator matching the trainer on exported nets; loader indices against
        python-chess; a random net whose per-bucket parts are perturbed, since
        zero deltas hide a wrong bucket index; engine against evaluator move by
        move across bucket changes; incremental against refresh at every node;
        a golden position set bit-identical after any rewrite.
    - [ ] **F.2.4** `[I2]` Trainer hardening and the learning curve
      It was F.3 until 2026-11-11; its baseline nets are F.6's.
      Deterministic pipeline, two seeds per configuration, validation selects,
      test opened once (archived 11.0.a, 11.1).
      It trains on a pilot slice generated to F.0's data contract
      (maintainer-run, hours), checks the recipe against a reference recipe
      there, and reads the learning curve (effective independent rows, label
      depth) that sizes F.2.5's corpus. Its runs are judged by holdout loss;
      nets are first judged in games in F.6, once F.2.3's conformance and
      F.5's speed stand.
      Triumviratus review inputs (2026-11-03,
      `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
      - Watch holdout loss at fixed λ=0 and λ=1, never the moving training
        loss: a λ cycle climbing back to 1.0 made Triumviratus's network imitate
        the labels, its game-result loss stopped where its Elo flattened, and a
        fixed λ restored the gain (TD-1).
      - Registered checkpoints with Elo targets; an early logarithmic fit
        mispredicted the plateau (TD-2). A restart cycle at a fraction of the
        peak rate moved a plateaued run; the final net averages the last epochs'
        weights (TD-3).
      - The loader, not the GPU, was the limit; files drawn uniformly over-read
        small files; sampling by piece count fed the endgame buckets; soft
        rather than hard early skipping (TD-4).
      - Its first network's failures, each visible in the command line (TD-11):
        no factoriser, a pure-evaluation target (λ 1.0) and a stop on a flat
        validation loss read −102 against the reference; with the factoriser,
        about 400 epochs and a λ squeeze, −39. A recipe is checked against a
        reference recipe before a GPU hour is paid.
      - Judging checkpoints (TD-12), applied in F.6: at 20+0.2 or longer
        (one net read −27 at 8+0.08 and −84 at 20+0.2) and against one
        fixed anchor
        (checkpoint-to-checkpoint gains summed to +71 where the direct gap
        closed by +28); the first epochs after a restart at a higher rate are
        recovery, not progress; a validation loss computed at a moving λ cannot
        rank checkpoints.
    - [ ] **F.2.5** `[V]` Data generation at scale
      It was F.2.1 until 2026-11-11.
      The corpus F.2.4's learning curve sizes: unique positions, by-game
      splits, manifests and hashes, maintainer-run (archived 11.0.b).
      Reference forms from Rarog's F.0 and its datagen step: node-limited
      self-play with soft and hard caps, opening
      books sampled by inverse use-count (`gyatso_read`, audit 2026-10-24).
      Triumviratus review inputs (2026-11-03,
      `analysis/triumviratus_review_2026-11-03.md`; IDs are its items), read
      for self-play data, since Basilisk's networks train only on its own
      games:
      - One label scale per run (TD-9): Triumviratus re-labelled every
        source with one evaluator before mixing, because two target
        distributions in one run train toward neither. Self-play from
        successive heads is re-scored by one search before it is mixed.
      - Label strength decides more than volume (TD-9): its network trained
        on Stockfish's 5,000-node self-play alone ended −84 against
        Stockfish's net, and a second stage on data with stronger labels
        closed half the gap. For self-play, stronger means deeper: the node
        budget per label is sized by the learning curve, not by throughput.
      - The stream's shape is measured, not assumed (TD-10): files drawn
        uniformly over-read small files; positions by piece count shaped
        toward endgames, which a material bucket otherwise starves; soft
        early skipping rather than hard; the positions the search actually
        evaluates compared with the training stream bucket by bucket (on
        Triumviratus the search held 2–3.5× more unbalanced material pairs
        than its data), with game positions at every ply as the source.
    - [ ] **F.2.6** `[V]` Classical refit on search-visited data
      It was F.2.2 until 2026-11-11.
      Added 2026-10-24 from Rarog's open plan (its F.2.1 then, 2026-10-22,
      `analysis/phase_c_review_2026-10-19.md` question 3). Rarog's same-search
      meter left 99 Elo that was not in the evaluation families, which read at
      static parity with the donor on played positions (RAR-E70), but in how
      the evaluation scores the positions the search visits. F.2.5's data is
      those positions with deep labels. The frozen classical evaluation's
      whole surface is refitted on it with C.2's protocol, screened statically
      on held-out rows and the frozen test, and gated as an evaluation change
      against the strongest classical release, with the same-search meter
      re-read at the close. A win is released as the classical line's next
      version; a loss closes the classical programme `NO_CHANGE`.
      Not a candidate here (2026-12-16, the survey's F5): piece-square
      tables bucketed by each king's square, which Rarog placed in its
      classical refit. C.7.2's boundary refuses them in the hand-crafted
      evaluation; in the network they are F.7's king buckets.
- [ ] **F.5** `[I2]` Incremental and SIMD inference
  Same-net parity on every move type, SIMD tiers with the scalar reference
  retained, cost attribution (archived 11.3).
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - Measured there (TN-7): a refresh cache per bucket; a pawn-block
    refresh cache keyed by the pawn bitboards (+2.8%); the hybrid update on
    king moves (Stockfish `db98633b`, +3.4%); both perspectives in one
    dirty-list pass (+1.5%); first-layer neurons permuted at export so zero
    blocks are skipped (+2.5%, bit-identical); no feature opened and closed
    inside one capture; the System V convention for inner functions on
    Win64; the network on large pages.
  - Memory is the cost: 47% of last-level misses in the incremental update
    (TN-8). A split accumulator cost +12% cycles; 8-bit weights quantised
    after training were slower than the bandwidth they saved (TN-5).
- [ ] **F.6** `[V]` First nets, then the search re-fit for the network
  The baseline nets first (F.3's until 2026-11-11): two seeds per
  configuration on F.2.5's corpus, validation selects, the frozen test
  reports once, and each net is judged at `20+0.2` or longer against one
  fixed anchor in a sibling-free slot (TD-12, in F.2.4's list). Then the
  search: score scale, correction, margins, qsearch and SEE thresholds,
  using C.8's protocol (archived 11.4.a–b); BAS-R02, R03, S08 and S09's retry triggers are
  reviewed here. The classical evaluator keeps its own overlay of the
  scale-sensitive constants (Phase F rules).
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - The eval scale per piece-count bucket recalibrated for each net, but by
    games: matching the raw ratio to the previous net lost; the
    scale-dependent margins retuned on the final net; blend constants
    inherited from another net tuned on this one (TD-8).
  - Network gains shrink at longer controls and hide behind shared cores:
    one net read +0.8 at 75 concurrent games and +23.4 at 38 (TD-7).
  - The printed score's scale is refitted here, per network, with
    C.10.1's tool and Stockfish's form (G.2's until 2026-11-11; TA-2;
    Rarog's F.6). Since 2026-11-21 the first fit is C.10.1's, on the
    classical head, so 1.12.0 already prints +1.00 as an even chance to
    win; each network gets its own constants.
- [ ] **F.7** `[R3]` Architecture ladder, one axis at a time
  Architecture ladder: output buckets, king buckets with mirroring, then
  relation and threat inputs, one axis at a time with multiple seeds; each net
  gated against the previous (archived 12.0.b).
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - Axes Triumviratus measured (TN-1 to TN-3): input-layer experts by total
    material, a shared base plus zero-started deltas (about +15 with its
    retune); per-side experts by the opponent's non-pawn material with int8
    king-relative weights and a cached pawn-king subnetwork (+10.3 ± 4.3);
    a passed-pawn block (+7); a pawn-pair block (+18 with own self-play
    data); threat inputs. Bucket keys can be chosen by measurement: its
    network's own regimes followed material × queens (TE-2).
  - The zero-initialised graft as a cheap screen for a new block, and its
    limit: frozen later layers may not use the new information (TN-4).
  - Negative priors (TN-5): averaging two buckets near an edge, a split
    accumulator, fixing the root's bucket for the whole search.
  - The order it climbed and what each rung bought (TD-13): threat inputs
    over plain king-relative inputs (+50 for the engine), a pawn-pair block
    grafted (+18), a passed-pawn block (+7), the whole net trained from
    scratch on one label scale (+23), then saturation: more epochs, an
    annealing tail and fine-tunes all read zero, and only capacity paid
    (material buckets, +15). Capacity is priced in speed first (L1 2048
    −20% NPS).
- [ ] **F.8** `[V]` Data frontier
  On-policy refresh with the strongest net, deduplication, hard-position
  mining; repeat while a cycle accepts (archived 12.0.a, 12.0.c).
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - More epochs on data of the same family moved a converged net by 1% in
    scale and 0 Elo; per-bucket fine-tunes +0.7 (TD-5). Hard examples
    (positions lost, or where a deep search contradicts the static score)
    need a dedicated generation at scale (TD-6).
  - A refresh adds new information, not more of the old: Triumviratus's
    one refine with its own self-play (6.5% of the mix, repeated ten times)
    rode with a new input block and new data, and its gain cannot be split
    between them (TD-14). Each refresh is gated against the previous net on
    the fixed anchor (TD-12).
- [ ] **F.9** `[M]` NNUE release
  Beat the classical release at STC, LTC and 4T; platform matrix; the
  classical arm's read against the strongest classical release (Phase F
  rules); version
  **2.0.0** (archived 11.4.c, 11.5; maintainer decision 2026-10-24);
  B.11.3's scans repeated on the candidate, with the trainer and the
  network's provenance named (PLAN §5). Open
  decision for this leaf: whether releases from 2.0.0 on use integer
  versions, as Stockfish does (Stockfish 17, 18), instead of X.Y.Z.
- [ ] **F.10** `[V]` CCRL top-100 gate
  Submit; the list decides; the shortfall is fed back into F.7 and F.8.

## Phase G — Scaling, platforms and the top 50

- [ ] **G.1** `[R2]` High-thread and NUMA
  8/16/32T scaling measured as time-to-depth and strength, TT and network
  placement, large pages, affinity (archived 13.0).
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Large pages moved to B.8.4 (D-8).
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - Threads spread over NUMA nodes, one network copy and one set of shared
    histories per node, each thread's handle on its node (TP-6).
- [ ] **G.2** `[I1]` Platform and product
  Compilers and ISAs on native hardware with behaviourally identical portable
  fallbacks; the optional universal CPU-dispatched binary, designed first and
  adopted only if it pays (archived 9.11, 13.1).
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - The ISA tier ladder measured, not chained (D-24); the ARM contract goes
    with A.10.4; the universal-binary design notes and traps (D-72); a
    slow-PEXT advisory (D-25).
  The universal binary was built in Phase A at the maintainer's choice
  (A.15.2 to A.15.5, 2026-10-28; `analysis/universal_binary_2026-10.md`
  and its amendments) and shipped by A.15.6, its tiers aligned to 64
  bytes after BAS-P20 read the unaligned relink 0.58% slower (BAS-P21
  passed). G.2 extends its tier list when Phase F's SIMD tiers arrive; the
  form applies unchanged. The candidates are Stockfish's: `avxvnni`,
  `avx512`, `vnni512` and `avx512icl` beside the four Basilisk has
  (A.15.7), each tried with the network and kept on a registered read.
  The development host (a 5950X) has none of them, so the reads wait for
  hardware that does; SDE covers only selection and the fingerprint.
  C++26 (checked 2026-10-27, `analysis/code_audit_2026-10-27.md` §6):
  the standard was finished at the March 2026 meeting. The release
  compilers are Clang 19 with libstdc++ on `ubuntu-24.04` (Linux; CI
  runs Clang 22), the pinned MSYS2 Clang 23 (Windows) and the macOS
  runner's AppleClang with libc++; GCC 15 runs only the PGO smoke job
  and MSVC is not in the matrix, so the floor is Clang 19 and
  AppleClang. On that floor `-std=c++26` buys `#embed`, pack
  indexing and `= delete("reason")`, nothing the engine needs; the
  features that would remove code — reflection for the hand-kept
  option, parameter and counter tables, erroneous behaviour for
  uninitialised reads, contracts — are in GCC 16 alone
  (`-freflection`). Decision: stay on C++23. Re-decide here when the
  macOS and Windows clangs ship reflection, with those tables as the
  first use; until then nothing is gained by changing the standard.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - Chess960 (TB-9): withdrawn 2026-11-14 (maintainer). The engine is
    built for standard chess. A later decision for Chess960 would rework
    the board then (X-FEN, castling written as the king taking its rook,
    the FRC perft suite).
  - An analysis build (TA-1): the second root move always searched with a
    full window, paused in quiet positions; the more direct of two clear
    wins played; the analysis search compiled as a second copy so games pay
    nothing.
  - The printed scale calibrated so +1.00 is a 50% chance to win is
    C.10.1's since 2026-11-21, refitted per network in F.6; tablebase wins printed as
    `cp 20000` minus the distance stay here (TA-2). Strength levels by
    search limits and line choice, calibrated in games (TA-3).
- [ ] **G.3** `[R3]` Frontier
  Larger nets, data scaling, search fit at LTC, rejected classical mechanisms
  reopened only where the NNUE fires their retry trigger (archived 12.1); the
  CCRL top-50 gate.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - The long-control tree shape (TS-19): Stockfish's reductions run deeper
    in endgames and its TT bounds fit more often; no single transplant
    shortened Triumviratus's tree, and its short-control tunes never saw
    depth beyond 15. Depth-dependent levers need a fit at a long control.

## Phase H — Refinements after the big gains

**Rule** (maintainer decision 2026-11-03): a mechanism whose measured gain
elsewhere is about 5 Elo or less waits here, after the NNUE switch and the
programmes that carry the large gains, so that small gains are not chased
while the engine is hundreds of Elo behind its targets. Items are
candidates with their source and evidence, not commitments. A programme
leaf may take one earlier only when the item is part of a defect it is
already repairing or a form it must choose anyway, and says so.

- [ ] **H.1** `[R2]` Refinement backlog triage
  From C.7.6 (2026-12-08; BAS-O26, BAS-E72), the relational tables' retry
  record:
  - **The five tables** (F6, F10, F11, F12, F15), built behind
    `EVAL_RELATIONAL` with their fitted values and not kept: +1.5 ± 3.1
    Elo over 8,000 pairs, one-sided 95% bound −1.06, at a cost of 2.07% in
    nodes a second. With every existing value held the screen read
    +3.04e-4 of static gain, and the fitted vector reads +2.88e-4 on the
    validation and test splits.
  - **The cost is the retry's condition.** Either a cheaper form, at about
    1% or less, or a refit of the old values beside the tables. One
    rewrite that read the tables less often did not make them cheaper
    (2.46%), and what they cost is not profiled.
  - **F4 and F5** pass the static screen and did not fit the cluster's
    5 ns a node: F4 `KING_PAWN_OWN`, an own pawn by its place from its own
    king, net +1.20e-4, and F5 `KING_PAWN_ENEMY`, from the enemy king,
    +6.4e-5, each read alone and about 2.25 ns by estimate.
  - **F14**, pieces by the enemy king's wing, is a near miss and not an
    item: net +3.77e-5 against a line of 4.0e-5. It is named so that a
    retry of the cluster knows it.
  From C.4.1 (2026-11-28): the Rarog note's candidates C (a rook on
  its seventh in the endgame) and D (several pieces attacked at once),
  each expected under 5 Elo, and the concept residual screen (TE-1),
  which had no evaluation deficit left to explain in Basilisk's own
  search (`analysis/rarog_import_2026-11-26.md` §5 to §7;
  `analysis/c511_residual_2026-11-27.md` §20.1).
  From C.5.2 (2026-12-04, maintainer;
  `analysis/c52_endgame_occurrence_2026-12-04.md` §10 and §11.6): queen
  endings with pawns, only-move precision. An open item with no
  mechanism known, here or in the donor: 73 of the head's 318 half
  points discarded in tablebase endings (KQP-KQ 57), level with
  Stockfish 16 HCE in the frontier games, and at most 1.0 Elo.
  From C.7.1 (2026-12-07; BAS-E71, *Research read of the trigger*), one
  position and not a rate: from `3k4/8/4K2P/3P4/8/6p1/8/8 b` the only
  drawing move leads to a drawn KQP-KQ, and the head scores that line −323 to
  −459 for the defender at 106,567 to 2,000,000 nodes, so the defender
  cannot tell the draw from a loss. The first reading is how often drawn
  KQP-KQ positions score so, before any scale rule is proposed.
  From D.4 (2026-12-16; `analysis/hce_survey_placement_2026-12-16.md`
  §5), if D.4 does not take them inside its own forms: typed pins and
  discovered-check blockers inside king danger (Sirius +4.6 ± 2.9), and
  threats priced by the side to move (Clockwork +2.0 and +2.4), each a
  self-test prior. From the same packet, a retry and not an item: passers
  graded by how many path squares are covered, held by `PassedPath`, opens
  only on a residual read that puts the loss in passer positions by path
  class.
  Opens when F.10 and G.3 have closed, or earlier by maintainer decision
  once two consecutive programme steps have each read under +5 Elo.
  Re-ranks the backlog of H.2 and H.3 against the NNUE head: which items its
  evaluation or search already covers, which need a network with buckets,
  what each would cost to screen, and the screening order, registered
  before any game. Sources: the items the Triumviratus review marks small
  (`analysis/triumviratus_review_2026-11-03.md`) and any later donor read.
  Added 2026-11-17 (B.11.1 declined its hybrid arms): whether Stockfish's
  search has moved far enough past `sf_19`, a later release or master, to
  re-read the donor's shape on the head's evaluation; RAR-O08's method
  applies, Stockfish only.
- [ ] **H.2** `[I2]` Search refinements, one at a time
  Each item alone against the head on the same binary, SPRT `[0,3]` run to
  a decision with no early stop on a lean (Triumviratus's stopped leans
  added up to nothing, TM-4); levers that tune together enter one SPSA
  rather than many SPRTs.
  Reverse futility's seek-mate cap (`B4RfpSeekMate`, B.6.6 row 16) is
  this leaf's, on the network. Its switch leaves in B.8.2 and is rebuilt
  here from `55e3010` (`search_kernel_core.cpp:1108`;
  `analysis/b82_switch_inventory_2026-11-14.md` §3).
  Rarog import input (2026-11-21, `analysis/rarog_import_2026-11-21.md`
  §2.5):
  - **Quiet checks after the skip.** Once late-move pruning or futility
    fires, the picker skips every quiet move left, direct checks among
    them (Stockfish's `skip_quiet_moves`, Reckless's alike).
    - On WAC positions and their continuations, Rarog's kernel with the
      skip then played a move allowing a mate in one in 1 of 123
      positions where a move avoids one, at every depth to 7. Without the
      skip it did not.
    - First a zero-game count of the same on Basilisk; then, if it fires,
      the skip that keeps direct checks, as one item.
  Rarog import input (2026-11-30, `analysis/rarog_import_2026-11-30.md`
  §3.3 and §5 D, after Rarog's D.21):
  - **The quiet stage's unread work** moved to C.8.3 on 2026-12-03
    (maintainer, at C.4.5's close). The line set here was a ceiling of
    3% of the node, and C.4.5 read both of the item's wastes over it:
    13.2% and 3.4%.
    - **Back here since 2026-12-08** (C.8.3, `NO_CHANGE`; BAS-S68;
      `analysis/c83_quiet_stage_2026-12-08.md`, Amendment 4). The
      ceilings stand, but the one form with a mechanism reads under
      the line: a refutation stage (two killers and a countermove)
      would save 10.0 ns a node, 2.65%, by a count on the head's tree
      that delivers nothing.
    - **The record.** Half of the eligible stages have no stored move
      that passes; where one exists it is the cutting move in 47% of
      cutoff stages. The count rule closes a stage inside the stored
      moves in 3.5% of its stages. A legality test at half its cost
      leaves the figure at 10.8 ns.
    - **Retry trigger:** the same count on a later classical head
      reading 3% of that head's node or more. A retry first counts why
      a slot is empty or refused. On the network head the stage is a
      smaller share of a dearer node.
    - **Not read:** futility ending the stage, about 2% of the node
      and a pruning change. It is one item with "quiet checks after
      the skip" above, since each undoes part of the other.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - Causal reduction: quiet siblings that touch none of a sibling's
    refutation squares reduced half a ply more (+4.27 ± 4.13) (TS-3).
  - TT cutoff value damped toward beta (+2.2 ± 3.2 over 11,774) (TS-4);
    a softmax-gradient history update (+0.9 ± 3.4) (TS-5); a
    discovered-check ordering bonus (TS-6); the late-move count scaled by
    the continuous two-ply eval change (TS-8); no null move with a minor
    piece or less (+1.3 ± 2.3 in endgames) (TS-9).
  - A low-depth hash-move extension with its per-line cap (+4.5 at 10 s,
    −9.4 at 40 s together with time rules) (TS-2); passed-pawn pushes in
    endgames reduced less and never pruned (+4.4 ± 6.8) (TS-10); a
    continuation correction six plies back with all correction weights
    rebalanced (TS-11); a draw value in defence (TS-18).
  - Chess-knowledge ordering terms (outposts, safe attacks, king shield,
    passed pushes, promotion, bishop-pair capture): worth nothing alone,
    baked through an SPSA, then removing them gained +4.21 ± 2.79 on the
    next network (TS-7). Read only as SPSA coordinates beside the
    histories they compete with.
  - Corrections and margins per network bucket (`CorrPhase` +3.2 ± 3.8,
    per-bucket pruning offsets +1.6 ± 4.3, piece values per bucket
    unbaked) (TS-12): only if F.7's network has buckets the search can key
    on.
  B.3.4 input (maintainer decision 2026-11-04):
  - Basilisk's kept forms against the donor's, each arm fitted: today
    `CoreHistoryFills` 0, `B3ProbCutTt` 0 and `B3ExtBudget` 1 (the
    fail-low store went to B.4). B.3.2 read the first two at −0.5 and
    +0.9 with the donor's form unfitted.
    - A paired run on one fitted arm is tilted toward whichever form the
      fit was made with, so the comparison refits each arm: the donor's
      forms switched on and refitted, against the current fitted arm,
      then one SPRT.
    - Until then Basilisk's forms stay, since they work.
  B.6.6 input (2026-11-05): a departures row that reads under +5 there is
  not cleared by a run on one fitted arm; it waits for the fair re-read
  with both arms refitted, which is H.6's since 2026-11-13, as are the
  B.3.4 forms above.
  B.4.3 input (2026-11-06, `analysis/b43_cluster3_research_2026-11-06.md`,
  research amendment 1 §4):
  - A queen capture exempt from quiescence's gain rules. On the B.4.2
    head, of the queen captures that are not recaptures, 45.9% of those
    futility prunes and 27.3% of those the alpha-relative SEE rule prunes
    beat alpha when searched. The population is 26,810 decisions in
    31.2M nodes, about a twentieth of what the recapture exemption
    recovers, which is why it waits here.
    - The cause is unmeasured. The leading hypothesis is the evaluation's
      king-safety swing when a queen leaves the board; an even queen
      trade has an SEE of 0 on any value vector.
    - First reading: B.4.5's pricing by class on Cluster 3's arm, which
      exempts the recaptures. The item is worth a game only if the
      remaining queen captures still beat either rule more than 10% of
      the time there.
    - Cheapest test of the cause, before any game: the same pricing
      split by whether the capturing side's king is under attack.
    - The figure belongs to this evaluation: re-read after C.3 rebuilds
      king safety, and again on the network.
  B.5 input, listed here from 2026-12-07
  (`analysis/b5_cluster4_research_2026-11-08.md` §14 sent it here):
  - **An iteration a stop interrupts.** Basilisk discards it whole
    (`src/search_worker.cpp`, the `stopped` break before the iteration's
    result is taken). The donor keeps a new best move the iteration had
    finished searching.
    - A case from C.7.1 (BAS-E71, KP-KP/EG0663) shows how long one
      iteration can run: the eleventh ends at node 5,007 and the twelfth
      at node 362,368 with the winning move. Budgets of 21,000, 64,000
      and 190,000 nodes all play the eleventh's drawing move. Whether the
      winning move was already the best at those stops was not read.
    - First a zero-game count: how often a stop discards a finished new
      best, and how often that move is the better one.
    - It meets the fail-high stop, which plays the previous best, so it
      is read on the clock D.1 leaves.
  B.6.4 inputs (2026-11-12, `analysis/b64_engine_audit_2026-11-12.md`
  §5; each is the donor's behaviour, copied faithfully, with its
  counter on the four-cluster head):
  - The frame a re-entry rewrites. An exclusion search's own fail high
    counts in `cutoff_cnt` as a child's and moves 1.3 to 3.1% of all
    reduction decisions; 22 to 25% of exclusion searches leave the
    grandchildren's count above 1 for the table move's child; the
    leaked `move_count` misdates about 1% of fail-low bonuses
    (Triumviratus read the move count alone at about ±0.5). One switch
    that saves and restores the three fields around the exclusion
    search and the verification, each arm refitted on the three
    cutoff-count coordinates.
  - IIR at a revisited fail-low node: 13 to 18% of IIR's reductions
    fall on a searched fail-low entry that has no move because the
    store keeps none. A switch exempting those; Rarog's −14.7 ± 13.8
    is the prior. First reading: B.16.2's pricing with a cell for it,
    which says whether the item deserves a game.
  - The null verification that is a quiescence search: 19 to 38% of
    verifications, because the reduction's eval term has no cap. A
    floor on the verification's depth.
  - The capture stage's under-promotions (F5): at most 0.19% of nodes
    in quiescence for a handful of fail highs; the donor's class is
    the re-read.
- [ ] **H.3** `[I2]` Time-management refinements at their own control
  Each measured at the time control it acts at, never only at `3+0.03`,
  and tuned against an external engine at release speed (TT-3); every
  rule here was about zero at short controls on Triumviratus.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - The surprise rule: ×1.2 time when the opponent does not play the
    predicted reply, silent while behind on the clock (+6.23 ± 6.75 at
    40+0.4, +0.7 ± 7.1 at 16+0.16) (TT-7).
  - Less time while behind on the clock (+5.23 ± 4.72 at 6+0.06, +0.36 ±
    5.13 at 30+0.3) (TT-8).
  - More time in a defence that is not lost, less with 24 or more pieces
    (+7.27 ± 7.08 at 40+0.4, the two never separated) (TT-9).
  - A guard against saving time on an unconfirmed score jump, a graded
    surprise, more time when the PV trades into another bucket, a time
    share by phase (TT-10).
  From D.1 (2026-12-15, maintainer; `analysis/d1_clock_research_2026-12-14.md`
  §13.10):
  - The donor's fail-high pair: no stop on a fail high past the optimum,
    and each re-search a ply shallower, against Basilisk's stop and
    full-depth re-search. Against it: WAC 137 to 119 (BAS-D17) and −10.9 ±
    9.4 (BAS-S53). For it: the re-search after a fail high is 30.6% of the
    nodes under the fitted clock's form, and BAS-S53's retry condition,
    `increaseDepth`, is met. Read on the network head, or sooner if a
    gate's census shows the fail-high stop ending more than 15% of
    searches.
  - A tune against an external engine in colosseum-cli, if D.1's run
    against Stockfish 16 disagrees with its self-play gate by more than its
    interval (packet §13.11).
- [ ] **H.4** `[R2]` Throughput at an identical tree on the network head
  Added 2026-11-11 (Rarog's H.4; `analysis/rarog_import_2026-11-11.md`).
  B.8.5 and C.4.2 profile the classical engine, and F.5 covers the
  network's inference. On the network head's profile, the leads that did
  not pay there, or were never read, are read again where the network
  changed what is hot: the board, SEE, picker, prefetch and layout items
  of B.8.5's list (TB-4 to TB-8, TB-12, TB-14; TB-16 holds the
  negatives). The profile is the first reading, and an item under 0.5%
  of samples is not built. Each change is behaviour-neutral: the exact
  fingerprint and the pooled read.
  Added 2026-11-14 (`analysis/b7_frontier_review_2026-11-14.md` §3, §5):
  the board forms that removed slider lookups and gained nothing on the
  classical head are read again here, where the network's weights and
  accumulators take the cache the slider tables sit in: `gives_check`
  and make's checkers without lookups, SEE attackers from aligned
  sliders, the generator's pins from aligned sliders, BAS-P26's
  compressed tables. Their kernels are in the review's patch. They are
  read first on B.7.5's replay and engine screen.
  Added 2026-12-03 (C.4.5's close,
  `analysis/c45_node_split_2026-12-02.md` §14.3; the maintainer's
  decision: the classical pass is not reopened for them): four exact
  candidates, each over the 0.5% line on the classical node and read
  again on the network head's profile before any is built. They are
  search and board work, which the network does not replace:
  - the check test worked out per move (13.4 ns a node, a ceiling of
    about 7). C.4.2's D1 and B.7.5 are priors against it;
  - the exchange test (19.5 ns against Stockfish 16's 13.8; the cause
    is not isolated);
  - the picker's copy of the generated list (5.2 ns);
  - the table's store, which scans its cluster again (5.5 ns against
    1.2).
- [ ] **H.5** `[I2]` Harness rewritten in Python for a Linux host
  Added 2026-11-12 at the maintainer's request, so that development can
  move to Linux, or run on a second Linux host, when the maintainer
  decides; the move itself is not scheduled. PowerShell 7 runs on Linux,
  but the harness is bound to Windows in places (survey 2026-11-12): the
  `host_sampler.ps1` reads `typeperf`, `nps_read.ps1` reads Windows
  counters and priority classes, the Colosseum pin names only a Windows
  asset, and the live
  scripts default to backslash paths, `.exe` names and the `D:/chess`
  tablebase path. The engine already builds and passes CI on Linux.
  - Python, already most of `tools/`, with `psutil` for affinity, host
    load and priority on both systems. One script per change, not a
    wholesale rewrite: the shared guards (`harness_common.ps1`) first,
    then `colosseum.ps1`, `build_test.ps1`, the NPS tools,
    `setup_tools.ps1`, `datagen.ps1` and `spsa_colosseum.ps1`. Since D.0
    the idle-host reading is the runner's `host-load`, which runs on both. The historical `run_*.ps1` scripts are not
    ported.
  - A port replaces its script only after parity: on fixed synthetic
    inputs covering the pass and fail case of every guard, old and new
    accept and refuse the same runs, and a dry-run preflight agrees on
    Windows and Linux. The `.ps1` is deleted in the commit that switches
    its callers.
  - Linux acceptance: a Linux build reproduces the bench fingerprint, the
    byte-hash fixtures pass in a Linux checkout, and Colosseum's Linux
    release is pinned beside the Windows one with its own SHA-256.
  - Ports are tested in WSL2 for function: parity, dry runs, process
    handling. WSL2 is not a measurement host, because its virtual CPUs
    float over the host's cores, so placement checks and speed reads
    need native Linux.
  - Windows-only opponents (Rybka and the other old gauntlet `.exe`
    engines) under Wine are Colosseum's to support, not Basilisk's.
    H.5 only reads those opponents' fault rate and time losses at
    `3+0.03` before a Linux gauntlet is trusted.
  - Speed reads and NPS baselines become specific to host and OS: both
    arms of a read or a gate run on one host under one OS, and the build
    manifest records the OS.
- [ ] **H.6** `[R2]` Donor-form re-reads, both arms refitted
  Added 2026-11-13 at the maintainer's request: every place the search
  still keeps a form that is not the donor's is checked against `sf_19`
  and tested, so that no departure stays a choice nobody measured
  fairly. It runs last in the phase, on the search H.2's refinements
  leave. The rows earlier leaves sent to "H.2 for the fair re-read" are
  this leaf's; H.2 keeps the new mechanisms.
  - **The check.** One census of the head against the donor, read afresh
    and not only from the departures tables: each place where the forms
    differ, Basilisk's form, the donor's, the prerequisite and whether it
    has landed, and the population counter on `bench 13` and the gate
    games. The tables and readings so far are the input:
    `analysis/b66_reconciliation_2026-11-12.md` §3 and §8 (B.6.6's 39
    rows), BAS-S59 and BAS-S60, and every later packet's departures table.
    Rows the network or time management owns go to F and H.3.
  - **The testing.** For each row whose population can carry a game: a
    switch for the donor's form, then both arms refitted on the
    coordinates the row moves, the same SPSA budget each, then one SPRT
    `[0,3]` of the refitted donor arm against the refitted head (the
    maintainer's 2026-11-04 rule: a run on one fitted arm can confirm the
    donor's form, never clear it). Rows that share coordinates are
    refitted and read together. H1 adopts the donor's form; anything else
    keeps Basilisk's, recorded with the reading as a measured choice.
  - Known rows today (B.6.6, BAS-S59): the TT-cutoff bonus whole, the
    donor's slope 112 with its cap 695 (BAS-S59 read the cap alone on the
    fitted slope 151: +8.0 ± 9.1 at `3+0.03`, −0.5 ± 8.6 at `10+0.1`); the
    rule-50 key (−4.5 ± 8.4); `CoreHistoryFills`, `B3ProbCutTt`,
    `B3ExtBudget`; the stand-pat store; the evasion order; the SEE vector;
    the capture stage's promotions (F5); razoring and reverse futility in
    the exclusion search and its estimate (R2a, R2b); the verification's
    frame (R7, with H.2's frame item); razoring in the donor's form and
    the kings in the non-pawn key (+10.6 ± 9.4 and +11.6 ± 9.3 alone,
    +2.2 ± 4.2 together over 10,000 games, BAS-S60). Their switches
    and `B6_DONOR_FORMS` leave in B.8.2 (maintainer, 2026-11-14). Each
    form is rebuilt here from `55e3010` at the place
    `analysis/b82_switch_inventory_2026-11-14.md` §3 names, with
    `B5NegExtMax`'s other two values.
  - The draw jitter (B.6.6 row 20; added 2026-11-15 at the maintainer's
    request): the donor scores a draw `VALUE_DRAW - 1 + (nodes & 2)`
    (`value_draw`, `search.cpp:134` at `sf_19`), Basilisk 0. B.6.6 kept 0
    with no card: B.5.3's blindness read found 0 of 885 repetition draws
    with the repeating side at +150 or better, and Rarog's jitter read
    −1.2. Since B.8.7 its input, the node count, is the donor's, so the
    form ports exactly. Its population counter is the draw returns
    (repetition, rule 50, the ply cap in check) on `bench 13` and the
    gate games; a small expected value, so it is read here and not
    earlier.

## 4. Measurement protocols

| Meter | Protocol | Owner |
|---|---|---|
| Pool score | Colosseum, fixed pool with Houdini 3, `3+0.03`, UHO, no adjudication, 400 games per pair, 1T and 4T | A.7, B.11.1, C.9, E.2 |
| Search deficit G(0) | Paired, head against the frozen classical-Stockfish search oracle rebuilt with the head's HCE, 3,000 games, no adjudication; at equal time (BAS-O05) and, from B.11.1, also with the bridge's price returned as time odds (RAR-O08) | A.7.3, B.11.1 |
| Evaluation deficit | Hybrid at the head against the classical-Stockfish-HCE hybrid, same search | C.9 |
| Cluster acceptance | Registered final-PGO SPRT, bracket per rule 5, `[0,10]` for B.2 | every cluster |
| Neutral change | Exact fingerprint, release and sanitizer CTest, pooled-PGO NPS | B.1, B.8, C.1, C.4.3, F.1 |
| Conversion | A.5.5's audit on the latest pool tournament | every checkpoint |
| Fixed-node shape | Oracle differential at stride 1, depth at 300k nodes, branching profile, WAC at fixed nodes, positional screen | B clusters |
| Endgame layers | Truth cohort, drawn overclaim, conversion at the deployment bracket, floors | C.5 |

Size every SPRT at the expected value before registration. Until Basilisk's
own gates calibrate a drift model, Rarog's RAR-M10 fit is the prior: drift
per game is about 8.3e-6 × (Elo1 − Elo0) × (true nElo − midpoint) at this
host's `3+0.03` conditions (BAS-X32). Bracket, cap, book, clock and
adjudication never change after games are seen.

## 5. Release rules

- A release ships only from a head whose every accepted cluster has a ledger
  row and whose deficit meters were recorded at the checkpoint before it.
- Releases follow each programme (maintainer decision 2026-10-24,
  replacing 2026-09-28's single release at E.3): **1.11.0** after B (B.11.4),
  **1.12.0** after C (C.10), **1.13.0** after E (E.3), and **2.0.0**, the
  first NNUE release (F.9). Between them nothing is released unless a
  correctness repair forces a patch.
- A classical release requires an accepted SPRT over the previous release at
  `3+0.03` 1T, and `10+0.1` and 4T direction checks whose 95% intervals
  exclude a loss. There is no 4T pool read at a release: a head-to-head cannot see a thread-scaling loss both versions share,
  and D.2's self-relative scaling read measures exactly that against
  Stockfish's and Reckless's references; E.2's target gate plays the field
  at 4T (maintainer decision 2026-11-18, replacing the 4T pool read beside
  every classical release; RAR-M76).
- An NNUE release requires a win over the last classical release at STC, LTC
  and 4T and a clean platform matrix. Whether versions from 2.0.0 on are
  integers, as Stockfish's are, is decided at F.9.
- `master` is the trunk: every coherent piece of work lands from its own
  short-lived branch as one squash commit through a PR, and the branch's
  commits stay cited under the PR (maintainer decision 2026-10-09, adopting
  Rarog's process; it replaces the long-lived `dev` branch and its
  `archive/dev-X.Y.Z` tags of 2026-10-08). PROCESS *Delivery* and *Release*
  hold the procedure.
- Every release is preceded by the originality and licence disclosure on
  its own candidate (maintainer decision 2026-10-23 for Rarog, adopted
  here 2026-11-11): B.11.3 builds the scans and writes the first one;
  C.10, E.3 and F.9 repeat them.
- Tag, push and publish only on maintainer instruction. A release is a
  `vX.Y.Z` tag on `master`; a patch while `master` holds unreleased work is
  tagged on a branch from the release tag, which the tag keeps. The workflow
  validates the tag, version sources, release line and changelog section,
  then builds and fingerprint-checks every asset, and publishes only after
  all of them pass.

## 6. Documentation ownership

| File | Purpose |
|---|---|
| `GUIDE.md` | One-page overview: the *Now* table, the model mapping, and the next step, held steps and step list generated from this file |
| `docs/PLAN.md` | This roadmap: objective, rules, phases, protocols; closed steps move to `docs/archive/` |
| `docs/PROCESS.md` | Research, handoff, registration, cluster delivery and the recurring build, fit, tune, gate and release procedures; the independence boundary |
| `docs/DESIGN.md` | Engine invariants and the four questions every mechanism answers first |
| `AGENTS.md` | How agents work: unit of work, ownership, verification, reporting, and which `agents/` file each task loads |
| `agents/` | Task rules loaded on demand: research and refusal, implementation, measurement and gates, records and evidence |
| `docs/EXPERIMENTS.md` | Frozen predictions, results, calibration, imported priors, retry triggers |
| `docs/HISTORY.md` | Completed work, retired numbering and the number map; never a source of the next step |
| `analysis/` | Research packets, amendments, implementation records and measurement records; raw artifacts stay in ignored `tools/results/` |
| `docs/archive/` | Verbatim archived roadmaps and closed PLAN steps (`PLAN-closed-2026-10-07.md`: A.1–A.7; `PLAN-closed-2026-10-30.md`: A.8–A.17, B.0–B.2, B.10; `PLAN-closed-2026-11-18.md`: the rest of Phase B; `PLAN-closed-2026-12-14.md`: Phase C) |
| `docs/reference/` | The pinned commits of the other repositories the plan uses (Rarog, Triumviratus), the manifests of their local copies, and the map from each leaf to its inputs; no other project's file is tracked |
