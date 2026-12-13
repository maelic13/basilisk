# C.10.3 — what the remote holds, and what leaves it

- State / class: `RESEARCH`, `[R2]`; the list waits for the maintainer's
  signature.
- Owner / date: agent (Opus), 2026-12-13, at `3f8eaae`. Nothing is removed.
- Decision needed: §2, class by class, and §5.
- Instruments, untracked: `tools/results/c103/` (`refs.py`, `edges.py`,
  `going.py`, `price.py`, `clone.py`).

## 1. Recommendation

**Remove nine classes from the tip and leave the history alone.** The tree goes
from 1,068 files and 23.20 MiB to 821 files and about 9.97 MiB. Nothing is lost:
every removed file stays readable on `master` by `git show <commit>:<path>`.

The rule behind the list: **a file stays while something that runs or binds
reads it** -- the code, the build, CI, a test, a rule of `AGENTS.md`, `agents/`
or PROCESS, PLAN's standing rules, an open leaf or an open retry trigger. A
ledger row, a closed leaf or another packet is not such a reader: it records
what was read, and the history serves that.

The main argument against it: a search of the working tree no longer finds the
old packets and launchers. The ledger, which is where a closed question is
looked up first, stays whole.

## 2. The list to sign

| # | Class | Files | KiB | What reads it today | Recommended |
|---|---|---:|---:|---|---|
| 1 | Unused logo images | 7 | 5,957 | nothing; the README shows `basilisk_detailed.png` alone | remove, and replace that one (2.0 MiB, shown 260 pixels wide) by a 520-pixel copy |
| 2 | Archived PLAN and GUIDE texts | 7 | 696 | 14 links in PLAN, GUIDE and HISTORY | remove; the links become commit references |
| 3 | Closed analysis packets | 68 | 1,535 | the ledger and closed leaves | remove; 35 packets stay |
| 4 | Launchers and instruments of closed leaves | 119 | 1,335 | the ledger; one CI test of its own | remove |
| 5 | SPSA inputs of finished blocks | 15 | 42 | their generator and its test | remove with the generator's branches for them |
| 6 | The rejected relational tables | 16 | 579 | `EVAL_RELATIONAL` in seven source files, two CI steps, six CI tests | remove; H.1's retry starts from the commit |
| 7 | The board trace | 6 | 40 | `BASILISK_BOARD_TRACE`; no CI job | remove |
| 8 | The evaluation-family ablation | 3 | 20 | `ABLATION`, a CI step, PROCESS *Matched ablation* | remove: the evaluation it switches is frozen |
| 9 | The Stockfish side of the evaluation fixture | 6 | 72 | a parity test that has been opt-in since `7d68e25` | remove, and trim `eval_reference.tsv` from 43 columns to the 6 its tests read (2,347 to 801 KiB) |

Classes 1 to 4 touch no engine or tool code. Classes 5 to 9 do, so they need
`[I1]` work. Its proof is cheap: classes 6 to 8 are compiled out today, so a
`nopgo` release built before and after with one `BASILISK_DEV_ID` should be
**the same file, byte for byte**; `bench 13` must hold in any case.

**The split:** C.10.4 stays `[M]` and takes classes 1 to 4 and §4. A new leaf,
C.10.7 `[I1]`, takes classes 5 to 9 before C.10.5's cut. Each lands as its own
pull request.

## 3. Asked about, and recommended to stay

- **`external/fathom/`:** compiled into every binary, and a source archive must
  build without a network. Its MIT notice is there.
- **`tools/oracle/`:** `build_oracle.ps1` and the bridge, repeat and rebuild
  patches stay: PLAN §7's deficit read uses them. The ablation patch goes with
  class 8, the transplant patch with class 4 and the reference patch with class
  9. Only the maintainer's machine can build the oracle, since its tag is local.
- **`tools/weather-factory-overlay/`:** PROCESS keeps the backup path at least
  until the classical release, which is C.10.5. Ask again at E.3. **It owes one
  repair now:** two of its files derive from weather-factory (MIT) and carry its
  copyright line without the permission notice MIT asks for. C.10.4 adds it.
- **`docs/experiments/`** (1.6 MiB): the ledger, which the rest leans on.
- **Two packets nothing live names:** the licence audit, which each release's
  scan answers to, and `search_programme_2026-10-06.md`, which holds the donor
  pin PROCESS points to.
- **Standing instruments only the ledger names:** the conversion and endgame
  audits, the truth brackets, the mate floors, the deficit tables, the ponder
  and `movestogo` matches, the time-by-phase read for D.1, and the launchers of
  B.11.4 and C.9, which C.10.5 and the next checkpoint copy.

## 4. Off the tree

| What | Now | Recommended |
|---|---|---|
| Branches | `master` alone; merged ones delete themselves | nothing |
| Release tags and releases | 29 and 29, about 260 MiB of assets, 25 to 47 downloads each | keep: they are public. `v1.4.1` has no assets |
| `archive/dev-1.10.0` | the only ref that holds 36 cited commits | keep: 29 are still cited after class 3 goes |
| `archive/nnue-local` | F.2.3's prior | keep until F.2.3 |
| Pull-request refs | 43 | GitHub owns them; no push removes them |
| Actions artifacts | 1,408 live, 588 MiB, mostly the per-platform binaries a release run hands to its next job, kept 90 days; 23 release candidates, kept 30 | delete, and set `retention-days: 7` on both workflows' hand-over files |
| Actions caches | 50, 7.8 GiB, all of merged pull requests | delete once; GitHub drops a cache unused for 7 days |

The artifacts and caches are no part of a clone. They are housekeeping.

**Nothing private is published.** No key, token, e-mail address or home path is
in the tree, with one exception: `tools/diag/canary_v1.json` names a user folder
of another of the maintainer's machines. C.10.4 shortens that path.

## 5. The history question

A clone is **17.4 MiB** today. Of that the logo images are 7.7 and the copies of
Rarog's and Triumviratus's files, removed on 2026-11-25, are 2.5.

| | The tip only | The history too |
|---|---|---|
| A full clone | 17.4 MiB | 7.3 MiB |
| A shallow clone, a source archive | small, as the tree | the same |
| Citations that break | none | **37**, in 65 documents, and not the 762 the leaf feared: 628 resolve under pull-request refs and 38 under the archive tag, which a rewrite does not touch |
| Release tags | untouched | all 29 move, so published versions name other commits |
| The old files on GitHub | in `master`'s history | still there, under the pull-request refs |
| §1's promise | holds: the commit is on `master` | fails for whatever is rewritten |

**Recommended: the tip only.** The rewrite is cheaper than the leaf assumed, and
it still buys 10 MiB once per clone at the price of 29 moved release tags. It
would not take the removed copies off GitHub either. What would change this: a
file that must not be public at all. The scan of §4 found none. The one licence
misfit in the history, the Reckless patch, was ruled on in the licence audit:
out of the tree, and the history keeps it.

## 6. What C.10.4 and C.10.7 change so that nothing breaks

- **One resolution rule, in HISTORY:** "a path a document names that is not in
  the tree is read at `<commit>`", the `master` commit before the removal. It
  covers the plain mentions of removed files, about 500, without editing them.
- **Links:** `check_roadmap.py` fails on a link to a missing file. 14 links in
  PLAN, GUIDE and HISTORY, and 2 in a staying packet, become plain references.
- **The archive's rule:** PLAN's document map and `agents/records.md` send
  closed steps to `docs/archive/`. They change to the HISTORY entry and its
  commit.
- **Citations:** 52 of the 150 declared exceptions lose their last reader and leave
  `citation_exceptions.tsv`; the check names them.
- **CI:** the ablation and relational flavours, the relational tuner build and
  the tests of classes 4 and 6 leave `ci.yml`.
- **Tools to edit:** `generate_spsa_surface.py` and its test (class 5);
  `surface.py`, `test_fit.py`, `test_surface.py`, `bake.py` and
  `check_rb_constants.py` (class 6); the two profile maps, `tools/README.md` and
  the texel handbook (all).
- **Proof:** a fresh clone builds, passes CTest, CI and the document checks, and
  for classes 5 to 9 the `nopgo` binary is compared byte for byte.

## 7. The files

### Class 1, `logo/`
`basilisk_dark.png`, `basilisk_dark_alternative.png`,
`basilisk_dark_alternative_2.png`, `basilisk_dark_alternative_3.png`,
`basilisk_light.png`, `basilisk_light_alternative.png`,
`basilisk_light_alternative_2.png`

### Class 2, `docs/archive/`
`GUIDE-2026-09-09.md`, `GUIDE-2026-09-28.md`, `PLAN-2026-09-09.md`,
`PLAN-2026-09-28.md`, `PLAN-closed-2026-10-07.md`,
`PLAN-closed-2026-10-30.md`, `PLAN-closed-2026-11-18.md`

### Class 3, `analysis/`
`a813_tb_bands_2026-10-07.md`, `a816_time_sink_2026-10-07.md`,
`b20_architecture_review_2026-10-10.md`, `b23_constants_2026-10-14.md`,
`b23_sweep_2026-10-13.md`, `b30_cluster2_research_2026-10-30.md`,
`b33_constants_2026-11-03.md`, `b33_sweep_2026-11-02.md`,
`b46_constants_2026-11-07.md`, `b46_sweep_2026-11-06.md`,
`b54_constants_2026-11-12.md`, `b54_sweep_2026-11-10.md`,
`b67_constants_2026-11-14.md`, `b67_surface_2026-11-13.md`,
`b71_board_contract_2026-11-14.md`, `b72_board_review_2026-11-14.md`,
`b77_second_round_2026-11-14.md`, `b7_board_speed_inputs_2026-11-14.md`,
`b85_speed_baseline_2026-11-15.md`, `b91_lifecycle_audit_2026-11-16.md`,
`b94_deferred_defects_2026-11-16.md`, `b95_repairs_2026-11-17.md`,
`c0_evaluation_programme_2026-11-18.md`, `c210_family_order_2026-11-24.md`,
`c22_corpus_design_2026-11-22.md`, `c24_label_arms_2026-11-23.md`,
`c25_initialization_2026-11-23.md`,
`c27_endgame_instruments_audit_2026-11-23.md`,
`c281_fit_registration_2026-11-23.md`, `c283_fit_report_2026-11-23.md`,
`c283_run2_report_2026-11-23.md`, `c28_pst_provenance_2026-11-24.md`,
`c31_transplant_2026-11-25.md`, `c36_own_forms_2026-11-26.md`,
`c42_speed_research_2026-11-28.md`, `c64_constants_2026-12-06.md`,
`c75_routed_verdicts_lab_2026-11-17.md`, `c85_joint_fit_2026-12-09.md`,
`c86_constants_2026-12-10.md`, `cluster55_audit_v1.md`,
`cluster56_audit_v1.md`, `cluster57_audit_v1.md`, `cluster58_audit_v1.md`,
`codebase_consolidation_v1.md`, `endgame_inventory_v1.md`,
`endgame_magnitude_audit_v1.md`, `engine-choice-audit-2026-09-07.md`,
`hce_analysis.md`, `hce_maturity_v1.md`, `hce_maturity_v2.md`,
`idea_inventory_v1.md`, `infra_analysis.md`, `kbnk_diagonal_port_v1.md`,
`manta_import_v1.md`, `mt_baseline_9.3.md`, `parameter_inventory_v1.md`,
`passed_pawn_king_approach_v1.md`, `pst_orientation_2026-10-23.md`,
`rarog_audit_2026-10-24_A.md`, `rarog_audit_2026-10-24_D.md`,
`rarog_board_handoff_2026-11-14.md`, `rarog_parity_review_2026-10-06.md`,
`reaudit_v1.md`, `rook_narrow_node_resolvability_v1.md`,
`search_analysis.md`, `step514_shallow_cost.md`, `toolchain_refresh_v1.md`,
`tt_publication_coherence_v1.md`

### Class 4, `tools/`
`board_compare/CONTRACT.md`, `board_compare/build.py`,
`diag/baseline_v1.json`, `diag/build_suite.py`, `diag/c31_checks.py`,
`diag/c31_table.py`, `diag/c34_table.py`, `diag/c6_screen.py`,
`diag/colosseum_parity.py`, `diag/datagen_label_audit.py`,
`diag/decision_diff.py`, `diag/deep_iteration_screen.py`,
`diag/endgame_cohort.py`, `diag/endgame_drawn_bias.py`,
`diag/endgame_label_census.py`, `diag/endgame_label_census_v1.json`,
`diag/engine_ab.py`, `diag/family_screen.py`, `diag/find_spin.py`,
`diag/form_screen.py`, `diag/krppkrp_cohort_v1`,
`diag/krppkrp_cohort_v1.manifest.json`, `diag/narrow_node_probe.py`,
`diag/passer_king_geometry.py`, `diag/pgn_cohort.py`, `diag/pmc_probe.ps1`,
`diag/pmc_read.py`, `diag/profile_entry_points.py`, `diag/promotion_book.py`,
`diag/promotion_choices_v1.epd`, `diag/replay_compare.py`,
`diag/rook_ending_failure_profile.py`, `diag/rules_inventory.py`,
`diag/scale_ratio.py`, `diag/seed_transplant.py`, `diag/tb_gate_audit.py`,
`diag/term_ablation.py`, `diag/test_c31_table.py`, `diag/test_c34_table.py`,
`diag/test_c6_screen.py`, `diag/test_colosseum_parity.py`,
`diag/test_deep_iteration_screen.py`, `diag/test_endgame_label_census.py`,
`diag/test_family_screen.py`, `diag/test_find_spin.py`,
`diag/test_pmc_read.py`, `diag/test_seed_transplant.py`,
`diag/test_term_ablation.py`, `diag/winrate_fit.py`,
`oracle/oracle-eval-transplant.patch`, `run_a1110_gate.ps1`,
`run_a1111_gate.ps1`, `run_a111_gate.ps1`, `run_a112_gate.ps1`,
`run_a1131_gate.ps1`, `run_a1132_gate.ps1`, `run_a1134_tb_gate.ps1`,
`run_a116_gate.ps1`, `run_a117_gate.ps1`, `run_a119_gate.ps1`,
`run_a119_up_gate.ps1`, `run_a119_up_retest.ps1`, `run_a156_nps_reads.ps1`,
`run_a158_nps_reads.ps1`, `run_a159_nps_reads.ps1`, `run_a15_nps_reads.ps1`,
`run_a16_nps_read.ps1`, `run_a17_nps_reads.ps1`, `run_a72_gauntlet.ps1`,
`run_a73_oracle_g0.ps1`, `run_a74_nps_baseline.ps1`,
`run_a820_nps_baseline.ps1`, `run_a94_nps_reads.ps1`,
`run_b02_oracle_g32.ps1`, `run_b10_gate.ps1`, `run_b12_gate.ps1`,
`run_b14_gate.ps1`, `run_b161_wallclock.ps1`, `run_b163_loss.ps1`,
`run_b164_pmc.ps1`, `run_b165_gate.ps1`, `run_b1_nps_gate.ps1`,
`run_b20_nps_gate.ps1`, `run_b22_games.ps1`, `run_b23_block1_match.ps1`,
`run_b23_vs_1102.ps1`, `run_b24_gates.ps1`, `run_b32_games.ps1`,
`run_b34_games.ps1`, `run_b35_gates.ps1`, `run_b36_gate.ps1`,
`run_b42_pins_gate.ps1`, `run_b42_promo_gate.ps1`, `run_b45_games.ps1`,
`run_b47_gates.ps1`, `run_b53_games.ps1`, `run_b53_m1.ps1`,
`run_b54_block1_match.ps1`, `run_b55_gates.ps1`, `run_b57_reads.ps1`,
`run_b66_sprt.py`, `run_b67_sprt.py`, `run_b71_gate.py`, `run_b72_reads.py`,
`run_b87_gate.py`, `run_b8_gate.py`, `run_b95_gate.py`, `run_c0_reads.py`,
`run_c284_gates.py`, `run_c31_reads.py`, `run_c34_fit_reads.py`,
`run_c34_fits.py`, `run_c35_gate.py`, `run_c36_reads.py`, `run_c44_reads.py`,
`run_c71_corpus.py`, `run_head_reads.ps1`, `smt_read.py`,
`texel/audit_store.py`

### Class 5, `tools/spsa_configs/`
`b67_surface.txt`, `colosseum/b3.tune.toml`, `colosseum/b33.tune.toml`,
`colosseum/b4.tune.toml`, `colosseum/b46.tune.toml`,
`colosseum/b5.tune.toml`, `colosseum/b54.tune.toml`,
`colosseum/b67.rule7c.tune.toml`, `colosseum/c6.rule7c.tune.toml`,
`config_b3.json`, `config_b33.json`, `config_b4.json`, `config_b46.json`,
`config_b5.json`, `config_b54.json`

### Class 6
`src/eval_rb_relational.h`,
`tests/data/endgame_verdicts_golden_relational.txt`,
`tools/diag/net_read.py`, `tools/diag/test_net_read.py`,
`tools/texel/fit_relational.py`, `tools/texel/read_test_split.py`,
`tools/texel/relational.py`, `tools/texel/relational_build.py`,
`tools/texel/relational_fixed_cells.tsv`, `tools/texel/relational_screen.py`,
`tools/texel/surface_relational_v1.tsv`,
`tools/texel/test_fit_relational.py`, `tools/texel/test_read_test_split.py`,
`tools/texel/test_relational.py`, `tools/texel/test_relational_build.py`,
`tools/texel/test_relational_screen.py`

and every `BASILISK_EVAL_RELATIONAL` site.

### Class 7
`src/board_trace.cpp`, `src/board_trace.h`, `src/board_trace_format.h`,
`tests/board_replay.cpp`, `tests/board_replay_check.cmake`,
`tools/diag/board_replay_run.py`

and every `BASILISK_BOARD_TRACE` site.

### Class 8
`tools/diag/ablation_liveness.py`, `tools/diag/test_ablation_liveness.py`,
`tools/oracle/oracle-eval-ablate.patch`

and every `BASILISK_ABLATION` site.

### Class 9
`tests/fixtures/eval_reference.json`,
`tests/fixtures/eval_reference_extra.txt`,
`tests/fixtures/eval_reference_generated.txt`,
`tools/diag/c32_coverage_rows.py`, `tools/diag/c32_reference.py`,
`tools/oracle/oracle-eval-reference.patch`

and the parity half of `tests/test_eval_rebuild.cpp`.
