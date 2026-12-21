# Tools

One line per tool: what it does, and the procedure, step or ledger entry that
uses it. Run everything from the repository root. The measurement rules are in
`agents/measurement.md` and the procedures in `docs/PROCESS.md`. Raw outputs go
to ignored `tools/results/`, and test binaries to ignored `tools/test_engines/`.
Ledger rows cite tool and fixture names, so these names do not change.

## Games and harness

Colosseum CLI plays every game and every tune; there is no backup runner
(PROCESS *Harness*). fastchess and its wrappers left on 2026-12-16 (PLAN D.0;
HISTORY *Files removed from the tree*).

### Colosseum CLI

| Tool | Purpose | Used by |
|---|---|---|
| `colosseum.ps1` | A gate, fixed match, null pair or gauntlet on the pinned Colosseum CLI, from the committed run files, with a cyclic control (`-MovesPerPeriod`) or pondering (`-Ponder`) when asked. It applies every provenance, policy and idle-host guard, writes a per-run manifest, then runs the post-run fault rule and an independent recount. It resumes a `-Dir` at its recorded seed, and refuses one the runner would not resume | PROCESS *Harness*, *Common commands*; every gate since A.3 |
| `colosseum/` | The run files that hold Basilisk's conditions (shared, the SPRT brackets, fixed match, gauntlet, tune, null), and `colosseum.pin.json`, which pins the runner by revision and SHA-256 | `colosseum.ps1`, `setup_tools.ps1`; `colosseum/README.md` |
| `spsa_colosseum.ps1` | One guarded Colosseum SPSA tune under PLAN rule 7c: run to a registered ceiling a checkpoint at a time, at the runner's default overlap or a registered `-Overlap`, each checkpoint read by `spsa_read.py`, stopped quiet, at the ceiling, on a rail or a fault, or by the maintainer's `STOP` file | PROCESS *Harness*, *SPSA go/no-go* |
| `spsa_read.py` | A tune read by its gradient test, at a checkpoint or live: every figure from the runner's `spsa read --json` (z, the excess, the gain and its null, distances to bounds, theta), and the project's own layer on them: the familywise line, live or quiet with its floor, rails, a frozen forecast scored later, the verdict; theta at a stop; `--accept-faults` records the maintainer's acceptance of a FAULT read's faults | `spsa_colosseum.ps1`; PLAN rule 7c |
| `smt_read.py` | Node rates under 15, 28 and 30 busy logical CPUs: each engine's share of a core and whether a pair keeps its speed ratio on SMT siblings | BAS-S58 |
| `cohort_read.py` | The loaded cohort read: two pools searched at once, fourteen engines, on the timed-game cohort under the gates' load, timed by each engine's process CPU time, decided by `nps_read.py`'s estimate; `--engines 1` reads one engine at a time; `fingerprint` prints the cohort's depth-10 node total and digest; `--cohort shared` takes the 200 positions Rarog and Manta share (`docs/reference/README.md`). Kept until colosseum-cli has a loaded read timed by process CPU time (its plan's step 25) | B.8.9; BAS-P37 |
| `run_c45_node.py` | `rates`: several engines timed one at a time on one cohort, the table cleared before every position; with `--cohort shared`, Basilisk beside Rarog and Manta. Two engines are `colosseum-cli nps`; three wait for its plan's step 24. `build-sf16` and `counts` are C.4.5's Stockfish 16 instruments | C.4.5; BAS-P69 |
| `diag/replay_compare.py` | Two runs of one pair over the same openings compared opening by opening, with nElo and the decision-speed ratio | BAS-S58 |
| `diag/colosseum_recount.py` | A run's paired sample recounted from its PGN | `colosseum.ps1`'s post-run check |
| `host_sampler.ps1` | A passive one-second typeperf sampler beside a multi-thread read: every logical CPU's load, parking and frequency, the engines' threads, and the core topology. Kept until colosseum-cli reports each engine's busy cores (its plan's step 23) | PROCESS *Harness*, multi-thread reads |
| `diag/smp_read.py` | A multi-thread run read: four threads in doublings of time (`scaling`), a reference control (`control`), the main thread's tree (`tree`), the pool's choice (`result`); per arm NPS, non-mate depth and the in-game thread ratio R by fifths (`sides`); per slot, how many physical cores the hot logical CPUs spanned (`placement`, from the sampler) | PROCESS *Harness*; PLAN D.2 |
| `diag/time_to_depth.py` | Time and nodes to a fixed depth, arm against arm, an arm being an engine at a thread count: a process a trial, arms in turn, paired by position, with a null arm | PLAN D.2, BAS-R15 |
| `run_d2_reads.py` | D.2's frozen launcher: the reads without games (`--run zero`) and the scaling legs, control and clock check (`--run games`), each followed by its reader | PLAN D.2, BAS-R15, BAS-M45 |
| `diag/pgn_census.py` | One engine's head-to-head records from PGN headers | `colosseum.ps1`'s gauntlet census; BAS-M08 |
| `diag/export_tournament_pgn.py` | One Colosseum desktop tournament exported to a PGN archive, the database read in place | desktop-app pool reads (BAS-M11) |
| `diag/tb_gate_audit.py` | A tablebase-enabled gate audited from its PGN | BAS-S19 |
| `diag/conversion_audit.py` | Games thrown away after a persistent material advantage | BAS-M08 |
| `ponder_match.py` | The ponder protocol gate: a ponder-on match refereed move by move, counting forfeits, hangs, stalls after `stop`, a bestmove sent while pondering and illegal moves, and how often an instant reply was offered. Kept because colosseum-cli neither faults a bestmove sent while pondering nor counts that exposure; `colosseum.ps1 -Ponder` plays ordinary ponder-on games | BAS-C11, BAS-C15 |

### Frozen launchers

Each runs one registered experiment with its binaries pinned by SHA-256, and is
kept so the run can be reproduced from its ledger entry.

| Launcher | Experiment |
|---|---|
| `run_a72_gauntlet.ps1` | BAS-M10, the 4-thread baseline gauntlet (void) |
| `run_a73_oracle_g0.ps1` | BAS-O05, the oracle deficit meter G(0) |
| `run_a74_nps_baseline.ps1` | BAS-P12, the pooled-PGO NPS baseline of 1.10.1 |
| `run_a820_nps_baseline.ps1` | BAS-P15, the pooled-PGO NPS baseline of A.8's head |
| `run_b02_oracle_g32.ps1` | BAS-S18, the oracle deficit meter G(32) |
| `run_b1_nps_gate.ps1` | BAS-P16, B.1's NPS gate |
| `run_b20_nps_gate.ps1` | BAS-P17, B.2.0's NPS pool |
| `run_b22_games.ps1` | BAS-S21, cluster 1's unfitted paired run |
| `run_b23_block1_match.ps1` | BAS-S24, SPSA block 1's centres against the seeds |
| `run_b23_vs_1102.ps1` | BAS-S25, the block-1 state against 1.10.2 |
| `run_b24_gates.ps1` | BAS-S23, cluster 1's two gates |
| `run_b10_gate.ps1` | BAS-S26, the piece-square orientation repair |
| `run_head_reads.ps1` | BAS-S27, the head against 1.10.2 at `10+0.1`, four threads and with tablebases |
| `run_a94_nps_reads.ps1` | BAS-P18 and BAS-P19, the pooled NPS read's null and the clang 22 to 23 read |
| `run_a15_nps_reads.ps1` | BAS-P20, the universal binary and the tier ladder |
| `run_a156_nps_reads.ps1` | BAS-P21, the universal binary with 64-byte function alignment |
| `run_a158_nps_reads.ps1` | BAS-P22, the native release build and MSVC against the universal binary |
| `run_a159_nps_reads.ps1` | BAS-P24, the universal binary's assembly route for Clang and GCC |
| `run_a16_nps_read.ps1` | BAS-P25, the zero-weight evaluation terms no longer computed |
| `run_a17_nps_reads.ps1` | BAS-P26, compressed PEXT tables and code generation |
| `run_b57_reads.ps1` | BAS-S58, 28 or 30 games on SMT siblings against 15 on 15 cores |
| `run_c9_reads.py` | BAS-M36 to BAS-M39 and BAS-O27, C.9's six game reads of the frozen head |
| `run_d1_form.py` | BAS-S73, D.1's second clock against the head's, one Tune build on both sides |

### Setup

| Tool | Purpose | Used by |
|---|---|---|
| `setup_tools.ps1` | Stage Colosseum CLI (from its pinned release, both digests checked) and the UHO book | a fresh checkout |

## Builds, speed and profiles

| Tool | Purpose | Used by |
|---|---|---|
| `build_test.ps1` | A final-PGO PEXT test binary of one flavor (Release, Tune, Diag, Profile) with its manifest; it warns when the local clang's LLVM major is not the release pin | PROCESS *Build, bench and NPS* |
| `nps_pool.ps1` | A pool of four independent PGO builds of one clean revision, built (another revision from a temporary worktree) or adopted | PROCESS *Build, bench and NPS*; A.9.4 |
| `nps_read.ps1` | The pooled NPS read: two or more pools and named contrasts between them, interleaved cycles of a pinned `bench 13 3`, every run archived, step 1 and `-Extend`. It times the engine's own `bench`, which colosseum-cli cannot run | PROCESS *Build, bench and NPS*; BAS-P18, BAS-P19, BAS-P21 |
| `diag/nps_read.py` | The read's decision from its archive: per-build medians, a Welch t-interval per contrast, the two steps and the disturbance rule | `nps_read.ps1` |
| `profile.ps1` | A user-mode sampling profile of a Profile-flavor engine over `bench 13` or an EPD cohort | PROCESS *Build, bench and NPS*; B.8.5, C.5.3 |
| `diag/profile_regions.py`, `.json` | The profile's samples charged by inline chain to the innermost engine file's region, and refused when that attribution cannot be trusted | `profile.ps1` |
| `diag/verify_isa.py` | Each asset's CPU-tier contract from its disassembly: portable, AVX2, PEXT, and ARM64 with its required `prfm` | CI, Release |
| `diag/release_check.py` | The release checks: version sources, CHANGELOG section, GUIDE's released row and fingerprint, the release line | PROCESS *Release*; `release.yml` |

## Records

| Tool | Purpose | Used by |
|---|---|---|
| `diag/check_roadmap.py` | PLAN's structure, order, register and fingerprint; the ledger's index against its entries, dispositions included; regenerates GUIDE's step list | AGENTS; every PLAN change; CI |
| `diag/plan_leaf.py` | What a session reads in PLAN for one step: the register's note and row, the phase's and parent's lead text, the step itself, each with its line range; the next open leaf by default | AGENTS *Token-efficient execution* |
| `diag/check_rules.py` | What each agent tool loads by itself, and each `agents/` module, against the budget `AGENTS.md` declares; the module index against the modules' headers; `--triggered` lists the modules a branch's changed paths require | AGENTS *Rules by task*, *Changing these rules*; CI |
| `diag/rules_inventory.py` | The 2026-11-25 restructure of the rules lost nothing: every block of the rule files before it, found word for word where its row says | `analysis/agent_rules_2026-11-25.md`; run at the commit that landed it |
| `diag/check_comments.py` | The engine's source names no other engine, and its comments cite no plan step, ledger entry or origin; `--against` finds sentences shared with another project's tree | `agents/implementation.md` *Names and comments*; CI |
| `diag/check_citations.py`, `diag/citation_exceptions.tsv` | Every cited commit stays reachable, or is declared another repository's | `agents/records.md`; PROCESS *Delivery*; CI |

## Search instruments

| Tool | Purpose | Used by |
|---|---|---|
| `diag/pgn_cohort.py`, `diag/game_cohort_v1.epd` | A deterministic EPD cohort from a PGN, one position a game; the timed-game cohort of BAS-S64's games | B.8.5's profile and loaded reads |
| `diag/clock_census.py` | A PGN's moves against Basilisk's own time budget, computed again from the clock: time past the optimum, moves at three times it, the base clock spent by move number; `check` proves the budget against an engine; `--first-form` names an engine up to 1.12.0, which had another clock | BAS-M41; D.1 |
| `diag/clock_replay.py` | What two clocks spend on the same games' moves, from `replay_games.py` rows: by own move number and clock left, with the second clock's factors | PLAN D.1 |
| `diag/score_unit.py` | Scores printed by 1.12.0 and later turned back to internal units by the position's material, so the readers' limits of 300, 800 and 1,500 mean the same in old and new games | `pgn_time_census.py`, `replay_read.py`; D.1 |
| `diag/hot_path_calls.py` | Allocator, copy and lock calls the binary can reach from the per-node search, each with its call path and inline chain; known guarded paths named with their reasons | PLAN *Standing contracts* |
| `diag/run_suite.py`, `diag/suite_v1.epd`, `diag/suite_v2.epd` | The fixed differential suite, run at a fixed depth with per-position counters | PROCESS *Fixed-budget search probes* |
| `diag/build_suite.py` | Builds the versioned differential suite | `diag/suite_v1.epd` |
| `diag/baseline_v1.json` | The counter baseline of `suite_v1` at depth 12 | `run_suite.py` comparisons |
| `diag/fixed_budget_probe.py` | Fixed-budget depth, PV and node probes over an EPD suite | B.0, B.2.3 |
| `diag/branching.py` | A reference-anchored consecutive-depth branching profile | PROCESS *Fixed-budget search probes* |
| `diag/sweep.py` | Engine options swept against the fixed suite, reporting tree shape only | BAS-D10, BAS-D11 |
| `diag/decision_trace.py` | The engine's bounded diagnostic decision trace, captured and validated | B.0, B.2 |
| `diag/canary.py`, `diag/canary_v1.json` | Immutable classical-oracle WAC canaries, built and enforced | B.0 |
| `diag/scale_ratio.py` | The evaluation scale ratios and the search-minus-static residual | B.0; BAS-C14 |
| `diag/winrate_fit.py` | Stockfish's win-rate model fitted to Basilisk's own games | BAS-C14 |
| `wdl_fit.py` | The same model behind the printed score: one engine's moves, a Newton fit for each material count, the calibration in bands of the printed score, intervals over opening pairs, and a check that the engine's source holds the constants | BAS-C16; PLAN C.10.1, E.3, F.6 |
| `diag/source_census.py` | A mechanical census of the engine source for an architecture review | B.2.0 |
| `diag/originality_scan.py` | Shared numeric runs, scaled tables and token runs between the engine's source and a donor's (ported from Rarog) | B.11.3; C.10, E.3, F.9 |
| `diag/uci_probe.py` | Black-box UCI probes for protocol and clock defects | A.8 |
| `oracle/build_oracle.ps1`, `oracle/bridge-board-access.patch` | The classical-Stockfish search oracle rebuilt around a Basilisk revision's evaluation | BAS-O05, BAS-S18 |
| `generate_spsa_surface.py` | The SPSA inputs generated from the search-parameter X-macro, and with `--rule7c` a run's tune file at its ceiling, the perturbation graded by room | BAS-S22; PLAN rule 7c |
| `spsa_configs/` | The generated search surface: its JSON and the Colosseum tune files | `spsa_colosseum.ps1`; `spsa_configs/README.md` |

## Endgames

The endgame instruments and frozen cohorts. Most were built in the retired
endgame phase, which HISTORY's *Number map* continues as C.4; the two label
tools serve C.2's corpus work.

| Tool | Purpose | Used by |
|---|---|---|
| `diag/endgame_truth.py` | The Syzygy-truth endgame corpus and conversion baseline; writes `basilisk-endgame-truth-v2` | C.4; BAS-E47; C.2.7.2 |
| `diag/endgame_contract.py` | The truth report's contract: schema, layers, per-family cohort digests, the post-fix v1 adapter, and `identical` for two runs record by record | C.2.7.2 |
| `diag/test_endgame_contract.py` | Known-bad tests for the contract and its consumers, including a sharded run against a fake engine that keeps state | C.2.7.2 |
| `diag/endgame_cohort.py`, `diag/endgame_cohort_v1.epd`, `.manifest.json` | The frozen Syzygy endgame cohort, generated and verified | C.4; A.8.13 |
| `diag/endgame_compare.py` | Position-paired confidence analysis of two truth reports: McNemar for conversion, INDETERMINATE under 6 discordant positions, a subset of families comparable by digest | C.4; C.2.7.2 |
| `diag/endgame_ceilings.py`, `diag/endgame_ceilings_v1.json`, `_v2.json` | Finite-node family ceilings derived from paired truth reports | C.4; BAS-E08, BAS-E50 |
| `diag/family_screen.py` | The evaluation family screen both ways: each donor family (`sf9587`, `sf16` classical) added to Basilisk's served score, and each Basilisk family (traced tuner terms by slot group) added to the donor's, by phase band, with game-bootstrap intervals; override and specialised rows apart. Refuses a misaligned join or a donor table that does not sum | C.2.9 |
| `diag/form_screen.py` | The own-forms screen's measure: two fitted arms' per-row squared error at one frozen K(phase), paired, with a bootstrap over games; refuses arms that use different rows or a loss that differs from the tuner's; `selftest` | C.3.6 |
| `diag/test_family_screen.py` | Known-bad tests for the screen's joins and parse, a planted family found both ways, and with `BASILISK_TEXEL` the tuner's `--dump-row-lines` against `--dump-coeffs` | C.2.9 |
| `diag/endgame_vetoes.py` | Absolute theory and engine-anomaly vetoes for truth candidates; the baseline is always named | C.4; C.2.7.2 |
| `diag/endgame_bracket_read.py` | Two arms' brackets read position by position before a gate: an exact sign test on the positions one arm alone fails, wins that run out of moves, and broken records; `same` shows whether an old run may be reused | C.7.6 |
| `diag/nodes_per_move.py` | Nodes per search under the gate's clock, read from a Colosseum run directory's PGN (`n=` per move, men from the replayed game), and the budget bracket it sets. The play is the runner's, which chooses the openings, so a read under it is registered afresh rather than continuing BAS-D23 | BAS-D23; C.2.7.3 |
| `diag/endgame_label_census.py`, `diag/endgame_label_census_v1.json` | Self-play labels checked against Syzygy on every corpus row of six men or fewer | C.2 |
| `diag/datagen_label_audit.py` | How often datagen's WDL labels contradict tablebase truth | C.2 |
| `diag/endgame_game_audit.py`, `diag/test_endgame_game_audit.py` | The endings of stored games against Syzygy, by family: occurrence, entry verdicts and the half points each engine's moves give away, the fifty-move counter read | C.5.2; BAS-D25 |
| `diag/endgame_search_occurrence.py`, `diag/test_endgame_search_occurrence.py` | How often reference endgame families occur inside search trees, at a depth or a node budget, in all and from roots above the census | C.4; C.5.2 |
| `diag/endgame_drawn_bias.py` | Per-class evaluation bias on the drawn subset | BAS-E54 |
| `diag/kbnk_cohort.py`, `diag/kbnk_cohort_v1.epd`, `.manifest.json` | The 198 Syzygy KBN-K wins of BAS-E35's census, frozen and verified | C.4; BAS-E35 |
| `diag/kbnk_outcomes.py` | A KBN-K outcome census, classified and Syzygy-validated | BAS-E35, BAS-E36 |
| `diag/krppkrp_cohort_v1`, `.manifest.json` | The frozen KRPP-KRP cohort | C.4 |
| `diag/narrow_node_probe.py` | Whether the narrow-window rook failure is resolvable at all | BAS-E53 |
| `diag/rook_ending_failure_profile.py` | Why won rook endings are thrown, against a control | C.4 |
| `diag/passer_king_geometry.py` | Whether king-to-passer distance explains the pawn-family losses | C.4 |

## Evaluation data and fitting

| Tool | Purpose | Used by |
|---|---|---|
| `datagen.ps1` | A self-play PGN dataset for Texel fitting, played by colosseum-cli (`tournament run`, one game per opening, fixed nodes, unpinned); a side over its node budget fails the run | PROCESS *Adjudication*; C.2 |
| `texel/` | The Texel pipeline: `extract.py` and `extract_parallel.py` (PGN to labelled FENs), `audit_starts.py`, `sample_fens.py`, `tuner.cpp`, `bake.py` (weights back into `src/eval_rb_params.h`), `surface.py` (the fit's surface manifest), `fit.py` (the fit driver; `phase911.ps1` retired 2026-11-22), `claim_test.py`, and their tests. The obsolete `import_beast.py` was removed on 2026-11-22 (last at `23f5557`) | PROCESS *Texel procedure*; `texel/README.md` |
| `diag/term_ablation.py`, `diag/test_term_ablation.py` | Every evaluation term zeroed in turn and its held-out loss read against the head's | BAS-E73 |
| `diag/reference_read.py`, `diag/test_reference_read.py` | Static evaluations scored against the reference's expected score by material class, at each class's own scale | BAS-O28 |

## Tests of the tools

Each `diag/test_*.py` or `diag/test_*.ps1` tests its namesake. Run a Python one
with `python tools/diag/test_<name>.py` and a PowerShell one with
`pwsh -NoProfile -File tools/diag/test_<name>.ps1`. `python tools/run_tool_tests.py
[NAME ...]` runs every Python one side by side, in about a minute, and CI runs it.
`check_roadmap.py --self-test` tests the roadmap checker itself.
