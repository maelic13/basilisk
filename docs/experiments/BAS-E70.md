# BAS-E70

**BAS-E70 — C.6.4's gate: C.6's baked theta against the head, SPRT `[0,3]`, release against release**

- Date / owner / category: registered 2026-12-06, before the pre-game
  bracket and before any game; maintainer-run; evaluation, parameter fit.
- Base: the head before the bake, `69fd194` (engine as `73ae43b`),
  `bench 13` 3,525,148:
  `tools/test_engines/basilisk-c64-base-pext-pgo.exe`, SHA-256
  8F7584F6F72B40FF3A70A35F82B2A51AABCBF77A6F2658D8B20B446F43C73729.
- Candidate: theta baked (`bb522d9`), built at `da8b563`, `bench 13`
  3,781,256 (equal to the tune binary's with theta set):
  `tools/test_engines/basilisk-c64-cand-pext-pgo.exe`, SHA-256
  D4CBA0EECFE57954148238F6ACA3926DBF25914A2080C35D71D3E025E97D665E.
- Both: clean final-PGO PEXT release builds by `tools/build_test.ps1
  -Flavor Release`, Clang 23.1.6 for both, manifests clean.
- Research question: does BAS-E69's theta, one rule-7c night over the
  rebuilt evaluation's 53 unfitted magnitudes, gain strength?
- Interacting mechanisms: the C.6.1 packet's §5; the fitted-constant
  analysis (`analysis/c64_constants_2026-12-06.md`).
- Competing hypotheses: the tune read quiet and its own gain read was
  +3.8 Elo against a null SD of 4.0, so theta may be noise around the
  seed.

#### CONDITIONS

- **A registered departure** from PROCESS's go/no-go item 6, which gates
  theta on the tune binary and then bakes: here theta is baked first and
  the gate is release against release (the C.6.1 packet's A1.7). The lazy
  thresholds were fitted to the tune build's evaluation cost, so only the
  release builds price them honestly.
- **The instrument**, by item 6: the tune's own gain read is under +10,
  so SPRT `[0,3]` nElo. Colosseum CLI `sprt` through `tools/colosseum.ps1`,
  `3+0.03`, margin 20 ms, 1T, Hash 64, `UHO_Lichess_4852_v1.epd` in
  random order, paired and colour-reversed, no adjudication, no
  tablebases, seed 640070, the runner's `sprt-default` fault policy
  (stop at three engine faults or three time losses, or a rate of 5 per
  1,000 games). Nothing else runs on the host.
  (Clerical correction, 2026-12-06, before any game: first written as
  "fault cap 0", copied from BAS-E66; the dry run resolves the policy
  above from `tools/colosseum/sprt-default.toml`, the run file BAS-E66's
  command also named.)
- **Cap 20,000 pairs**, sized by PLAN §4's drift model (8.3e-6 per game
  per bracket width per nElo from the midpoint): at the tune's read,
  about +3.8 Elo (some +6.6 nElo), the test is expected to stop near
  11,500 pairs; at the frozen prior of +6 Elo, near 7,000; at +2 Elo the
  cap binds first.
- **Pre-game checks**, before the first game, each a hold if it fails:
  release CTest green at the candidate (59 of 59); `test_endgames
  --conversion` 24 of 24; the lazy-exit audit at theta beside the seed's;
  and the C.2.7 endgame bracket at 21,000, 64,000 and 190,000 nodes,
  base and candidate. In the bracket a hard failure
  (`new_rule50_failure`, `engine_anomaly`, `malformed_record`) holds the
  gate for research. Clean-win discards are recorded and handed to the
  standing audit's family read; they hold nothing (C.5 closed with the
  audit as its standing read).
- **The standing endgame audit** (PLAN §2): both arms' games read by
  `tools/diag/endgame_game_audit.py` before the verdict is recorded. A
  family where the candidate discards three or more half points more than
  the base, or a trigger that fires, goes to research first.
- No bound, cap, book, clock or adjudication changes after a game is seen.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-06

- BAS-E69's P8 stands: +6 Elo, 80% band −2 to +15; theta accepted 0.55.
- Given the tune's read since (+3.8 against a null SD of 4.0): H1 inside
  the cap 0.45; H0 0.15; the cap reached unresolved 0.40.
- The standing audit flags a family: 0.15.

#### Registered rule

- **H1 with no hold:** theta is kept; the bake stays; `bench 13`
  3,781,256 becomes the fingerprint; the 53 coordinates are labelled
  fitted (the vector the gate accepts).
- **H0 or the cap:** theta is not kept; the bake is reverted and the head
  stays at 3,525,148; the 53 are labelled tune-held. C.6 closes on that
  record.
- The estimate at a stop is a first-crossing estimate. Never extended or
  re-run on the same pair.

#### PRE-GAME RECORD — append before the first game

Recorded 2026-12-06, before any game.

- **Arms** as registered: the candidate's and the base's manifests are
  clean, their `bench 13` reproduce 3,781,256 and 3,525,148, and their
  SHA-256 are the registered ones. Clang 23.1.6 for both.
- **CTest** at the candidate's source: 59 of 59 (release); the Tune
  build's three option tests pass at theta. `test_endgames --conversion`
  24 of 24.
- **The lazy-exit audit** on C's validation at theta: 34,958 exits, 4
  sign flips, 686 margin crossings (1.96%), largest change 2,003; the
  seed read 36,257, 3, 702 (1.94%) and 1,889 (BAS-E66).
- **The C.2.7 bracket** (`tools/results/c64-gate-bracket/`, 8 workers,
  fixed nodes). Converted of 480 won Cohort positions at 21,000 / 64,000
  / 190,000 nodes: candidate **440 / 456 / 459**, base **443 / 448 /
  457**.
  - No hard failure: the tool's confirmed `new_rule50_failure`,
    `engine_anomaly` and `malformed_record` sets are empty.
  - Three clean-win discards at two of three budgets (the tool's verdict
    BLOCK, exit 2): KBPP-KB/EG0745 (64k, 190k), KNN-KP/EG0455 (21k,
    190k), KR-KN/EG0353 (21k, 64k). By the registered rule they hold
    nothing and go to the standing audit's family read.
  - Provisional, one budget each: 14 clean-win discards and two rule-50
    failures, KNN-KP/EG0458 and KR-KN/EG0331, both at 21,000 only. A
    one-budget failure is the tool's provisional class, not its
    confirmed one; BAS-E66 recorded the same class beside an empty
    confirmed set. They hold nothing and are recorded here.
  - Families where the arms differ (base to candidate, the three
    budgets): KNN-KP 4/4/7 to 4/9/10, KQ-KR 24/23/24 to 24/24/24, KP-KP
    23/23/23 to 24/24/24, KR-KN 20/22/23 to 21/21/23, KRP-KR 20/23/24 to
    21/23/23, KRP-KB 23/23/24 to 22/24/24, KBP-KB 23/23/24 to 21/23/24,
    KBP-KN 23/22/23 to 21/24/23, KBPP-KB 21/22/22 to 20/21/21.
- **The dry run** is accepted
  (`tools/results/colosseum_sprt_c64-gate_20261206_100047.manifest.txt`):
  `[0,3]` at alpha = beta = 0.05, cap 20,000 pairs, `3+0.03` margin 20
  ms, UHO in random order, no adjudication, no tablebases, 15 at once,
  seed 640070. It ran with `-AllowBusyHost` because the bracket's
  engines were still playing; the gate's own command does not.

#### RESULT — append after exposure

Recorded 2026-12-06. The verdict is held: the standing audit flags a
family at the line and a retry trigger fires, so by the registered rule
both go to research before the verdict is recorded.

- **The SPRT accepts H1** at 8,162 pairs (16,324 games, 2 h 44 min):
  LLR +2.95 against +2.94, +4.9 ± 3.0 Elo, +8.8 ± 5.3 nElo (a
  first-crossing estimate). W/D/L 4,374 / 7,808 / 4,142; pentanomial
  [121, 1,935, 3,879, 2,045, 182]. Sixteen post-terminal pairs are kept
  as evidence outside the sample (`tools/results/c64-gate/`).
- **One fault**, a time loss by the candidate (round 5,874, ply 108):
  its search ended at 47 ms and the move arrived at 120 ms, with 61 ms
  charged while its process was not running. A host stall, inside the
  policy (one of three).
- **Search cost** is level: 136,258 against 136,894 nodes a move, 1.95M
  against 1.96M nodes a second, the same 69.8 ms a move.
- **The standing audit** (`endgame_game_audit.py`, both Syzygy sets,
  `tools/results/c64-gate/endgame-audit.{txt,json}`): 10,238 games reach
  seven men; the candidate discards 277 half points, the base 285, and
  neither leaves an undropped draw.
  - **KRPP-KR at the line:** the candidate 17 half points, the base 14,
    in 949 games: three more, the rule's threshold exactly. The split is
    17 of 31; with equal rates a split this uneven or more comes 36% of
    the time. Five of the 949 games hold discards by both arms
    (back-and-forth in one ending). The candidate's 17 are 10 failed
    conversions and 7 defences let go; the base's 14 are 4 and 10.
  - **C.5.3's retry trigger fires** for both arms: pawn and
    opposite-bishop endings lose verdict half points. Pawn endings: the
    candidate 2 (KPP-KPP, KPPP-KP), the base 1 (KPP-KP); opposite
    bishops with pawns (KBPP-KB): 1 each.
  - No other family is three half points worse for the candidate; the
    largest moves the other way are KRP-KR (18 against 25), KNPP-KN (0
    against 4) and KQPP-KQ (8 against 11). No KBN-K game is lost (V5's
    trigger), and C.5.6's trigger, BAS-D25's family read against a
    foreign engine, has no foreign engine here.
- **Against the prediction:** H1 inside the cap (0.45) and the audit
  flagging a family (0.15) both happened.
