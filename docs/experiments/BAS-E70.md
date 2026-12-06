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

#### RESEARCH READ AND RULING — 2026-12-06

**Ruling: no hold; theta is kept.** By the registered rule H1 stands:
the bake stays, `bench 13` 3,781,256 is the fingerprint and the 53
coordinates are labelled fitted. The KRPP-KR line is what exchangeable
arms give at this sample, and theta gives it no mechanism. C.5.3's
trigger reads the head, not theta.

Zero games. The scripts, the probe's source and its outputs are in
`tools/results/c64-gate/research-read/` (`SHA256SUMS` there).

- **The instrument.** The release binaries print no static evaluation,
  so the read is `Evaluator::rebuild_record` in a probe compiled from
  each arm's `src/` (`69fd194` and `bb522d9`, the manifests' sources;
  Clang 23.1.6, `-O2`). Each probe's 53 compiled constants equal the
  seed and the theta columns of
  `tools/results/c64-spsa/constants-analysis.txt`. The counts are from
  the gate's PGN through the audit's own walker, which reproduces the
  stored report (16,324 games, 562 events, the KRPP-KR row).
- **What theta does to KRPP-KR.** It acts on every position, as one
  nearly uniform rescale.
  - Of the 31 discard positions, 6 have the mover in check, where the
    search takes no static evaluation. At the other 25 both arms read
    phase 0, a silent endgame layer, no lazy exit and the mate drive
    on at the same 22. The general scale factor is 50 of 64 in the
    base and 52 in the candidate at all 25 (`EvalSfDefaultBase` and
    `EvalSfDefaultPawn` at two pawns), and the complexity gives the
    pawn-up side 8 or 9 units more (`EvalCxOffset`, `EvalCxPawns`,
    `EvalCxPassed`). The pawn-up side's value rises 7 to 25 cp on 114
    to 520: by 2% to 9%, 5% at the median.
  - At all 13,961 distinct KRPP-KR positions of the gate's games not
    in check: the factor is 50 and 52 at every one, the phase 0 and
    the layer silent at every one in both arms, and no value changes
    sign. The pawn-up side's value is 1.047 times the base's at the
    median (1.035 to 1.065 from the 5th to the 95th percentile, over
    the 13,877 positions the base scores at 100 or more). The king
    family differs by 5 units on average and 17 at most (king
    danger's queenless subtraction, 1097 to 1002). The second lazy
    exit is taken at 1,627 positions against 1,436, and the mate
    drive's 200 cp gate differs at 62.
  - Against the tables: won positions average 530 in the base and 555
    in the candidate, drawn ones 312 and 328. A won position outscores
    a drawn one with probability 0.793 and 0.794.
  - Not reaching the family: the phase limits (its 2,552 of non-pawn
    material is under both endgame limits), the space threshold, the
    pawnless steps, the opposite-bishop and queen factors, and the
    rooks' one-flank factor, which needs a majority of at most one
    pawn.
  - The neighbours move the same way: KRP-KR's factor is 43 and 45 at
    9,313 of its 9,476 positions (1.053 at the median where the layer
    is silent; won against drawn 0.884 in both), and a pawn ending's
    with two pawns 50 and 52. No border of the family moved against
    it.
  - A static read cannot exclude a search effect of a score 5% larger
    against fixed pruning margins. The counts below read that.
- **The counts, with exposure.**
  - The candidate held the pawn-up side at a tablebase win more
    often: 409 games against 343, and 4,335 winning plies to move
    against 3,196. Its 10 failed conversions are in 8 games (three in
    game 7829, where the base twice handed the win back), the base's 4
    in 4. Games with one: 8 of 409 against 4 of 343 (Fisher,
    two-sided, 0.56). Per 1,000 winning plies: 2.31 against 1.25
    (one-sided 0.22 at that exposure; at equal exposure 0.09
    one-sided and 0.18 two-sided).
  - Defences let go per 1,000 drawn plies to move: 11.4 (7 in 616)
    against 11.2 (10 in 896). The same rate; the base defended more.
  - By result, games that enter KRPP-KR end 9 half points under their
    entry verdict for the candidate (6 won entries drawn, 3 drawn
    entries lost) and 13 for the base (4 and 9).
  - All 14 failed conversions, both arms', were played at a score of
    +227 to +758 by the mover. They are wrong moves in positions the
    evaluation already calls won: only-move precision, BAS-D25's
    kind, which no scale repairs.
  - **The line's false-alarm rate.** 49 families hold a discard. With
    the arms' labels swapped game by game (20,000 draws, seed 640070),
    KRPP-KR reads three or more against the candidate in 33% of
    draws, and at least one family does in 89% (1.9 families on
    average). Here one family does, and three read three or more
    against the base (KRP-KR, KNPP-KN and KQPP-KQ). Rook against
    rook, every family together: 140 half points against 142.
- **C.5.3's retry trigger** fires as written and holds nothing here.
  - Both arms fire it, and the base is the head before the bake:
    reverting theta would leave it firing.
  - At the five positions the layer is silent and no flag differs
    between the arms. The factors are 50 and 52 in KPP-KP and KPP-KPP,
    57 and 59 in KPPP-KP, and 26 and 25 in both opposite-bishop
    positions (`EvalSfOcbAloneBase` 144 to 139): 3 to 20 cp on 89 to
    384.
  - Four of the five were played at a winning score (252, 475, 525
    and 594), the fifth at 0 from a won position at depth 21. Wrong
    moves again, not a wrong scale. The rate: 3 half points in 1,930
    games that reach a pawn ending, 2 in 605 that reach opposite
    bishops.
  - The trigger's other clause did not fire: no scale factor improved
    C.6.3's loss column or passed the tune's line (the largest z is
    `EvalSfOcbAlonePasser`'s +2.18 against 3.30).
  - So C.5.3's question may be proposed again, and these five do not
    make its case. C.7.1's gate is read by the same audit and says
    whether the classes lose again; whether the five positions enter
    C.7.2's design is the maintainer's call. No leaf is added.
- **What would change the ruling:** KRPP-KR conversions failing again
  at this rate against a fixed base. The standing audit reads the
  family on C.7.1's gate; this gate's rates are 2.3 and 1.3 per 1,000
  winning plies. `endgame_budget_bracket.py` on won KRPP-KR positions
  from these games, both binaries at fixed nodes, would separate the
  arms directly (the C.2.7 cohort holds no KRPP-KR position). Not
  run: the read was asked static.
- **Calibration:** the frozen 0.15 for a flagged family was far too
  low. A fixed line of three half points flags some family in about
  nine gates of ten at this sample.
- **The line after this gate** (maintainer, 2026-12-06; PLAN C.5.7):
  the audit flags a family against the candidate at a swap
  probability under 0.05, a game the unit. On these games the tool
  flags none (KRPP-KR 0.32; the smallest is KNPP-KN's 0.06, against
  the base), and some family in 16% of draws with the labels swapped
  (100,000 draws, seed 640070; the old line 89%).
  `tools/results/c64-gate/research-read/endgame-audit-swap.{txt,json}`.

**ACCEPTED 2026-12-06.** H1 with no hold: theta is kept, `bench 13`
is 3,781,256, and the 53 coordinates are fitted.
