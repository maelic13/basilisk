# BAS-E72

**BAS-E72 — C.7.6's gate: the head with the admitted relational forms against the head, release against release; the instrument is the maintainer's choice of three**

- Date / owner / category: registered 2026-12-07 as a design, before any
  instrument, fit or candidate exists; maintainer-run; evaluation, new
  forms. **It runs only if BAS-O26 admits a cluster**, and not before
  the maintainer has chosen its instrument below.
- Base: the head after C.6, `bench 13` 3,781,256.
- Candidate: the head with the admitted families' slots at the values
  C.7.6 fits on corpora C and D, every existing value held
  (`analysis/c72_relational_forms_2026-12-07.md` §4 and §9). Its hash and
  `bench 13` are recorded in the pre-game record.
- Both: clean final-PGO PEXT release builds, one compiler, manifests
  clean.
- Research question: do the admitted relational forms, at their fitted
  values and their cost in time, play better than the head?
- Interacting mechanisms: the terms each family overlaps (the packet's
  §5); the lazy thresholds, fitted to the head's scale; for F1 and F9,
  every margin the search compares a static evaluation with.
- Competing hypotheses: the static gain is real and the search already
  resolves what the table says (BAS-E68's lesson); or the cost in time
  eats a real gain.

#### CONDITIONS

- Colosseum CLI through `tools/colosseum.ps1`, `3+0.03`, margin 20 ms,
  1T, Hash 64, `UHO_Lichess_4852_v1.epd` in random order, paired and
  colour-reversed, no adjudication, no tablebases, seed 720072, the run
  file's fault policy. Nothing else runs on the host.
- **The instrument, one of three, chosen by the maintainer before any
  game** (the packet's §10; the chance each keeps a cluster of a given
  true worth, from `tools/results/c72/gate_options.py`):

  | Option | Longest | True 0 | +2 Elo | +3 | +5 |
  |---|---:|---:|---:|---:|---:|
  | 1. Fixed 8,000 pairs, kept when the 95% lower bound is above 0 | 2.7 h | 5% | 37% | 62% | 95% |
  | 2. SPRT `[0,5]` nElo, cap 10,000 pairs | 3.3 h | 2% | 25% | 51% | 92% |
  | 3. Fixed 6,000 pairs, same rule as 1 | 2.0 h | 5% | 30% | 52% | 88% |

  Research's pick is option 1. `[0,10]` with a cap of 5,000 pairs was
  offered earlier and is not approved. The choice is recorded here as an
  amendment before the candidate is built; no option changes after a
  game.
- **Pre-game checks**, each a hold if it fails:
  - C.7.6's test-split read (the packet's §9): a lower bound at or under
    zero goes to research;
  - `tools/texel/pregame_check.py` on the fit: a band or class losing
    with its whole interval below 0 goes to research;
  - release CTest green at the candidate; `test_endgames --conversion`
    24 of 24; the lazy-exit audit beside the head's;
  - the cost in pooled nodes a second, read with the maintainer's leave:
    over 1.0% goes to research;
  - the C.2.7 endgame bracket, both arms at 21,000, 64,000 and 190,000
    nodes, read as the packet's §11 says.
- **The standing endgame audit** (PLAN §2): both arms' games, before the
  verdict is recorded.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-07

Research's, conditional on an admitted cluster (the packet's §12).

- +3.5 Elo net of its time cost, 80% band −1 to +8.
- Kept under option 1: 0.55.
- The standing audit flags a family against the candidate: 0.15.
- Most likely failure mode: the static gain is real and the search
  already resolved what the table says.

#### Registered rule

- **Fixed match (options 1 and 3):** kept when the one-sided 95% lower
  bound of the Elo estimate, from the match's own pentanomial, is above
  0, with no hold. Otherwise not kept.
- **SPRT (option 2):** kept at H1 with no hold. H0 or the cap: not kept.
- **Kept:** the switch's default flips, the bake stays, its `bench 13`
  becomes the fingerprint, and C.7.7 runs a cycle from the new head.
- **Not kept:** the switch stays off, the head's fingerprint stands, and
  C.7.7 closes without a run.
- A flagged family, or a retry trigger that fires, goes to research
  before the verdict is recorded.
- One run. Never extended, replaced or re-scored.

#### AMENDMENT 1 — 2026-12-08, clerical, before any instrument, fit or candidate

The maintainer chose the instrument on 2026-12-07: **option 1**, a fixed
8,000 pairs, kept when the one-sided 95% lower bound of the Elo estimate
is above 0 with no hold. Options 2 and 3 are not used. The candidate's
families may include F11 to F15 of the packet's Amendment 2.

#### AMENDMENT 2 — 2026-12-08, clerical, after the independent review

- A fixed match in place of the SPRT bracket departs from PLAN §2 rule 5
  and `agents/measurement.md`. The maintainer granted it for this gate
  on 2026-12-07.
- The bound is one-sided 95%. Concurrency is PLAN's rule 7; at 14 the
  match takes about 2.9 hours. C.7.6 prepares the run file.
- The test-split read's bound is the change less 1.645 bootstrap
  standard deviations over starts (2,000 resamples, seed 720027).
- The pre-game check runs once on each corpus's validation.
- The bracket's two-arm reading and its definition of a failure are
  written as an amendment at C.7.4's close if a cluster is admitted.

#### AMENDMENT 3 — 2026-12-08, research, after BAS-O26's screen and its review, before the candidate is built

The packet's Amendments 8 to 10. Substantive only where a hold gains a
line; the gate, its length and its rule do not change.

- **The candidate:** the five admitted tables (F6, F10, F11, F12, F15)
  behind `EVAL_RELATIONAL`, fitted on game results with every existing
  value held, against the head with the option off.
- **The pre-game check's line:** on each corpus's validation the
  candidate's "all" row gains 8.0e-5 or more over the head. Under it
  goes to research.
- **The lazy-exit audit's limit**, on C's validation, where the head
  reads 4 sign flips and 686 margin crossings in 34,958 exits: at most
  10 sign flips, and margin crossings at most 2.9% of the candidate's
  exits. Over either goes to research.
- **The bracket's reading** is the packet's A8.4 as Amendment 10
  restates it: a failure is an `outcome` other than `mated`; a position
  fails at two budgets or more; the holds are an anomaly or a malformed
  record in the candidate, the exact one-sided sign test under 0.05,
  and a clean `fifty_move` or `ply_limit` at two budgets or more where
  the base mates at all three.
- The registered prediction stands as written.

#### AMENDMENT 4 — 2026-12-08, implementation, the cost read made exact, before any timing

The hold is unchanged: a cost over 1.0% goes to research. Research ruled
on 2026-12-08 that it is read before the fit, on the tables at 0, where
both arms search the same tree and the difference is the code's cost
alone. The maintainer's leave for the speed read is from 2026-12-07.

- **Arms:** one source, `854d790`, `EVAL_RELATIONAL` off (the head) and
  on, a pool of four final-PGO PEXT builds each (`tools/nps_pool.ps1`),
  every build at `bench 13` 3,781,256.
- **Read:** `tools/nps_read.ps1 -NoRegression`, all six cycles whatever
  step 1 says (`-Extend -Force`), so that the figure held against 1.0%
  is the six-cycle one. Nothing else runs on the host.
- **The figure** is the estimate of the change over the six cycles; its
  interval is printed beside it and decides nothing. A loss over 1.0% is
  the hold.
- A disturbed read by PROCESS's own rule is repeated once, and that is
  recorded. A read is not repeated for its value.

#### THE COST READ — 2026-12-08: a hold

**The tables at 0 cost 2.07%, 95% interval [1.86%, 2.27%], over the 1.0%.
The work goes to research, and no fit has run.** Read as Amendment 4 says
(`tools/results/c76/nps`, `nps_read.log` beside it).

| Arm | Mean of build medians | The four builds |
|---|---:|---|
| the head, the option off | 2.4090M nodes a second | 2.413, 2.408, 2.408, 2.406 |
| the tables on, every value 0 | 2.3592M | 2.358, 2.357, 2.363, 2.359 |

- About 8.8 ns a node, against A3.4's budget of 5.0 and the build's
  own estimate of 5.4.
- Six cycles, none disturbed; step 1 read the same, 2.04%. The builds of
  an arm agree within 0.3%, and the arms' ranges do not meet.
- Every build benches 3,781,256, so both arms searched the same tree.

#### AMENDMENT 5 — 2026-12-08, research, the ruling on the cost hold, before the rewrite exists

The packet's Amendment 14. The 1.0% line and the candidate's function
do not change.

- **One behaviour-neutral rewrite** of how the tables are summed, with
  the same function proved (the build's ten items, its four broken
  builds, and the served hash at one fixed random vector equal to
  `854d790`'s), and reviewed by the separate session before any timing.
- **One new read** of the rewritten code: the method of Amendment 4,
  the tables at 0 against the head. Its result stands.
- At or under 1.0% the fit runs. Over 1.0% the work stops and goes to
  the maintainer: no second rewrite and no third read.

#### THE SECOND COST READ — 2026-12-08: over the line, and the work stops

**The rewritten tables at 0 cost 2.46%, 95% interval [2.26%, 2.65%], over
the 1.0%.** By Amendment 5 the work stops and goes to the maintainer: no
second rewrite, no third read, and no fit has run. Read as Amendment 4
says (`tools/results/c76/nps-rewrite`, `nps_read_rewrite.log` beside it).

| Arm, `5fa93ad` | Mean of build medians | The four builds |
|---|---:|---|
| the head, the option off | 2.4098M nodes a second | 2.411, 2.411, 2.410, 2.408 |
| the tables on, every value 0 | 2.3506M | 2.348, 2.353, 2.348, 2.354 |

- About 10.5 ns a node, against a budget of 5.0 and 8.8 before the
  rewrite. Six cycles, none disturbed.
- **The rewrite did not help, and the reading is worse than the first.**
  The intervals of the two reads, [1.86%, 2.27%] and [2.26%, 2.65%],
  barely touch. The arms without the tables read alike in both, 2.4090M
  and 2.4098M.
- Fewer table reads a node (5.4 to about 3.8, by the counts) did not buy
  speed, so the count of reads does not explain the cost. What does has
  not been measured: no profile of the rewritten code was taken, by the
  ruling's order.

#### AMENDMENT 6 — 2026-12-08, the maintainer's decision on the cost hold, before any fit or game

Substantive. Both cost reads are over the registered 1.0% (2.07% and,
after one rewrite, 2.46%), and by Amendment 5 the work went to the
maintainer. Asked the same day whether to waive the line for this
cluster and let the gate decide, the maintainer answered **"Run the
gate"**.

- **The cost hold is waived for this cluster, by the maintainer.** No
  other hold changes, and the gate's length and rule do not change.
- **The candidate's code** is the first build's (`854d790`), which read
  2.07%; the rewrite is reverted. Research's ruling: the rewrite was no
  faster.
- **What the waiver costs the gate:** at PLAN's price 2.07% is about 3
  Elo the tables must earn back, against the 1.5 the registered
  prediction assumed. The prediction is not rewritten; on its own
  figures the expected net falls to about +2.
- A kept cluster carries its cost to a speed leaf afterwards.

#### PRE-GAME RECORD — 2026-12-08, before the first game

**Every hold passes, the cost apart, which the maintainer waived
(Amendment 6).** The order is the packet's A8.3, the lines Amendment 3's.

- **The fit.** The first one returned under its check and is not used; the
  second, with the screen's anchors in the tuner (the packet's Amendment
  16), correlates with the stored cluster at 1.0000
  (`tools/results/c76/fit2`). Vector SHA-256 1D64402A…1861.
- **Arms**, both `c44cd86`, clean manifests, Clang 23.1.6, final-PGO PEXT
  release builds by `build_test.ps1`:
  - the candidate, `EVAL_RELATIONAL` on:
    `tools/test_engines/basilisk-c76-cand-c44cd86-pext-pgo.exe`, SHA-256
    93C408653B44FE46D83451B0069841270CFA290F5DBD626A5DF31021B66EC903,
    `bench 13` **3,429,355**, the same as the build without PGO;
  - the base, off: `basilisk-c76-base-c44cd86-pext-pgo.exe`, SHA-256
    BDBBF8E7FF4632090952DD5615C195E267410EC9AF9946D46AE9009648CE76E1,
    `bench 13` **3,781,256**, the head's.
- **The served scores** of the release build are the tuner's on the pooled
  validation (c65869bd5d882adb).
- **The pre-game check**, "all" row against a line of 8.0e-5: +3.00e-4 on
  C's validation, +2.76e-4 on D's. No band or class loses on either
  (`tools/results/c76/pregame-C`, `pregame-D`). Pooled +2.88e-4, which is
  what the screen's stored cluster reads on the same rows (ratio 1.00).
- **The test splits**, claimed once for this vector
  (`read_test_split.py`, `tools/results/c76/test-split`): 394,322 rows of
  49,905 starts, +2.88e-4, standard deviation 3.0e-5, bound **+2.38e-4**.
  C +2.61e-4, D +3.16e-4.
- **CTest** 59 of 59 with the option off and on. The option's arm has its
  own endgame-verdict golden: KRvKR's static misreads are 283 against
  295, and 33 of 20,001 KRvKB positions leave the scale-4 site, 10 for
  the scale of 0 and 23 for the estimate.
  `test_endgames --conversion` 24 of 24.
- **The lazy-exit audit** on C's validation: 35,276 exits, 4 sign flips
  (at most 10), 662 margin crossings, 1.88% (at most 2.9%), the largest
  change 2,004. The head: 34,958, 4, 686 (1.96%) and 2,003.
- **The cost:** 2.07%, over the 1.0%, waived by the maintainer.
- **The bracket** (`tools/results/c76/bracket`), both arms played at all
  three budgets. Converted of 480 at 21,000 / 64,000 / 190,000: candidate
  442 / 453 / 460, base 440 / 456 / 459. Failed at two budgets or more:
  candidate 27, base 26; alone, 5 against 4, one-sided 0.50. No anomaly,
  no malformed record, **no hold**. Two clean `ply_limit` records at one
  budget go to the standing audit's family read with their moves
  (`read.json`): KRP-KB/EG0554 at 21,000 and KQ-KRP/EG0698 at 64,000. The
  base's 21,000 games are BAS-E71's move for move.
- **The dry run** is accepted on an idle host
  (`tools/results/colosseum_match_c76-gate_20261208_194504.manifest.txt`):
  16,000 games, `3+0.03` margin 20 ms, UHO in random order, no
  adjudication, 15 at once, seed 720072.

#### RESULT — appended 2026-12-08, after exposure

- **The match:** 16,000 of 16,000 games, **+1.5 ± 3.1 Elo**. W/D/L 4,330 /
  7,411 / 4,259; pentanomial [191, 1,893, 3,725, 2,036, 155]. No engine
  fault and no time loss; the wrapper's recount of the PGN agrees
  (`tools/results/c76-gate/`; `games.pgn` SHA-256
  7E676DCFABAABE4EE877708D9BFAB18E57CAAFA54410F189D29B018DB2D3F666).
- **The registered bound:** score 0.502219, standard error 0.002278 from
  the pentanomial, so the one-sided 95% lower bound is **−1.06 Elo**, not
  above 0.
- **One match in three stretches,** all with the same command, seed 720072
  and run directory. No stop was made on a result. Manifests are
  `tools/results/colosseum_match_c76-gate_20261208_<time>.manifest.txt`.
  - `194732`: the launch, stopped at 22:04:36 on the maintainer's order.
    Its manifest has no closing line.
  - `222147`: resumed at 13,679 games at 22:21:48, with the resume command
    handed to the maintainer; started by neither agent session. It stopped
    softly after 83 games.
  - `222642`: resumed at 13,762 games at 22:26:43 by the research session,
    on the maintainer's order, and closed at 22:49:16 with exit 0.
  - `194504` and `220459` are dry runs. There is no failed-games record.
- **The cost was paid in the games as measured:** 135,511 against 138,355
  nodes a move, −2.06%; 1.94M against 1.98M nodes a second; 69.8 ms a move
  for both.
- **The standing audit** (`endgame_game_audit.py --candidate`, both Syzygy
  sets, `tools/results/c76-gate/endgame-audit.{txt,json}`) flags no family.
  10,020 games reach seven men. The candidate discards 224 half points, the
  base 213, with 1 undropped draw each.
  - The nearest line against the candidate is KRP-KRP, 8 half points
    against 3 in 7 games (swap 0.0625).
  - The families of the bracket's two records: KQ-KRP 4 against 2 (swap
    0.25); KRP-KB nothing from either arm in 122 games.
  - **C.5.3's retry trigger fires**, and so goes to research first (below).
    Opposite bishops, KBPP-KB: one event each. Pawn endings: the candidate
    1 (KPP-KP), the base 0.
- **Against the prediction.** Research's +3.5 Elo (band −1 to +8) holds the
  estimate in its lower half. After the waiver the expected net was about
  +2 (Amendment 6), close to the +1.5 read. Kept was given 0.55 and did not
  come; an audit flag was given 0.15 and did not come. This instrument
  keeps a cluster truly worth +2 Elo 37% of the time, so the result does
  not show that the tables are worth nothing.

#### RESEARCH READ OF THE TRIGGER — 2026-12-08

Research (Fable), zero games. Ruling: **nothing holds the close and no
leaf is added.** The registered rule already reads not kept. A trigger can
only hold a candidate back, so it cannot change that.

- **The audit** reads as exchangeable arms: the candidate discards 108
  wins and 116 draws, the base 96 and 117. KRP-KRP is over the 0.05 line
  and is not read further.
- **C.5.3's trigger is met as written, and it reads the head again,** as in
  BAS-E70 and BAS-E71. C.5.3's case is not made, and C.5.3 stays closed.
  - Opposite bishops: the candidate in game 10863, a draw to a loss, and
    the base in game 3891, a win to a draw.
  - Pawn endings: the candidate alone, one move in game 13612, a win to a
    draw.
  - That is three events in 16,000 games, against eleven in the two
    earlier gates' 56,324. The rate has not moved.
- The two positions the candidate misplayed are searched afterwards. That
  is evidence for the tables' retry record (H.1), not a condition of this
  close.

**NEUTRAL/INCONCLUSIVE 2026-12-08, not kept.** The bound is not above 0, so
by the registered rule `EVAL_RELATIONAL` stays off and the head stays at
`bench 13` 3,781,256. C.7.6 closes `NO_CHANGE` and C.7.7 closes without a
run. The retry record is H.1's.

#### THE TWO POSITIONS, SEARCHED AFTERWARDS — 2026-12-08

**Neither half point is the tables'.** Both gate arms searched the two
positions the candidate misplayed, each from an empty hash, at the game's
nodes, at 400,000 and at 2,000,000. The candidate holds the half point in
all six of its searches, so H.1's record does not change
(`tools/results/c76/trigger_positions.{py,txt}`; verdicts from Syzygy).

| Position | Nodes | Candidate | Base |
|---|---:|---|---|
| Game 13612, `8/8/8/1pp2K1P/8/k7/8/8 b - - 0 43`; c5c4 was played and draws, only b5b4 wins | 163,920 | b5b4, +395 | b5b4, +388 |
| | 400,000 | b5b4, +485 | b5b4, +445 |
| | 2,000,000 | b5b4, +436 | b5b4, +479 |
| Game 10863, `8/7B/3k4/3pp3/1b6/8/4K3/8 w - - 2 38`; e2d3 was played and loses, five moves draw | 90,907 | e2e3 draws, −168 | **e2d3 loses**, −250 |
| | 400,000 | e2e3 draws, −238 | e2f3 draws, −191 |
| | 2,000,000 | e2e3 draws, −460 | h7d3 draws, −390 |

- The only losing move in the twelve searches is the base's, the same
  e2d3, at the game's nodes.
- The games' moves came from a hash filled by the game, which these
  searches do not reproduce.
