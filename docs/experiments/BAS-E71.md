# BAS-E71

**BAS-E71 — C.7.1's gate: the second cycle's refit against the head, SPRT `[0,3]`, release against release**

- Date / owner / category: registered 2026-12-06, before corpus D
  exists and before any fit or game; agent-run with the maintainer's
  leave (2026-12-06); evaluation, parameter fit.
- Base: the head, `373d3fa` (built at `a98869d`, the same source),
  `bench 13` 3,781,256:
  `tools/test_engines/basilisk-c71-corpusD-a98869d-pext-pgo.exe`, SHA-256
  024D6751BD79A3E7641FAB258D0AA1E5B8972A1DC11DC0927374AAC95DBFADF2, the
  engine that played corpus D.
- Candidate: BAS-O24's refit baked into `src/eval_rb_params.h` in its
  own engine commit, built by `tools/build_test.ps1 -Flavor Release`;
  its SHA-256 and `bench 13` are recorded in the pre-game record before
  any game.
- Both: clean final-PGO PEXT release builds, the same Clang (23.1.6),
  manifests clean.
- Research question: does the head's evaluation, refitted on its own
  games, play better than the head?
- Interacting mechanisms: every linear slot; C.6's 53 tuned constants,
  which the refit holds (BAS-O24); the lazy thresholds, fitted to the
  head's score scale, which the frozen K and the re-levelled material
  keep; the search's margins.
- Competing hypotheses: a second pass gains little, since R was fitted
  on games of a nearby function; or C.6 moved the linear optimum and
  the refit picks it up (the parent's 2026-12-04 decision).

#### CONDITIONS

- **The instrument:** SPRT `[0,3]` nElo, alpha = beta = 0.05. Colosseum
  CLI `sprt` through `tools/colosseum.ps1` (run file
  `tools/colosseum/sprt-default.toml`), `3+0.03`, margin 20 ms, 1T, Hash
  64, `UHO_Lichess_4852_v1.epd` in random order, paired and
  colour-reversed, no adjudication, no tablebases, seed 710071, the run
  file's fault policy (stop at three engine faults or three time losses,
  or a rate of 5 per 1,000 games). Nothing else runs on the host.
- **Cap 20,000 pairs**, by PLAN §4's drift model: at the prediction's
  +5 Elo (about +9 nElo) the test is expected to stop near 8,000 pairs,
  as BAS-E70 did at +4.9; at +2 Elo the cap binds first.
- **Pre-game checks**, before the first game, each a hold if it fails:
  - BAS-O24's pre-game check (`tools/texel/pregame_check.py --run`): a
    phase band or ending class losing with its whole interval below 0
    goes to research first;
  - release CTest green at the candidate; `test_endgames --conversion`
    24 of 24;
  - the lazy-exit audit at the candidate beside the head's;
  - the C.2.7 endgame bracket at 21,000, 64,000 and 190,000 nodes, base
    and candidate. A hard failure (`new_rule50_failure`,
    `engine_anomaly`, `malformed_record`) holds the gate for research;
    clean-win discards are recorded and go to the standing audit's
    family read.
- **The standing endgame audit** (PLAN §2): both arms' games read by
  `tools/diag/endgame_game_audit.py` before the verdict is recorded. A
  family where the candidate discards three or more half points more
  than the base, or a trigger that fires, goes to research first.
- No bound, cap, book, clock or adjudication changes after a game is
  seen.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-06

Implementation's (Opus), before corpus D or any fit exists.

- The refit gains +5 Elo, 80% band −2 to +12: BAS-E66's first cycle
  read +14.3 (first-crossing), and refit cycles diminish (Rarog +11.0,
  then +6.7).
- H1 inside the cap 0.5; H0 0.2; the cap reached unresolved 0.3.
- The standing audit flags a family: 0.2 (BAS-E70's KRPP-KR line came
  at the threshold between exchangeable arms).

#### Registered rule

- **H1 with no hold:** the refit is kept; its bake stays and its
  `bench 13` becomes the fingerprint; D's test split is claimed once
  for it and reported. C.7.5 then runs a further cycle.
- **H0 or the cap:** the refit is not kept; the bake is reverted and the
  head stays at 3,781,256. D's test split stays unclaimed.
- The estimate at a stop is a first-crossing estimate. Never extended or
  re-run on the same pair.

#### AMENDMENT 1 — 2026-12-06, research (Fable), before any fit or game

Recorded by implementation from research's ruling.

- **The cap: 30,000 pairs, if the maintainer grants it before the first
  game; otherwise 20,000 stands.** PLAN §4's drift model at this clock
  (about 1.77 nElo an Elo): +3 Elo stops near 15,600 pairs, +2 Elo near
  28,800, and at 0 Elo H0 needs about 39,400. At 20,000 about half of
  research's prior ends unresolved, which the cycle rule reads as a
  stop. 30,000 pairs is about 10 h at C.6.4's rate (99.5 games a minute)
  against 6.7 h. At 20,000, a true +2 is likelier unresolved than
  accepted. The cap in force is written in the pre-game record before
  the first game.
- **At the cap:** not baked, recorded unresolved; C.7.4's whole-surface
  fit on C and D is the retry, and C.7.5 does not run on it.
- **The test split:** D's is not claimed at the close, whatever the
  verdict (BAS-O24, Amendment 1). This replaces the claim in the
  registered rule's first item.
- Everything else stands: bounds, clock, book, seed 710071, the
  pre-game checks, and the standing audit at C.5.7's swap line.

**Research's prediction, frozen 2026-12-06** (implementation's above
stands beside it): +3 Elo, 80% band −2 to +9; structure says +1 to +2,
since D replaces C's sampling noise rather than adding rows, and
research's +4 for the first cycle read +14.3, so it shades up. At cap
30,000: H1 0.50, H0 0.15, the cap 0.35. At cap 20,000: H1 0.42, H0
0.08, the cap 0.50. The standing audit flags a family against the
candidate: 0.18.

#### PRE-GAME RECORD — append before the first game

Recorded 2026-12-07, before any game. **The gate is held for research:
the bracket has a hard failure.**

- **Arms.** The candidate is `09b6a64`'s bake (BAS-O24's refit), built
  at `4080325` (its golden regenerated in its own commit):
  `tools/test_engines/basilisk-c71-cand-4080325-pext-pgo.exe`, SHA-256
  2F8B22DBD4F42D2263B340665DFFC1AC1DC36835A68827C0C5A3B9C046DFC4B7,
  `bench 13` **3,473,672**. The base is as registered, 3,781,256. Both
  manifests clean, Clang 23.1.6.
- **The cap in force: 20,000 pairs.** The maintainer has not granted
  30,000 (Amendment 1).
- **BAS-O24's pre-game check passes** (`tools/results/c71/pregame/`): no
  phase band or ending class loses.
- **CTest** at the candidate: 59 of 59 (release), after the
  endgame-verdict golden moved with the weights (KRvKR's static misreads
  295 to 288; one KRvKB row from the estimate to the scale-4 site).
  `test_endgames --conversion` 24 of 24.
- **The lazy-exit audit** on C's validation: the candidate 34,772 exits,
  3 sign flips, 689 margin crossings (1.98%), largest change 1,999; the
  base 34,958, 4, 686 (1.96%) and 2,003, the same as BAS-E70's theta.
- **The C.2.7 bracket** (`tools/results/c71/bracket/`, fixed nodes).
  The base's 21,000-node run, replayed, is identical family by family to
  BAS-E70's candidate (the same source), so its 64,000 and 190,000 runs
  are reused (`base/PROVENANCE.txt`). Converted of 480 at 21,000 /
  64,000 / 190,000: candidate **439 / 448 / 458**, base **440 / 456 /
  459**.
  - **Hard failure:** `new_rule50_failure` KR-KN/EG0338
    (`8/8/8/8/n7/8/3R4/2K3k1 w`, DTZ 36) at 21,000 and 190,000: the
    candidate reaches the fifty-move draw at ply 99 both times and mates
    at 64,000; the base mates at 21,000 (after a discard at ply 2) and
    at 190,000, and at 64,000 discards at ply 0 and ends in
    insufficient material, as BAS-E70's bracket recorded for the head.
    By the registered rule the gate is held for research.
  - Clean-win discards at a majority of budgets (BLOCK, exit 2):
    KP-KP/EG0663 (`8/8/8/p7/4P3/8/8/5K1k w`, DTZ 3) at all three, ending
    in insufficient material by ply 11 at 21,000 and 64,000, where the
    base mates every time; KBP-KN/EG0613 (64,000, 190,000); KNN-KP/EG0457
    (64,000, 190,000).
  - Provisional, one budget each: 21 clean-win discards and one rule-50
    failure (KQ-KR/EG0433 at 21,000).
  - Families where the arms differ (base to candidate): KP-KP 24/24/24
    to 21/23/23, KQ-KR 24/24/24 to 21/23/24, KRP-KR 21/23/23 to
    21/21/23, KNN-KP 4/9/10 to 5/7/10, KBP-KN 21/24/23 to 22/22/23,
    KR-KN 21/21/23 to 22/23/22, KR-KP and KR-KB 24/24/24 to 23/24/24,
    KRP-KB 22/24/24 to 23/23/23, KBP-KB 21/23/24 to 22/23/23, KQ-KRP
    22/23/23 to 23/22/24, KBPP-KB 20/21/21 to 21/21/23.
- **The dry run** is accepted
  (`tools/results/colosseum_sprt_c71-gate_20261207_053423.manifest.txt`),
  with `-AllowBusyHost` because the bracket was playing: `[0,3]`, cap
  20,000 pairs, `3+0.03` margin 20 ms, UHO, no adjudication, 15 at
  once, seed 710071.

#### RESEARCH READ OF THE HOLD — 2026-12-07, before any game

Research (Fable) ran zero games; its reads are in
`tools/results/c71/research-bracket/` (`SHA256SUMS` there). Ruling:
**the hold is cleared, and the SPRT runs as registered at the cap in
force (20,000)**. Neither held position shows a defect of the refit's
evaluation.

- **KR-KN/EG0338** is a rule-50 failure by how the drawn game ended,
  not in substance. The candidate held a won position to move for five
  plies, the last at ply 8, then discarded the win with one rook move
  (ply 4 at 21,000, ply 8 at 190,000; only-move positions at DTZ 36).
  The remaining 91 plies are a tablebase draw, which in KR-KN ends at the
  fifty-move rule unless the rook goes. The base discards the same
  position at two of three budgets. The family converts as often (base
  21/21/23, candidate 22/23/22). Fifty-move endings over the cohort are
  2/0/0 against 2/0/1.
- **KP-KP/EG0663** is one search event counted at three budgets. Only Ke2
  and Ke1 win; e5 draws, since a1=Q comes with check.
  - Asked for Ke2 alone, the candidate scores it +607 at 21,000 nodes.
  - In the free search, iterations 9 to 11 keep e5 at 0 and end at node
    5,007. Iteration 12 runs to node 362,368 and ends with Ke2 at a won
    score.
  - All three budgets stop inside that iteration, and a stopped
    iteration is discarded (`src/search_worker.cpp:718`). The base's
    search turns to Ke2 at depth 9 (node 12,564), before its first
    budget.
  - Implementation reproduced the turn: at 21,000 nodes the last
    completed iteration is depth 11 at node 5,007 with e5 at 0, and at
    400,000 nodes the candidate plays Ke2 (Hash 16).
  - The other two KP-KP failures (EG0654, EG0669) are 21,000-only.
- **The bracket as a whole** reads as exchangeable arms. Converted
  cells: candidate 1,345 of 1,440, base 1,355; R had 1,348 and the
  shipped vector 1,346 in BAS-E66. Cells where one arm fails and the
  other converts: candidate 36, base 26. Positions failed at two
  budgets or more: candidate 6, base 3 (KNN-KP/EG0460, KNN-KP/EG0468,
  KRP-KR/EG0501), which the one-sided veto log does not print.
- **In force:** the standing audit reads the games before the verdict.
  Either of the following goes to research first:
  - a pawn-ending or KR-KN family against the candidate at C.5.7's
    swap line (under 0.05);
  - C.5.3's trigger firing for the candidate and not for the base.

  Research's expectation, frozen now: no pawn-ending flag against the
  candidate, 0.8. The three majority clean-win discards go to the
  audit's family read.

#### RESULT — append after exposure

Recorded 2026-12-07.

- **The SPRT reaches its cap unresolved:** 20,000 pairs (40,000 games,
  6 h 39 min of play), LLR −2.30 in [−2.94, +2.94], −0.5 ± 1.9 Elo,
  −0.8 ± 3.4 nElo. W/D/L 10,426 / 19,095 / 10,479; pentanomial [395,
  4,811, 9,643, 4,754, 397]. No engine fault and no time loss
  (`tools/results/c71-gate/`; `games.pgn` SHA-256
  d643f368d03eacfe1bd33ff5a975ac065000fde10848b5cef7614fcaa3cbebc6).
- **One stop and resume.** At 16,320 checkpointed games the agent's run
  was stopped at the maintainer's request, and the maintainer resumed it
  in their own console from the checkpoint: the same command, seed and
  run directory. Nothing registered changed. The four `EngineCrash` files
  in `failed-games` are the games the stop killed; none is in the sample.
- **Search cost** is level: 137,207 against 137,773 nodes a move, 1.96M
  against 1.97M nodes a second, 69.9 against 69.8 ms a move.
- **The standing audit** (`endgame_game_audit.py --candidate`, both
  Syzygy sets, `tools/results/c71-gate/endgame-audit.{txt,json}`) flags
  no family. 25,064 games reach seven men; the candidate discards 618
  half points, the base 643, with 1 and 2 undropped draws.
  - The nearest line against the candidate is KRP-KR, 29 half points
    against 21 (swap 0.067).
  - KR-KN, named in the hold's ruling: 2 against 1 (swap 0.5).
  - KRPP-KR, which BAS-E70's ruling asked this gate to read again: 57
    against 57. Failed conversions per 1,000 winning plies to move are
    3.2 (28 in 8,857) against 3.2 (30 in 9,258), so BAS-E70's 2.3
    against 1.3 does not repeat.
  - **C.5.3's retry trigger fires**, and so goes to research first
    (below). Opposite bishops, all KBPP-KB: the candidate 3, the base 2.
    Pawn endings: the candidate 1 (KPP-KP, one game of 972), the base 0.
- **How much the refit changed.** 1,021 of the header's 1,450 values
  move, by 2 at the median and 6 at most, in units where a pawn is 138
  and 234. The validation loss fell by 0.057% (BAS-O24).
- **Against the predictions.** Implementation's +5 Elo (band −2 to +12)
  and research's +3 (band −2 to +9) are both above the interval's top
  (+1.4); both bands hold the estimate near their lower end. The cap
  unresolved was 0.3 and 0.50. An audit flag (0.2 and 0.18) did not come,
  and neither did a pawn-ending flag (research's 0.8 against one).
- **The gate's size.** It was sized at +5 Elo. With no difference between
  the arms `[0,3]` needs about 39,400 pairs to reach H0 (Amendment 1), so
  a null could only run to the cap. The maintainer asks for a shorter
  gate next time (2026-12-07).

#### RESEARCH READ OF THE TRIGGER — 2026-12-07

Research (Fable), zero games. Ruling: **nothing holds the close and no
leaf is added.**

- **The audit** reads as exchangeable arms: the candidate discards 306
  wins and 312 draws, the base 272 and 371. KRP-KR's excess is above the
  line, and on the defending side (draws discarded 18 against 8, wins 11
  against 13).
- **C.5.3's trigger is met, and it is the head's again**, as in BAS-E70.
  It does not make C.5.3's case, and C.5.3 stays closed. The two gates
  since it closed hold eleven such positions in 56,324 games.
  - Opposite bishops: five events in three games, all KBPP-KB. Game
    16343 holds three of them, where the arms hand the win back and
    forth. By game the candidate is short 2 half points and the base 1,
    in 1,447 games that reach the class.
  - Pawn endings, the candidate alone: one move, in game 26570 at
    `3k4/8/4K2P/3P4/8/6p1/8/8 b`, where only g3g2 draws. From an empty
    hash both arms play g3g2 at the game's 106,567 nodes, at 400,000 and
    at 2,000,000, and both score it between −271 and −482. They read the
    drawn queen ending behind it as lost. So the candidate chose between
    two lines it read as lost: one move's chance, not a property of the
    refit (`tools/results/c71/research-gate/`, `SHA256SUMS` there).
- **No extension.** At this drift about 11,000 more games would most
  likely read H0, and H0 and the cap have the same consequence.
- **The retry.** Amendment 1 names C.7.4's whole-surface fit on C and D.
  Research no longer confirms that clause: whether C.7.4 frees the whole
  surface or holds the head's values where the new forms do not overlap
  is C.7.2's design question. This gate is evidence on it.

**NEUTRAL/INCONCLUSIVE 2026-12-07.** The cap is reached unresolved, so by
Amendment 1 the refit is not kept. `09b6a64` and `4080325` are reverted
(`a5ac65d`, `ce5a91a`): `src/` and `tests/` are those of `a98869d`,
`bench 13` is 3,781,256 again and CTest passes 59 of 59. D's test split is
not claimed.
