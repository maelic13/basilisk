# Basilisk development plan

This is the forward roadmap. It says what will be done, in what order, why,
and what decides each step. It does not record history: completed work lives
in [HISTORY.md](HISTORY.md), measured evidence in
[EXPERIMENTS.md](EXPERIMENTS.md), procedures in [PROCESS.md](PROCESS.md),
engine invariants in [DESIGN.md](DESIGN.md), and a one-page overview,
whose step list is generated from this file, in [GUIDE.md](../GUIDE.md). Closed
steps and older roadmaps are in `docs/archive/` (§6), and HISTORY's number map
resolves every retired identifier.

The method is Rarog's, a sibling engine whose search was rebuilt cluster by cluster in
a donor's shape; Basilisk's donor is Stockfish. Phases are lettered (A–H, with E2
put between E and F on 2026-12-23), and a step
that is the same step as Rarog's carries the same identifier. **The plan depends on no
later state of the Rarog repository:** what it uses is pinned
([docs/reference/README.md](reference/README.md)) and imported into the ledger.

## 1. Objective and gates

**Objective.** Make Basilisk the strongest engine we can build, in two
stages (maintainer decision 2026-09-28).

1. **Classical stage: closed 2026-12-22 with 1.13.0** (maintainer).
   - The four targets of the hand-crafted era, Critter 1.6a, Houdini 3, Rybka 4.1 and
     Fritz 16, are beaten by 390 Elo or more each at one thread (BAS-M38). At four
     threads that is inferred and not played.
   - The aim beyond them was first place among hand-crafted engines. The target,
     Stockfish 16 with `Use NNUE=false`, is beaten at `3+0.03` by 28.0 ± 9.3 (BAS-M46). It
     led by 193 when Phase C opened. Since 2026-12-24 it is beaten at `10+0.1`, at
     `40+0.4` and on four threads too, and so is `SF_classical` (BAS-M48). Rarog, the
     other rival, is ahead by 10.0 ± 3.0 at `3+0.03` over 20,000 games (RAR-M103), and a
     round robin of twelve repeats both places (BAS-M49).
     **So Basilisk is second among hand-crafted engines.**
   - No strength work on the hand-crafted evaluation is planned but F.2.6's refit on the
     network's data. Phase E2 works on the threads, the board, the speed and the donors'
     constants first (maintainer, 2026-12-23).
2. **NNUE stage.** Train networks on Basilisk's own data only, then reach the
   **CCRL top 100**, and later the top 50.

**The NNUE target gate (F.10).** A CCRL 40/15 or Blitz list rating inside the
top 100, established by CCRL's own testing after a public release.

### Where we stand (1.13.0)

1.13.1 (2026-12-27) is the same engine, with a Linux ARM64 download that Android runs, so
every figure here is its too.

The baseline the network has to beat. 1.13.0 has 1.12.0's search and evaluation, so a
figure read on 1.12.0 or its frozen head still describes it, but for the clock.

| Fact | Value | Source |
|---|---|---|
| Fingerprint | `bench 13` 3,175,461, as 1.12.0 | GUIDE |
| Over 1.12.0 | +13.8 ± 10.7 at `3+0.03`, a first-crossing estimate; +12.2 ± 7.9 at `10+0.1`; four threads unread | BAS-S75, BAS-M43 |
| Against Stockfish 16 HCE | +28.0 ± 9.3 at `3+0.03`; +18.4 ± 12.5 at `10+0.1`; +19.1 ± 12.0 at `40+0.4`; +12.9 ± 8.9 on four threads | BAS-M46, BAS-M48 |
| Against `SF_classical` | +54.3 ± 10.0 at `3+0.03` | BAS-M48 |
| Against Rarog's head | −10.0 ± 3.0 at `3+0.03`, 20,000 games; before it −5.0 ± 9.5 in 2,000 | RAR-M103, BAS-M47 |
| Won endings with tablebases | 456 of 456 converted, no fault or time loss | BAS-M48 |
| The hand-crafted field, `3+0.03` | second of the ten hand-crafted in a field of twelve: 10.5 [2.3, 17.6] behind Rarog 2.9.0, 26.2 [19.0, 33.4] ahead of Stockfish 16 HCE, the other seven beaten head to head; 1.12.0 stood in the same place | BAS-M49, BAS-M44 |
| The first networks, `3+0.03` | Dragon 1 is 39.8 [32.7, 46.7] above 1.13.0 and Stockfish 12 100.5 [93.2, 107.8], in that field | BAS-M49 |
| Evaluation, inside one search | 27.7 ± 8.0 behind Stockfish 16's classical one at equal nodes | BAS-O27 |
| Four threads | 4.13 times one thread's speed, worth 1.27 [1.07, 1.47] doublings of time | BAS-M45 |
| The clock | no loss on time in 1,000 games at `40/1`, 2,000 at `10+0.1`, 1,000 at `40+0.4`, 2,400 at four threads; the slowest answer cost 1.76 ms of a 20 ms reserve | BAS-M43, BAS-M45, BAS-M48, BAS-R14 |
| A piece up | 17.6 draws and 4.0 losses per 1,000 games in that field; 15.9 and 2.1 for 1.12.0 in the field without the networks | BAS-M49, BAS-M44 |

Where the stage started, its Elo budget and how each band missed are in
[`docs/archive/PLAN-closed-2026-12-22.md`](archive/PLAN-closed-2026-12-22.md).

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
     master) was the donor of the evaluation, and stays the deficit oracle
     (tag `oracle/hybrid`);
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
   - a removal or simplification uses `[-5,0]`;
   - a repair follows PROCESS *Decision rules*.

   Never change a gate after seeing games. Accepting H1 is a decision, not
   an effect size: report the estimate and interval beside the verdict.
6. **Two rejected clusters in one programme stop it** and force a new
   evidence audit before a third is built.
7. **Every strength A/B runs with adjudication off**, at `3+0.03`, 1T,
   Hash 64, paired UHO (`tools/books/UHO_Lichess_4852_v1.epd`), normalized
   Elo, pinned physical cores, 15 concurrent games on the 5950X,
   tablebases off, unless the registration states otherwise and why.
   Multi-thread Colosseum gates allocate one shared physical core per engine
   thread in each non-ponder game, one logical CPU per physical core
   (sibling-free: an SMT sibling packs the threads, BAS-X41).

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
10. **The meters are re-measured at every programme checkpoint:** the rating in a fixed
    pool, the conversion instrument, the endgame truth cohort and pooled-PGO nodes a
    second. The classical programmes' two deficits against Stockfish closed with them;
    F.2.6 reads the evaluation's once more.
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
| `R3` | Frontier causal/architecture research | programme investigations (F.0), cluster research |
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
| Score perspective, mate band (`MATE_SCORE − MAX_PLY` = 31,872, defined once in `src/constants.h`), endgame scale floor, lazy-eval path | `DESIGN.md` §3; `tests/test_endgames.cpp` static assert |
| TT publication incoherence is a known defect, kept (maintainer, 2026-12-22, on its count); every consumer validates the stored move | `DESIGN.md` §3; BAS-C05 |
| SEE king legality, created pins and promotion recaptures repaired; a check on the exchange stays unmodelled | BAS-C08, BAS-C09; `tests/test_board.cpp` |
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
coordinate) is not a defect; its owner decides. Two defects are kept, the
only exceptions: B.9.3's V5 (maintainer decision 2026-12-04, on
`analysis/b93_hard_verdicts_2026-11-16.md` §10), whose retry trigger is read
by the standing game audit, and BAS-C05 (maintainer decision 2026-12-22, on
its count). An exception lapses when its trigger is met. IDs are the Rarog audit's
(`analysis/rarog_audit_2026-10-24.md`) unless named; F-numbers are §3 of
`analysis/rarog_import_2026-11-11.md`. Every other defect found in Phases A to E was
repaired in its leaf, or proved to be the donor's own form: a clock tested inside an
iteration by its maximum and the fail-high stop alone (A-47, D.1).

| Owner | Defects |
|---|---|
| None, kept | B.9.3's V5, KBN-K's known win (C.5.5): an override that states a win, false in 0.69% of quiet positions, where the bare king forks or traps a minor. Kept as an exception above: no static narrowing is exact, the known win drives the conversion, and 42 of 42 KBN-K games were won (BAS-D25). Retry trigger: a KBN-K game lost to a fork or trap in any gate's conversion read. |
| None, a limitation | A-57 cold root reads on the clock (B.9.4, D.3): the tables needed are known only after `go`, and the donor pays the same. Move Overhead is the remedy |
| None, kept | BAS-C05, the TT key and payload published separately: a reader can take another position's entry. At most 2 matched reads in 280 million did, where 21,000 met an ordinary collision of the 16-bit key, and both repairs cost speed (3.91% and 1.22%). Retry trigger: a new entry format wanted for another reason, or a strength fault at several threads traced to it |
| H.7 | The pool's choice of answer, which compares iteration labels and not searched depths; A-46's join before `bestmove` and DRIVER-15, a join behind a table read, a known limitation (kept by B.9.4) |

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

**Closed 2026-10-30** with A.17, its last leaf.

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

**Closed 2026-11-18** with B.11.4, the 1.11.0 release.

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

**Closed 2026-12-14** with C.10.12, the 1.12.0 release.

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
  result or a legality defect still reopens it, F.2.6 refits it, and a strength
  idea goes to Phase H. The frozen head stood 2.5 below Stockfish 16 HCE in the
  field and 15.6 ± 8.0 below it head to head (BAS-M37, BAS-M36).
- **C.10 released 1.12.0:** the printed score on a fitted scale with the
  win, draw and loss chances (C.10.1), the remote cleaned (C.10.4), the board
  rewritten (C.10.8 to C.10.11). +207.0 ± 20.7 over 1.11.0 at `3+0.03`
  (BAS-S72), +223.7 at `10+0.1` and +208.7 at 4T (BAS-M40). `bench 13` is
  3,175,461.

## Phase D — Clock, threads, tablebases, evaluation forms

**Goal:** bring the clock, the threads and the tablebases to the donor's form, each
where a read shows a defect, and try the hand-crafted field's evaluation ideas.

**Closed 2026-12-22** with D.3.

D.0–D.5 closed between 2026-12-17 and 2026-12-22; their text is in
[`docs/archive/PLAN-closed-2026-12-22.md`](archive/PLAN-closed-2026-12-22.md).

- **D.1, the clock.** The time manager of Stockfish's master at `84eda064`, whole, under
  Basilisk's guards, its score seeds converted on Basilisk's own games and seven
  coordinates tuned (BAS-S74). +13.8 ± 10.7 Elo at `3+0.03`, a first-crossing estimate of a gate that
  asked only whether it harms (BAS-S75); **+12.2 ± 7.9** at `10+0.1` over 2,000 games, and
  no time loss at `40/1` (BAS-M43). `bench 13` did not move.
- **D.2, four threads: no change.** They are worth 1.27 [1.07, 1.47] doublings of
  Basilisk's time, against 1.54 and 1.49 for two engines with networks, and no cause was
  found (BAS-M45, BAS-R15). H.7 reads it again on the network's search. The table's split
  publication was counted and kept (BAS-C05).
- **D.3, tablebases.** The simplest wins now rank by distance to mate: up to 38 plies
  over the shortest before, none beyond the tables' rounding since (BAS-R16). Fathom, the
  probe depth and the limits stay.
- **D.4, the field survey's evaluation forms: withdrawn** before it opened. Rarog had
  tried most of them without a gain, and Basilisk's own record agreed. The untried ideas
  are H.1's.
- **D.0 and D.5, the harness.** Every game and speed read runs on colosseum-cli, 0.7.0
  since D.5, through Python tools that are the same files in Rarog. fastchess and the
  PowerShell harness left.

## Phase E — Classical checkpoint and release

**Goal:** measure where the classical stage ended, and release it.

**Closed 2026-12-22** with 1.13.0, cut to what could still change something
(maintainer): the search and the evaluation are 1.12.0's, so 1.12.0's checkpoint still
describes the head.

E.1–E.3 closed on 2026-12-22; their text, and what was left unread, are in
[`docs/archive/PLAN-closed-2026-12-22.md`](archive/PLAN-closed-2026-12-22.md).

- **E.1, the checkpoint,** became two matches of 2,000 games at `3+0.03`: **+28.0 ± 9.3**
  over Stockfish 16 HCE (BAS-M46), and −5.0 ± 9.5, level, against Rarog's head (BAS-M47).
- **E.2, the four targets,** is taken as met: each beaten by 390 Elo or more at one thread
  (BAS-M38), and by inference at four, where no match was played.
- **E.3 released 1.13.0** on D.1's reads over 1.12.0, without a check at four threads
  (maintainer), with the printed score fitted again for the new clock (BAS-C16).
  `bench 13` is 3,175,461.

## Phase E2 — Threads, board, speed and Basilisk's own constants

**Goal** (maintainer, 2026-12-23): before the network, finish what Phases C to E left
unread in the parts a network keeps: the threads, the board, the speed, and the constants
that are still a donor's. Added the same day (maintainer): the tests 1.13.0 was released
without and three questions they or its games leave open (E2.6 to E2.9), what Phase D left
unbuilt (E2.10, E2.11), how far Basilisk stands from its donor (E2.12), and D.4's evaluation
ideas as an option (E2.13).

**Rules.**

- **No strength is given up to be different** (maintainer, 2026-12-23). A donor's idea
  that measures best is used and credited in README. A constant or a form is replaced
  where ours is as strong or stronger, and never only because it is a donor's.
- **Small gains may be taken here.** Phase H's rule holds back mechanisms worth about
  5 Elo or less. The four subjects above are exempt by this decision, and nothing else is.
- **The network replaces the hand-crafted evaluation,** so work that only that evaluation
  would keep is not started here. E2.13 is the one exception, and the maintainer opens it.
- Each step opens with its reads, and its handoff names its sub-steps or closes it
  `NO_CHANGE`. Whether the phase ends in a classical release is decided at its close.

### Active workflow register

One row per open leaf of the current phase. The checker requires every open
leaf of the current phase to have a row, and each row's class to match the
leaf's tag. Later phases carry only a class until they open; Phase F's rows
were written before this phase was put in front of it, and stay.

| Leaf | Workflow state | Class | Current decision |
|---|---|---|---|
| E2.2 | RESEARCH | R2 | Next. The label fault is known and sized; the choice between three rules opens it |
| E2.3 | RESEARCH | R2 | Zero games: a profile and an audit of repeated work |
| E2.4 | RESEARCH | I2 | Opens on E2.3's profile |
| E2.5 | RESEARCH | R2 | The inventory first; no fit before it is agreed |
| E2.7 | RESEARCH | R2 | Opens on E2.6's games at `10+0.1` and `40+0.4` |
| E2.8 | RESEARCH | R2 | Zero games: the lost games are stored |
| E2.9 | RESEARCH | V | One match of 25 minutes, to be registered |
| E2.10 | RESEARCH | R2 | After E2.2, which changes the same threads |
| E2.11 | RESEARCH | R2 | Zero games first: the tree under a full table |
| E2.12 | RESEARCH | R3 | Zero games: the count against the donor, then the maintainer's line |
| E2.13 | RESEARCH | R3 | Optional and last; opened by the maintainer alone |
| F.0 | RESEARCH | R3 | Not started: a programme investigation, zero games and no engine code |
| F.1 | RESEARCH | I2 | Its board contract is fixed; the rest opens on F.0's handoff |
| F.2.3 | RESEARCH | I2 | Opens on F.0's handoff |
| F.2.4 | RESEARCH | I2 | Opens after F.2.3 |
| F.2.5 | RESEARCH | V | Opens on F.2.4's learning curve |
| F.2.6 | RESEARCH | V | Opens on F.2.5's corpus |
| F.5 | RESEARCH | I2 | Opens after F.2.3 |
| F.6 | RESEARCH | V | Opens on F.2.5 and F.5 |
| F.7 | RESEARCH | R3 | Opens on F.6's baseline |
| F.8 | RESEARCH | V | Opens on F.7 |
| F.9 | RESEARCH | M | The 2.0.0 release |
| F.10 | RESEARCH | V | After F.9, by CCRL's own testing |

### Steps

- [x] **E2.1** `[I1]` CI: run only what a change can break
  **Closed 2026-12-25:** all three conditions met, the first two on GitHub (the last two
  points below) and the planted faults here.
  A pull request that changes only documents or tools already skips the engine's jobs
  (`.github/engine-changed.sh`). What is left, counted on 2026-12-23:
  - **The skip list misses files that no build reads.** PR 55 changed `logo/basilisk.png`
    alone and ran every engine job and all six release builds. Rarog's release workflow
    names the paths a binary is built from instead, so an unknown file skips it. That form
    is the one to weigh, with a test that no file the build reads is left out.
  - **macOS is the wait, not the work.** An engine pull request takes two macOS machines,
    one for `Tests (macOS)` and one for the release candidate. Each works one to four
    minutes. On 1.13.0's they waited 72 and 141 minutes for a machine, and the second held
    back the tier checks and the final one.
  - **Two macOS machines stay** (maintainer, 2026-12-24): the tests belong to CI and the
    release build to Release, so neither moves into the other. The macOS release build is
    now a job of its own, so the tier checks no longer wait for it; the final check, which
    needs all five binaries, still does.
  - Whether each remaining job still answers a question no other does, by the time it takes.
  - **Built 2026-12-24.** `.github/reads` lists the files each group of jobs reads (tests,
    tuner, binaries), and a pull request runs only the groups it touches. Each job checks
    out only its own lists, so a file left off them fails that job. A tool that drives the
    tuner runs the tuner's checks alone. Two tool tests that need no tuner left that job;
    `Documents and tools` runs them.
  - **Checked here:** the `check`, tune, diagnostic, tuner and universal builds pass from
    their listed files alone, the last at `bench 13` 3,175,461; taking `suite_v2.epd` or
    `game_cohort_v1.epd` off its list fails the test that reads it.
  - **On GitHub, 2026-12-25** (pull request 57, which changed the workflows and all three
    lists): every group ran and all 19 jobs passed. Both tier checks had finished by 09:58
    UTC; the macOS release build got its machine at 11:31, and only the final check, which
    needs all five binaries, waited for it.
  - **A change of documents alone** (pull request 58, this file): `tests`, `tuner` and
    `binaries` all read unchanged, and no test, sanitizer, build or tier job started. The
    five jobs left passed, the longest in 68 seconds. Pictures, tools and the tools that
    drive the tuner are read by `tools/diag/test_what_changed.py` alone.
  Done when a change of documents, tools or pictures runs no engine job but the tuner's for
  the tools that drive it, the tier checks do not wait for macOS, and a planted fault still
  fails the check it belongs to.
- [ ] **E2.2** `[R2]` Four threads: the answer's choice and its depth
  D.2 closed without a change and left this to H.7, on the network. It comes here
  (maintainer, 2026-12-23); H.7 keeps the read on the network's search.
  - **The fault.** The pool compares iteration labels, and since D.1's clock a label can
    pass the depth searched. A deeper helper was passed over for the label alone in 52.4%
    of 1,402 searches (BAS-R15). No loss is measured, and one or two plies is the usual gap.
  - **First, without games:** the pool's diagnostic line names each thread's move, so that
    the rules can be compared on the same searches; the 41 positions where the pool played
    another move than the main thread's are labelled by a reference, as BAS-R15 requires.
  - **The choice of three:** compare searched depths; one held depth for all threads; or a
    vote by move and score with no depth in it, which is Stockfish's and Rarog's rule.
  - **Its gate** at four threads. The first is a repair, SPRT `[-10,0]`, about 3,000 pairs
    at a true zero. The other two alter a mechanism and are registered as such.
  - **What four threads are worth:** 1.27 [1.07, 1.47] doublings against 1.54 and 1.49 for
    two engines with networks (BAS-M45). Its control was not played, so its verdict was not
    acted on. The control is played (200 games, about 40 minutes) before the scaling is
    read again with the choice repaired. *Read in play since* (BAS-M48): the lead over
    Stockfish 16 HCE is 28.0 ± 9.3 on one thread and 12.9 ± 8.9 on four, where Rarog's does not
    shrink, and Basilisk's speed on four threads is not the reason. Shared correction tables are E2.10's, whatever this
    reads; shared pawn and continuation histories open only on a deficit that stays.
- [ ] **E2.3** `[R2]` The board against what the search asks of it
  C.10's board was timed on Basilisk's own recorded search and is the fastest of the five
  read there (`analysis/c108_new_board_2026-12-13.md` §2), and it gave the engine +9.20%
  (BAS-P72). So its operations are measured. What was not read is whether the engine asks
  for the right things: which facts the search, the picker, the exchange test and the
  evaluation each work out again.
  - **The model** is Rarog's card for its own board (`analysis/e158_board_2026-12-13.md` at
    `8d2b679`, read for this step at the maintainer's request). It listed five suspected
    repeats and confirmed all five in the source. Its board then read +17.19% in its
    engine, and 1.02 to 1.04 times Basilisk's time a node on the same recorded search,
    which its record calls no clear difference (RAR-P80). Its design is its own search's:
    a prior here, not a form to copy.
  - **The reads:** a profile of the head's PGO build grouped by who asks; the calls a node
    of each board query, by caller; every fact computed twice in one node, first the pins
    (the generator, the exchange test, the evaluation), the check squares, the child's key
    and the non-pawn material.
  - **The answer** is a list of repeats with their cost, for E2.4, or that the split is
    right. The board is not written again unless the list calls for it.
- [ ] **E2.4** `[I2]` Speed: the same tree in less time
  Behaviour-neutral: `bench 13` does not move, and the pooled read accepts each part
  (PROCESS *Build, bench and NPS*).
  - **From E2.3,** its list, dearest first.
  - **The four exact candidates C.4.5 left to H.4:** the exchange test (19.5 ns a node
    against Stockfish 16's 13.8), the check test, the picker's copy of the list and the
    table's store, which scans its cluster again. They are work a network keeps, so they
    are read now on the classical head; H.4 reads again only what the network makes hot.
  - **The table's prefetch at the pick:** today it is asked for inside the make, once the
    child's key is known (`src/search_worker.h`). Asked for where the move is picked, before the pruning rules, it gave Rarog a further +1.12%
    (`analysis/rarog_import_2026-11-21.md` §2.3). A memory item, read by PROCESS's rule for one.
  - **Then a wide pass** (maintainer, 2026-12-23): many small neutral candidates anywhere in
    the code a network keeps, each tried as a throwaway and kept only by the pooled read,
    beyond what the profile's list names. The prior is Rarog's night of 61 candidates, of
    which three were kept, for +5.01% (RAR-P83, read at `8d2b679`). Part of that was in its
    evaluation, so less is expected here.
  - **Not here:** the hand-crafted evaluation's own arithmetic.
  - An item of the list under 0.5% of the profile is not built.
- [ ] **E2.5** `[R2]` The donors' constants: which stay, and why
  Every number the engine plays by that is still a donor's, and for each whether a value of
  our own is as strong. Known on 2026-12-23, to be counted again by the inventory:
  - **Search:** 31 of the 118 kernel literals that began at Stockfish 19's value, some
    converted to our units, still hold it (`src/kernel_literals.h` against
    `analysis/b67_kernel_literals.md`, *Screened*). The other 87 moved by a median of 4.9%.
    Most of the 31 are depths, counts and gates.
  - **Tables unchanged:** the LMR history divisors, the history-consistency multipliers and
    the piece values inside the histories (`analysis/b113_originality_2026-11-18.md` §2).
  - **Clock:** the budget's constants (`analysis/e3_originality_2026-12-22.md` §2).
  - **Evaluation:** 102 weights at 1.12.0 and the fixed numbers of
    `tools/diag/rb_structure_constants.tsv` that C.6 did not tune. The network retires them.
    They are counted here and left to F.2.6's refit unless the maintainer says otherwise.
  The research sorts them before any run:
  - *no choice in it:* a rule of chess, a unit, a table's shape. It stays and is said so;
  - *derived:* a formula or a measurement of Basilisk's own can replace the number;
  - *fitted:* it responds, so it joins one tune, gated as a whole against the head;
  - *flat:* no reading tells it from its neighbours. It takes our own rounded value only if
    the tree and a no-loss gate allow it, all such values together.
  - **Priors:** B.6.7's joint fit moved most literals by less than half a step, which is
    noise about the donor's value (`analysis/b67_kernel_literals.md`, *Fitted by B.6.7*).
    Expect little gain. A constant that reads worse in every other form stays, credited.
  - F.6 fits the search again for the network. What the network's scale would move anyway
    waits for it; the inventory names those.
  - **A lead for the tune, not planned** (2026-12-25; Ratchet HCE at `960c64f`, its results page
    only, an idea and no value, sent by Rarog's session on the maintainer's word): the search's
    constants fitted on games at two controls in one tune, so that a value good only at the
    short clock is not kept. There: 60,000 games at `8+0.08` and 21,900 at `40+0.4` over 81 and
    then 84 directions, read +21.4 ± 6.6 and +9.3 ± 4.6 Elo at `60+0.6` counted in nodes, each
    against its head before. No arm was tuned at one control, so nothing shows that the second
    clock made the gain. Here B.6.7's fit was gated at `3+0.03` alone (+28.2 ± 7.9, BAS-S62) and
    never read longer; Rarog's read alike at both, +29.3 ± 4.9 and +30.7 ± 7.6 at `10+0.1`
    (RAR-S150, read at `8d2b679`). The shared runner tunes at one control and rule 7c's test is
    written for one, so it needs a tool agreed with Rarog and a stop rule of its own, and its
    long share is about 60 hours by BAS-M48's 2 h 45 a thousand games at `40+0.4`.
    *Trigger:* this step's tune reading resolved lower at `10+0.1` than at `3+0.03`, which asks
    its gate for a read at `10+0.1`; the handoff decides that. Until then nothing is registered.
- [x] **E2.6** `[V]` The tests 1.13.0 was released without (ANY TIME)
  **Closed 2026-12-24** (BAS-M48): all five met. The tablebase check passed, and Stockfish 16
  HCE is beaten by 18.4 ± 12.5 at `10+0.1`, 19.1 ± 12.0 at `40+0.4` and 12.9 ± 8.9 on four
  threads, `SF_classical` by 54.3 ± 10.0. No fault or time loss, so no repair opens. Rarog leads
  Basilisk by 10.0 ± 3.0 over 20,000 games at `3+0.03` (RAR-M103), and against Stockfish 16 HCE
  it does 36 ± 16 better at `40+0.4` and 42 ± 12 better on four threads. E2.2, E2.7 and E2.10
  hold those two gaps.
  Phase E was cut to two matches at `3+0.03`. The five that Rarog's release has to pass and
  1.13.0 skipped are registered as BAS-M48: won endings with tablebases, `SF_classical`, and
  Stockfish 16 HCE at `10+0.1`, at `40+0.4` and on four threads.
  - The four-thread read is also D.1's clock at `3+0.03` with four threads, owed at F.9.
  - The match against Rarog that follows them is Rarog's (RAR-M103). Its result is entered
    beside BAS-M47's.
  - *Not played, with the reason:* 1.12.0 and the four targets on four threads (waived by the
    maintainer, and no decision waits for them); the older heads and the source counts.
  Done when the five are read by their rules and §1's table carries them. A fault, a time
  loss or an unconverted win opens its own repair before the phase closes.
- [ ] **E2.7** `[R2]` The clock at long controls
  D.1's clock was tuned at `3+0.03` and has been read no higher than `10+0.1`, where 4.4% of its
  moves took half the clock or more against 1.3% for the clock before it (BAS-M43). The rating
  lists play far slower. The long-clock probe D.1 listed (A-47) was run only on the old clock.
  In play the lead over Stockfish 16 HCE does not grow with time, +28.0, +18.4 and +19.1 from
  `3+0.03` to `40+0.4`, where Rarog's reads +28.6, +37.3 and +55.0 (BAS-M48). Whether the clock
  has a part in that is this step's question.
  - **The games:** BAS-M48's at `10+0.1` and `40+0.4`: how often a move takes its whole maximum,
    in what positions, and what those games scored against like ones.
  - **Single searches:** `won_battery.py` on the 1.13.0 build at `60000+600` and `180000+2000`,
    and the same positions at 40 moves in 15 minutes.
  - **Priors:** Rarog plays the same clock with its own constants. One won ending there still
    thinks 146 s at `180+2`, and in 29,648 games such a think never cost a win (RAR-R56). Its
    repair, a stop on a fail high, lost 10.4 ± 8.1 Elo (RAR-R47; both read at `8d2b679`).
  - **A second explanation, held by E2.5:** the search's constants were fitted at `3+0.03` and
    never read longer (BAS-S62). Against it: Rarog's were fitted at the same control (RAR-S149,
    read at `8d2b679`) and its lead grows. E2.5 carries the lead and its trigger; this step
    reads the clock alone.
  - No match of its own. It closes `NO_CHANGE` unless long thinks lose time or points; the rule
    is frozen before the games are read.
- [ ] **E2.8** `[R2]` Games lost a piece up
  Against Stockfish 16 HCE at `3+0.03` Basilisk lost 15 of 2,000 games after holding a piece for
  twelve plies (BAS-M46). Rarog lost 9 of 4,000 there and Stockfish 1 of 2,000, by the same
  `conversion_audit.py`, counted 2026-12-23 (Rarog's on RAR-M99's games). Few games, and the head
  before the new clock lost 15 of 3,000 (BAS-M36). F.6 was to look again under the network; the
  cause is read first, since the search and the clock stay.
  - **Each lost game of BAS-M46, BAS-M47 and BAS-M48:** the move where the game turned, by a
    reference engine; the score, depth and time Basilisk had there; the same position searched
    longer.
  - **Sorted into** the evaluation (the piece was never worth what it claimed), the search (more
    depth finds the move), the clock (no time left) or a sound sacrifice by the opponent.
  - An evaluation cause goes to F.6 as it stands. A search or clock cause becomes a repair here,
    with its own gate.
- [ ] **E2.9** `[V]` What tablebases are worth in games
  Table reads take 13 to 25% of the time in endings of seven to twelve men (BAS-R16), and D.3 kept
  the probing as it is without a game. One build against itself, with the 3- to 6-man tables and
  without: 2,000 games at `3+0.03`, about 25 minutes, registered first.
  - The interval below 0: the probing costs more than it gives, and the probe depth is opened.
    Otherwise it stays as it is.
  - **Beside it, the losing side's order.** At a tablebase root every lost move ranks alike, where
    the donor ranks them by distance (BAS-R16). Lost moves rank by the longest DTZ, so that an
    opponent without tables has the most to do. The result by the tables is the same, so it owes
    its tests and no gate; it lands after the match, whose two sides are one build.
- [ ] **E2.10** `[R2]` Correction tables shared between threads
  Each thread learns alone where the evaluation errs. Stockfish and Rarog let all threads learn
  into one set. D.2 left this until a scaling deficit was confirmed, and its read cannot see a gap
  of this size: it leaves 0.2 doublings, about 19 Elo at four threads, unseen two times in three.
  So it is built and gated on its own (maintainer, 2026-12-23).
  - **Prior:** Rarog's gate at four threads and `3+0.03` took H1 at 2,468 games, 648-1291-529,
    about +17 Elo as a first-crossing estimate, on the search it has since replaced; it cost 0.4%
    of speed at one thread (RAR-S141, RAR-P68, read at `8d2b679`).
  - **The form** is this step's to choose: which of the pawn, minor-piece, non-pawn and
    continuation corrections are shared, and whether the tables grow with the threads. Relaxed
    loads and stores, so an update may be lost and never torn. Correction alone: sharing pawn and
    continuation histories is a later question (RAR-R06).
  - **Acceptance:** `bench 13` exact at one thread, the no-regression speed read, the thread
    sanitizer clean, then an SPRT at four threads; `[0,3]` or `[0,10]` is chosen at the
    registration from the length each expects.
- [ ] **E2.11** `[R2]` The hash table when it is full
  Basilisk's rules for what the table keeps differ from the donor's in four places, and no record
  says why (`analysis/b64_engine_audit_2026-11-12.md` §6): an old entry ages by 2 a search against
  the donor's 64; a declined store drops its move; no bonus for a PV entry; nothing stored at a node
  without moves. No game has read them, because no gate fills the table: one search at `3+0.03` and
  four threads fills 3% of 256 MB (BAS-R15). At 40 moves in 15 minutes one search visits about two
  to three times what 256 MB holds (an estimate from the engine's speed), so a rating list sees
  what our gates do not.
  - **First, without games:** the evictions of a current entry beside a stale one, and the tree at a
    fixed depth, for each rule at Hash 1 to 64, over game sequences so that the table ages.
  - **Then,** if a rule shrinks the tree under pressure: the rules that do, as one change, in games
    at Hash 1 and `10+0.1`, about four and a half visited positions an entry, and a no-harm gate at
    the usual Hash 64.
  - A new entry layout is not opened here (BAS-C05, H.7).
- [ ] **E2.12** `[R3]` How much of Basilisk is its own
  **The aim** (maintainer, 2026-12-23): Basilisk is an engine of its own that uses ideas from
  Stockfish, and is not fairly called a copy, a clone or a reimplementation of it. README says
  "reimplementation" today, of the search and of the evaluation.
  - **Known:** the scans find no long run of shared code
    (`analysis/e3_originality_2026-12-22.md`). At 100 ms a move Basilisk agrees with Stockfish 10,
    11, 16 hand-crafted and 19 on 61.3, 59.8, 62.3 and 57.1% of 2,000 positions, where unrelated
    engines average 58.9% with a deviation of 2.5: not singled out. At depth 1, which shows mostly
    the evaluation, it reads 68.1% with Stockfish 16's (RAR-M102, read at `8d2b679`).
  - **Not known:** how many of the search's steps have the donor's conditions and formulas. The
    scans compare text and cannot see that.
  - **0. The instruments are Rarog's, copied and not written again** (maintainer, 2026-12-23),
    from its commit `8d2b679`:
    - `tools/similarity.py`, the move test, with `tools/similarity_positions_v1.jsonl` and its
      manifest, `tools/similarity_panel.json` and `tools/diag/test_similarity.py`. The script and
      the positions join the files that are the same in both projects (PROCESS *Harness*). The
      panel is each project's own, and here Basilisk's head is the engine asked about;
    - the move test's method and its two recorded faults (`analysis/similarity_test_2026-12-22.md`,
      RAR-M102): what is read is the panel's own comparison, not the community's 60% line;
    - the rule of the source count (`analysis/port_literalness_2026-12-22.md`), done by readers and
      not by a script;
    - `tools/diag/originality_scan.py` is here already.
    Qualified by its tests and by one read of 1.13.0 that gives RAR-M102's figures again. The
    move test takes about ten minutes of an idle host, and is read before and after any change.
  - **1. The count,** zero games: the main search, quiescence, the picker, the histories, the table,
    the threads and the clock beside the donor's, step by step: the same conditions and formula,
    the same idea in another form, or Basilisk's own; and the constants equal to the donor's. Two
    independent readers, by one written rule. It is the rule of Rarog's count, so that the two
    engines compare: there 22 of the main search's 24 steps, 9 of quiescence's 10 and 120 of 285
    constants are the donor's (`analysis/port_literalness_2026-12-22.md` at `8d2b679`). The search's
    known departures (`analysis/b66_reconciliation_2026-11-12.md` §3) are its start, not its answer.
  - **2. The line,** set by the maintainer on that count, before any change: what must be Basilisk's
    own for README to say so. It covers what the network keeps, so the evaluation is counted and
    not rewritten.
  - **3. The changes** the line asks for, designed together as one cluster in forms of Basilisk's
    own and never another engine's: fitted by one tune, gated once. By this phase's rule they cost
    no strength; a budget for a loss is the maintainer's to give. The clock is the first candidate:
    it is the donor's whole, with thirteen of its constants.
  - **4. The network** is planned here in the same light, for F.0: Phase F names Stockfish as the
    runtime's donor. The data, the training and the shape are Basilisk's; which parts of the
    runtime are designed here is named.
  - **5. README** then states what is Basilisk's and what came from whom. Every borrowed idea stays
    credited, whatever the count reads. The maintainer decides the wording.
  - E2.5's constants are counted here and not treated twice: a refitted number stays inside the
    donor's form, so constants alone do not reach the aim.
- [ ] **E2.13** `[R3]` D.4's evaluation ideas (optional)
  Last in the phase, and only on the maintainer's word: worth it if Basilisk ends a little behind
  Rarog. D.4 was withdrawn before it opened; its forms, sources and kill reads are in
  `analysis/hce_survey_placement_2026-12-16.md`. The network retires whatever is won here, except
  that a better evaluation also plays better training games.
  - **Which ideas.** Untried by either engine: pins and discovered-check blockers by type in king
    danger, threats priced by the side to move, a fully fitted imbalance table, a second mobility
    for rooks and queens. Read by Rarog without a gain, and taken only with a reason why Basilisk
    differs: the bounded king-danger curve, threats by attacker, victim and defence, the relational
    tables (RAR-E81, RAR-E85, RAR-E88).
  - **A lead, already read here in a near form** (2026-12-25; Ratchet HCE at `960c64f`,
    GPL-3.0-or-later, its results page only, sent by Rarog's session on the maintainer's word):
    square tables split by whether the opponent still has a queen. An idea only: no table, value
    or layout of that engine. Its author's figure orders reads and accepts nothing: +18.5 ± 7.0
    Elo in 2,984 games at `24+0.24`, at an SPRT's stop, for the split together with a refit of
    its pawn-pair tables, the split's share not separated, and on tables bucketed by the king's
    square, which C.7.2's boundary refuses here. Basilisk has built the near form: C.7's
    `PSQT_QUEENLESS`, the squares of pawn, knight, bishop, rook and king with no queen on the
    board, passed its static screen at three times its line (BAS-O26), and with pawn-pair tables
    among the five admitted it read +1.5 ± 3.1 Elo in 16,000 games at a cost of 2.07% in nodes a
    second, not kept (BAS-E72). So it is not on the untried list. New is only the side, the
    opponent's queen in place of both; the card may read that against `PSQT_QUEENLESS` on the
    same rows, and without a gain over it nothing is built.
  - **1. The card and the kill reads,** zero games, in the tools alone: each idea's gain on held-out
    positions against a line frozen first. None passes: the step closes `NO_CHANGE`.
  - **2. Build** what passed, together, behind one switch, `bench 13` exact with it off; its cost in
    speed; its values fitted on Basilisk's own games; an independent review.
  - **3. The direction read:** 2,000 games at `3+0.03` against the head, search untouched. The
    interval wholly below 0 ends it. A read near level goes on, because the search was fitted to the
    old evaluation.
  - **4. The search's tune, only if it can matter:** the curvature sweep first (rule 8), over the
    margins that compare with the evaluation. Flat: no tune. Otherwise one SPSA by rule 7c.
  - **5. The gate:** the whole, tuned or not, against the head: SPRT `[0,3]` at `3+0.03`, then a
    no-harm read at `10+0.1`. Accepted or removed whole.
  - **Prior:** +4 Elo, 80% band −1 to +10, as D.4's packet has it, and lower since Rarog's results.

## Phase F — NNUE (own data only)

**Rules.** Networks train only on data generated by Basilisk's classical head
and later its NNUE heads. The first is the head Phase E2 leaves. Stockfish is the runtime donor. The trainer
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

### Steps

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
  Losses a piece up (2026-12-22, BAS-M46): the hand-crafted head lost 15 games of 2,000
  after holding a piece, Stockfish 16 HCE 1; 15 and 6 in BAS-M36, 6 and 3 against Rarog
  (BAS-M47). E2.8 reads the cause. The first network's conversion read counts them again: if
  they persist, the fault is the search's or the clock's, and it is read before the fit.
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
  network's provenance named (PLAN §5).
  Owed from 1.13.0, which shipped without them (maintainer, 2026-12-22): D.1's clock at
  four threads and `3+0.03`, where its reserve binds. The 4T gate plays that control or a
  short run beside it does, and one time loss is a defect to explain. *Settled
  2026-12-24* on 1.13.0 itself: 2,000 games, none lost on time (BAS-M48's read 4). Open
  decision for this leaf: whether releases from 2.0.0 on use integer
  versions, as Stockfish does (Stockfish 17, 18), instead of X.Y.Z.
- [ ] **F.10** `[V]` CCRL top-100 gate
  Submit; the list decides; the shortfall is fed back into F.7 and F.8.

## Phase G — Scaling, platforms and the top 50

- [ ] **G.1** `[R2]` High-thread and NUMA
  8/16/32T scaling measured as time-to-depth and strength, TT and network
  placement, large pages, affinity (archived 13.0).
  Four threads are H.7's. Triumviratus review inputs (2026-11-03,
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
  - Tablebase roots in analysis (D.3, 2026-12-22): the root keeps only its best-ranked
    moves, so MultiPV shows no other line there, and the losing side ranks all losses
    alike where Stockfish holds out longest. Neither changes a result.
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

**The items, their evidence and their retry conditions are in
`analysis/phase_h_backlog_2026-12-22.md`,** one section a leaf. Read the section when the
leaf opens; a new finding for a leaf goes there, dated.

*H.6, the donor-form re-reads, was dropped on 2026-12-23* (maintainer): it could only bring
the search nearer to Stockfish's, against E2.12's aim. Its number is retired.

- [ ] **H.1** `[R2]` Refinement backlog triage
  Opens when F.10 and G.3 have closed, or earlier by maintainer decision once two
  consecutive programme steps have each read under +5 Elo. It re-ranks H.2 and H.3
  against the network head, before any game. It also holds the hand-crafted
  evaluation's leftovers: the relational tables (BAS-E72), queen endings with pawns, and
  the field survey's untried forms. Those matter only while that evaluator ships.
- [ ] **H.2** `[I2]` Search refinements, one at a time
  Each alone against the head, SPRT `[0,3]` run to a decision: quiet checks after the
  quiet skip, the quiet stage's unread work, a queen capture exempt from quiescence's gain
  rules, an iteration a stop interrupts, the frame a re-entry rewrites, IIR at a
  revisited fail-low node, and Triumviratus's small gains.
- [ ] **H.3** `[I2]` Time-management refinements at their own control
  The surprise rule, time by phase and by standing on the clock, and the donor's fail-high
  pair, each measured at the control it acts at and tuned against another engine.
- [ ] **H.4** `[R2]` Throughput at an identical tree on the network head
  A profile of the network head first; the board, SEE, picker and table leads that did
  not pay on the classical one are read again where it moved the cost. E2.4 takes the four exact
  candidates first.
- [ ] **H.5** `[I2]` The Linux host: what is left of the harness
  Not scheduled: when the maintainer moves development, or adds a second host.
- [ ] **H.7** `[R2]` Four threads again, on the network's search
  Four threads were worth 1.27 [1.07, 1.47] doublings of Basilisk's own time, against 1.54
  and 1.49 for two engines with networks (BAS-M45). It starts with that read again on the
  network head. Nothing is designed before a deficit and its cause are found. The pool's
  choice of answer went to E2.2; the table's next layout stays here.

## 4. Measurement protocols

| Meter | Protocol | Owner |
|---|---|---|
| Pool score | Colosseum, a fixed pool that brackets the head, `3+0.03`, UHO, no adjudication, 400 games per pair | F.6, F.9 |
| Evaluation deficit | Hybrid at the head against the classical-Stockfish-HCE hybrid, same search | F.2.6 |
| Cluster acceptance | Registered final-PGO SPRT, bracket per rule 5 | every cluster |
| Neutral change | Exact fingerprint, release and sanitizer CTest, pooled-PGO NPS | F.1, F.5 |
| Conversion | The conversion audit on the latest pool tournament (`tools/diag/conversion_audit.py`) | every checkpoint |
| Fixed-node shape | Oracle differential at stride 1, depth at 300k nodes, branching profile, WAC at fixed nodes, positional screen | search clusters |
| Endgame layers | Truth cohort, drawn overclaim, conversion at the deployment bracket, floors | every evaluation change |

Size every SPRT at the expected value before registration. Until Basilisk's
own gates calibrate a drift model, Rarog's RAR-M10 fit is the prior: drift
per game is about 8.3e-6 × (Elo1 − Elo0) × (true nElo − midpoint) at this
host's `3+0.03` conditions (BAS-X32). Bracket, cap, book, clock and
adjudication never change after games are seen.

## 5. Release rules

- A release ships only from a head whose every accepted cluster has a ledger
  row and whose deficit meters were recorded at the checkpoint before it.
- Releases follow each programme (maintainer decision 2026-10-24): **1.13.0**
  closed the classical stage, and the next is **2.0.0**, the first NNUE release
  (F.9). Between them nothing is released unless a correctness repair forces a
  patch, F.2.6's refit wins, or the maintainer releases what Phase E2 gained.
  **1.13.1** (maintainer, 2026-12-27) is a patch at a tester's request: the Linux ARM64
  download moved to musl, so that Android runs it (BAS-P74).
- **The number** follows what changes. A patch (`X.Y.Z+1`) is a repair to a release or to
  its builds and nothing else; a change to how the engine plays takes the next minor version.
- A classical release requires an accepted SPRT over the previous release at
  `3+0.03` 1T, and `10+0.1` and 4T direction checks whose 95% intervals
  exclude a loss. 1.13.0 was licensed by its clock's own reads and without the 4T
  check (maintainer, 2026-12-22). There is no 4T pool read at a release: a
  head-to-head cannot see a thread-scaling loss both versions share, and the
  self-relative scaling read measures exactly that (BAS-M45; H.7).
- An NNUE release requires a win over the last classical release at STC, LTC
  and 4T and a clean platform matrix. Whether versions from 2.0.0 on are
  integers, as Stockfish's are, is decided at F.9.
- `master` is the trunk: every coherent piece of work lands from its own
  short-lived branch as one squash commit through a PR, and the branch's
  commits stay cited under the PR (maintainer decision 2026-10-09). PROCESS *Delivery* and *Release*
  hold the procedure.
- Every release is preceded by the originality and licence disclosure on
  its own candidate (maintainer decision 2026-10-23 for Rarog, adopted
  here 2026-11-11), by B.11.3's scans (`tools/diag/originality_scan.py`); F.9
  repeats them.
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
| `docs/PLAN.md` | This roadmap: objective, rules, phases, protocols; closed steps move to `docs/archive/`, and each closed phase keeps its summary here |
| `docs/PROCESS.md` | Research, handoff, registration, cluster delivery and the recurring build, fit, tune, gate and release procedures; the independence boundary |
| `docs/DESIGN.md` | Engine invariants and the four questions every mechanism answers first |
| `AGENTS.md` | How agents work: unit of work, ownership, verification, reporting, and which `agents/` file each task loads |
| `agents/` | Task rules loaded on demand: research and refusal, implementation, measurement and gates, records and evidence |
| `docs/EXPERIMENTS.md` | Frozen predictions, results, calibration, imported priors, retry triggers |
| `docs/HISTORY.md` | Completed work, retired numbering and the number map; never a source of the next step |
| `analysis/` | Research packets, amendments, implementation records and measurement records; raw artifacts stay in ignored `tools/results/` |
| `docs/archive/` | Verbatim archived roadmaps and closed PLAN steps (`PLAN-closed-2026-10-07.md`: A.1–A.7; `PLAN-closed-2026-10-30.md`: A.8–A.17, B.0–B.2, B.10; `PLAN-closed-2026-11-18.md`: the rest of Phase B; `PLAN-closed-2026-12-14.md`: Phase C; `PLAN-closed-2026-12-22.md`: Phases D and E, and §1's meters until then) |
| `docs/reference/` | The pinned commits of the other repositories the plan uses (Rarog, Triumviratus), the manifests of their local copies, and the map from each leaf to its inputs; no other project's file is tracked |
