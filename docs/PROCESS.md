# Basilisk recurring procedures

The recurring procedures: how a leaf is researched, registered, implemented,
reviewed, gated and closed, and how the build, fit, tune and gate instruments
are run. `AGENTS.md` and `agents/` hold the rules that stop wrong results, `PLAN.md` the
roadmap and `DESIGN.md` the engine invariants. This file also owns the
independence boundary with the donor engines.

## Working with the engine agent

1. Ask **"what measured defect are we fixing?"** before asking which feature
   to add. Keep unresolved chess or architecture reasoning in `RESEARCH`.
2. Use the cheapest useful falsifier before expensive coding or games. Search
   prior negative results and do not retry one unless its recorded trigger
   fired (`EXPERIMENTS.md` §9).
3. Promote to `READY_FOR_IMPLEMENTATION` only when the mechanism, semantics,
   local evidence, interactions, invariants, falsifier and accept/reject rule
   are frozen.
4. Let the implementation agent act like a colleague on ordinary code
   structure, builds, tests and cheap qualification. It does not redesign or
   broaden the experiment; a false premise returns the leaf to `RESEARCH`,
   and the researcher answers with a numbered amendment.
5. The agent prepares and verifies long tournaments, SPRTs, SPSA, datagen,
   PGO and profiling jobs; the maintainer starts them. One pinned harness at
   a time on the shared host (Rarog's jobs included), about three SPRT-sized
   runs per day, SPSA overnight.
6. Freeze the prediction before exposure; judge the postmortem against it.
7. A clean negative result is progress. Clusters, not features; compatibility
   over completeness; donor architecture, own implementation.

| State | Boundary / control |
|---|---|
| `RESEARCH` | Evidence, alternatives, interactions, prediction, falsifier and stop rule are being established. |
| `READY_FOR_IMPLEMENTATION` | Research decision frozen; implementation may make ordinary local engineering choices. |
| `IMPLEMENTED` | Intended semantics exist; no qualification claim. |
| `LOCAL_QUALIFIED` | Cheap correctness/performance checks passed; expensive gate prepared. |
| `GAME_GATE` | Registered playing gate running or resolved under maintainer control. |
| `CLOSED` | Accepted, rejected, no-change or deferred disposition and calibration recorded. |

### The loop in practice

PLAN §2's *research–implementation loop* is the method; this is who runs each
turn of it.

| Turn | Class | Prompt | Output |
|---|---|---|---|
| Programme or cluster investigation; research amendment after a returned premise | `R3` | research | `analysis/` packet ending in handoffs or `NO_CHANGE`; the next sub-steps |
| Registration, architecture review, implementation review, audits | `R2` | review, or research for an audit | EXPERIMENTS row; review record with fingerprints reproduced |
| Cluster implementation | `I2` | implementation | Ordered tickets behind the umbrella switch; implementation record in the packet |
| Tooling, instruments, behaviour-neutral restructure | `I1` | implementation | Code with its tests and a negative check |
| Documents, inventories, provenance | `M` | implementation | Documents in their owners |
| Gate preparation, sweeps, reading returned artifacts | `V` | implementation | One runnable command; the registered verdict applied |

The reviewer is never the implementer's session. A returned premise never
goes back to the implementer for a fix: it goes to research.

### Reusable research prompt

> Investigate `<PLAN leaf>` as research, not implementation. Read the
> leaf's entry in PLAN with the lead text of its step and its phase,
> EXPERIMENTS (including the retry map), HISTORY's number map, DESIGN, the
> linked analysis and the relevant source; measured evidence outranks
> roadmap assumptions. Read the donor (modern Stockfish at the pinned
> revision for search, TT, histories, time and threads; classical Stockfish
> for the evaluation, `sf_16`'s first and `9587eeeb`'s second, and
> `9587eeeb` as the oracle) for mechanism, population
> and interaction, never for transcription; read Rarog at its pinned
> commits (`docs/reference/README.md`) as a worked example of the same
> method, never at its live head and never as a donor. State the precise question, the leading
> and competing hypotheses, the shared signals and interactions, and whether
> search, evaluation, tooling or instrument effects could explain it. Design
> the cheapest discriminating test first; freeze its prediction, confidence,
> falsifiers and stop rule before exposure. Spawn the implementation and
> measurement sub-steps the handoff needs under the investigation's step,
> with a class each. Finish `READY_FOR_IMPLEMENTATION`, `MORE_RESEARCH` or
> `NO_CHANGE`, with the evidence for that verdict. When answering a returned
> premise, write a numbered research amendment in the same packet.

### Reusable implementation prompt

> Implement `<PLAN leaf>` from its registered handoff. Treat the research
> decision, semantics, invariants and experiment design as fixed. Write the
> donor's mechanism in Basilisk's own structure; do not transcribe. Keep the
> umbrella-off arm at the exact accepted fingerprint at every commit. Use
> normal engineering judgment for code, focused builds, debugging, tests and
> cheap qualification. Do not broaden the mechanism, tune unrelated
> behaviour, relax a correctness test or continue other roadmap work. If a
> research premise is false, stop the mechanism, preserve useful
> instrumentation, document the contradiction with its evidence and options
> in the packet and return the leaf to `RESEARCH`. Prepare but do not start
> maintainer-owned expensive jobs. Report changes, interactions, validation,
> the remaining gate and false assumptions; update PLAN, GUIDE and
> EXPERIMENTS under their ownership rules.

### Reusable review prompt

> Review `<PLAN leaf>` as an independent reviewer; you did not implement it.
> Rebuild both arms from clean sources and reproduce every fingerprint the
> implementation record claims, on each ISA the record names. Run the test
> suites on both arms. Check the code against the handoff clause by clause:
> list every deviation, whether it is an ordinary engineering choice or a
> change of mechanism, and whether the packet records it. Check the
> invariants in `DESIGN.md` §3 and the interactions the handoff names. Do not
> fix anything: record accept, accept with named follow-ups, or return to
> research with the evidence.

## Research packet and implementation handoff

Use a packet under `analysis/` when the decision would make PLAN unwieldy;
trivial work stays in PLAN. The packet format is defined in
[analysis/README.md](../analysis/README.md). A packet is a live decision record,
not a second roadmap; PLAN owns its state and links it.

The handoff fixes the following. If any central field is still a design
choice, the leaf remains `RESEARCH`.

- the goal and exact intended semantics;
- why local evidence says it should work here;
- the producer → stored state → consumer map where relevant;
- files and subsystems, interactions and invariants;
- instrumentation, deterministic tests and cheap qualification;
- the maintainer-owned expensive gate and the acceptance/rejection rule;
- explicit non-goals and adjacent mechanisms not to change.

During research, inspect PLAN, EXPERIMENTS, the retry map, linked analyses and
the relevant source. Prefer the cheapest test that separates causal
explanations. For important interactions use a bounded baseline/A/B/A+B
screen when it can distinguish independence from masking; do not require it
for every small change. Freeze predictions in EXPERIMENTS before exposure. A
later explanation is calibration, never proof that the outcome was predicted.

**Returns and amendments.** When implementation finds a false premise, the
implementer appends to the packet a *Return N* section: the premise, the
evidence against it (counters, traces, failing tests), what was built and
kept, and the options the implementer can see. The researcher answers with an
*Amendment N* section that picks an option, re-registers any prediction the
change affects (explicitly, as a clerical or substantive amendment, before any
game), and updates the handoff. The leaf's PLAN text records the return and
its resolution in one line each. Implementation never resolves a return by
itself.

**Implementation record.** When a cluster is implemented, the packet gains an
*Implementation record*: commits per ticket, the fingerprints of both arms,
the tests added, every deviation from the handoff with its reason, and what
the reviewer must check. The reviewer's acceptance is appended below it.

## Experiment registration

Register an experiment before any games as one entry file,
`docs/experiments/<ID>.md`, plus one index line in the `EXPERIMENTS.md` section
that owns it. The template and the index line's form are EXPERIMENTS §11. When the registration
is longer than an entry, write it in an `analysis/` packet with the template's
fields and cite the packet; append the result and calibration there without
rewriting the prediction.

## Step lifecycle

Before selecting a leaf, review GUIDE's *Now* table, next step and held
steps, and PLAN's register. Select the earliest unblocked leaf; keep skipped work visible and
return when its unblock condition holds. After one leaf, record its result
and status, commit the verified work, report the next executable leaf and
the relevant holds, then stop.

Analysis-only leaves deliver findings, an interaction and cost map, derived
numbered implementation leaves, or a justified no-change. They do not
implement speculative improvements during the audit. Before any subsystem
optimization, inventory producer → stored state → consumer → invalidation,
undo and reset, profile realistic search, and classify each finding. A
faster operation can still build a worse tree.

For every behavioural cluster, **gate the fitted dependency-complete cluster,
not each feature and not the whole phase at once.** Internal sub-steps may be
too sparse or coupled to win before their consumers and weights move together;
postponing all games to the end destroys attribution and lets losing
structures hide.

1. **Audit** — name the problem, its C++ owner, all interacting consumers and
   the local diagnostic population. Update PLAN first if the evidence
   contradicts the planned order.
2. **Register** — an EXPERIMENTS entry with hypothesis, baseline revision,
   candidate scope, expected direction, gate, cap and stop rule, before
   games. Bounds default to `[0,3]` nElo; the method and cap fit the change
   (`agents/measurement.md` *Gating*).
3. **Implement** — the smallest dependency-complete cluster, behind its
   umbrella switch (below).
4. **Prove correctness** — the `check` and ASan/UBSan CTest on both arms,
   `bench 13` exact on the off arm at every commit, and
   ThreadSanitizer when threading or shared state is touched.
5. **Review** — a separate session accepts it against the handoff.
6. **Explain** — the rule-8 screens at fixed depth and nodes against the
   oracle: nodes, qnodes, move source, cutoff index, TT use, reductions and
   re-searches, pruning, extensions, aspiration. Counters explain a candidate
   and cannot accept it. A true correctness canary may veto; disagreement
   between aggregate depth and tactical counts is otherwise inconclusive until
   the per-position and equal-cost results explain it.
7. **Paired run** — the unfitted 2,000-game paired run, which governs.
8. **Fit** — categorical semantics held fixed, the curvature sweep, then SPSA
   over the live surface (PLAN rule 7c); theta is the rounded centres at the
   checkpoint where the tune stopped, never one selected among checkpoints.
9. **Gate** — prepare and verify the fitted candidate, the revision-matched
   baseline, clean final-PGO builds, manifests and the registered command. The
   maintainer starts it. Do not change the candidate, bounds, cap, book or
   adjudication after observing games.
10. **Close** — accept and flip the default only on a passing result.
    Otherwise revert the behaviour, keep the evidence row and restore the prior
    fingerprint. Ablate a surprising integrated result before crediting a
    subcomponent.
11. **Advance** — the next item starts only after this one is accepted,
    rejected, explicitly closed, or visibly held.

A separable categorical alternative may have a preliminary paired run, which
never replaces the fitted integrated cluster's SPRT. A programme's checkpoint
owns the combined confirmation runs; none may rescue an
earlier losing cluster. Two failed coherent clusters in one programme trigger
a return to evidence (PLAN rule 6), not silent closure.

## Cluster delivery shape

Taken from Rarog's B.2 and B.3, which took it from Manta's 6.5.10.

- **One umbrella switch per cluster.** A CMake `option()` defaulting OFF
  compiles the cluster in. The off arm reproduces the accepted `bench 13`
  fingerprint exactly at every commit, so the baseline is always the same
  tree as the candidate minus the cluster. The switch flips to ON in one
  commit after the gate; the old path stays compilable until the programme's
  cleanup leaf deletes it, and is neither fixed nor maintained meanwhile:
  repairs touch the default path alone. At the flip the tests move to the
  default path too: their old-arm branches go, and CI builds the old path
  without testing it (maintainer 2026-11-07).
- **Tickets.** The cluster lands in ordered tickets, one mechanism each, every
  one keeping the off arm exact. Ticket 0 installs the decision trace (a
  diag-only printout, bounded to plies one and two under `searchmoves`, of
  every prune, reduction and extension with its inputs). The trace finds
  defects that counters cannot see.
- **Categorical switches.** A handoff choice that the research could not
  settle becomes a tune-build UCI option with values `0..1`, its default equal
  to the handoff's choice. It is settled by a 2,000-game paired run on one
  tune build (no build offset between the arms), adopted at ≥ +5 Elo and
  rejected at ≤ −5 only when the 95% interval also excludes 0 (2,000
  games read about ±8, so a bare ±5 crossing is noise about one time in
  four; maintainer decision 2026-11-01), and left at default otherwise.
  It is never an SPSA coordinate.
- **Canaries are anchored to the reference.** A tactical canary must be
  solved at the depth classical Stockfish solves it, not at whatever depth
  the current build manages. A changed canary is recorded with its cause and
  never re-blessed.
- **Implementer and reviewer are separate roles.** The reviewer's acceptance
  is recorded before diagnostics start.

## The independence boundary

Donors (maintainer decision 2026-09-28; PLAN rule 1 points here):
- **Modern Stockfish**, pinned by B.0 (2026-10-06) at the `sf_19` release tag
  `edb0d9db` (2026-09-05), for search, TT, histories, move ordering, time
  management, threads and the later NNUE runtime. A later revision enters
  only through a new dated pin recorded in the search programme packet. The
  clock has one: master at `84eda064` (2026-12-13; maintainer 2026-12-14).
- **Classical Stockfish** for the evaluation: `9587eeeb`'s classical
  evaluation is the reference of the whole rebuild (maintainer decision
  2026-11-25, PLAN C.3) and the deficit oracle (`oracle/hybrid`).
  `sf_16`'s was C.0's family donor; the two play level (BAS-O09), and
  its added terms are candidates for later reads.
- **Triumviratus** (maintainer decision 2026-11-03), for mechanisms only:
  measured priors on its Stockfish-19-shaped search, board and
  infrastructure, time management, NNUE architecture and training, and its
  own measurement failures. Read at its pinned commits (`main` at `0c18907`,
  the networks at `5f3dc60`), in the local copies
  `docs/reference/README.md` describes, never the live
  repository; a later finding enters only through a new pinned commit.
  `analysis/triumviratus_review_2026-11-03.md` maps every finding to its
  leaf. Its verdicts are priors, like Rarog's: one machine, self-play,
  often early-stopped SPRTs, a search tuned around a network.

Idea sources, not donors (maintainer decision 2026-12-16):
Weiss, Lynx, Clockwork and Sirius, the hand-crafted engines of Rarog's
field survey, at the commits `analysis/hce_survey_placement_2026-12-16.md`
names. Ideas only from all four: no code, formula, table or constant.
Clockwork is AGPL-3.0 and Sirius has no licence; Weiss's GPL-3.0 and
Lynx's MIT would permit more, and Basilisk's own values keep them at ideas
too. Their Elo figures are priors.

Rarog and Manta are worked examples of the same method; Reckless is Rarog's
donor. None of them donates to Basilisk, and their verdicts are priors, never
acceptance. Rarog is read only at its two pinned commits, `015bccae` and the
last import, `dcf15c51`, never at its live head; `docs/reference/README.md`
says where they are and how to resolve a reference. No later Rarog finding
enters (maintainer decision 2026-10-06), and Rarog's files are not copied
here (maintainer decision 2026-11-25). No Basilisk leaf may depend on the live
Rarog repository.

- **May cross:** architecture, mechanisms, population choices, contracts,
  failure modes and constants. A constant is a seed on the donor's scale: it
  is converted through the measured scale ratio, fitted locally and gated
  (PLAN rule 2).
- **Written by us:** code in Basilisk's own structure. Line-for-line
  transcription only where an algorithm has one natural form, or a different
  form provably loses throughput. Stockfish and Basilisk are both GPL-3, so
  the licence permits more than this boundary does. The boundary is about
  understanding, not law.
- **How:** read the donor, close the file, then design from Basilisk's own
  code and its measured evidence. If a change cannot be justified without
  pointing at the donor, it is not understood well enough to ship.
- `README.md`'s acknowledgements name what crossed, by category (B.11.3,
  2026-11-18), and each release's check keeps them true.
  What crossed unchanged into 1.13.0:
  - the time manager's formula, from Stockfish's master at `84eda064`, and those of
    its constants that D.1 did not fit;
  - three small search tables:
    - the LMR history divisors;
    - the history-consistency multipliers;
    - the piece values inside the histories;
  - the search constants that kept their Stockfish seed: those B.6.7's and
    C.8.6's fits left out or rounded back to it;
  - several of classical Stockfish's endgame scaling rules, and its formulas
    for mating a lone king;
  - of the classical evaluation, 102 of 1,450 weights, 38 of them in entries
    no position reaches, and the fixed numbers C.6 did not tune
    (`tools/diag/rb_structure_constants.tsv`);
  - the order in which the moves are generated.
  - Three small routines with one natural form also stay close to
    Stockfish's code: the Windows large-page set-up, the cuckoo table and
    the compile date.

  Everything else from the donors is mechanism and structure in Basilisk's
  own code. PeSTO's piece-square tables, in every release up to 1.11.0, are
  gone. The scan records are `analysis/b113_originality_2026-11-18.md`,
  `analysis/c1012_originality_2026-12-13.md` and
  `analysis/e3_originality_2026-12-22.md`.
  Rarog, the oracle and Triumviratus need no disclosure: Rarog is the
  maintainer's own engine, the oracle never ships, and Triumviratus gave
  mechanisms and lessons only.
- Do not merge the `oracle/hybrid` package into Basilisk or read the oracle as
  permission for an unmeasured rewrite.
- Similarity is never a reason to accept anything, and a counter that diverges
  from the oracle is a question, not a defect. Games decide.
- Deciding that a donor mechanism does not apply here is a first-class result;
  record it with its reason.

## Adjudication

Every instrument plays games out, and none has an option to do otherwise.
Adjudication destroys endgames before they are reached
and is an evaluator-dependent confounder across engines: it moved one
cross-engine estimate by 74 Elo (BAS-X10). Syzygy truth may label training positions (C.2.4);
it never adjudicates a strength game. Use fixed movetime or nodes only for
deterministic diagnostics.

## Harness

**Colosseum CLI is the one harness** for gates, fixed matches, tunes, null
pairs, gauntlets, speed reads and datagen, and there is no backup runner: a run
that it cannot play waits for it. It is pinned by revision and SHA-256, one build a
platform, in `tools/colosseum/colosseum.pin.json` (`colosseum-cli` 0.7.0 since
2026-12-22); a different binary is refused, not substituted. Colosseum is
qualified in its own repository, and Basilisk repeats none of that qualification.
A new version owes its two digests, the tools' tests and their dry runs.

**The tools that drive it are the same files in Basilisk and Rarog** (maintainer,
2026-12-22): one approach, and no custom script or calculation that the runner
can replace. They are Python, for Windows and Linux.

| Tool | Does |
|---|---|
| `colosseum.py` | `sprt`, `match`, `calibrate` (the null pair), `gauntlet`, `spsa` |
| `nps.py`, `nps_pool.py` | speed reads and the pools they read (*Build, bench and NPS*) |
| `datagen.py` | a corpus's self-play |
| `spsa_read.py`, `spsa_surface.py`, `spsa_theta_audit.py` | a tune's verdict, its tune file, the constants its analysis owes a line |
| `harness.py`, `setup_tools.py` | what they share; staging the runner and the book |
| `diag/code_compare.py` | whether two builds run the same instructions |

What differs is in `tools/project.json`: names, directories, the build command, the
position sets. A change to a shared file is agreed with the other project and made in
both; no engine is named in one, and a diff of the two checkouts shows a drift.

**What the wrapper does.** Before a game it refuses a busy host, a runner that is not
the pinned one, a build whose sidecar does not match its bytes, was made from
uncommitted changes, is of a kind the mode does not play or benches another
fingerprint than the registered one, arms built differently, an option the engine does
not have, and a resolved run that differs from the one asked for in any condition. It
writes a manifest beside the run: every input with its hash, then the runner's report.
`--dry-run` does all of that and plays nothing. The same command resumes an
interrupted run at its recorded seed.

**Faults** (maintainer, 2026-12-22). An engine of ours voids a run by any fault but a
loss on time, and by losses on time in more than 0.5% of its games; `--max-time-loss-percent
0` is the form of a clock experiment. A foreign engine's faults are its own up to 1%
of its games. A fault of the runner voids the run. The runner's report is trusted:
no run is recounted. In a tune any fault stops at its checkpoint, below.

What the runner's figures mean across versions:
- **Book move counters reach the engines.** An EPD opening's halfmove clock
  and move number are sent instead of `0 1`, so on the UHO book an engine
  sees move 3 to 9. Basilisk's clock reads the game ply from the move number,
  so a clock or spending figure read on 0.5.0's games is not comparable with
  one read on 0.6.0's; a gate between two arms on one runner stays fair. A
  0.5.0 directory from an EPD book does not resume on 0.6.0.
- **The PGN** writes the standard `TimeControl` tag (`3+0.03`, `40/10+0.1`,
  `0.1/move`, `-`; `WhiteTimeControl` and `BlackTimeControl` when the sides
  differ) and each move's clock after it, `c=`, which the readers take in
  place of a clock rebuilt from the rounded `t=`.
- **Each run reads its game CPUs** for three seconds before its first game,
  and records every 500 ms how much of each slot's CPU time went to work
  outside the run (per game `outside_share_max`; per slot mean, 95th
  percentile and highest). The figures decide nothing; the wrapper's idle
  refusal is its own, and it reads the host with the runner's `host-load`.
- **An SPSA tune overlaps its iterations** by default, which keeps its slots
  full: overlap 1 at fifteen slots and thirty games, about 1.25 times the
  games an hour. Iteration k's arms stand on the centres after k − 1
  updates. `--overlap` registers another, and the manifest records it.
- **`results.txt`** beside a run holds its results per engine: games by colour,
  terminations, faults, search, and since 0.7.0 each side's speed and depth over the
  run and over each fifth of it, with their ratio. `colosseum-cli stats <run>` gives
  the same for a kept run, an older version's included.

A tune requires zero engine, time and infrastructure faults, read at every checkpoint: a fault
lets the run reach its checkpoint, reads FAULT there and stops with no theta
(the runner itself ends a run sooner past its own cap: more faults than the
larger of 3 and 0.5% of the games played).
The faults are then analysed with the maintainer, who may accept the recorded
counts with their reason (`tools/spsa_read.py <dir> --accept-faults "<reason>"`);
the tune's command then reads that checkpoint again for its real verdict and
resumes or stops by it, and a fault beyond the accepted counts stops it again
(maintainer, 2026-11-12). A tune is one run (PLAN rule 7c): `colosseum.py spsa`
plays it to its registered ceiling a checkpoint at a time, reads each checkpoint with
`spsa_read.py`, and resumes or stops; a file named `STOP` in the run directory stops it
at the next checkpoint, and `--pause-at <checkpoint>` holds a live tune there for the
maintainer (the same command without it continues; with a `STOP` file it stops
there with that checkpoint's centres). Its surface is
`tools/spsa_configs/config_<name>.json`, written by `tools/generate_spsa_surface.py`;
the tune file is made from it for each run and kept beside the run. A registration may
state another shape than rule 7c's with `--other-shape`, and the manifest records it.

A registered experiment names its runner and never changes it mid-way.

Shared conditions: `3+0.03`, Hash 64, one thread, the UHO book in random order
and paired, no adjudication, a 20 ms time margin, and automatic placement on
one shared physical core per non-ponder game with headroom. A registered
multi-thread run gives a game as many cores as the larger side has threads;
because pondering is off, both arms share the slot's core set. **A multi-thread run is
sibling-free**: since 0.6.0 an automatic slot for a multi-thread engine holds
one logical CPU of each of its physical cores and no SMT sibling, and
`colosseum.py` refuses a resolved plan that does not say so
(`siblings: one-logical-cpu-per-core`) or keeps no core of headroom. A slot with both siblings let Windows 11 pack a
four-thread engine onto two or three cores' siblings, where a thread keeps
about 0.63 of its work for any engine, so Rarog read its four threads at 2.65
times one thread in such a slot and 4.03 sibling-free, and a thread-scaling
deficit that was the placement (Rarog RAR-P54, RAR-M82, 2026-11-03). Every
multi-thread read before this rule, BAS-M11's unpinned 4T pool included,
carries that confound. `--tc 40/10+0.1` plays a cyclic control, and `--ponder` a
ponder-on match, each engine on its own cores; it is the ponder protocol's gate, void
on a single `bestmove` that our engine sends before `ponderhit` or `stop`, and its
report says how soon each `ponderhit` came. A
self-relative scaling read plays one engine against itself with `--threads-b`
or with `--tc-b` time odds, and the ratio of the sides' speeds by fifths in its results
is the leg's validity check: an engine packed on siblings reads about 2.6 at four
threads. Depth is read without mate scores, whose moves stop at unrelated depths.
Windows CPU 0 is never a timed game core; on hybrid
CPUs only the highest efficiency class is eligible. The Ryzen
9 5950X production host therefore runs fifteen concurrent Colosseum games, one
per physical core 1–15, with CPU 0's core free. A tune runs the registered
fifteen slots × thirty games per iteration there; a different host may reduce
concurrency only for an explicitly labelled instrument smoke, never for a
registered tune. Datagen alone runs unpinned and oversubscribed
(`--placement off`): its games are node-limited, so placement cannot change a
move. **Never run two pinned harnesses at once, from Basilisk and Rarog
together included.**

**Null pair.** A null pair is owed only after a new host or a change of its scheduler
or CPU topology, and the maintainer is asked first. A new version of the runner owes
none. It is the same executable on both arms, judged on the full 95% nElo interval
inside ±5, never on LLR.

Foreign opponents with a move-overhead option play their smallest safe value,
10 ms. A default set for long controls costs tens of Elo at `3+0.03`:
Stockfish 11's `Move Overhead` of 30 removed 23% of its opening horizon in
Rarog's pool. Ratings measured before and after this rule are not comparable.
B.11.5's HCE frontier field set it on every engine that has one (BAS-M18).

`colosseum.py sprt --bracket` is `default` `[0,3]`, `removal` `[-5,0]`, `notworse`
`[-10,0]`, `repair` `[-5,5]` or `wide` `[0,10]`, at α = β = 0.05. `match` is a
measurement that decides nothing. `--option-a` and `--option-b` test a
UCI option on one binary without a rebuild.

## Build, bench and NPS

- Presets: `release`, `universal` and `debug`; Clang and GCC (MSVC was
  dropped after BAS-P22 read it 14% behind Clang). `release` probes this CPU
  and builds its tier with the release's fixed flags, the universal binary's
  rule; `-DNATIVE=ON` builds with `-march=native` instead (1.0% slower on the
  5950X, BAS-P22, all of it the znver3 tuning model, BAS-P26). `-DUSE_PEXT`, `-DUSE_AVX2` or `-DUSE_SSE41_POPCNT` with
  `-DPORTABLE_BUILD=ON` names a tier and skips the probe, as `build_test.py`,
  CI and the universal build do. `cmake --build --preset release` builds
  the PGO binary (the `pgo` target, which trains on the bench suite);
  `--target all` builds the engine without PGO and the tests, the
  development loop; `--target nopgo` the engine alone. Every build is copied
  to `build/dist` as `basilisk-<version>-<os>-<x64|arm64>[-<tier>][-<kind>]`
  (`cmake/dist-copy.cmake`): the version the engine reports, the tier on an
  x64 single-tier build, and `-nopgo`, `-debug`, `-tune` and the like for
  anything but a PGO release build. The x86-64 release asset is the
  universal binary (`cmake --build --preset universal --target universal`:
  four tiers' PGO builds, functions aligned to 64 bytes, behind a baseline
  dispatcher;
  `docs/release_tiers.md`). Every measurement stays on the single-tier pext
  build, which is its pext tier less the alignment (BAS-P21 read the two
  level); `build_test.py --universal` stages the universal binary and its
  tier builds when a read needs them, and `--gcc` builds any of its builds
  with GCC. `TUNE=ON` exposes diagnostics and search constants as UCI
  options; `DIAGNOSTIC=ON` exposes diagnostics without tunable constants;
  the two flavors are mutually exclusive. `TEXEL=ON` builds the Texel target
  and is never measured for strength.
- **Build names.** A release reports `Basilisk X.Y.Z`. A development build
  reports `Basilisk dev-<commit date>-<8 hash characters>`, with `-m` when
  its tree differed from the commit, from a header regenerated at every
  build. A byte-identity comparison builds both sides with the same
  `-DBASILISK_DEV_ID=<date>-<hash>`, since the name is part of `.rdata`.
- **The Windows compiler's LLVM major is pinned** in
  `.github/windows-clang-version`.
  - Every Windows cell of the release workflow refreshes MSYS2, prints its
    clang and `llvm-profdata` versions, and fails on another major. Shipped assets
    therefore come from the compiler measurements use.
  - `build_test.py` warns when this machine's clang is on another major.
  - Patch releases (MSYS2 ships several a month) pass.
  - A new major fails the release workflow until the pin moves. Moving it is a commit that
    follows the compiler rule under *Speed reads* below.
  - Linux and macOS use the newest GitHub images (`ubuntu-26.04`,
    `macos-26`) with their own compiler: Clang 22 and AppleClang. Labels
    are pinned and move when GitHub ships a newer image.
  - Release assets do not depend on the build image. The Linux binary is
    linked statically (no glibc or libstdc++ floor; as fast as the dynamic
    one or faster, +5% in a WSL read) and the macOS one targets macOS 13.3,
    arm64 only: every Apple silicon Mac runs it, and libc++'s `std::format`
    needs it. The release workflow checks both on the built asset; the ISA
    check exempts the static C runtime's own archives, whose CPU-specific
    variants run only where the CPU has them.
  - Linux releases still build on `ubuntu-24.04` with Ubuntu's `clang-19`:
    the static binary carries the C++ library, and `ubuntu-26.04`'s
    `libstdc++.a` holds AVX2 code outside any runtime dispatch, which the
    portable ISA check rejects. 24.04's is built for the baseline CPU.
  - **The Linux ARM64 binary is built on Alpine,** whose C library is musl, so that
    Android runs it (BAS-P74). Android ends an app's process at a system call outside its
    list, and glibc makes three (`set_robust_list`, `rseq`, and `clone3` up to Android 14).
    - The container's image is pinned in `.github/release-cells.json`. Alpine 3.21 is
      the release whose own compiler is Clang 19, the Linux x64 build's major. It is past
      its support and its packages no longer change. The image moves when that major does.
    - `STATIC_RUNTIME=ON` with a musl compiler links a static position-independent
      program, the only kind Android's loader accepts.
    - The release workflow traces the asset's system calls and fails on one that is not on
      its list. A new call is looked up in bionic's `SECCOMP_*.TXT` and `SYSCALLS.TXT`
      first.
    - The Linux x64 binary stays on glibc: Rarog lost 1.9% of its speed there on musl
      (RAR-P84), and Android on x64 is rare.
    - To build it by hand on ARM64 Linux, run the workflow's commands in that container;
      on another processor the PGO training would need an emulator.
- CTest runs two kinds of test, both on the `check` preset: optimised, with the
  assertions and the standard library's bounds checks on and no link-time
  optimisation. `ctest --preset check` is the correctness suite, about ten
  seconds. `ctest --preset strength` holds the WAC solved count and the endgame
  conversion floors, for every qualification. Every section prints its time.
- What CI asks is written at the head of `.github/workflows/ci.yml`: the tests
  on three systems, the sanitizers, the other builds, and the documents and
  tools. The release workflow builds, checks and benches the shipped binaries
  of all platforms on the same pull request, so CI benches nothing. Both run
  only the jobs that read a changed file (`.github/what-changed.sh`). The files
  are listed in `.github/reads`, and a job checks out only its own lists: a new
  file that a build, test or check reads is added there, or the job fails.
- `bench 13` is the fingerprint: 40 positions, single-threaded, identical on
  every platform. `bench 13 1 N` is for multi-thread speed only.
- `python tools/build_test.py <suffix>` builds a release-equivalent PEXT+PGO engine
  into `tools/test_engines/`; `--kind` is `release`, `tune`, `diag` or `profile`. Use
  `--arm <BOOL_OPTION>=ON|OFF` for a cluster umbrella; both PGO phases receive it
  and the sidecar records it apart from the kind. It starts from a fresh cache,
  forces portable tier codegen, checks the bench and the kind's UCI options, and
  writes `<engine>.json`, the sidecar every measuring tool reads: source revision and
  tree, binary hash, compiler, tier, kind, arm and fingerprint.
- **Speed reads** are the runner's `nps`, by `tools/nps.py`, with one method and one
  rule for Basilisk and Rarog (maintainer, 2026-12-22). `bench` is the fingerprint
  and times nothing. The deciding read until then timed `bench 13`: its results are
  comparable only with each other.
  - **Pools.** An arm is a pool of four final-PGO builds of one clean revision, by
    `tools/nps_pool.py`; another revision is built in a temporary worktree. Our four
    builds are usually one program in four files that differ in the linker's stamps
    (`images` in `pool.json`). A file still keeps a small speed of its own, and one is
    now and then far slower, which a single file would hide. Such a read's interval
    holds that placement and noise, not differences in code.
  - **The ordinary read** decides every speed change: `nps.py read`. One engine
    searches at a time, each position in a fresh process, 200 positions from play
    (`tools/nps_positions_v1.jsonl`) at 186,000 nodes, Hash 64.
    - *Gain:* two cycles accept at +0.9% or more and are NO_CHANGE at +0.1% or less;
      in between `nps.py extend` makes them six, which accept at +0.5% or more with
      the lower bound above 0.
    - *No regression* (`--no-regression`): two cycles pass at −0.1% or above and fail
      at −0.9% or below; six fail at −0.5% or below with the upper bound under 0.
  - **The interval** is Welch's 95% on the builds' medians.
  - **A read that disagrees with itself is not judged** (REPEAT). At two cycles an
    arm's cycles agree within 1%. At six, a cycle more than 1% off its arm's median is
    disturbed; an arm absorbs two, and three repeat the read. A build whose median is
    more than 1% off its arm's builds voids the read: it is repeated once, into
    another directory with `--repeat-of`. The same build slow again is rebuilt;
    another slow build, or a second void read, goes to the maintainer. The host's load
    explains a disturbance and is no verdict.
  - **A memory item** (a prefetch, an entry's size, a probe saved) may add
    `nps.py loaded`: fourteen engines at once, half from each arm, on the timed-game
    cohort (`tools/game_cohort_v1.epd`), each timed by its CPU time, six cycles. The
    item is kept when the ordinary read accepts it, or when both hold: the loaded read
    is +1.0% or more with its lower bound above 0, and the ordinary read shows no
    resolved loss (above −0.5%, its upper bound at 0 or above). BAS-P73 held this read
    against the one it replaces.
  - **Leave the PC alone.** Work on an engine's sibling CPU slows it without taking
    its CPU time, and Windows starts its idle maintenance after about four minutes
    (BAS-P73).
  - **Other engines on one workload** are `colosseum-cli nps A --against B` on the
    same positions. It decides nothing: nodes are not the same work in two engines.
  - **A compiler update.** No compiler step, not even a patch release, falls between
    the arms of a measurement, except in a read that compares compilers. At a feature
    release of the compiler (a new LLVM major) compare the instructions of a build from
    each (`tools/diag/code_compare.py`). Where they differ, the ordinary
    no-regression speed read is made and recorded. A patch release needs neither.
- **Profiling:** `tools/profile.ps1` samples a `build_test.py --kind
  profile` engine, which is a release build plus line tables with inline records
  and byte-identical code. It needs no administrator rights.
  - **Cohorts.** `bench 13`, or a frozen EPD file searched to `-Nodes`.
  - **Sampling.** About once a millisecond, every thread that ran for at
    least half as long as the busiest one is suspended and its instruction
    pointer read.
  - **Attribution.** `tools/diag/profile_regions.py` charges each sample to
    the source file of its innermost engine frame, through
    llvm-symbolizer's inline chains. The region map is
    `tools/diag/profile_regions.json`, and its test fails on any unmapped
    file in `src/`.
  - **Refusals.** The profile is refused when under 30% of samples carry an
    inline chain, when under 90% resolve to an engine file, or when an
    engine file is unmapped. `profile.ps1` refuses a stale, dirty or
    non-Profile binary.
  - **Never charge by function.** On the head's bench, charging each
    sample to the function that contains it moved about half of board
    work, and all of attacks and TT, into search (A.9.5).
- **Converting NPS to Elo:** about 2 Elo per 1% NPS at `3+0.03` (BAS-P01).
  - Rarog measured it holding to +22%: RAR-S98 read +18.4% NPS as +35.5 ±
    9.0, and RAR-S99 read +22.47% as +42.3 ± 9.5. That is about 145 Elo per
    doubling, where the textbook rule gives 60.
  - Use it as the prior for this engine class at `3+0.03`. Other controls
    are not covered, and every conversion says which rule it used.
- **Converting nodes to depth:** a node-count change is converted to plies
  (divide by log EBF) before it is called expensive. +19% bench nodes was
  0.165 ply, and strength-neutral.

## Fixed-budget search probes

Run WAC from an interactive engine process; do not pipe a trailing `quit`
behind the search command, because engines consume it while searching and
abort the measurement. The canonical search-programme screens are:

```text
wac nodes 100000
wac nodes 400000
wac depthpv 10
```

Each command uses one thread, clears TT and histories before every position,
and prints one `wac record` per position. Node records distinguish the last
completed iteration's `nodes` from total `search_nodes`; only the former is a
completed-depth measure. `depthpv` also prints one `wac pv` row per completed
iteration and records the first correct depth and the depth from which the
answer remains stable. Zero means the condition was never met. Solved counts
and PV stability are diagnostic layers, never strength acceptance.

For the search-oracle comparison, use the same node and hash budget on both
arms and preserve the JSON output:

```powershell
python tools/diag/run_suite.py `
  --engine <basilisk.exe> --oracle <oracle.exe> `
  --nodes 300000 --hash 64 --out tools/results/<run>/fixed-budget.json
```

`run_suite.py` starts a fresh process per position, rejects unknown options,
and records each arm's last completed depth, nodes and best move. Aspiration
bound lines are not completed iterations. Best-move agreement excludes rows
where either arm returns `0000`; the comparable count is always reported with
the agreement count. Keep the per-position rows: aggregates cannot reveal a
single position dominating or a terminal/non-comparable record.

The reference-anchored branching profile uses one fresh process per arm and
depth over depths 4–14, with every position separated by `ucinewgame` and
readiness. Hash 64 and Threads 1 are global fixed inputs and cannot be
overridden per arm:

```powershell
python tools/diag/branching.py `
  --engine <basilisk.exe> --label basilisk `
  --reference "oracle=<oracle.exe>|Use Basilisk HCE=true" `
  --reference "stockfish=<stockfish.exe>" `
  --min-depth 4 --max-depth 14 --hash 64 `
  --out tools/results/<run>/branching.json
```

The report retains cumulative nodes, consecutive-depth and iteration growth,
every position's depth sequence, the aggregate endpoint factor and the median,
minimum and maximum per-position endpoint factors. Comparisons use only the
common set of positions that completed every requested depth on every arm;
terminal or early-mate exclusions and their missing arm/depths remain in the
report. Read the per-position median beside the aggregate, and compare both
the shallow node ratio and growth: a small branching factor can coexist with
an already oversized shallow tree.

## Matched ablation (deficit decomposition)

One shared bit mask on Basilisk and on the oracle build, so the same number
ablates the same mechanism on each side (A.5.4 fixes the order), compiled
away in a shipped build.

Basilisk's search mask, the old Ablate flavour, was removed when the search
froze at B.11.1's close (2026-11-18); the oracle keeps its mask. A new
search decomposition rebuilds Basilisk's side from `4d2742f`
(`analysis/b82_switch_inventory_2026-11-14.md` §7.5). The evaluation-family
mask, `EvalAblationMask`, left on 2026-12-13, when the evaluation was frozen
(C.10.4). A new evaluation decomposition rebuilds both sides from `0108b1b`:
the `ABLATION` option, `ablation_liveness.py` and
`tools/oracle/oracle-eval-ablate.patch`.

1. The harness refuses an option an engine does not expose. A run that sets a
   missing option plays the whole match at the default and measures nothing.
2. Prove every bit live before trusting any number from it: nodes to a fixed
   depth must move for each bit. A guard that reads ×1.00 is dead.
3. Prefer matched cross-engine runs to self-play deltas: Basilisk against the
   oracle at the same mask, reading G(0) − G(mask) as the Elo that mechanism
   explains.
4. Keep the ablated arm inside roughly 20–80% score; outside it the Elo curve
   saturates and small score differences read as large Elo.
5. About 2,000 games is enough for these 40–250 Elo effects; mechanisms under
   about 10 Elo are not measurable this way at `3+0.03`.
6. Net out NPS before comparing engines; it cancels in G(0) − G(mask) but not
   in any absolute statement.

An evaluation mask by family follows the same rules (C.2.9): one bit
switches the same family off in Basilisk's evaluation and in the oracle's
own, and E(0) − E(mask) is the Elo of the evaluation deficit that family
explains.

## Texel procedure

The operation, its resources, contracts, traps and numbers are in
[`tools/texel/HANDBOOK.md`](../tools/texel/HANDBOOK.md). A fit runs through
`tools/texel/fit.py`. The policy:

1. The labels are game results, exactly `0`, `0.5`, `1` from White's side, of
   games that ended by the rules. The row contract checks it mechanically; a
   filename or a prose summary is not proof.
2. Train, validation and test are split by the start's hash, and the test
   split is claimed once, after model selection.
3. Every evaluation coordinate is classed free, fixed or excluded, with its
   reason, in the surface manifest, which sums exactly to the registry. The
   free surface has full rank under its anchors on the corpus fitted.
4. The fit models the played score: the tuner's model must reproduce the
   engine on every row (`--verify`), and its played hash must equal a release
   build's served hash.
5. K is fitted once on validation and frozen. Each stage starts from the last
   one's complete vector (`--init`); nothing is baked between stages. The whole
   final vector is baked, never one block of it.
6. A stage stopped by its schedule, not by convergence, is not a fit: the
   tuner exits 3 and nothing is baked.
7. Fit loss is a screen and a falsifier, never acceptance. Bake the fit into
   clean PGO and gate it.
8. Keep search parameters fixed during an evaluation fit; re-measure their
   populations at C.8 rather than co-tuning.

## SPSA go/no-go procedure

SPSA is owed where a cluster's registration names its live coordinates (PLAN
B.2.3, B.6, C.7, C.8, F.6). An undirected broad tune is forbidden, and
evaluation and search coordinates never share a run.

1. Name the strength-bearing mechanism and show local evidence that its
   consumers are misfit. Estimate the plausible Elo and cancel if it is inside
   the gate's dead zone.
2. Gate categorical switches separately and freeze the winner in both arms;
   never pin a binary knob as an SPSA constant.
3. Run the curvature sweep (PLAN rule 8); flat or monotone on every registered
   coordinate skips the tune.
4. Select continuous coordinates from activation and interaction evidence,
   never from a historical coordinate count. Generate the surface from the
   X-macro table in `src/search_params.h` so defaults and ranges cannot drift.
5. Register the tune as one run (PLAN rule 7c): the surface, fixed values,
   binary hash and fingerprint, slots, the ceiling in games, the
   perturbation, the gain (`r_end` 0.00155), the checkpoints and the
   estimator, before launch. The test, the checkpoints and the ceiling never
   change after the first game.
6. Theta is the rounded centres at the checkpoint where the tune stopped,
   without selection among checkpoints. The fit is gated once, theta against
   the seeds on the tune binary. Where the tune's own read of its gain is
   +10 Elo or more, the gate is a fixed 6,000 games and passes when its 95%
   interval excludes 0 (BAS-S56's rule); otherwise it is the `[0,3]` SPRT.
   The read chooses the instrument before any gate game. Bake theta into a
   fresh clean PGO binary whose `bench 13` reproduces the tune binary's
   count with theta set.
7. Verify at bake time that every correctness floor still passes under
   generous limits, not only the fixed-depth test: a tuned optimum once broke
   the KBNK conversion core that the fast-TC games never reached, and was
   excluded on that evidence.

## Opening books

SPRT and SPSA both use `tools/books/UHO_Lichess_4852_v1.epd`, paired and
reversed, at `3+0.03`, so the optimizer and the gate see the same openings and
clock. Datagen uses a diverse start set (`tools/texel/data/beast_seed.epd`,
`-BookFormat epd`): identical engines at fixed nodes are deterministic, and a
small book collapsed 200,000 games into 31,880 unique positions.

## Decision rules

- One item open at a time; each candidate gates against the current accepted
  head, never against a stale baseline or another unresolved candidate.
- Categorical architecture is gated before its constants are fitted.
- A touched dormant switch is removed, kept inert with a named owner, or
  separately gated; it is never activated opportunistically.
- Borderline results are not accumulated as hidden debt. Accept or revert.
- One gate, one read. Only when an SPRT stops under 2,000 games may a longer
  match be discussed, and it is registered then, not in advance.
- **The sides' speed is checked before a close result is trusted** (maintainer,
  2026-12-22; the same rule in Rarog): one that a few Elo would turn, whichever side it
  favours. The report's ratio of the two speeds is held against the one expected: that
  of the arms' speed read, or 1 for a change that should cost no time. More than 1%
  apart without a reason goes to the maintainer with the result, before it is recorded
  as accepted or rejected. A match plays one file a side, and files with the same bytes
  can differ in speed.
- **A repair** is a correction kept because it is correct, unless it costs strength.
  A change that claims strength is not one and takes `[0,3]`.
  1. It cannot change a move in the rated configuration, shown by the same bench and
     a check of what the bench does not reach: no games.
  2. Its measured exposure, the share of recent gate games that reach it, is under
     2%: SPRT `[-5,5]` capped at 1,500 pairs. It rejects a true −10 nElo about half
     the time and a true −20 in 0.93 of cases.
  3. Anything else: SPRT `[-10,0]` capped at 6,000 pairs. It rejects a true −10 nElo
     in 0.84 of cases, but lets a true −5 through two times in three.

  In 2 and 3, H1 and the cap keep the repair and H0 rejects it. The registration
  states the exposure. A long symmetric SPRT rejects a harmless repair one time in
  three, so none is used (simulated by both projects, 2026-12-22).
- Tune and non-PGO results are diagnostics; final-PGO games decide promotion.
- A correctness exception names the invariant, the tests and the incomplete
  strength evidence.

## Delivery

`master` is the trunk; nothing else lives long.

1. **One branch per coherent piece of work.** A feature or experiment, or
   one tooling or documentation change, gets its own short-lived branch from
   `master`. On it, commit in small verified steps: each commit is
   qualified (exact bench, CTest) as it is made. These are working records;
   their subjects may name the plan leaf or phase.
2. **One squash commit per branch.** The branch lands on `master` through a
   pull request the maintainer squash-merges. No merge commits and no rebase
   merges; the repository allows only squash merges. GitHub keeps the
   branch's commits under the PR (`refs/pull/<n>/head`) after the squash, so
   a document may cite them.
3. **The squash message is the PR's title and description**, and it alone
   reaches `master`, so it alone has a fixed shape. The title is
   short and imperative and says what changed ("Rebuild king safety"), with
   no results and no phase, plan or ledger references. The description is a
   few plain lines on what and why, wrapped at 72 columns; then the test
   results, one per line ("STC 3+0.03: +32.7 ± 8.9 Elo (2,450 games)"); then,
   after an empty line, `Bench: <nodes>`, the `bench 13` count `master` will
   have. An empty line also separates the title, the description and the
   results. No AI attribution anywhere: no `Co-Authored-By`, no
   "Generated with" line; `.claude/settings.json` turns Claude Code's off.
4. **Before opening the PR**, merge `master` into the branch if `master`
   moved, so the PR shows only the branch's own change. `master`'s branch
   protection requires two checks, which gather the rest:
   - `CI complete` gathers every CI job;
   - `Verify the complete matrix` gathers every Release build.
   Each always runs, and fails unless every job it gathers succeeded, or was
   skipped because no engine file changed. GitHub reports a skipped job as
   passing, so a required check must never be skipped itself. The protection also requires the
   branch to be up to date with `master`.
5. **After the merge**, delete the branch locally and on `origin`.
6. **Citations.** A document cites only commits that stay reachable: on
   `master`, under a PR, or on a kept tag. A throwaway branch (a test arm) is
   cited by its recipe or patch file, never by its hash. CI's `documents`
   job fails on any cited hash that does not resolve and is not declared in
   `tools/diag/citation_exceptions.tsv`. No preservation tags or kept branches
   without the maintainer's agreement (HISTORY *Preserved commits*).

```bash
git config --add remote.origin.fetch "+refs/pull/*/head:refs/remotes/origin/pr/*"   # once per clone
git fetch origin
git switch -c <branch> origin/master
python tools/diag/check_citations.py
```

## Release

A release is a `vX.Y.Z` tag on `master`, cut only on maintainer instruction
(PLAN §5), through `.github/workflows/release.yml`; nothing else creates
one. There are no permanent release branches.

1. **The release commit, by PR.** On a branch from `master`, both version
   sources read `X.Y.Z`: `project(basilisk VERSION X.Y.Z` in
   `CMakeLists.txt` and `engineVersion` in `src/constants.h`. CHANGELOG's
   `[Unreleased]` becomes `## [X.Y.Z] - YYYY-MM-DD`, with a fresh empty
   `[Unreleased]` above it. The section opens with a short summary and a
   `### Highlights` list of the basics; the release page shows only those
   and links the full section, which keeps every detail. GUIDE's *Released baseline* row names **X.Y.Z**
   and states its `bench 13` count, and the *Bench fingerprint* row holds the
   same count, restated where the roadmap checker requires. The release
   check refuses a release whose two counts differ. `python
   tools/diag/release_check.py check vX.Y.Z --base HEAD` passes.
2. **The rehearsal is that PR.** Its `CI` run and its `Release` candidate
   run must both be green: the candidate builds, benches and fingerprints all
   five assets and every x86 tier, checks the tier selection under SDE, and
   runs the release check for a plain version. The
   maintainer squash-merges it; the squash has the PR head's exact tree, so
   the candidate run stands for it.
3. **The tag.** On the merged `master`, the maintainer tags and pushes. The
   tag run checks again, rebuilds the five assets, asserts one fingerprint
   equal to GUIDE's, and only then publishes, with the CHANGELOG section as
   the notes.
4. **Repair.** A failed tag run publishes nothing. Delete the tag locally and
   on `origin`, fix `master` through a PR, and tag again.
5. **Reopen.** The next PR into `master` bumps both sources to the next
   version, with `engineVersion` carrying `-dev` (CMake takes only the
   numbers). A `-dev` version's PR candidate run skips the release check.
   CHANGELOG's `[Unreleased]` grows as user-facing changes land, so step 1
   only dates it.

```bash
git fetch origin
git tag -a vX.Y.Z -m "Basilisk X.Y.Z" origin/master
git push origin vX.Y.Z
```

**A patch while `master` holds unreleased work.** Land the fix on `master` by
its own PR first. Then branch from the last release tag, cherry-pick the fix
with `-x`, make the release commit of step 1 for `X.Y.Z+1` (version sources,
CHANGELOG, GUIDE), tag it there, push only the tag, and delete the branch:
the tag keeps the commit. The tag run accepts a patch tag whose commit
descends from `vX.Y.0` on `master` (`release_check.py line`). Rehearse it
first by a manual dispatch of `Release` on the branch.

```bash
git switch -c patch-X.Y.Z vX.Y.(Z-1)
git cherry-pick -x <fix-on-master>
git tag -a vX.Y.Z -m "Basilisk X.Y.Z"
git push origin vX.Y.Z
git switch master
git branch -D patch-X.Y.Z
```

A rehearsal without a PR is a manual dispatch of `Release` on any ref; it
builds the bundle as a workflow artifact and creates no tag or release.

## Common commands

The Python tools run from the repository's `.venv` on Python 3.15, with
`pyproject.toml`'s `tools` group, never from the system Python. Activate the
venv in a shell first: the commands below call a bare `python`.

```powershell
py -3.15 -m venv .venv
.venv\Scripts\python.exe -m pip install --group tools
.venv\Scripts\Activate.ps1
```

```powershell
cmake --preset release -DCOMP=clang
cmake --build --preset release --target all
ctest --test-dir build/release --output-on-failure
cmake --build --preset release
python tools/diag/check_roadmap.py
python tools/diag/check_roadmap.py --self-test
```

```powershell
# MAIN PATH — registered [0,3] gate.
python tools/colosseum.py sprt <candidate> <baseline> --max-pairs <registered-cap> `
  --seed <seed> --expect-revision <sha> --bench-a <candidate-bench> --bench-b <baseline-bench> `
  --dir tools/results/<experiment>

# MAIN PATH — one registered SPSA tune (PLAN rule 7c): its surface, then the run,
# read and stopped at its checkpoints; --dry-run first.
python tools/generate_spsa_surface.py --rule7c <surface>
python tools/colosseum.py spsa <tune-build> --surface <surface> --ceiling 6000 `
  --bench-a <bench> --seed <seed> --dir tools/results/<tune>
# A live read between checkpoints decides nothing; it is safe while the tune runs.
python tools/spsa_read.py tools/results/<tune>
# After a FAULT read, once the faults are analysed and the maintainer accepts them;
# then the run command above again.
python tools/spsa_read.py tools/results/<tune> --accept-faults "<reason>"

# A measurement with an interval, which decides nothing
python tools/colosseum.py match <a> <b> --games 2000 --seed <seed> `
  --bench-a <a> --bench-b <b> --dir tools/results/<experiment>

# Non-regression / simplification, [-5,0]
python tools/colosseum.py sprt <candidate> <baseline> --bracket removal --max-pairs <cap> `
  --seed <seed> --bench-a <a> --bench-b <b> --dir tools/results/<experiment>

# Builds: a gate's, a tune's, and a pool for a speed read
python tools/build_test.py <suffix>
python tools/build_test.py <suffix> --kind tune
python tools/nps_pool.py build tools/test_engines/<pool> --bench <bench> --revision <sha>

# A speed read on an idle PC, and its last four cycles when it says EXTEND
python tools/nps.py read --base <pool> --cand <pool> --out tools/results/<read>
python tools/nps.py extend tools/results/<read>
```
