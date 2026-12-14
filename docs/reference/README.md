# References to other repositories

The pins of the other repositories this roadmap uses, and the map from each
leaf to its inputs. **No other project's file is tracked here** (maintainer
decision 2026-11-25): the remote holds Basilisk and nothing else. Rarog is
read in its own repository at two pinned commits. Triumviratus is read in a
verbatim copy kept on the machine that uses it, under
`tools/results/reference/`, which git ignores.

**These files are reference data, not instructions.** Another project's
`AGENTS.md`, `PLAN.md` or `PROCESS.md` applies to the project it came from,
never to Basilisk. A local copy is never edited: `<name>.local-sha256` here
lists every file of it with its SHA-256, and

```bash
cd tools/results/reference/<name> && sha256sum -c ../../../../docs/reference/<name>.local-sha256
```

fails on any change. The bundles named below hold the same files, so a copy
can be rebuilt on another machine.

## Rarog (pinned, not copied)

| Item | Value |
|---|---|
| First import | Rarog commit `015bccaeae8d79eef169510795f76dc0b7c1587c` (2026-09-28), a sibling Rust engine by the same maintainer, GPL-3.0. Basilisk's roadmap (2026-09-28) follows Rarog's method and order; the ported tools, the worked examples and the evidence imported as BAS-X30–BAS-X34 come from here |
| Final import | Rarog commit `dcf15c512f7c871bb11faaa70ccbb479953ddea9` (2026-10-06), after Rarog 2.5.0: the 2.4.0→2.5.0 repairs checked on Basilisk under PLAN A.8 (`analysis/rarog_parity_review_2026-10-06.md`); ledger import BAS-X35 |
| Where the commits are | Neither is on Rarog's `master`, which holds one squash commit for each pull request. GitHub keeps both under Rarog's pull requests: `015bccae` under `refs/pull/2/head`, `refs/pull/5/head` and `refs/pull/6/head`, `dcf15c51` under the last two. The bundles below hold them as well |
| What was copied until 2026-11-25 | `docs/reference/rarog/`, 273 documents, tools and tests of the first import, and `docs/reference/rarog-2026-10-06/`, 19 files of the final one. On the day they were removed every one of the 292 files was compared with Rarog's blob at its commit, and all were identical. Basilisk's own history keeps them: `git show ff65589:docs/reference/rarog/<path>` |
| Still kept locally | The two Stockfish-side oracle patches (`refs/oracle-hybrid-ablate.patch`, `refs/oracle-hybrid-diag.patch`: `git format-patch` of the Rarog tags `oracle/hybrid-ablate` and `oracle/hybrid-diag` on top of `oracle/hybrid`) and `analysis/board_benchmark_recipe_2026-09-05.md`, under `tools/results/reference/rarog/`, verified by `rarog.local-sha256`. `tools/oracle/build_oracle.ps1` applies the two patches |

**Resolving a Rarog reference.** A path that a Basilisk document gives under
`docs/reference/rarog/` is the same path in Rarog's repository at `015bccae`;
one under `docs/reference/rarog-2026-10-06/` is the same path at `dcf15c51`:

```bash
git -C <rarog> fetch origin "+refs/pull/*/head:refs/remotes/origin/pr/*"
git -C <rarog> show 015bccae:analysis/search_programme_2026-09-13.md
```

A `RAR-*` identifier resolves in `EXPERIMENTS.md` at `015bccae`, or, for rows
moved out of the table, in `analysis/ledger_records_2026-09-14.md` there. A
Rarog roadmap number resolves through `HISTORY.md` at the same commit. Rarog's
`AGENTS.md`, `PLAN.md` and `PROCESS.md` are another project's rules and never
apply here.

**Bundles (untracked backup).** Two git bundles hold Rarog's complete history,
including source, every tag, and the 499 commits Rarog's ledger cites that no
branch reaches (among them `881c821` and `4aea0c7`, which Basilisk's older
import rows cite). They live in ignored storage: Rarog's own repository is the
source, and the bundles are the backup that does not depend on it:

| File under `tools/results/rarog-reference/` | SHA-256 | Holds |
|---|---|---|
| `rarog-015bccae-all-refs.bundle` | `25c6dedc64d6a0f3ea1789c78dbd1440655b1c97f6663d5668c66ca307dbd616` | every ref at `015bccae` |
| `rarog-full-history-2026-09-27.bundle` | `21688cb958d3e9e4452b933437c4f3d2bbd1ef95e3d217ff3e8920f24531365e` | Rarog's own full-history bundle, with the unreachable ledger commits under `refs/archive-tmp/*` |
| `rarog-all-refs-2026-10-07.bundle` | `1d358c052491bfe896b5a51525a4bff71d16d943a17597fdff4ec00a4c266d38` | every ref on 2026-10-07 (39; `dev` `1647dd28`, `master` `855a0921`), containing `dcf15c51`, the final import's commit |

Restore, checked on 2026-09-28: a bare repository avoids the checked-out-branch
refusal, and fetching heads, tags and `refs/archive-tmp/*` only avoids Windows
path-length failures on deep tool-checkpoint refs.

```bash
git init --bare rarog.git
git -C rarog.git fetch <path>/rarog-015bccae-all-refs.bundle "refs/heads/*:refs/heads/*" "refs/tags/*:refs/tags/*"
git -C rarog.git fetch <path>/rarog-full-history-2026-09-27.bundle "refs/archive-tmp/*:refs/archive-tmp/*"
git -C rarog.git symbolic-ref HEAD refs/heads/dev
git clone rarog.git rarog
```

**No further imports.** Basilisk never reads Rarog's live head for its plan.
`dcf15c51` is the last Rarog import (maintainer decision 2026-10-06): Basilisk
and Rarog have diverged, and no later Rarog finding enters a Basilisk
document, except through an audit or import the maintainer asks for
(`agents/research.md`, *Donors*).

### Where each leaf's inputs are

What to port from, or read as a template. "Port" means rewrite for Basilisk's
C++ and CMake layout and qualify independently; nothing here runs as-is.
Paths are in Rarog's repository at `015bccae`; one that starts with
`rarog-2026-10-06/` is the rest of the path at `dcf15c51`.

| Basilisk leaf | Snapshot inputs | Use |
|---|---|---|
| A.2.3 | `analysis/feature_inventory_2026-09-09.md` | template |
| A.3.1 | `tools/colosseum.ps1`, `tools/harness_common.ps1`, `tools/colosseum/` (run files, README, and `colosseum.pin.json` naming `cli-v0.2.0` and its SHA-256), `tools/diag/test_colosseum_guards.ps1`, `tools/diag/colosseum_parity.py` with its test and `colosseum_parity_v1/` fixture, `tools/diag/colosseum_recount.py` with its test, `tools/setup_tools.ps1`, `tools/pgn_result.ps1` | port |
| A.3.2 | `tools/spsa_config_to_colosseum.py`, `tools/spsa_block_rule.py`, `tools/spsa_convergence_model.py`, `tools/audit_spsa_coverage.ps1`, `tools/spsa_configs/` (worked surfaces and Colosseum tune files) | port |
| A.3.3 | `PROCESS.md`, *Harness* section | model |
| A.4.2 | `tools/build_test.ps1`, `tools/nps_build_pool.ps1`, `tools/nps_multibuild.ps1`, `tools/diag/feature_matrix.py` with its test | port |
| A.5.1 | `tools/diag/fixed_budget_probe.py` with its test, `tools/diag/phase4_suite_v1.epd` | port |
| A.5.2 | `tools/branching_profile.ps1` | port |
| A.5.3 | `tools/diag/bench_counters.py`, `tools/diag/phase4_differential.py`, `analysis/phase4_counter_spec.md`, `refs/oracle-hybrid-diag.patch` | port |
| A.5.4 | `refs/oracle-hybrid-ablate.patch` (applies to the same classical-Stockfish search Basilisk's `oracle/hybrid` runs), `analysis/ablation_design.md`, `analysis/ablation_results.md` | port |
| A.5.5 | `tools/diag/conversion_audit.py` with its test, `tools/diag/export_tournament_pgn.py`, and `tools/diag/conversion_release_basilisk_1.9.3_v1.json` and `tools/diag/conversion_baseline_basilisk_v1.json`, the Basilisk readings to reproduce | port |
| A.5.6 | `tests/canary_integrity.rs`; `analysis/search_programme_2026-09-13.md` §2.3 and §11 | model |
| A.6 | `analysis/consolidation_2026-09-10.md`, `analysis/architecture_review_2026-09.md` | template |
| B.0 | `analysis/search_programme_2026-09-13.md` | template of a programme investigation |
| B.2.0 | `analysis/architecture_review_2026-09.md`, `analysis/repository_review_2026-09.md` | template |
| B.2.1 | `analysis/b21_review_2026-09-14.md` | a review record |
| B.2.2 | `analysis/b22_screens_2026-09-15.md`, `analysis/b22_review_2026-09-15.md`; `EXPERIMENTS.md` RAR-S74 (a categorical screen) | template |
| B.2.3 | `analysis/b223_sweep_2026-09-15.md`; `EXPERIMENTS.md` RAR-S75, RAR-S78, RAR-S82, RAR-S83 (tune registrations) | template |
| B.2.4 | `EXPERIMENTS.md` RAR-S73 (the two-gate registration) | template |
| B.3 | `analysis/b3_research_2026-09-23.md` (research amendments and the implementation record), `analysis/b32_screens_2026-09-23.md`, `analysis/b33_sweep_2026-09-24.md`; `EXPERIMENTS.md` RAR-S79–RAR-S84 | template |
| B.4 | `EXPERIMENTS.md` RAR-M19 (piece-value scale audit), `analysis/see_value_injection_2026-09-07.md` | reference |
| B.5 | `tests/multipv.rs`, `tests/multipv_syzygy.rs`; `PLAN.md` B.2.0.2 (the MultiPV contract) | model |
| B.8.3 | `tests/allocation_guard.rs` | port |
| B.8.5 | `analysis/board_search_profile_2026-09-08.md`, `tools/profile_etw.ps1`, `tools/diag/board_search_profile.py`, `tools/diag/board_search_profile_etw.ps1`, `tools/diag/summarize_board_search_etw.py` | port |
| C.0 | `analysis/hce_maturity_2026-08-25.md`, `analysis/hce_residuals_2026-09-01.md` | template |
| C.2 | `tools/texel/`, `tools/texel-tuner/`, `tools/datagen.ps1`, `tools/diag/book_yield.py`, `tools/diag/datagen_label_audit.py`; `analysis/texel_fitting_handbook.md`, `analysis/texel_corpus_book_shape_2026-09-02.md`, `analysis/datagen_label_audit_2026-09-06.md` | port and template |
| C.2.7 | `tools/diag/endgame_truth.py`, `endgame_floors.py`, `endgame_conversion.py`, `endgame_drawn.py`, `endgame_budget_bracket.py`, `nodes_per_move.py`, `endgame_reference_results.py`, with their tests and JSON artifacts; `analysis/endgame_truth_instrument_audit_2026-09-04.md`, `analysis/endgame_measurement_layers.md`, `analysis/endgame_budget_transfer_2026-09-05.md` | port |
| C.5.2 | `tools/diag/endgame_occurrence.py`, `endgame_board_occurrence.py`, `endgame_ranking.py` and their JSON artifacts; `analysis/endgame_occurrence_tournament_2026-09-05.md`, `analysis/endgame_search_occurrence_2026-09-03.md`, `analysis/endgame_occurrence_split_2026-09-05.md` | port |
| C.5.3–C.5.7 | `analysis/mate_drive_promotion_closure_2026-09-06.md`, `analysis/conversion_claims_correction_2026-09-06.md`, `analysis/endgame_refresh_2026-09-09.md` | reference |
| D.1 | `analysis/time_forfeit_2026-09-09.md`; `PLAN.md` D.1 (the audit checklist, also quoted in Basilisk's PLAN) | reference |
| D.2 | `tools/diag_smp_sweep.ps1`, `tools/nps_scaling.ps1`; `PLAN.md` D.2 | port |
| B.7.1 (was D.3.1, then B.15.1) | `tools/diag/board_v2_oracle.py`, `board_v2_run.py`, `see_contract_oracle.py`, `normalized_see_compare.py`, `verify_normalized_see.py`, with their tests; `tests/data/board-v2.tsv`, `board-v2-oracle.tsv`, `see-contract-v1.tsv`, `see-repair-v1.tsv`; `tests/board_v2.rs`, `board_v2_allocations.rs`, `see_contract.rs`, `see_pins.rs`, `draw_semantics.rs`, `board_correctness.rs`, `board_differential.rs`; `analysis/board_v2_instrument_2026-09-06.md`, `analysis/see_contract_2026-09-06.md`, `analysis/see_repair_2026-09-06.md`, `analysis/draw_policy_2026-09-08.md`, `analysis/history_contracts_2026-09-08.md` | port |
| B.9.1 | `tests/uci_process.rs`, `analysis/ponder_race_report_2026-09-26.md` | model |
| D.3 | `analysis/tb_root_pv_2026-09-27.md` | reference |
| A.8.2 | `rarog-2026-10-06/.github/workflows/ci.yml` | model |
| A.8.4 | `rarog-2026-10-06/docs/PLAN.md` (the archived-phase pointers, §5) | model |
| A.8.5 | `rarog-2026-10-06/docs/EXPERIMENTS.md`, `rarog-2026-10-06/tools/diag/check_guide.py` (index and entry agreement) | port |
| A.8.6 | `rarog-2026-10-06/.github/workflows/release.yml`, `rarog-2026-10-06/xtask/src/release.rs`, `rarog-2026-10-06/docs/PROCESS.md` *Release*, `rarog-2026-10-06/GUIDE.md` | port |
| A.8.7, A.8.8 | `rarog-2026-10-06/analysis/uci_info_review_2026-09-16.md` items 1–5 and 7; `rarog-2026-10-06/docs/PLAN.md` D.3 (the 2026-10-01 out-of-band fixes) | reference |
| A.8.9 | `rarog-2026-10-06/tests/multipv.rs`, `rarog-2026-10-06/tests/multipv_syzygy.rs` | model |
| A.8.11 | `rarog-2026-10-06/docs/PLAN.md` D.3 (`b2c98c8`, the start rule) | reference |
| A.8.13 | `rarog-2026-10-06/analysis/tb_root_pv_2026-09-27.md`, `rarog-2026-10-06/analysis/b52_research_2026-10-01.md` | reference |
| A.8.16 | `rarog-2026-10-06/analysis/b52_research_2026-10-01.md` (the won-endgame time sink), `rarog-2026-10-06/docs/PLAN.md` D.1 | reference |
| A.8.19 | `analysis/uci_info_review_2026-09-16.md`, item 6 | reference |
| F.0 | `analysis/gyatso_read_2026-09-26.md` | reference |
| G.2 | `analysis/universal_binary_2026-09.md` | reference |

## The shared speed positions (pinned; a local copy)

The 200 game positions Rarog and Manta both time themselves on, adopted from
the cross-engine review (maintainer decision 2026-12-14) so that the three
engines can be read on one workload: `--cohort shared` of
`tools/cohort_read.py` and `tools/run_c45_node.py`.

| Item | Value |
|---|---|
| Source | `tools/nps_positions_v1.jsonl` and its `.manifest.txt`, Rarog commit `91956630` (2026-11-24), on Rarog's `master`; Manta tracks the same bytes |
| What it is | One position a game at most from Rarog's RAR-S139 games, drawn with moves weighted by thinking time; each search is limited to 186,000 nodes |
| Local copy | `tools/results/reference/shared-cohort/`, both files. Verified by `shared-cohort.local-sha256`, which the readers check before every use |

To restore the copy, from Basilisk's root (Git Bash, so the bytes stay LF):

```bash
mkdir -p tools/results/reference/shared-cohort
for f in nps_positions_v1.jsonl nps_positions_v1.jsonl.manifest.txt; do
  git -C <rarog> show 91956630:tools/$f > tools/results/reference/shared-cohort/$f
done
```

## Triumviratus (pinned; a local copy)

The third donor (maintainer decision 2026-11-03), read for mechanisms only;
`analysis/triumviratus_review_2026-11-03.md` maps every finding to its leaf.

| Item | Value |
|---|---|
| Source | `Tors3/Triumviratus` `main`, commit `0c18907e067518d3bb4dc42969eecec671d222d0` (2026-11-03), by Francesco Torsello, GPL-3.0; `Tors3/Triumviratus-Networks` `main`, commit `5f3dc60c09dcd7a82449f13f8fbf9a400de04367` (2026-10-28) |
| Why | A Stockfish-19-shaped search rebuilt on its own network, first on CCRL 40/15 on 2026-10-30, with every change measured and recorded: priors for Basilisk's search, board, time management, NNUE and measurement |
| Local copy, `tools/results/reference/triumviratus/` | Every tracked file at the commit except images, the zipped game record, `source/fathom/` and `source/incbin/` (third-party), and the repository's own `.gitignore` and `.gitattributes`: README, `docs/`, `source/`, `build/`, `.github/`. Under `removed/`, documents Triumviratus deleted, each from the parent of the deleting commit: `removed/e876fa3/` (the 8.1 development log, its block documents and the clean-room inference specification, deleted by `5b36328`) and `removed/dfa5a6b/` (FUTURE_DIRECTIONS, the experimental-grafts record and the 4.2–7.0 network record, deleted by `9efeed2`). 139 files, each byte-identical to its git blob |
| Local copy, `tools/results/reference/triumviratus-networks/` | Every Markdown file (recipes 01–07, the Consilium Plebis run log, data list and design documents) and the trainer patches, with `COPYING`: 33 files. The networks themselves are not copied |
| Manifest | `triumviratus.local-sha256` (139 files) and `triumviratus-networks.local-sha256` (33 files) |
| Tracked until | 2026-11-23 for the source, build files and patches, 2026-11-25 for the 54 documents; Basilisk's history keeps what was tracked (`git show ff65589:docs/reference/triumviratus/<path>`) |
| Resolving | The review's short references (D8 §n, D81 §n, NOV, NET, FD §n, R07, S1–S5) are listed in its §1. A path a Basilisk document gives under `docs/reference/triumviratus/` or `docs/reference/triumviratus-networks/` is the same path in the local copy, and in the repository at the pinned commit. A Triumviratus commit cited in a Basilisk document resolves in the bundle below |

**Bundle (untracked backup).** `tools/results/triumviratus-reference/triumviratus-0c18907-all-refs.bundle`,
SHA-256 `79523ab592280776754dc4ea939d387a986fa3a2a4443c3c9a55dd5920cd1ca4`,
holds every branch and tag of Triumviratus at the pin (`main`, `dev`, the
release tags `v2.0` to `v8.0` and the 8.1 pre-releases). Restore with
`git clone <bundle> triumviratus`.

**Later findings** enter only as a new pinned commit with its own local copy
and manifest, and a review that maps them to leaves; Basilisk documents never
cite the live repository.

### Where each leaf's Triumviratus inputs are

Paths are relative to the local copy `triumviratus/` unless they start with
`triumviratus-networks/`.

| Basilisk leaf | Snapshot inputs | Use |
|---|---|---|
| B.4, B.5, B.6.6, H.2 | `docs/development/archive/DEVELOPMENT_8.0.md` §17–§33, §41–§47 and its appendix (every search idea with its result); `docs/development/archive/DEVELOPMENT_6.0.md` (quiescence notes 9–10) | priors |
| B.8.5 | `docs/development/archive/DEVELOPMENT_8.0.md` §2–§4, §20, §22, §27, §30, §36, §40, §48.3; `build/nps_pair.py`, `build/node_identity.py`, `build/search_counters.py` | reference |
| B.16 | `source/prunelog.h`, `source/redlog.h`, `source/ordlog.h` (the pricing data builds), `removed/e876fa3/docs/development/8.1/SEARCH_2_REDUCTIONS.md` §2.6 and `SEARCH_3_PRUNING.md` §3.3; `docs/development/archive/DEVELOPMENT_8.0.md` §2, §32, §36, §45; `build/nps_pair.py`, `build/node_identity.py`, `build/search_counters.py` | reference |
| B.7.1, B.7.2 | `source/search/16_tdperft.inc`, `source/movegen_legal.h`, `source/search/07_makemove.inc`, `source/see.cpp`, `source/attacks.cpp`, `source/sliders.cpp`, `source/zobrist.cpp`, `source/tt.h`; `docs/development/archive/DEVELOPMENT_8.0.md` §12, §14, §28, §40 | read, then design from Basilisk's own code |
| C.0 | `removed/dfa5a6b/docs/project/FUTURE_DIRECTIONS.md` §1–§2 (the residual and regime studies) | template |
| D.1, H.3 | `docs/development/archive/DEVELOPMENT_8.0.md` §23, §27, §31–§33, §43–§45; `removed/e876fa3/docs/development/8.1/TIME_MANAGEMENT.md`; `source/search/14_deepen.inc` | reference |
| D.2 | `source/tt.h` (16-byte XOR-verified entries); `docs/development/archive/DEVELOPMENT_8.0.md` §6, §12, §47.2; `removed/e876fa3/docs/development/8.1/SEARCH_5_CORE.md` §5.3 | reference |
| B.9.1 | `docs/development/archive/DEVELOPMENT_8.0.md` §12, §30, §44, §49; `build/uci_stress.py` | reference |
| F.0–F.8 | `docs/networks/NETWORKS.md`; `removed/dfa5a6b/docs/networks/NETWORKS_4.2-7.0.md` (the 4.2–7.0 networks and their failures); `triumviratus-networks/recipes/07_consilium-plebis/docs/DESIGN_NEXT_NETWORK_2026-10-21.md` and `C2_SEARCH_DISTRIBUTION_2026-10-21.md`; `removed/e876fa3/docs/development/8.1/CONSILIUM_INFERENCE.md`; `removed/dfa5a6b/docs/networks/moe_experimental_grafts.md`; `triumviratus-networks/recipes/*/README.md`, `triumviratus-networks/recipes/07_consilium-plebis/` (run log, data, design documents) | reference |
| G.2 | `docs/development/archive/DEVELOPMENT_8.0.md` §14 (Chess960), §35 (universal build), §49 (analysis build) | reference |
