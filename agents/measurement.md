# Measurement, gates and long runs

Scope: Measurement, acceptance, gates and long runs.

Read in full when: Task -- Any `V` leaf. Paths -- `docs/experiments/`,
`docs/EXPERIMENTS.md`, `tools/colosseum/`, `tools/run_*`,
`.github/windows-clang-version`. Actions -- Before building a binary to
measure; before running or reading bench, NPS, `Diag` counters or a profile;
before running, registering or preparing games, an SPRT, SPSA, gauntlet,
datagen or fit; before handing the maintainer a command or launcher; before
any run that loads the machine for minutes; before reading returned artifacts.

Register an
experiment by `agents/research.md`, *Experiment design*, before it runs.

## Measurement

- Colosseum CLI is the one harness for gates, fixed matches, tunes, null
  pairs, gauntlets, speed reads and datagen, driven by `tools/colosseum.py`,
  `tools/nps.py` and `tools/datagen.py` (PROCESS *Harness*). It has no backup
  runner: a run waits for it. A registered experiment names its runner and never
  changes it mid-way.
- **The tools that drive it are the same files in Basilisk and Rarog**
  (maintainer, 2026-12-22). A fault in one is fixed with the other project, not
  here alone, and nothing the runner can report is computed again.
- Never measure strength or NPS on a `TEXEL` or diagnostic build. If a number
  you are not changing changes, check the binary.
- Measure only on an idle host: check CPU use and running engine, harness or
  build processes first, and if the machine is busy stop and ask rather than
  measure. Keep builds and profiling off a match host while it plays.
- Rebuild before measuring, with the exact preset and options. For a
  multi-run study, build once, verify the fingerprint, hash and archive that
  executable, and measure the copy; rebuild only when source, options,
  toolchain or build settings change.
- `bench` and `Diag` counters are per position; sum them with the committed
  tools, never a hand-rolled parser. Before differencing two counters, confirm
  they are in the same unit; a passing invariant does not prove comparability.
  Counter ratios are valid only at sampling stride 1.
- No compiler step, not even a patch release, falls between the arms of a
  measurement, except in a read that compares compilers. At a new LLVM major the
  instructions of a build from each are compared (`tools/diag/code_compare.py`)
  before the Windows pin (`.github/windows-clang-version`) moves; where they
  differ, the ordinary no-regression speed read is made and recorded. A patch
  release needs neither. CI prints it, and every build's sidecar records the
  exact compiler.
- A SQLite database is copied together with its `-wal` file, or read in place
  (RAR-M45).
- A binary entered in a rated pool is a tagged release or carries its bench
  fingerprint or build flag in its version string, and its ledger row names
  the fingerprint. The harness runner is pinned the same way.
- The current fingerprint is declared once, in GUIDE's *Now* table;
  `check_roadmap.py` fails when the restatement in
  `agents/implementation.md` or DESIGN disagrees.

## Acceptance

- A playing change needs deterministic regression evidence, the relevant
  tactical/endgame tests, bench accounting and an appropriately registered
  strength gate. Reasoning, node counts and static fit loss do not prove Elo.
- Build the actual candidate configuration that will be tested. Keep compiler,
  PGO, binary, book, seed, time control, hash, threads, affinity, adjudication
  and data provenance comparable and recorded.
- Score-based game adjudication is off by default. Use it only for an explicitly
  registered compatibility experiment.
- Never accept a candidate that fails a hard correctness, mate, rule-50,
  tablebase or time-forfeit gate even if its strength estimate is positive.
- Prove a guard or harness wire live before trusting a null from it: a known-bad
  input must make it fail, an absurd option value must move the numbers.
  Proving the engine responds is not proving the instrument reports it.

## Gating

- The strength unit is one dependency-complete, locally fitted cluster;
  internal sub-steps get no gates of their own. Register it (an entry file
  and its index line, `docs/EXPERIMENTS.md` §11) before any games, and never
  change bounds, cap, book or adjudication after seeing games. Never shrink a
  registered run after seeing results.
- `[0,3]` nElo is the default bracket; `colosseum.py sprt --bracket` names any
  other. Widen only for a genuinely large
  prior and say why. A removal or simplification uses `[-5,0]`. Size the cap from
  the drift model at the expected value first.
- A null pair is owed only after a new host or a change of its scheduler or CPU
  topology, and the maintainer is asked first. A new version of the runner owes
  none.
- **Fit the gate to the change; never copy the last launcher's method or
  cap.** The registration names the question the games must answer, the
  cheapest method that answers it, and why (BAS-S32, BAS-S33):
  - a strength claim: the SPRT bracket above, its cap from the drift model
    at the expected value;
  - a repair kept unless it harms: PROCESS *Decision rules* gives its gate. Its
    exposure is measured first -- how often the changed condition arises in
    recent gate games -- and under 2% it takes `[-5,5]` capped at 1,500 pairs,
    otherwise `[-10,0]` capped at 6,000;
  - a change that cannot alter a move (output, logging): no games.
- High bounds reject small gains. That is overnight compute: budget the games,
  do not widen the bounds or poll.
- Bench and counter screens choose candidates and never accept strength. Do
  not invent an acceptance rule after seeing a result.
- An unresolved stop is not "probably fine": a high LOS on a point estimate is
  not evidence the mechanism works.
- One gate, one read: an SPRT's verdict and its estimate at the stop are the
  record; no fixed match of the same pair runs beside it.
- Before a result that a few Elo would turn is recorded, compare the sides' speeds
  in the runner's report with the ratio expected; more than 1% apart without a
  reason, it goes to the maintainer first (PROCESS *Decision rules*).
- **First-crossing estimates.** The estimate at a stop was selected at the
  boundary, so it is recorded as a first-crossing estimate, never as the
  effect size.
  - The bias is not one-sided (Rarog PROCESS *Harness*, 2026-10-11).
  - A stopped SPRT is never extended, and never re-scored on a
    counterfactual.
  - A stopped SPRT is the wrong instrument for parity.
- SPSA is conditional: first show activation, interaction and curvature with a
  zero-game sweep; a flat or monotone surface is evidence against the tune. A
  tune is one registered run, read at checkpoints by its gradient test and
  stopped when that reads quiet (PLAN rule 7c), never on a horizon chosen to
  fit the answer.

## Long-running work

- Agents may run short builds, benches, focused tests and targeted diagnostics
  when they are the appropriate verification for the current leaf.
- Do not start long SPRTs, SPSAs, tournaments, large datagen jobs, long fits or
  comparable machine-saturating work unless the maintainer explicitly asks the
  agent to run it.
- For a required long run, prepare and validate the runnable state, commit it
  on the work's branch with a clear Prepare <step> subject, provide exactly
  one copy-pasteable single-line command, and stop. Keep the checklist item
  open.
- After the maintainer returns the artifacts, analyze them, apply the
  pre-registered verdict, finish the checklist/docs, commit with a clear
  Complete <step> subject, report the outcome and next leaf, then stop.
- Respect temporary resource reservations stated in the conversation. Do not
  compete with an active engine job merely because a command is normally short.
- The host is shared with Rarog. Never start a pinned harness while another
  pinned harness runs, from either repository: both compute the same core
  list, and two at once oversubscribe every core and forfeit games.
