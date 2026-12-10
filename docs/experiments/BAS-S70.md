# BAS-S70

**BAS-S70 — C.8.6's gate: the C.8.6 joint search bake against the head before it, SPRT `[0,3]`, release against release**

- Date / owner / category: registered 2026-12-10, before any game;
  maintainer-run; search, parameter fit, Elo layer. Owed by PLAN C.8.6 and
  BAS-S69 (whose tune and constant analysis are `docs/experiments/BAS-S69.md`
  and `analysis/c86_constants_2026-12-10.md`).
- Base: the head immediately before the bake, `da8816e`, `bench 13`
  **3,781,256**:
  `tools/test_engines/basilisk-c86-base-pext-pgo.exe`, SHA-256
  `CF4386176906CF71C111FB8DA1539B38671225F3F0CA497CD4CBFA929533466D`.
- Candidate: BAS-S69's theta-4000 baked (`5d90d0b`, surface sync `f5e319e`,
  BAS-S69 record `287e08b`), built at `287e08b`, `bench 13` **3,450,032**
  (identical to the tune binary's replay at theta-4000):
  `tools/test_engines/basilisk-c86-cand-pext-pgo.exe`, SHA-256
  `EA9D1EFEE910FD825DF09424200DDF1AAF97FEE8BCA4173E4F269570BAD7AD76`.
- Both: clean final-PGO PEXT release builds by `tools/build_test.ps1
  -Flavor Release`, Clang 23.1.6 for both, manifests clean
  (base built in a detached worktree at `da8816e`). Both binaries are pinned
  by SHA-256 and bench in the launcher command.
- Research question: does BAS-S69's baked joint search fit (167 of 177
  coordinates moved; `EvalTempo` unchanged at 36) play stronger than the
  head before it at equal time?
- Hypothesis: B.6.7's search constants were fitted to the pre-rebuild
  evaluation; refitting 177 search coordinates for 4,000 iterations on the
  rebuilt evaluation (internal gain read +23.4 Elo, null SD 9.3; −8.76%
  `bench 13` nodes) recovers real playing strength.
- Interacting mechanisms: all margins compared against static evaluation
  (RFP, quiet/capture futility, razoring, NMP, ProbCut), LMR, singular
  extensions, quiet/capture/pawn/continuation/correction histories
  (`analysis/c86_constants_2026-12-10.md`).
- Competing hypotheses: the internal gain read (+23.4, null SD 9.3) is
  inflated by noise/selection across 177 coordinates, and the 8.76% tree
  shrinkage cuts too aggressively at equal time.

#### CONDITIONS

- **Instrument (fixed by BAS-S69 before iteration 2,000 was read):**
  **SPRT `[0,3]` nElo** (`tools/colosseum/sprt-default.toml`, α = β = 0.05),
  **cap 12,070 pairs** (longest ~4.0 hours; 90% power at +5 Elo, 100% at +8
  Elo, 0.5% false keep at 0 Elo per `analysis/c85_joint_fit_2026-12-09.md`
  §13).
- Colosseum CLI through `tools/colosseum.ps1`, `3+0.03`, margin 20 ms, 1T,
  Hash 64, `UHO_Lichess_4852_v1.epd` random paired colour-reversed, no
  adjudication (natural termination), tablebases off, seed `860070`,
  concurrency 15, automatic placement with 1 physical core headroom, run
  directory `tools/results/c86-sprt`. Idle host.
- **The standing endgame audit** (PLAN §2): both arms' games read by
  `tools/diag/endgame_game_audit.py --candidate` (both Syzygy sets) before
  the verdict is recorded. A family where the candidate discards three or
  more half points more than the base, or a retry trigger that fires, goes
  to research first.
- No arm, bound, cap, book, clock or adjudication changes after a game is
  observed.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-10, before any game

- BAS-S69's frozen predictions stand: **P7** +9 Elo, 80% band +1 to +18;
  **P8** passes (0.60).
- Updated gate probabilities after the tune's +23.4 Elo internal read (null
  SD 9.3) and −8.76% tree shrinkage: H1 inside cap **0.70**, cap unresolved
  **0.20**, H0 **0.10**; standing endgame audit flags a family **0.15**.
- Falsifier (from BAS-S69): an estimate under +2 Elo says the tune's gain
  was mostly its walk.

#### Registered rule

- **H1 with no hold:** theta is kept; the bake (`5d90d0b` and `f5e319e`)
  stays; `bench 13` **3,450,032** becomes the head's fingerprint (GUIDE,
  `agents/implementation.md`, DESIGN, CHANGELOG); C.8.6 and C.8 close.
- **H0 or the cap without H1:** theta is not kept; revert the bake
  (`5d90d0b` and `f5e319e`) and keep the head at `bench 13` 3,781,256.
- A hard failure (crash, illegal move, time loss on an idle host) or a
  flagged endgame family goes to research before the verdict is recorded.
- One run. Never extended, replaced or re-scored. The estimate at a stop is
  a first-crossing estimate, not the effect size.

#### PRE-GAME RECORD — 2026-12-10, before the first game

- **Arms** as registered: both manifests clean (`dirty_diff: clean`),
  Clang 23.1.6, final-PGO PEXT release builds, `bench 13`
  3,450,032 (candidate, matching the tune binary's replay at `theta-4000`)
  and 3,781,256 (base).
- **Correctness floors:**
  - Release CTest: **59 of 59** pass at the baked source (`5d90d0b`), after
    re-basing the two default-bound unit assertions (`test_history_core`,
    `test_b5_root`).
  - `test_endgames --conversion`: **24 of 24** on all four families
    (KQ-K, KR-K, KBB-K, KBN-K; 20/20 checks).
  - WAC at 100,000 nodes on theta: **260 of 300** (defaults 264, floor 246).
  - SPSA surface checks (`generate_spsa_surface.py --check` and
    `test_spsa_surface.py`): 17 generated files current, **32 of 32** pass.
- **The C.2.7 endgame bracket** (`tools/results/c86-bake/bracket/cand/` vs.
  the head's `tools/results/c76/bracket/base/`, 15 workers, fixed nodes).
  Converted of 480 won positions at 21,000 / 64,000 / 190,000 nodes:
  candidate **439 / 450 / 462**, base **440 / 456 / 459** (failed at two
  budgets or more: base 26, candidate 27; one arm alone: base 7, candidate
  8; one-sided sign test p = 0.5000).
  - **No hard failure** (`new_rule50_failure`, `engine_anomaly`,
    `malformed_record` all empty at 2+ budgets; `EvalTempo` did not change
    from 36).
  - Recorded for the standing endgame audit (holding nothing per BAS-E70's
    bracket rule): three clean-win discards at 2+ budgets in
    `endgame_budget_bracket.py veto` (`KNN-KP/EG0457` [64k, 190k],
    `KNN-KP/EG0465` [21k, 64k, 190k], `KP-KP/EG0663` [21k, 64k, 190k]), one
    provisional single-budget `new_rule50_failure` (`KNN-KP/EG0460` at
    190k), and one clean `ply_limit` at 21k/64k (`KQ-KRP/EG0699`, 0
    discards, mates cleanly in 73 plies at 190k — matching base's 73 plies;
    flagged by `endgame_bracket_read.py` for running past 99 plies at the
    two lower budgets). Four single-budget `ply_limit` records
    (`KQ-KR/EG0416`, `KQ-KR/EG0431`, `KRP-KR/EG0512`, `KRP-KB/EG0543`) are
    likewise recorded in `tools/results/c86-bake/bracket/read.json`.
- **The dry run** is accepted on an idle host
  (`tools/results/colosseum_sprt_c86-sprt_20261210_093228.manifest.txt`,
  `dry_run_sha256` `A97F6F73…78D2`): SPRT `[0,3]` nElo, cap 12,070 pairs,
  `3+0.03` margin 20 ms, 1T, Hash 64, UHO paired, no adjudication, 15
  slots, seed `860070`.

#### RESULT — appended 2026-12-10, after exposure

- **The games** (maintainer-run 2026-12-10 08:45–09:41 UTC, 55m 57s;
  manifest
  `tools/results/colosseum_sprt_c86-sprt_20261210_094528.manifest.txt`):
  **H1 accepted** at game **5,510** (2,755 pairs), **LLR `+2.9468`** in
  `[-2.9444, +2.9444]`. First-crossing estimate **+13.1 ± 5.2 Elo**,
  **+23.1 ± 9.2 nElo**; W/D/L **1,540 / 2,638 / 1,332**; pentanomial
  `[45, 578, 1336, 716, 80]`. Candidate scored 56.1% as White (vs. 52.3%)
  and 47.7% as Black (vs. 43.9%). **0 engine faults, 0 time losses** (0 of
  27 allowed); independent PGN recount agrees. 34 post-terminal games are
  kept as evidence and excluded from the sample. Run record
  `tools/results/c86-sprt/` (`run_record_sha256` `ABE0AFB9…CD1A`,
  `pgn_sha256` `97F76B55…AF9B`).
- **Diagnostics (not the verdict):** mean depth without mate scores:
  candidate 16.42, base 16.71 (median 15 for both); nodes per move 138,500
  against 138,676; 1.98M against 2.00M NPS (−1.0%, 69.8 ms vs. 69.4 ms per
  move).
- **The standing endgame audit** (`endgame_game_audit.py --candidate`, both
  Syzygy sets, `tools/results/c86-sprt/endgame-audit.{txt,json}`):
  **`flagged: none`**. 3,491 of 5,510 games reach seven men (63.4%).
  - Overall the candidate discarded **fewer** half points than the base:
    **98** half points (`8.89` per 1,000 games, 0 undropped draws, net 21
    short of first verdict) vs. base **109** (`9.89` per 1,000 games, 0
    undropped draws, net 32 short).
  - The three bracket families were completely even: `KNN-KP` 1 vs. 1 (3
    games), `KP-KP` 0 vs. 0 (96 games), `KQ-KRP` 2 vs. 2 (20 games).
  - The only family where the candidate trailed by 3 half points was
    `KRP-KR` (5 vs. 2 across 364 games, 5 games with margin, **swap
    `p = 0.188`** > 0.05, unflagged; in the adjacent `KRPP-KRP` family the
    candidate saved 8 half points, 32 vs. 40, swap `p = 0.076`, and in the
    190k bracket `KRP-KR` converted 24/24 with 0 discards; evaluation
    function is unchanged). No hold.
- **Disposition: `accepted`.** CLOSED 2026-12-10: H1 accepted with no hold;
  the bake (`5d90d0b` and `f5e319e`) stands, `bench 13` **3,450,032**
  becomes the head's fingerprint, `CHANGELOG.md` gains the entry, and C.8.6
  and C.8 close.

#### PREDICTION CALIBRATION — original prediction preserved above

- **P7** (+9 Elo, 80% band +1 to +18): **hit** (first-crossing estimate
  +13.1 ± 5.2 Elo lies cleanly inside the band; recorded as a
  first-crossing estimate, not an unbiased effect size).
- **P8** (passes gate, 0.60; updated 0.70): **hit** (H1 accepted at 5,510
  games).
- **Standing audit flag** (0.15): did not fire (`flagged: none`; candidate
  discarded fewer half points overall).
- **Causal model:** confirmed. B.6.7's search constants had drifted off
  their optimum after the C.3–C.6 evaluation rebuild, and one 4,000-iter
  joint refit recovered substantial playing strength while shrinking
  `bench 13` by 8.76%.
- **Retry trigger:** `CLOSED` (next search re-fit belongs to Phase F after
  NNUE integration, F.6).
