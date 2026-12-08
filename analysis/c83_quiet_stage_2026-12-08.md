# C.8.3 — what can the quiet stage stop doing, and is it worth a gate?

- State / class: `RESEARCH`, `R3`. Proposed close: a conditional
  `READY_FOR_IMPLEMENTATION` for C.8.4 (section 8).
- Owner / date: research, 2026-12-08, on the head after C.7 (`bench 13`
  3,781,256). Zero games. Nothing was built, run or measured for this
  packet: every figure is C.4.5's, or arithmetic on its count files.
- Decision needed: the independent review of this design; then the
  maintainer's choice of gate instrument (section 10) before any game.

**Recommendation.** Count before building: have C.8.4's first ticket count,
on the head and with no game, how many quiet stages two killers and a
countermove would have answered, and build the refutation stage only if
that count shows 3% of the node or more. My estimate sits on that line
(3.0%, 80% band 1.2 to 5.0), so a build ordered today would be a coin
toss the count can settle in two minutes of one core.

Claims are labelled **evidence**, **inference**, **hypothesis** or
**decision** where the kind is not plain from the sentence.

## 1. Known evidence

### 1.1 What was read

- Basilisk's source at the head: `src/move_picker_core.h/.cpp`,
  `src/search_kernel_core.cpp` (the node entry, the table cutoff, the move
  loop), `src/search_history_core.cpp`, `src/history_core.h/.cpp`,
  `src/search_types.h`, `src/board.cpp` (`is_legal`),
  `tests/test_move_picker_core.cpp`. The search files are unchanged since
  `47aa69e`, the source C.4.5 counted; only `src/eval.cpp` moved.
- `analysis/c45_node_split_2026-12-02.md` §9, §13, §14 and §18, with its
  kept files: `tools/results/c45/session/counts-basilisk.json`,
  `counts-sf16.json`, `split.txt`, and the two counting patches.
- `analysis/rarog_import_2026-11-30.md` §3.3 and §5 D;
  `analysis/b88_speed_packet_2026-11-15.md` §1.2 and §7;
  `analysis/search_programme_2026-10-06.md` §3.6, §6 and §18 to §19;
  `analysis/b20_architecture_review_2026-10-10.md` §5.10.
- `docs/DESIGN.md`, `docs/EXPERIMENTS.md` and its retry map, PLAN's C.8
  lead, C.8.3, C.8.4 and H.2.
- Stockfish 16 at `68e1e9b3` in the local clone `D:/code/stockfish`:
  `movepick.cpp` (the stages) and `search.cpp` (where killers and the
  countermove are cleared, stored and read). Read for mechanism; the
  design below is written from Basilisk's code.
- Triumviratus, the pinned copy: its search keeps killer and countermove
  memories only as features of a data build ("classic ideas the search does
  not use"); an older state gained +12.15 ± 5.97 (3,290 games at 16+0.16)
  from clearing the child ply's killers at every node. Priors only.
- Rarog: not read. The import packet's §3.3 is the only Rarog input.

### 1.2 The defect, in Basilisk's own numbers

**Evidence**, all from C.4.5 (game cohort, 1,000 positions at 150,000
nodes, one thread; a node is a made move; the corrected reading). The
counts are of the head before C.6's constants; the search has not changed.

- The quiet stage is 73.1 ns of a 378.7 ns node, 19.3%: the score 34.7,
  the quiets' part of the sort 14.4, of generation 24.0.
- 4.62 quiets a node are scored and 1.31 delivered. A scored quiet costs
  7.5 ns to score, 3.1 to sort and 5.2 to generate (24.0 over 4.62):
  **15.8 ns for a quiet of a stage that need not have run**.
- What ended the 0.221 interior stages a node:

| The stage ended because | Stages a node | Scored | Delivered | ns a stage | ns a node |
|---|---:|---:|---:|---:|---:|
| the list ran out | 0.0457 | 11.5 | 11.5 | 182 | 8.3 |
| the count rule stopped it | 0.0981 | 24.7 | 6.6 | 391 | 38.3 |
| the node returned (a cutoff) | 0.0775 | 20.5 | 1.5 | 323 | 25.0 |

- Of the cutoff stages, 0.0610 a node cut on the first quiet delivered,
  0.0086 on the second, 0.0053 on the third or fourth.
- Of the count-rule stages, 0.0074 a node delivered one quiet, 0.0186 two,
  0.0204 three or four, 0.0271 five to eight, 0.0247 more.
- Of 1.293 quiets a node delivered to the interior loop, 0.589 are made
  and 0.703 pruned first: futility 0.565, the exchange test 0.113, the
  continuation rule 0.026. Each was fetched (9.6 ns) and tested for check
  (9.2 ns) before it was dropped: 14.8 ns, 3.9%.
- A legality test of a stored move costs 12.4 ns here (0.19 a node, the
  table move's), against Stockfish's 4.0.

**Inference.** The two kinds of waste are not alike. A stage the list
ends is all needed work. A stage a cutoff ends is needed only for the one
move that cut. A stage the count rule ends after one to three quiets is
needed only for those quiets. The last two are the part a stored move can
answer: up to 25.0 ns and about 14 ns a node.

### 1.3 What the code does today

- **Stages** (`CoreMovePicker::next`): the table move; good captures;
  quiet generation, scoring and the partial sort (`QuietInit`); good
  quiets; the captures set aside; the remaining quiets. In check the same
  stages deliver the legal evasions. Generation is legal.
- **The count rule** is in the move loop (`search_one`, "Count pruning"):
  once `move_count >= (4 + depth²) / (2 − improving)` it calls
  `picker.skip_quiets()`. It needs a move already searched, a node that is
  not the root, a best score above a tablebase loss and a side with a
  piece. A stage entered after the skip generates nothing.
- The rule fires on the move being fetched, which is still tested and may
  be searched. At depth 1 and not improving the limit is 2: the second
  move fetched sets the skip, whatever it is.
- **Futility** prunes one quiet and goes on. No rule but the count ends
  the stage.
- **Every delivered quiet is tested for check** before any pruning rule:
  `move_gives_check()` chooses between the capture-and-check branch and
  the quiet branch. Nothing else in the loop reads it.
- **The quiet score** reads seven tables (main, pawn, continuation 1, 2,
  3, 4 and 6 plies back), a check bonus behind an exchange test, the
  threat maps and the low-ply table.
- **No killers and no countermove.** Basilisk had both until B.2 and
  dropped them with the cluster, without a gate of their own
  (`search_programme_2026-10-06.md` §6: "no standalone evidence; absent in
  the donor").

### 1.4 The donors

- **Stockfish 16** (**evidence**, its counts on the same cohort): a
  refutation stage between good captures and quiet generation delivers
  0.139 refutations a node; it generates quiets 0.124 times a node and
  scores 3.16; its upkeep and stage cost 0.6 ns a node. It tries killer 1,
  killer 2, then the countermove unless it equals a killer; each must be
  non-capturing and pseudo-legal; the quiet stage skips the three. It
  clears the killers two plies down at every node, stores at every node
  with a quiet best move and at a table cutoff by a quiet move, and
  delivers refutations even after its count rule fired.
- **Stockfish 19 and Triumviratus** have neither. Basilisk's search is
  shaped on Stockfish 19's, whose histories were fitted without them.
  Why Stockfish removed them, and on what measurement, could not be read:
  the local clone is shallow. **Hypothesis**, from memory and unverified:
  the removals passed as simplifications, so in that search the order
  killers gave was worth nothing either way.
- **Inference.** In a network engine the stage's time is a small share
  of the node, so a neutral order leaves nothing to gain. Here the stage
  is 19% of the node. The donor's verdict on order may transfer; its
  verdict on time does not.

### 1.5 The ledger

- No entry closes killers, a countermove or a refutation stage, and the
  retry map holds none. B.2 dropped them inside a cluster.
- B.8.8 §7 closed "scoring fewer quiets" as "a behaviour change, Phase H".
  C.4.5's 3% line moved it here on 2026-12-03 by the maintainer's
  decision. This packet is that retry.
- H.2 holds "quiet checks after the skip". This design does not touch it.
- H.4 holds C.4.5's exact candidate X1, the check test from check squares.

## 2. Unknowns and hypotheses

Why does Basilisk spend 73 ns where Stockfish 16 spends 41?

- **E1.** It runs the stage more often, for want of a refutation stage
  (C.4.5's reading: 0.243 generations a node against 0.124).
- **E2.** A scored quiet costs 7.5 ns against 3.0: seven tables, the check
  bonus's exchange test. These are C.4.5's trades M2 to M5, which the
  maintainer decided not to price; C.8.5 has them as input.
- **E3.** A generation costs 35.7 ns against 21.6. An exact item, not
  listed by C.4.5.
- Not a cause: the share never delivered is 72% here and 73% there.

**A limit of E1's evidence, found in this read.** C.4.5 §9.1 compares
unlike counts. Basilisk's 0.221 interior stages include its in-check
nodes, whose quiets are evasions; Stockfish's 0.124 quiet generations
exclude its evasion stage (0.080 a node, quiescence included). Like for
like the gap is smaller than "32% against 20%" by an unknown amount;
0.06 to 0.07 stages a node is my guess, not 0.10.

For this leaf:

- **H (leading).** A killer or countermove tried before generation
  answers enough stages (those a cutoff ends, and those the count rule
  ends within the stored moves) to save 3% of the node or more, and the
  changed order costs less than that buys.
- **C1.** Basilisk's histories already put the cutting move first, and
  it changes too often between siblings for a stored move to hit: few
  stages answered.
- **C2.** Enough stages are answered, but the legality test at 12.4 ns
  and the moves tried in vain eat the saving.
- **C3.** The time is saved, and the order costs it back: the stack was
  fitted without refutations, and they take places under the count rule
  and in late-move reduction from history's choices.

No number read so far separates H from C1 or C2. That is why the first
ticket is a count.

## 3. The four questions

1. **What mechanism should produce strength?** A quiet move that just
   refuted the same enemy move (the countermove) or a sibling position at
   the same ply (a killer) often refutes here too. Tried before quiets
   exist, it lets the node return, or lets the count rule close the
   stage, without generating, scoring and sorting some twenty quiets. The
   strength is time. I expect nothing from the order itself.
2. **What interacts with it?** Section 5, with file and symbol.
3. **What invariants must stay true?** A stored move carries no
   guarantee, like the table's `move16` (DESIGN §3): it is proved legal
   here before it is played. Every legal move is delivered at most once,
   and exactly once when the stage is not skipped. `skip_quiets()` still
   ends all quiet delivery. One thread's state only. A search at one
   thread is deterministic. Mate, table and rule-50 semantics are not
   touched: no score is stored or returned by the mechanism.
4. **What would falsify it?** Section 6's count under its line, before
   any engine code; section 6's count on the build; the gate's rule.

## 4. Candidate forms, priced in time

Ceilings are time a node from C.4.5's counts. None is Elo.

| Form | What it removes | Ceiling | My estimate | Changes play by |
|---|---|---:|---:|---|
| **F1** a refutation stage before generation | whole stages a cutoff or a short count allowance ends | 39 ns, 10% | 11 ns net, 3.0% | the order of up to three quiets |
| F2 score fewer quiets under the count allowance | the full score of quiets beyond the allowance | 0 exactly; about 13 ns as an approximation | not built | which quiets are searched |
| F3 futility ends the stage | fetches and check tests after the first futile quiet | about 7.6 ns, 2.0% | not built | pruning more |
| F4 futility before the fetch | the fetch and the check test of a pruned quiet | 0 exactly | not built | nothing |
| F5 nothing | | 0 | | |

- **F1.** The ceiling is every cutoff stage (25.0 ns) and the count-rule
  stages that deliver three quiets or fewer (about 14 ns). The estimate
  is section 7's. Its costs are counted: a legality test for a stored
  move, the upkeep, and a filter against delivering a move twice.
- **F2.** At `QuietInit` the count rule's remaining allowance bounds how
  many quiets can still be delivered, but which ones is known only once
  all are scored: no exact form, as B.8.8 §7 said. The approximation
  ranks every quiet by one table and scores in full only the best few. It
  can only pick worse than today by today's own score, at every
  count-limited node, it needs a new size to tune, and no engine read
  here has measured it. **Decision:** not built. F1 reaches the same
  stages by adding information instead of removing it.
- **F3.** Rarog's form, and Ethereal's. Of 0.565 futility prunes a node
  it saves those after a stage's first, about 0.40 at 18.8 ns. It also
  drops every later quiet check and well-rated quiet, which futility
  spares today. That is a pruning change under the 3% line. **Decision:**
  H.2's, beside "quiet checks after the skip", which pulls the other way.
- **F4.** No exact form exists. The check test is what chooses a quiet's
  pruning branch, so a quiet that futility would drop still needs it to
  show it is not a check. The picker's check squares would make the test
  cheap for direct checks; that is X1, H.4's.
- **F5.** The fit is then made on today's stage and both wastes stay.
  This is where F1 lands if its count is under the line.

**Decision.** F1, conditionally. It is the only form with a mechanism
behind it, it adds no value to tune, and it is the donor's measured
shape. Whether it is worth building here is section 6's first count.

## 5. Interaction map

Producer, stored state, consumer, reset; then each neighbour.

- **Producers.** A node that rewards a quiet move as its best:
  `Searcher::update_all_stats` (`src/search_history_core.cpp`, the
  `!best_capture_stage` branch) and the early table cutoff in
  `Searcher::negamax` (`src/search_kernel_core.cpp`, where
  `update_quiet_histories(ss, tt_move, ...)` is called).
- **Stored state.** Two killers in the ply's `SearchStack`
  (`src/search_types.h`); one countermove a `[piece][to]` of the previous
  move in `CoreHistoryTables` (`src/history_core.h`). Both per thread.
- **Consumer.** `CoreMovePicker` at an interior node that is not the
  root and not in check.
- **Reset.** Killers: the stack is rebuilt at every `go`
  (`kernel_begin_search`), and a node clears the killers two plies down.
  Countermoves: `CoreHistoryTables::clear` at `ucinewgame`; not aged.

The neighbours:

- **Stage order** (`CoreMovePicker::next`). The new stage sits between
  `GoodCapture` and `QuietInit`. `BadCapture` and `BadQuiet` are as now.
- **The table move** (`table_move_usable`, the `TT` stage). A stored
  move equal to it is never delivered. A refutation that cuts becomes the
  position's table move at the next visit, as any cutting move does.
- **The count rule** (`search_one`, `picker.skip_quiets()`). Ordering
  feeds pruning here: a refutation takes one of the places the rule
  allows, from the quiet history rated last among those it would have
  let through. When the allowance is spent within the refutations the
  stage never generates. `lmp_base` and `lmp_square_scale` were fitted
  (B.6.7) with history's order.
- **Futility, the continuation rule, the quiet exchange test**
  (`search_one`, the quiet branch). A refutation is a quiet and passes
  the same tests. `lmr_depth` falls with `move_count`, so a move tried
  earlier is pruned less.
- **Late-move reduction** (`lmr_reduction` and the `lmr_move_count`
  term). A refutation is reduced as the quiet it is; the quiets after it
  come one to three places later, which moves their reduction (up, for
  the early places).
- **The first move.** With no table move and no good capture the first
  killer is the node's first move: never pruned, searched as a first
  move. Today that place is history's best quiet.
- **The histories that score quiets** (`score_quiets`; costs from C.4.5
  §14.1). Main; pawn (M2, 3.1 ns); continuation at 1, 2, 3, 4 and 6 plies
  (the third is M3, 3.0 ns); low-ply (M4, 1.2 ns); the check bonus's
  exchange test (M5, 2.9 ns). A stage that never runs pays none of them.
  Duplicate signals: the countermove is close to the best cell of the
  one-ply continuation row, and a killer to a recent high cell of the
  main and low-ply tables.
- **History updates** (`update_all_stats`). A refutation that cuts is
  rewarded as any quiet; one that fails is the first of
  `quiets_searched` and takes the largest malus. Killers have no
  gravity: one that keeps failing stays until another quiet is rewarded
  at that ply or a node two plies up clears it.
- **Check detection** (`move_gives_check`). Unchanged. A refutation that
  gives check goes to the capture-and-check branch.
- **Singular extension** (`ss->excluded`). The exclusion search runs at
  the same ply. The picker is given the excluded move and never delivers
  it, as a refutation or otherwise. That search may store killers at its
  ply, as it trains the histories.
- **The null move.** Its child sees no previous move, so it reads and
  stores no countermove. Its cutting move is stored as a killer of that
  ply, so the threat that refuted the null is tried early in the sibling
  nodes. No change to the null move's conditions or to zugzwang handling.
- **The root.** No refutation stage: the root has its own ordering
  (`RootOrdering`) and its table move is its own line's.
- **Quiescence.** Outside check it does not use this picker. In check it
  does, at depth 0, and the stage is off in check. Quiescence stores
  nothing.
- **ProbCut** (`ProbCutPicker`). Unchanged.
- **Mate scores, repetition, rule 50.** No score is stored or returned
  by the mechanism, and no return path is added.
- **SMP.** The stack and `hist_` belong to one `Searcher`. Nothing is
  shared and no atomic is added. Threads keep different killers, which is
  the same kind of difference their histories already have.
- **Diagnostic builds.** `first_denied_quiet` (pricing) must know the
  stage; the cutoff-source counters must still sum to the fail highs.
- **Budget.** The cohort searches 150,000 nodes; the last gate's games
  ran 135,000 to 138,000 nodes a move. The counts are at the games' size.

## 6. Cheapest discriminating tests

Both are counts on the cohort by C.4.5's counting patch and
`tools/run_c45_node.py counts`. They are deterministic and play no game.
They need a scratch build, so they wait until no game runs on the host.

### 6.1 The shadow count (ticket 1): can kill H before any engine code

- **The build.** C.4.5's patch ported to the head (its `eval.cpp` hunk
  re-anchored), plus the upkeep of section 9.3 kept as shadow state: the
  killers and countermoves are cleared and stored exactly as specified
  and never delivered. A clone of the head plus the patch, Release, PEXT,
  no PGO, as C.4.5 §2. The patch stays under `tools/results/c83/` with
  its SHA-256; nothing is committed to `src/`.
- **Proof it changed nothing.** `bench 13` is 3,781,256, the bench's
  made moves equal its nodes, and the cohort's first five positions give
  the release build's depth, nodes and best move.
- **An eligible stage** is an interior picker (depth above 0), not the
  root, not in check, at the moment `QuietInit` generates.
- **At that moment**, for each slot in the order killer 1, killer 2,
  countermove, the patch records whether section 9.4's test would
  deliver it (`ok`), and whether the test reached `is_legal`.
- **At the picker's end**, with C.4.5's own classes (list, count rule,
  return), `D` the quiets delivered, `Q` the quiets scored and `last`
  the last quiet delivered, for each of the seven non-empty subsets `M`
  of the three slots:
  - *answered by a cutoff*: the class is "return", the last move the
    picker delivered was a quiet, and `last` is an `ok` slot of `M`;
  - *answered by the count rule*: the class is "count rule" and `M` holds
    at least `D` `ok` slots;
  - `AVOIDED(M)` adds `Q` for an answered stage;
  - `LEGAL(M)` adds the slots of `M` that reach `is_legal`, up to the
    answering slot in an answered stage and all of them otherwise.
  It also records the eligible stages, the count of `ok` slots, the hits
  by slot, and the return stages with an `ok` slot and no hit.
- **The figure**, in ns a node at C.4.5's unit times, `MADE` the made
  moves:

      net(M) = (15.8 × AVOIDED(M) − 12.4 × LEGAL(M)) / MADE − 1.5

  The 1.5 ns is the upkeep and the duplicate filter, charged whole to
  every subset.
- **The line.** The best subset's `net` is **11.4 ns or more**, 3.0% of
  the 378.7 ns node. It is C.4.5's own line for what belongs in C.8's
  cluster, applied to what the form can deliver, not to the waste's
  ceiling.
- **What it decides.** At or over the line, C.8.4 builds the best
  subset (ties to the fewer slots). Under it, C.8.4 returns here with no
  engine code written, and my ruling is then `NO_CHANGE` (section 12).
- **What the count cannot see** (**inference**). It reads the head's
  tree. A stored move tried first may cut where another move cut in that
  tree, so answered cutoff stages are a lower bound. A stored move tried
  in vain is a search the head did not make; that cost is in nodes, not
  in ns a node, and section 6.2's tree check is what looks for it.

### 6.2 The qualifying count (ticket 3): the build before any game

On the switch's ON arm with C.4.5's counters ported (refutations counted
beside quiets: delivered, made, pruned by rule, cutoffs, stages ended
without generating), against the head's counts from ticket 1:

    saved = 15.8 × (q_head − q_cand) − 12.4 × (l_cand − l_head) − 1.5

with `q` the quiets scored a node and `l` the legality tests a node.

- **The line.** `saved` is at least **four fifths of the shadow figure**
  of the subset built. The shadow is a lower bound on the unchanged
  tree, so a build under four fifths of it is not doing what was
  modelled: a wiring defect or a false premise. It returns to research.
- **The tree check, a hold.**
  `.venv/Scripts/python.exe tools/cohort_read.py fingerprint <exe>` on
  both arms' release builds: the cohort's node total at depth 10. A
  rise of **5.0% or more** goes to research before any game: it would
  cancel the whole predicted saving. Below that it is recorded and
  decides nothing; a node count at fixed depth is not strength.
- **Recorded, deciding nothing:** refutations delivered a node and the
  share that end the stage; the first-move share of fail highs; the ON
  arm's `bench 13`.

### 6.3 Instruments that exist for what stays inference

- The time actually saved: the gate's own nodes a second, read
  afterwards as BAS-E72 read them; or, before the gate and only with the
  maintainer's leave for a speed read, `tools/cohort_read.py run` on a
  pool of each arm, which times game positions under load. Not a hold.
- What the stage did to the order: the Diag cutoff-source counters and
  the first-move share of fail highs, on both arms.
- What the count rule now denies: the pricing build's `SkipQuiets` rule
  (B.16), if a result needs explaining.

## 7. Prospective prediction — frozen 2026-12-08, before any read

Bands are 80%. Rates are per made move on the cohort.

**The shadow count** (the three-slot subset unless said):

| Quantity | Predicted |
|---|---|
| in-check share of interior quiet stages | 10% [5, 15] |
| `ok` slots an eligible stage | 1.3 [0.9, 1.8] |
| return stages whose cutting move is an `ok` slot | 50% [32, 65] |
| count-rule stages answered | 16% [8, 26] |
| stages answered a node | 0.049 [0.027, 0.072] |
| quiets not scored a node | 1.02 [0.55, 1.50] |
| legality tests added a node | 0.27 [0.20, 0.34] |
| `net`, the best subset | 11.3 ns [4, 19]; 3.0% [1.0, 5.1] |
| the best subset | all three, 0.5; no second killer, 0.35; other, 0.15 |

- At or over the line: **0.50**.
- The scenarios behind the band, from C.4.5's counts: 3.6 ns (in-check
  share 15%, hits 30% and 8%), 11.3 ns (10%, 50% and 16%), 19.2 ns (5%,
  65% and 26%).

**The build**, if the count passes:

| Quantity | Head (C.4.5) | Predicted |
|---|---:|---|
| quiet generations a node | 0.243 | 0.185 [0.165, 0.205] |
| quiets scored a node | 4.62 | 3.45 [3.0, 3.8] |
| refutations delivered a node | 0 | 0.13 [0.08, 0.19] |
| share of them that end the stage | | 40% [25, 55] |
| legality tests a node | 0.19 | 0.46 [0.38, 0.56] |
| `saved` | | 14 ns [10, 21]; 3.7% |
| cohort nodes at depth 10 | | within ±3%, 0.75; the hold, 0.08 |

- The build delivers four fifths of its shadow and no hold fires: 0.85.

**The games**, if the build qualifies:

- **+5 Elo, band 0 to +10.** Time: 3.9% of the node at PLAN's price of
  1.5 Elo a percent (BAS-M31), +5.8. Order: −0.5, with a standard
  deviation of 3.
- The true effect is above zero: 0.88.
- Kept by a fixed 8,000 pairs under section 10's rule: **0.68**.
- Before any read: the form reaches a gate 0.43, and is kept 0.29.
- Most likely failure: C1, at the count. At the gate: C3.

**Falsifiers.**

- The shadow `net` under 11.4 ns falsifies H at Basilisk's histories.
- A build under four fifths of its shadow falsifies the model of what
  the stage answers.
- Cohort nodes up 5% or more: the order is costing what the time saves.
- The gate's bound not above zero: H's second half is false, or too
  small to see.

**Stop rules.**

- One shadow read and one qualifying read. Neither is repeated for its
  value. No slot is added, dropped or reordered after a read except by
  section 6.1's rule, and no neighbouring constant is touched.
- A correctness, mate, endgame or tactical floor that fails on the ON arm
  stops the build and returns it. No test is relaxed.
- One gate, never extended, replaced or re-scored.

**The price.** The count: an hour of an implementer's work and two
minutes of one core. The build and its review: a session each. The gate:
2.7 hours of the host. Kept, the engine carries 4 bytes a ply, a 1.8 KB
table a thread, one picker stage and its tests, and no new constant.

## 8. Decision

**`READY_FOR_IMPLEMENTATION`, conditional**, once the independent review
accepts this packet:

- C.8.4's ticket 1, the shadow count, is ready as written.
- Tickets 2 to 5 are ready only when ticket 1 reads at or over its line.
  Under it C.8.4 closes with no engine change and the item returns to
  H.2 with the count as its record.
- No central field is left a design choice. The one thing ticket 1
  settles besides go or no-go, which slots are built, follows a
  mechanical rule (section 6.1).
- BAS-S68 (section 11) is registered, its entry file and index line
  committed, before ticket 1's count is read: that count is the
  experiment's first exposure, and section 7 is frozen by the
  registration. The maintainer's choice of instrument is needed only
  before the first game.

If the director would rather hold C.8.3 in `RESEARCH` until the count is
in, the count is ticket 1 word for word; this pass was not allowed to
build it.

C.8.4 is **confirmed** as one leaf, `[I2]`, in five tickets (section
9.8). I see no reason to split it: its gate is its own, and renumbering
C.8.5 and C.8.6 again buys nothing.

## 9. Implementation handoff (C.8.4)

### 9.1 Goal

A refutation stage in `CoreMovePicker`: up to three stored quiet moves
tried after the good captures and before quiets are generated, so that a
node which cuts on one, or whose count allowance ends within them, never
generates. Behind one build switch, `SEARCH_REFUTATIONS` (compile
definition `BASILISK_REFUTATIONS`), default OFF. With the switch off the
build is the head's: no field, no table, no stage, `bench 13` 3,781,256
at every commit.

"The slots built" below means the subset ticket 1 chose. The text is
written for all three; a slot not chosen has no state and no upkeep.

### 9.2 State

- `SearchStack::killers[2]`, `Move`, default `MOVE_NONE`. Per ply, per
  thread.
- `CoreHistoryTables::counter`, a `Move entry[HIST_PIECE_NB][SQUARE_NB]`
  (1,792 bytes), indexed by the piece standing on the previous move's
  destination and that square. `clear()` sets every entry to `MOVE_NONE`
  in both of its modes; `age()` leaves it alone.

### 9.3 Upkeep

- **Clear.** At every `negamax` entry, where `(ss + 2)->cutoff_cnt = 0`
  is written: both killers of `ss + 2` become `MOVE_NONE`.
- **Store.** One helper, called with the node's rewarded quiet move `m`:
  - in `update_all_stats`, in the branch where the best move is not of
    the capture stage, beside its bonus;
  - at the early table cutoff, where the quiet table move is given its
    bonus (`tt_score >= beta`, `tt_move_playable`, not `tt_capture`).

  It does nothing while `PRICE_PROBING()`, and nothing when
  `ss->in_check`. Otherwise:
  - if `ss->killers[0] != m`: `killers[1] = killers[0]`, `killers[0] = m`;
  - if the previous move was made (`(ss - 1)->move` is neither
    `MOVE_NONE` nor `MOVE_NULL`): `counter.entry[hist_piece(piece on its
    destination)][its destination] = m`.
- **Which nodes store.** Every interior node at every depth, fail highs
  and exact nodes alike, exclusion searches included, as the histories
  are trained. Not quiescence. Not a capture-stage best move. Not a
  malus, the fail-low parent's bonus or the bonus after a reduced search.

### 9.4 The stage

- **Enabled** when the picker's `root_` is null and the side to move is
  not in check. Otherwise the picker behaves as today.
- **Read.** The node passes `ss->killers[0]`, `ss->killers[1]` and, when
  the previous move was made, its `counter` entry; else `MOVE_NONE`.
- **Order.** Table move; good captures; **refutations: killer 1, killer
  2, countermove**; quiet generation; good quiets; captures set aside;
  remaining quiets.
- **A slot's move `m` is delivered** only when all of these hold, tested
  in this order:
  1. `skip_quiets()` has not been called;
  2. `m != MOVE_NONE`;
  3. `m != tt_move_` and `m != excluded_`;
  4. `m` differs from every earlier slot's move;
  5. `!is_capture_stage(board, m)`;
  6. `table_move_usable(board, m)`: a piece of the side to move stands
     on its origin and `Board::is_legal(m)` holds.

  A slot that fails is passed over; the next is tried. The stage tests a
  slot only when it is reached, so a cutoff on killer 1 tests nothing
  else. When `skip_quiets()` has been called the stage ends at once.
- **Source.** A delivered refutation reports a new source,
  `Src::Refutation`. The kernel treats it as a quiet wherever it asks
  what a move is, which it already does from the move itself.
- **No move twice.** The quiet list leaves out every refutation this
  picker delivered. A slot that was passed over, or never reached, stays
  in the list.
- **After the stage** `QuietInit` is as today: it generates unless
  `skip_quiets()` was called.
- **Diagnostic builds.** `first_denied_quiet` returns the next
  deliverable refutation when the picker has not passed the stage, then
  the quiets as today. A cutoff by a refutation counts in
  `cutoff_src_quiet`, so the four sources still sum to the fail highs,
  and in one new counter added at the table's end.

### 9.5 What stays unchanged

The table move's test and place; capture scoring and the good-capture
threshold; quiet generation, `score_quiets`, the sort and both quiet
stages for every move they deliver; the count rule and its limit;
futility, the continuation rule and both exchange rules; the check test;
late-move reduction; every history update and its size; singular
extension; the null move; ProbCut; quiescence; the root; the table; time.
No search parameter and no kernel literal changes.

### 9.6 Where this departs from Stockfish 16, and why

- **Refutations obey `skip_quiets()`.** There they are delivered after
  the count rule fired. Here the picker's contract is that no quiet is
  delivered after the skip, and a test binds it.
- **Full legality.** There a pseudo-legal move goes to a later legality
  test. Basilisk generates legal moves and has one validator for a
  stored move.
- **No store in check.** There every node stores. An evasion says
  nothing of sibling positions that are not in check, and here it would
  be tried first in them.
- **No stage at the root.** The root's order is its own.
- **Cleared before the drop into quiescence**, beside `cutoff_cnt`,
  where Stockfish clears after it. One place and one rule.
- **Not taken:** its extension of a quiet table move that is also killer
  1, and the killer clause of its penalty for the previous ply's early
  quiet. Neither is part of the stage.

### 9.7 Invariants and tests

The build must pass these; each new test is shown live by a planted
defect that makes it fail, recorded in the implementation record.

1. **A stored move from another position is never played illegally.**
   `test_move_picker_core`: on the random-walk corpus, refutation slots
   drawn from a legal quiet of the position, a legal move of another
   position, a capture or promotion of this one, the table move, the
   excluded move, `MOVE_NONE`, random 16-bit values, and equal slots.
   Every delivered move is in the legal list.
2. **No move twice, none skipped.** Same test: without a skip the
   delivered moves are exactly the legal moves, each once (less the
   excluded one).
3. **Order.** A slot's move is delivered exactly when section 9.4's six
   conditions hold, after the last good capture and before any other
   quiet, in slot order.
4. **The skip.** `skip_quiets()` at the start: the capture stage only,
   no refutation. After the first quiet, refutation or not: that quiet
   and the capture stage, and no other quiet.
5. **Off where it must be.** In check and with a root ordering the
   delivered sequence equals the OFF arm's for the same inputs.
6. **Checked builds.** Under `CORE_NODE_CHECK` every move from
   `Src::Refutation` is found in `gen_legal`'s list, over `bench`.
7. **Lifecycle.** A default `SearchStack` has no killers;
   `CoreHistoryTables::clear()` leaves no countermove in either mode
   (`test_history_core`); after `ucinewgame` a search's node count
   equals a fresh process's.
8. **Determinism.** The ON arm's `bench 13` is the same twice in one
   process, in two processes, and on the PEXT and plain builds.
9. **The fingerprints.** OFF arm 3,781,256 at every commit. The ON
   arm's count is recorded in the implementation record and the
   pre-game record.
10. **The standing suites**, both arms: release and sanitizer CTest,
    the tactical and mate floors among them,
    `test_endgames --conversion` 24 of 24, `test_allocation_guard`.
    The tactical floor has failed on a picker change before
    (`search_programme_2026-10-06.md` §18). If it fails here the build
    returns; the floor is not moved.

### 9.8 Tickets

1. **The shadow count** (section 6.1), read only after BAS-S68 is
   registered. No engine source. Its record goes into this packet and
   into BAS-S68's pre-game record. Under the line: stop and return.
2. **The build** (sections 9.1 to 9.5) for the subset chosen, with tests
   1 to 9. Engine and tests in commits separate from tools and documents.
3. **Qualification** (section 6.2 and test 10), then the independent
   review of the code against this handoff.
4. **The gate prepared:** the run file, both arms' clean final-PGO PEXT
   builds from one revision, the dry run, one command for the maintainer.
5. **The close** by BAS-S68's rule. Kept: the default flips, the OFF arm
   and the switch are removed in the same change, the ON arm's `bench 13`
   becomes the fingerprint (GUIDE, DESIGN, `agents/implementation.md`,
   CHANGELOG's `[Unreleased]`). Not kept: my position is that the stage
   and its switch are removed too, since its retry (section 12) rebuilds
   from this packet; the maintainer may prefer the switch left off.

### 9.9 Non-goals

No change to what the count rule or futility prunes. No killer term in
reduction, extension or history. No fourth slot. No scoring change. No
refit: C.8.6 fits the search on whichever stage is kept. X1 (the check
test from check squares) stays H.4's, and a cheaper validator for a
stored move is a finding (section 14), not part of this.

## 10. The gate

**The question the games must answer:** does the head with the
refutation stage, at the time it saves and with the order it changes,
play better than the head? It is a strength claim of about +5 Elo with a
real chance of nothing, on a mechanism that adds state to the search, so
"kept unless it harms" is the wrong question.

Operating figures are BAS-E72's (`tools/results/c72/gate_options.txt`;
100.3 games a minute):

| Option | Longest | True 0 | +2 | +3 | +4 | +5 | +8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1. Fixed 8,000 pairs, kept when the one-sided 95% lower bound is above 0 | 2.7 h | 5% | 37% | 62% | 83% | 95% | 100% |
| 2. Fixed 6,000 pairs, same rule | 2.0 h | 5% | 30% | 52% | 73% | 88% | 100% |
| 3. SPRT `[0,5]` nElo, cap 8,000 pairs | 2.7 h | 2% | 18% | 38% | 63% | 83% | 100% |
| 4. SPRT `[0,3]`, cap 20,000 pairs (the default bracket) | 6.6 h | 2% | 41% | 77% | 96% | 100% | 100% |

- **At zero gain:** option 1 costs 2.7 hours and keeps a null 5% of the
  time; option 2, 2.0 hours and 5%; option 3, 2.3 hours on average and
  2%; option 4, 6.0 hours on average.
- **At the expected +5:** option 1 keeps it 95% of the time in 2.7
  hours; option 2, 88% in 2.0; option 3, 83% in 1.7 on average; option
  4, nearly always in 2.7 on average.

**My position: option 1.** The change is worth keeping from about +3,
and there 8,000 pairs keep it 62% of the time against 52% and 38%. At
zero it costs 0.7 hours more than option 2 and no more than option 3's
cap. Option 4 is the length the maintainer ruled out. A fixed match in
place of the SPRT bracket departs from PLAN §2 rule 5 and
`agents/measurement.md`; the maintainer granted that for BAS-E72 only,
so it needs granting again. The choice is recorded as an amendment
before any game.

A bias to know, not to correct: the head's count-rule and reduction
constants were fitted on history's order (B.6.7), so the gate reads the
candidate unfitted. C.8.6 refits whichever stage is kept.

## 11. Ledger entry, drafted

The ledger files a search mechanism under S, and the next free number is
BAS-S68 (BAS-E73 is also free; E is the evaluation's). Not registered:
`docs/EXPERIMENTS.md` and `docs/experiments/` are untouched. The index
line, for §3 after BAS-S67's:

    - [BAS-S68](experiments/BAS-S68.md) — C.8.4's gate: a refutation stage ahead of quiet generation against the head, release against release; the instrument is the maintainer's choice — registered

The entry file's text, `docs/experiments/BAS-S68.md`:

```markdown
# BAS-S68

**BAS-S68 — C.8.4's gate: the head with a refutation stage ahead of quiet generation against the head, release against release; the instrument is the maintainer's choice**

- Date / owner / category: registered 2026-12-08 as a design, before any
  count, build or candidate exists; maintainer-run; search/selectivity.
  **It runs only if the shadow count and the qualifying count below pass
  their lines**, and not before the maintainer has chosen its instrument.
- Base: the head after C.7, `bench 13` 3,781,256; `SEARCH_REFUTATIONS`
  off.
- Candidate: the same revision with `SEARCH_REFUTATIONS` on
  (`analysis/c83_quiet_stage_2026-12-08.md` §9). Its hash, its slots and
  its `bench 13` are recorded in the pre-game record.
- Both: clean final-PGO PEXT release builds, one compiler, manifests
  clean.
- Research question: does a stage that tries stored quiet moves before
  quiets are generated play better than the head, at the time it saves
  and with the order it changes?
- Mechanism: a killer or countermove that cuts, or that spends the count
  rule's allowance, lets the node skip generating, scoring and sorting
  its quiets. The gain is time; none is expected from the order.
- Interacting mechanisms: the picker's stages; the count rule; futility
  and the quiet exchange rule; late-move reduction by move count; the
  quiet histories and their malus; the table move; singular exclusion.
- Competing hypotheses: the histories already find the cutting move and
  it changes too often for a stored move to hit; the legality test and
  the moves tried in vain eat the saving; the changed order costs what
  the time buys, in a search fitted without it.

#### CONDITIONS

- Colosseum CLI through `tools/colosseum.ps1`, `3+0.03`, margin 20 ms,
  1T, Hash 64, `UHO_Lichess_4852_v1.epd` in random order, paired and
  colour-reversed, no adjudication, no tablebases, seed 830068,
  concurrency by PLAN rule 7, the run file's fault policy. Nothing else
  runs on the host.
- **The instrument, chosen by the maintainer before any game** (the
  packet's §10; the chance each keeps a change of a given true worth):

  | Option | Longest | True 0 | +2 Elo | +3 | +5 |
  |---|---:|---:|---:|---:|---:|
  | 1. Fixed 8,000 pairs, kept when the one-sided 95% lower bound is above 0 | 2.7 h | 5% | 37% | 62% | 95% |
  | 2. Fixed 6,000 pairs, same rule | 2.0 h | 5% | 30% | 52% | 88% |
  | 3. SPRT `[0,5]` nElo, cap 8,000 pairs | 2.7 h | 2% | 18% | 38% | 83% |

  Research's pick is option 1. A fixed match departs from PLAN §2 rule 5
  and needs the maintainer's grant. The choice is recorded here as an
  amendment before the candidate plays; no option changes after a game.
- **Pre-game checks**, each a return to research if it fails:
  - the shadow count on the head (the packet's §6.1): the best subset's
    `net` at 11.4 ns a node or more;
  - release and sanitizer CTest green on both arms, the tactical and
    mate floors among them; `test_endgames --conversion` 24 of 24;
  - the qualifying count on the candidate (§6.2): `saved` at four fifths
    of the shadow figure or more;
  - the cohort's node total at depth 10: a rise of 5.0% or more;
  - the independent review's acceptance of the code.
- The gate's games are read by the standing endgame audit before the
  verdict is recorded, as the evaluation gates' are: a search change can
  move conversions too.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-08

Research's (the packet's §7).

- The shadow count: `net` 11.3 ns, 80% band 4 to 19; at or over the
  line, 0.50.
- The build, if the count passes: quiet generations a node 0.243 to
  0.185 (0.165 to 0.205), quiets scored 4.62 to 3.45 (3.0 to 3.8),
  legality tests 0.19 to 0.46 (0.38 to 0.56); it qualifies, 0.85.
- The games, if the build qualifies: +5 Elo, 80% band 0 to +10; above
  zero, 0.88; kept under option 1, 0.68.
- Before any read: kept, 0.29.
- Most likely failure mode: too few stages answered, at the count; at
  the gate, the order costing what the time saves.
- Cheapest prior falsifier: the shadow count.

#### Registered rule

- **Fixed match (options 1 and 2):** kept when the one-sided 95% lower
  bound of the Elo estimate, from the match's own pentanomial, is above
  0, with no hold. Otherwise not kept.
- **SPRT (option 3):** kept at H1 with no hold. H0 or the cap: not kept.
- **Kept:** the default flips, the old arm and the switch are removed,
  and the candidate's `bench 13` becomes the fingerprint.
- **Not kept:** the head's fingerprint stands; the retry record is the
  packet's §12.
- A hard failure (a crash, an illegal move, a time loss on an idle host)
  or a flagged endgame family goes to research before the verdict is
  recorded.
- One run. Never extended, replaced or re-scored.
```

## 12. Not chosen, and the retry triggers

- **F1 under the shadow line: `NO_CHANGE`.** C.8.4 closes without a
  build and the item returns to H.2 as a record. Retry: a cohort count
  on a later classical head in which the best subset's `net` reaches 3%
  of that head's node. Two things could bring that: a validator for a
  stored quiet move at half the 12.4 ns, or histories whose first quiet
  cuts less often. Under the network the stage is a smaller share of a
  dearer node, so I expect no retry there.
- **F1 not kept at the gate.** The estimate decides where it goes. At
  −2 Elo or better it is a form read on an arm fitted without it, and
  its fair re-read, both arms refitted, is H.6's. Below −2 it is closed
  for the classical line.
- **F2, fewer quiets scored: closed.** No exact form; the approximate
  one orders worse by construction. Retry: a measured ranking by one
  table that keeps the first delivered quiet in 99% of stages.
- **F3, futility ends the stage: H.2's**, one item with "quiet checks
  after the skip", since each undoes part of the other.
- **F4, futility before the fetch: closed** as a form of its own. Its
  time is the check test's, and X1 in H.4 owns that.
- **W2 as a whole** stays at 14.8 ns. Nothing here reduces it.

## 13. Limits, and what reading could not settle

- **The hit rates are not measured.** Section 7's 50% and 16% are priors
  from Stockfish 16's counts and general knowledge. Ticket 1 measures
  them. The commands, once its build exists and no game is running:

      .venv/Scripts/python.exe tools/run_c45_node.py counts --engine tools/results/c83/basilisk-c83-shadow.exe --family basilisk --out tools/results/c83/counts-shadow.json

  One build carries C.4.5's counters and the shadow's, so one run gives
  the head's baseline and the shadow figure. It decides whether C.8.4
  builds anything, and which slots.
- **The unit times are C.4.5's**, taken before C.6's constants on an
  idle host. The generation part of the 15.8 ns (5.2) is an allocation
  by moves, not a measured cost of one quiet generation. Were a quiet
  generation half that, `net` would fall by about 2.7 ns.
- **The count reads the head's tree** (section 6.1). The build's own
  count and the tree check cover the rest before a game; the games'
  nodes a second show the time actually saved.
- **The order's worth is unknown in either direction.** No Basilisk
  record prices killers alone; B.2 dropped them inside a cluster. The
  donor's reason for removing them could not be read locally.
- **The in-check share of interior stages is not counted** by C.4.5's
  patch. Ticket 1's eligible-stage counter gives it.
- **One Elo a percent.** The +5 rests on PLAN's 1.5 Elo a percent, read
  against Stockfish 16, not in self-play.

## 14. Findings outside the leaf

Reported, not acted on.

- **C.4.5 §9.1 and §14.1 compare unlike counts** in "20% of interior
  nodes against Basilisk's 32%" (section 2 here). The packet's split and
  its waste figures do not depend on the sentence; the size of
  Stockfish's lead in stages a node does.
- **A cheaper validator for a stored move** would become an exact
  candidate if the stage is kept: legality tests would rise from 0.19 to
  about 0.46 a node at 12.4 ns, 1.5% of the node, against Stockfish's
  4.0 ns each. It belongs with H.4's list.
- **The local Stockfish clone is shallow** (85 commits and the `sf_16`
  tag), so the donor's history cannot be read on this machine.
  `docs/reference/README.md` still does not name the clone, as C.4.5
  §17 reported.
- **A stale comment:** the header of `tests/test_move_picker_core.cpp`
  describes a "direct checks kept" case the test no longer has.

## Amendment 1 — independent review (2026-12-08)

The review of sections 1 to 14, verbatim from
`tools/results/c83/review/design-review.md` (SHA-256 9F36045F…09DF). Its
title is this heading and its own headings are one level lower here;
nothing else is changed. The reviewer is a separate session that did not
write the design and does not implement it.

- Reviewed: `analysis/c83_quiet_stage_2026-12-08.md` as it stood untracked on
  `c83-quiet-stage` at `c23a1f3`, 2026-12-08, before any count was read.
- Checked against: the source at the head, C.4.5's packet and its kept count
  files, `docs/EXPERIMENTS.md` and the entry files, PLAN section 2,
  `agents/measurement.md`, `tools/results/c72/gate_options.txt`, and
  Stockfish 16 at `68e1e9b3` in the local clone.
- Nothing was built, run or measured. No tracked file was written.
- Rule modules read for this review: `AGENTS.md`, `agents/research.md`,
  `agents/measurement.md`.

### Verdict

**Accept with changes.** The premises are C.4.5's, the ledger holds nothing
against the form, the code facts are right and the stage as designed cannot
play an illegal move. Three findings block, each with a small answer: B2
before the shadow count is read, B3 before BAS-S68 is committed, B1 before
ticket 2.

My position on the open question: read the count. It costs two minutes and
is the only number that separates H from C1 and C2.

### Blocking

#### B1. Test 1 contradicts section 9.4: a legal move in a second encoding

- `Board::is_legal` reads a move's type from bits 12 and 13 and never looks
  at bits 14 and 15 unless the type is a promotion (`src/board.cpp`
  971 to 1120; `src/move.h`). A `NORMAL` or `CASTLING` move with those bits
  set passes `table_move_usable` and is not the move the generator makes.
- Test 1 draws slots from "random 16-bit values" and requires every
  delivered move to be in the legal list. A build that follows 9.4's six
  conditions fails it: by my rough count about one random value in a
  thousand is such a move, and the test draws thousands.
- In play the same move would be delivered as a refutation and again from
  the quiet list, since the filter compares moves for equality. It can
  arrive only through a table move from a key collision, stored at the
  early table cutoff, and then it stays in the countermove table for the
  game.
- **Smallest change:** add a condition to 9.4 ahead of the legality test:
  the move's type is `NORMAL` or `CASTLING` and its promotion bits are
  zero. A stored quiet never has another encoding, and the test is two
  compares. Or take random values out of test 1 and say why.
- Outside the leaf: the table move has the same gap today (`fill` leaves
  out the delivered table move by equality).

#### B2. The count leaves two definitions to its author, and both move the figure

- **When the slots are read.** Section 9.4 says the node "passes" the
  killers and the countermove; section 6.1 records them "at the moment
  `QuietInit` generates". Between the picker's construction
  (`search_kernel_core.cpp` 1218) and its refutation stage, the singular
  search re-enters `negamax` on the same `ss` (1504 to 1508) and, by 9.3,
  may store a killer and a countermove at this ply. A picker that copies
  at construction and one that reads at the stage deliver different moves
  after a singular search that fails high. Stockfish 16 copies at
  construction (`search.cpp` 916). The packet does not say which, so the
  shadow and the build can differ, and two implementers get two
  fingerprints.
- **What `ok` means in a subset.** Condition 4 rejects a slot equal to an
  earlier slot. Recorded once for the three slots, a countermove equal to
  killer 1 is not `ok`, which is wrong for the subsets without killer 1:
  the countermove alone is understated by every such stage.
- **Which subsets exist.** Seven are scored, but killer 2 has no state
  without killer 1 (9.3's shift), so two of them cannot be built. The rule
  "C.8.4 builds the best subset" has no answer if one of those wins.
- **Smallest change:** one sentence in 9.4 and 6.1 fixing the moment of the
  read, the same in both; `ok` evaluated within the subset; the five
  buildable subsets named.

#### B3. BAS-S68's draft offers no instrument that runs without a grant

- By `agents/measurement.md` (*Gating*) and PLAN rule 5 a strength claim
  takes the SPRT at `[0,3]` nElo, widened "only for a genuinely large
  prior", with its cap "from the drift model at the expected value".
- Options 1 and 2 are fixed matches. Option 3 is `[0,5]`: a widened bracket
  on a prior of +5 with zero in its band, which is not a large prior. The
  packet and the draft name only the fixed match as a departure. The
  draft's table drops option 4, so none of its three rows conforms.
- **The instrument that conforms without a grant:** SPRT `[0,3]` nElo,
  capped where the drift model puts 90% of runs at the expected +5:
  12,070 pairs, 4.0 hours (`gate_options.txt`, row A). Option 4's cap of
  20,000 pairs is not sized at the expected value, and it is the length
  the maintainer ruled out.
- **What it costs.** My own arithmetic, the Wald approximation with the
  tool's 1.795 nElo an Elo, which gives the tool's own rows to within
  0.02; the tool should confirm it before registration.

  | Instrument | Longest | At zero gain | Keeps 0 | +2 | +3 | +4 | +5 |
  |---|---:|---:|---:|---:|---:|---:|---:|
  | `[0,3]`, cap 12,070 pairs | 4.0 h | about 3.9 h; 89% of runs reach the cap | 1% | 16% | 41% | 71% | 91% |
  | `[0,3]`, cap 20,000 pairs (option 4) | 6.6 h | 6.0 h | 2% | 41% | 77% | 96% | 100% |
  | Fixed 8,000 pairs (option 1, needs the grant) | 2.7 h | 2.7 h | 5% | 37% | 62% | 83% | 95% |

- **Smallest change:** add the conforming row to the draft as the
  instrument that stands unless the maintainer grants another, and mark
  options 1 to 3 as departures with the rule each departs from. Nothing
  here needs the maintainer tonight: the count can be read once the entry
  is committed with that default.

### Should fix

#### S1. Refutations that obey the skip can lose the cutoff the head had

- Section 9.6's first departure is the one place where the form is not the
  donor's measured shape, and it is where ordering feeds pruning. Stockfish
  16 delivers all three refutations after its count rule fired
  (`movepick.cpp` 216 to 225); here the stage ends at the skip.
- The case: the head cut on its first quiet, that move is the countermove,
  and both killers are playable and fail. At depth 1, not improving, with
  no table move, the limit is 2: the second killer's fetch sets the skip
  and the countermove is never tried. The node fails low where the head
  failed high. The shadow counts the stage as answered, which is true of
  the time and not of the play.
- The count-rule class also includes stages where the skip fired on a
  quiet that then cut (C.4.5's patch classes by the skip, not by the
  return).
- Section 7's stop rule forbids changing the form after a read, so this is
  decided now or not at all. **Ask:** name the cost in 9.6, and have the
  shadow record the return stages whose cutting slot comes later among the
  `ok` slots than the head's allowance let through.

#### S2. The shadow figure is not a lower bound, and the line sits inside its error

Which way each part leans:

| Part | Leans | Size |
|---|---|---|
| A stored move that would cut where another move cut | under | unknown; the packet names it |
| In-check stages are small (four quiets in quiescence's), so scaling stage counts by their share at 20.5 quiets a stage | under, in the estimate only | about 1 ns at a 10% share |
| The 5.2 ns of generation a quiet is an allocation by moves over all generations; a generation's fixed cost is charged to quiets | over | 1 to 3 ns |
| A count-rule stage whose skip fired on a capture set aside after the good quiets ran out | over | small |
| The cheap tests of slots that never reach `is_legal`; the 1.5 ns of upkeep is a guess | either | under 1 ns |

- The sum is unknown in sign to about 3 ns, and the line is 11.4 with the
  estimate at 11.3. A read between about 8.5 and 14.5 is decided by the
  convention of C.4.5's unit times, not by evidence. That is acceptable
  for a frozen rule if the packet says so.
- Section 6.2 rests its four-fifths rule on "the shadow is a lower bound".
  Only the first row is. The rule still works as a wiring check; the
  sentence should go.
- The 3% line itself is not fitted. It is H.2's and C.4.5's line, older
  than this packet, and at 1.5 Elo a percent it is Phase H's "about 5 Elo
  or less" rule. What sits on the line is the estimate, from round priors.

#### S3. The shadow's own legality tests must stay out of C.4.5's `LEGAL`

- C.4.5's patch counts inside `Board::is_legal`. A shadow that calls
  `table_move_usable` for its slots adds about 0.27 a node to the counter
  that section 6.2 reads as the head's `l`.
- `saved` would then be overstated by 12.4 × 0.27 = 3.3 ns and the
  four-fifths line passed by a build that should return.
- **Ask:** say that the shadow's tests are counted apart, and that the
  head's `l` is the count without them.

#### S4. The tree hold is above the saving it guards

- The hold fires at a 5.0% rise in the cohort's nodes "since it would
  cancel the whole predicted saving". The predicted saving is 3.7%. A
  build that rises 4% is slower to depth than the head and goes to the
  gate.
- PLAN rule 8's speed screen for a change of tree shape is time to depth.
  Neither `saved` (a count at unit times) nor the node total is that.
- **Ask:** either set the hold where the node rise meets the measured
  `saved` share, or keep 5% and drop the sentence.

#### S5. Section 7 disagrees with itself in three places

Clerical now, a recorded miss after the freeze.

- **Refutations delivered.** 1.3 `ok` slots at 0.199 eligible stages a
  node is 0.26 slots a node, and nearly all are delivered unless a cut or
  the skip comes first: about 0.20 to 0.25 a node. The table says 0.13
  [0.08, 0.19], and 40% of them ending the stage where the same sums give
  about 25%. The 0.27 legality tests added agree with the larger figure.
- **The time's share.** `saved` is 14 ns, 3.7%; the games' line prices
  3.9%. The difference is 0.3 Elo.
- **The in-check share.** Section 2 guesses a like-for-like gap of 0.06 to
  0.07 stages a node, which needs a share of 13% to 18%; section 7 predicts
  10%, which gives 0.075.

The chain itself is consistent: 0.50 × 0.85 = 0.43 and × 0.68 = 0.29. With
+5, a band of 0 to +10 and option 1's curve I get 0.71 to 0.72 for "kept"
against the packet's 0.68.

#### S6. No test binds the upkeep

- Tests 1 to 6 bind the picker, 7 the defaults and the clear at
  `ucinewgame`, 8 and 9 the fingerprints. The ON arm's `bench 13` has no
  reference value.
- A build that stores in check, stores at the wrong index, or never clears
  two plies down passes all ten and qualifies at four fifths of the shadow.
  Only the code review would see it.
- **Ask:** one test, or checks under `CORE_NODE_CHECK`, for 9.3: no store
  in check, the shift rule, the countermove's index and its absence after
  a null move, the clear at `ss + 2`. Each with its planted defect.

### What was checked and found right

#### 1. Premises

Every figure below is recomputed from `counts-basilisk.json`,
`counts-sf16.json` and `split.txt`.

| The packet's figure | From | Recomputed |
|---|---|---|
| 73.1 ns, 19.3% of 378.7 | score 34.7, sort 14.4, generation 24.0 | 73.1 |
| 15.8 ns a scored quiet | 34.7, 14.4 and 24.0 over 4.619 | 7.51 + 3.12 + 5.19 = 15.8 |
| 12.4 ns a legality test | 2.3 ns over 0.189 a node | 12.4 |
| stages a node 0.0457, 0.0981, 0.0775 | the three classes' buckets over 146,459,730 | 0.0457, 0.0981, 0.0775; sum 0.2213 |
| scored and delivered a stage | class totals over class stages | 11.5 and 11.5; 24.7 and 6.6; 20.5 and 1.5 |
| cutoff stages 0.0610, 0.0086, 0.0053 | buckets 1, 2 and 3 to 4 | 0.0610, 0.0086, 0.0053 |
| count-rule stages 0.0074 to 0.0247 | buckets 1 to 6 | 0.0074, 0.0186, 0.0204, 0.0271, 0.0247 |
| delivered 1.293, made 0.589, pruned 0.703 | `Q_SEEN`, `Q_MADE`, the four rules | 1.293, 0.589, 0.703 |
| Stockfish 0.139, 0.124, 3.16, 0.080 | its counters over 147,667,144 | 0.139, 0.124, 3.16, 0.080 |

- **The finding against C.4.5 section 9.1 is right.** Basilisk's 0.243
  generations are its 0.221 interior stages, in-check nodes among them,
  and 0.022 in-check quiescence stages; the two sum to `QUIET_GEN` exactly.
  Stockfish's 0.124 leaves out its 0.080 evasion generations. "32% against
  20%" divides the first by interior entries and the second without
  evasions. C.4.5's split and waste figures do not use the sentence.
- Two small things. The 14.8 ns of W2 is the fetch and the check test
  (13.2) plus the exchange tests of the two rules that ran one (1.6), not
  the first two alone. "Only `src/eval.cpp` moved" is loose: 17 files under
  `src/` changed since `47aa69e`, all evaluation but three; the picker, the
  kernel, the histories and `board.cpp` did not change, which is what the
  claim needs.

#### 2. The ledger

- No entry file and no index line names a killer, a countermove or a
  refutation stage. They were dropped at B.2 inside the cluster, under
  rule 3, with no gate of their own (`search_programme_2026-10-06.md`,
  the dispositions table; gated as BAS-S23). The B.2 architecture review
  did not ask for the categorical run. No retry trigger was recorded, so
  none is unmet.
- BAS-D01's "ordering is TT and capture driven" was read on the old
  search, with killers in it. It is not evidence against them.
- PLAN's C.8.3 names the refutation stage as the first candidate, and
  PLAN's C.8 lead gives the reason a 5 Elo item runs before Phase H.
- BAS-S68 is free and S is the series: section 3's last entry is BAS-S67
  and no file or document names S68. The draft lacks the base revision's
  hash, which the template asks for.

#### 3. Code facts

- **Stages** are as section 1.3 says, and the new stage has one place:
  after `GoodCapture`'s loop, before `QuietInit`.
- **Store points.** `update_all_stats`' quiet branch
  (`search_history_core.cpp` 186) and the early table cutoff's quiet bonus
  (`search_kernel_core.cpp` 857 to 861). The second runs before the cutoff
  is decided, so it stores when the rule-50 or graph check then refuses
  the cut; `ss->in_check` is set by then.
- **The clear's place**, line 637, is ahead of the drop into quiescence
  and behind four early returns, none of which searches a child.
- **`table_move_usable`** is a full legality test of 16 arbitrary bits but
  for B1's encoding: a pawn's plain move to the last rank, a diagonal step
  to an empty square, castling without the right or through an attack are
  all refused.
- **`skip_quiets()`**, the excluded move, the root (`root_` is non-null
  only there) and in-check quiescence (the same picker, depth 0, always in
  check) are as described. The move loop reads the picker's source for
  diagnostics only.
- **The count rule** is `(lmp_base + depth² × lmp_square_scale / 16) /
  (2 − improving)` with 4 and 16, and `move_count` counts pruned moves.
- **Per thread:** `hist_` and the stack are members of one `Searcher`; the
  stack is rebuilt in `kernel_begin_search`. The table is 14 × 64 × 2 =
  1,792 bytes.
- **Stockfish 16:** the clear at `ss + 2`, the store rule, the stage not
  gated by the skip, and the two uses of killer 1 that 9.6 does not take
  are as the packet says.

#### 4. Soundness

- A stored move is never a promotion or an en passant capture, and a move
  that is a capture here fails condition 5 and comes from the capture
  stage instead. None is skipped.
- The countermove's index is the same board read at store and at read.
  After a null move and at the root there is none.
- Nothing random is added, and nothing is shared between threads.

### Notes

- **The price of time.** BAS-M31 reads 129 Elo a doubling, which is 1.85
  Elo a percent near 1%; the 1.5 is its 61.7 Elo over the 38.8% step. Both
  are against Stockfish 16, as section 13 says.
- **The in-check share** is probably above the packet's 10%. An in-check
  node skips every rule that returns before the move loop, so it reaches
  the quiet stage more often than its share of nodes.
- **The gate binary.** The pre-game record should show the ON arm's
  `bench 13` on the PGO binary that plays, built through the arm option,
  so that the head is not gated against itself.
- **`first_denied_quiet`** changes meaning in 9.4 and has no test named.
- **The pre-game list** in the draft states four passes and one failure
  ("a rise of 5.0% or more") under "a return if it fails".
- **Where the count runs.** The count decides a research question inside
  an `[I2]` leaf. The packet offers the other order itself; either is
  consistent with the rules as long as the rule is frozen first.

### Not checked

- Triumviratus's record and the reason Stockfish dropped killers.
- `docs/DESIGN.md` section 3 against the invariants the packet lists.
- Whether `tools/run_c45_node.py counts` reads new counters without a
  change, and the hour the packet prices for ticket 1.
- The Wald figures in B3 against the options tool at the new cap.

## Amendment 2 — research, 2026-12-08, before any read: the review answered, the director's decisions, and the shadow count's final specification

Amendment 1 is the independent review, verbatim. Sections 1 to 14 stay as
written; this amendment says which sentences it replaces. I checked each
finding against the source before ruling on it. Nothing was built or
counted. The only thing run was the gate arithmetic of A2.4.

**For the implementer of the count: A2.12 is complete in itself.**

### A2.1 Rulings

| Finding | Ruling | In one line |
|---|---|---|
| B1 | accepted | a stored move must be a plain quiet encoding, tested ahead of legality and at the store |
| B2 | accepted, all three parts | slots are copied once at the stage's entry; `ok` is judged inside each subset; five subsets |
| B3 | accepted; the director's decisions | SPRT `[0,3]`, cap 12,070 pairs, stands; C.8.3 stays in `RESEARCH` until the count is read |
| S1 | accepted, and taken further | the form changes: refutations no longer obey the skip; the cutoffs it can lose are counted |
| S2 | accepted; the line stays | the figure is not a bound; a read within 3 ns of the line is decided by convention, and is ruled as frozen anyway |
| S3 | accepted | the shadow's own legality tests are counted apart and proved absent from `LEGAL` |
| S4 | accepted | the hold moves to where the node rise meets the build's own saved share |
| S5 | accepted | three corrections, and the predictions the changes move are registered again |
| S6 | accepted | an upkeep test with planted defects; a test for `first_denied_quiet` |

The review's two small things and its notes are answered in A2.10.

### A2.2 B1: a second encoding of a legal move

**Checked.** `Board::is_legal` (`src/board.cpp`) reads `move_type(m)`, bits
12 and 13, and reads bits 14 and 15 only through `promo_type`, which no
path of a `NORMAL` or `CASTLING` move calls. `make_move` and
`make_castling` leave those bits zero (`src/move.h`). So 16 bits with a
legal from, to and type and a stray bit 14 or 15 pass
`table_move_usable` and equal no generated move. The table move can be
such a value, and both store points take the table move. The finding is
right.

**Rule.** A *plain quiet encoding* is a move whose type is `NORMAL` or
`CASTLING` and whose bits 14 and 15 are zero.

- Section 9.4 gains a condition between "differs from every earlier
  slot's move" and `!is_capture_stage`: **`m` is a plain quiet encoding**.
  A2.11 gives the list whole.
- Section 9.3's store gains: **it does nothing when `m` is not a plain
  quiet encoding.** A slot then never holds a move that cannot be
  delivered, and the countermove table does not keep one for a game.
- Test 1 stays as written and now agrees with 9.4. It gains one case: a
  legal quiet of the position with bit 14 or 15 set is never delivered,
  and the store helper refuses it.

The table move's own gap is outside the leaf (A2.10).

### A2.3 B2: what the count left to its author

**(a) When the slots are read. Checked:** the picker is built before the
move loop, and the singular search re-enters `negamax` on the same stack
entry while the table move is being handled, before the picker reaches its
second stage. By 9.3 that search may store a killer and a countermove at
this ply. So the moment matters, and the packet named two.

**Decision: the three slots are copied once, at the `next()` call that
first reaches the refutation stage** (the good captures are spent). The
node gives the picker where to read, not copies: this ply's killers and
the countermove's cell, or no cell when no previous move was made.

- Why not at construction, as Stockfish 16 does: the exclusion search
  ran in this very position. Its best quiet is the most relevant stored
  move there is, and reading at the stage is what lets it be tried.
- Why once and not slot by slot: a deeper node can overwrite the
  countermove's cell while killer 1 is searched. One copy makes the
  three slots a fixed list for the node.
- This replaces section 9.4's "Read." sentence. Section 6.1's "at that
  moment" is the same moment: in the head the call that spends the good
  captures is the call that reaches `QuietInit`.

**(b) `ok` inside a subset.** Accepted. A slot is `ok` in a subset when it
passes its own tests and no *earlier slot of that subset* holds the same
move. A countermove equal to killer 1 is `ok` in the subsets without
killer 1.

**(c) Which subsets.** Accepted: killer 2 has no state without killer 1.
The five that can be built, with the names the counters use:

| Name | Slots |
|---|---|
| `K` | killer 1 |
| `KK` | killer 1, killer 2 |
| `C` | the countermove |
| `KC` | killer 1, the countermove |
| `KKC` | killer 1, killer 2, the countermove |

This replaces "each of the seven non-empty subsets" in section 6.1.
Killer 1 is the same move whether one killer or two are kept, so one
shadow state serves all five.

### A2.4 B3: the director's decisions

Recorded as the director's, made on 2026-12-08 on the review's B3 and on
section 8's offer. The maintainer was away.

1. **The instrument that stands is the one that needs no grant: SPRT
   `[0,3]` nElo, cap 12,070 pairs.** It conforms to PLAN §2 rule 5 and
   `agents/measurement.md`. The cap is where the drift model puts 90% of
   runs at the expected +5. The fixed matches and `[0,5]` stay in the
   entry as departures the maintainer may grant before the first game.
   Nothing changes after a game.
2. **C.8.3 stays in `RESEARCH` until the shadow count is read.** The
   count is this leaf's cheapest test and runs inside it. After it I
   rule, by A2.13.

**The figures**, from the options tool's own model. Its definitions were
executed unchanged (seed 720072, 40,000 simulated runs, 100.3 games a
minute, 1.772 nElo an Elo) at the new cap:
`tools/results/c83/gate_s68.py` and `gate_s68.txt` (SHA-256 4FF9CF83…07FE
and C3549BD6…30D3).

| True worth | H1 | H0 | Cap | Mean length |
|---|---:|---:|---:|---:|
| 0 | 0.5% | 10% | 90% | 11,774 pairs, 3.9 h |
| +2 Elo | 15% | 0.3% | 85% | 11,641 pairs, 3.9 h |
| +3 | 39% | 0 | 61% | 10,820 pairs, 3.6 h |
| +4 | 69% | 0 | 31% | 9,441 pairs, 3.1 h |
| +5 | 90% | 0 | 10% | 7,892 pairs, 2.6 h |
| +8 | 100% | 0 | 0 | 4,712 pairs, 1.6 h |

- Longest 4.0 hours. The reviewer's own arithmetic gave 1%, 16%, 41%,
  71% and 91%; the tool's figures are the ones used.
- Against my pick: at +3 it keeps 39% where a fixed 8,000 pairs keep
  62%, and at zero it runs 3.9 hours against 2.7. It keeps a null one
  time in two hundred against one in twenty.
- **What this replaces.** Section 10's "My position: option 1" stays on
  record as my position and does not stand. Section 10's option 4 (cap
  20,000) is not offered. Section 8's decision is replaced by A2.13.
  Section 9.8's ticket 1 is done under C.8.3, not C.8.4.

### A2.5 S1: refutations and the skip

**Checked, and the review understates it.** With `skip_quiets()` obeyed
the stored moves can spend the whole allowance, and then none of
history's quiets is tried, its best among them. At depth 1, not
improving, with a table move, the allowance is one quiet: the node would
try killer 1 where the head tries history's first choice. Section 5's
count-rule bullet called the displaced quiet "rated last"; that is wrong
when the allowance is spent.

There is a second fault, mine. Section 6.1 counts a cutoff stage as
answered whenever the cutting move is an `ok` slot. That is true only if
every `ok` slot is tried, which section 9.4's first condition prevents.
The count and the form disagreed.

**Decision, substantive, before any read: refutations are delivered
whether or not `skip_quiets()` has been called.** The skip stops
generation and the delivery of generated quiets, as today.

- It is the donor's measured shape at the one place where order feeds
  pruning. My reason for departing was the picker's contract, not chess.
- Each stored move gets its try. The review's case (killers fail, the
  countermove cuts) is then found.
- It makes section 6.1's definition true as written.
- **Replaces:** section 9.4's condition 1 and its sentence "When
  `skip_quiets()` has been called the stage ends at once"; section 9.6's
  first bullet, which is withdrawn; test 4 (A2.11); in section 5, the
  count rule's second sentence, which now reads: *a refutation takes one
  of the places the rule allows; when the stored moves spend the
  allowance the stage never generates, and then none of history's quiets
  is tried.*
- A stage entered after the skip (0.005 a node in the head) now tries
  its stored moves. That is new work, counted in the legality cost.

**The cost that remains, named.** A node where the head cut on a quiet
that is no stored move, and whose allowance the stored moves spend, loses
that cutoff: it never generates. The shadow counts these stages as
`LOST`, with their quiets. They are left out of `net`: counting the time
of a destroyed cutoff as a saving would reward the damage. No line is set
on `LOST`, because nothing converts a lost cutoff into ns. It is recorded,
it lowers my prior for the order (A2.9), and the gate reads it.

The review's second point is taken too: a count-rule stage whose skip was
set by a quiet that then cut is a cutoff stage. The shadow now classes by
the cutoff first (A2.12).

### A2.6 S2: what the figure is, and how the line is read

Accepted. The shadow figure is not a lower bound. After this amendment it
leans:

| Part | Leans |
|---|---|
| a stored move that would cut where another move cut | under |
| the `LOST` stages' time, left out on purpose | under |
| the generation's fixed cost charged to quiets by moves | over, 1 to 3 ns |
| the cheap tests before `is_legal`; the 1.5 ns of upkeep, a guess | either, under 1 ns |

The stage whose skip fired on a capture set aside is no longer counted
(A2.12, class `OTHER`).

- **The line stays at 11.4 ns.** It is H.2's and C.4.5's 3%, older than
  this packet, and I cannot show it was mis-set. It is not moved.
- **What the error does to the reading.** A read between about 8.4 and
  14.4 ns is decided by the convention of C.4.5's unit times and of this
  specification, not by evidence that the form is worth more or less
  than 3% of the node. The rule is applied as frozen all the same
  (A2.13), and the record will say when the read fell in that band.
- **Replaces** section 6.2's sentence "The shadow is a lower bound on the
  unchanged tree, so a build under four fifths of it is not doing what
  was modelled" with: *the four-fifths rule is a wiring check: a build
  that saves under four fifths of what its own count modelled is not
  doing what was modelled.* Section 6.1's "so answered cutoff stages are
  a lower bound" holds for that one part only.

### A2.7 S3: the shadow's legality tests

Accepted. C.4.5's patch counts inside `Board::is_legal`, so a shadow that
validates its slots would add about 0.27 a node to `LEGAL` and overstate
`saved` by about 3.3 ns. The specification keeps them apart and proves it
(A2.12, parts 6 and 12): `LEGAL` on `bench 13` must equal the port
build's. The head's `l` in section 6.2 is `LEGAL` from the shadow run,
which then holds no shadow call.

### A2.8 S4: the tree hold

Accepted. The sentence "it would cancel the whole predicted saving" was
wrong at 5.0% against a saving of 3.7%.

- **Replaces** section 6.2's hold with: *a rise in the cohort's node
  total at depth 10 that is at or above the build's own `saved` share of
  the node (`saved` / 378.7) goes to research for a written cause before
  any game.* At that point the two zero-game figures together say the
  build reaches depth no sooner than the head.
- It is a diagnostic in PLAN rule 8's sense: a failure needs a written
  cause, and research may release the build with one.
- Rule 8's own speed screen is time to depth from a pooled speed read.
  That needs the maintainer's leave and an idle host. It is offered, not
  required: the gate's nodes a second show the time afterwards.

### A2.9 S5: corrections, and the predictions registered again

**Clerical corrections, before any read.**

- **Refutations delivered.** Section 7's 0.13 [0.08, 0.19] a node, and
  "40% of them end the stage", did not follow from its own 1.3 `ok` slots
  at about 0.19 eligible stages a node. Corrected below.
- **The time's share.** The games' line priced 3.9% where `saved` was
  3.7%. One figure is used below.
- **The in-check share.** Section 2's "0.06 to 0.07 stages a node" and
  section 7's 10% disagreed. Section 2 should read "0.05 to 0.08"; the
  share is predicted at 13% [7, 20], which gives 0.069. The review's
  note that 10% was low is right: an in-check node skips every rule
  that returns before the move loop.

**Substantive, before any read.** The form changed (A2.5), the in-check
stages are small (about 4.5 quiets) so the eligible stages hold more
quiets each, and `LOST` is new. Where the in-check stages sit among the
three classes is not known; the centre moves by less than either
assumption would move it. These figures replace section 7's. Bands are
80%; rates are per made move on the cohort; subset `KKC` unless said.

*The shadow count:*

| Quantity | Predicted |
|---|---|
| in-check share of interior quiet stages | 13% [7, 20] |
| eligible stages a node | 0.19 [0.175, 0.205] |
| `ok` slots an eligible stage | 1.3 [0.9, 1.8] |
| cutoff stages whose cutting move is an `ok` slot | 50% [32, 65] |
| count-rule stages answered | 16% [8, 26] |
| stages answered a node | 0.050 [0.027, 0.074] |
| quiets not scored a node | 1.08 [0.60, 1.65] |
| legality tests added a node | 0.27 [0.20, 0.34] |
| `LOST`, share of cutoff stages | 8% [4, 15] |
| `net`, the best subset | 12.2 ns [4.5, 20]; 3.2% [1.2, 5.3] |
| the best subset | `KKC` 0.45; `KC` 0.35; another 0.20 |

- At or over the line: **0.53** (was 0.50).

*The build, if the count passes:*

| Quantity | Head (C.4.5) | Predicted |
|---|---:|---|
| eligible stages that end without generating | 0 | 31% [19, 43] |
| quiet generations a node | 0.243 | 0.183 [0.158, 0.208] |
| quiets scored a node | 4.62 | 3.30 [2.8, 3.8] |
| refutations delivered a node | 0 | 0.24 [0.16, 0.32] |
| legality tests a node | 0.19 | 0.46 [0.38, 0.56] |
| `saved` | | 16 ns [10, 24]; 4.2% |
| cohort nodes at depth 10 | | within ±3%, 0.75; the hold, 0.10 |

- The build's `saved` is above its shadow because the `LOST` stages do
  not generate either, and because a stored move can cut where another
  move cut.
- It qualifies and no hold fires: 0.83 (was 0.85).

*The games, if the build qualifies:*

- **+5 Elo, band 0 to +10**, unchanged. Time: 4.2% of the node at 1.5
  Elo a percent, +6.3. Order: −1.3, with a standard deviation of 3; the
  lost cutoffs are why it is lower than section 7's −0.5.
- Above zero: 0.88.
- Kept by the instrument that stands (H1): **0.66**. By a fixed 8,000
  pairs it would be about 0.72; the review is right that section 7's
  0.68 was low for its own inputs.
- **The chain, before any read:** 0.53 × 0.83 = 0.44 reaches a gate;
  × 0.66 = **0.29** kept.

Falsifiers and stop rules are section 7's, with the hold as A2.8 states
it.

### A2.10 S6, the review's small things and its notes

**S6, accepted.** Section 9.7 gains two tests, each shown live by planted
defects:

- **Test 11, the upkeep.** The store is one helper that a test can call
  without a search. The test binds: nothing is stored in check; a new
  move shifts killer 1 to killer 2 and the same move changes nothing; a
  move that is not a plain quiet encoding is refused; the countermove is
  written at the piece standing on the previous move's destination and
  that square; nothing is written when the previous move is none or the
  null move. Under `CORE_NODE_CHECK`, at every `negamax` entry both
  killers of `ss + 2` are `MOVE_NONE` after the clear, beside the check
  `cutoff_cnt` already has. Planted defects: a store in check, a store
  without the shift, the index taken from the move's origin, a missing
  clear.
- **Test 12, `first_denied_quiet`** (diagnostic builds). It returns the
  first generated quiet that the skip keeps back and that the refutation
  stage does not deliver; a stored move is never denied.

**The two small things, both right; clerical.**

- Section 1.2: the 14.8 ns of W2 is 13.2 for the fetch and the check
  test and 1.6 for the exchange tests of the two rules that ran one.
- Section 1.1: 17 files under `src/` changed since `47aa69e`, all
  evaluation but `parameters.cpp`, `search_diagnostics.cpp` and
  `search_worker.cpp`. The picker, the kernel, the histories and
  `board.cpp` did not change, which is what the counts need.

**The notes.**

- *The price of time.* Both readings of BAS-M31 stay in section 13's
  limit; the 1.5 is PLAN's.
- *The gate binary.* Taken: the pre-game record shows the ON arm's
  `bench 13` on the PGO binary that plays, built through the arm option.
- *The pre-game list* is rewritten as conditions that pass (the entry).
- *The base's hash* is in the entry.
- *Outside the leaf:* the table move has B1's gap today. A table move
  that is a second encoding of a legal quiet is delivered from the table
  stage and again from the quiet list, since `fill` compares for
  equality. It needs a key collision or a torn entry. Reported, not
  acted on.

### A2.11 The handoff's clauses as they now read

For tickets 2 to 5, if the count clears them. Everything in section 9 not
named here stands.

**9.3, the store, complete.** The helper does nothing while
`PRICE_PROBING()`, nothing when `ss->in_check`, and nothing when `m` is
not a plain quiet encoding. Otherwise it shifts the killers and writes
the countermove as section 9.3 says.

**9.4, read.** The node gives the picker this ply's killers and the
countermove's cell (none when no previous move was made). The picker
copies the slots built once, at the `next()` call that first reaches the
stage.

**9.4, a slot's move `m` is delivered** only when all of these hold,
tested in this order:

1. `m != MOVE_NONE`;
2. `m != tt_move_` and `m != excluded_`;
3. `m` differs from every earlier slot's move;
4. `m` is a plain quiet encoding;
5. `!is_capture_stage(board, m)`;
6. `table_move_usable(board, m)`.

A slot that fails is passed over. A slot is tested only when it is
reached. The stage delivers its refutations whether or not
`skip_quiets()` has been called; after the stage, `QuietInit` generates
unless it has.

**9.7, test 4, replaced.** `skip_quiets()` at the start: the capture
stage and the deliverable refutations in slot order, and no generated
quiet. After the first generated quiet: that quiet, the refutations
before it and the capture stage, and no other generated quiet.

**9.7, tests 11 and 12:** A2.10.

**The picker's header comment** must say what the skip now means.

### A2.12 The shadow count: final specification

Self-contained. It measures, on the head's own tree, what a refutation
stage would have answered. It delivers nothing and changes no move.

**1. Base.** `tools/results/c83/basilisk-counters.patch`, the port of
C.4.5's counters to the head (SHA-256 22E6FA39…63A5), already proved
neutral as `tools/results/c83/basilisk-c83-port.exe`. The shadow is a
second patch on top of it, kept beside it with its SHA-256. Build as the
port was built. Nothing under `src/` is committed.

**2. State kept.**

- Two moves in every stack entry, killer 1 and killer 2, `MOVE_NONE` by
  default. The stack's rebuild at every `go` therefore clears them.
- One move for each `[piece][square]` in `CoreHistoryTables`
  (`HIST_PIECE_NB` by `SQUARE_NB`), `MOVE_NONE` at construction and after
  `clear()` in both of its modes. `age()` leaves it alone.

**3. Cleared.** At every `negamax` entry, on the line that sets
`(ss + 2)->cutoff_cnt = 0`: both killers of `ss + 2` become `MOVE_NONE`.

**4. Stored.** One helper, called with the move `m` at two places:

- in `update_all_stats`, in the branch where the best move is not of the
  capture stage, with that best move;
- at the early table cutoff, where the quiet table move is given its
  bonus (`tt_score >= beta`, `tt_move_playable(tt_move)`, not
  `tt_capture`), with the table move.

It stores nothing when `ss->in_check`, and nothing unless `m` is a plain
quiet encoding: type `NORMAL` or `CASTLING`, bits 14 and 15 zero.
Otherwise:

- if killer 1 is not `m`: killer 2 takes killer 1's move and killer 1
  becomes `m`;
- if `(ss - 1)->move` is neither `MOVE_NONE` nor `MOVE_NULL`: the table's
  entry for the piece standing on that move's destination, at that
  square, becomes `m`.

**5. Read.** Only the picker `negamax` builds, never quiescence's.

- At construction it is given the address of this ply's two killers and
  the address of the countermove's entry for `(ss - 1)->move`, or none
  when that move is `MOVE_NONE` or `MOVE_NULL`.
- A stage is **eligible** when the picker's depth is above 0, it has no
  root ordering, the side to move is not in check, and `next()` reaches
  `QuietInit`, whether or not `skip_quiets()` has been called by then.
- On reaching `QuietInit` in an eligible stage, before anything is
  generated, the three moves are copied once: killer 1, killer 2, the
  countermove (`MOVE_NONE` when there is no entry).

**6. The test of one slot**, on the copied move `m`, in this order:

1. `m != MOVE_NONE`;
2. `m != tt_move_` and `m != excluded_`;
3. `m` is a plain quiet encoding;
4. `!is_capture_stage(board, m)`;
5. `table_move_usable(board, m)`.

- The slot **reaches** when 1 to 4 hold, and **passes** when all five do.
- The call in 5 must not count in C.4.5's `LEGAL`. It counts in
  `C83_SHADOW_LEGAL`.
- In a subset, a slot is **`ok`** when it is in the subset, passes, and
  no earlier slot of the subset holds the same move. It is **tested** in
  a subset when it is in the subset, reaches, and no earlier slot of the
  subset holds the same move.

**7. What the kernel tells the picker**, in the patch only:

- Before each `picker.next()` of `negamax`'s move loop, the count rule's
  limit as it is then: `(lmp_base + depth * depth * lmp_square_scale /
  16) / (2 - improving)` when the node is not the root and the side to
  move has a piece other than pawns and king; no limit otherwise. The
  rule's other conditions (a move already searched, a best score above
  a tablebase loss) are not modelled.
- When the node fails high on a move whose source is `Src::Quiet`: that
  it was cut by a quiet.

**8. What the picker keeps for the stage's end:**

- `Q`, the quiets scored, and `D`, the quiets delivered (C.4.5's patch
  has both);
- the last quiet delivered;
- at `QuietInit`: `A`, the limit less the moves this picker has delivered
  so far (the quiet that would set the skip is the `A`-th);
- when `skip_quiets()` is first called with quiets left: whether the last
  move delivered was a quiet.

**9. Classes**, at the picker's end, of an eligible stage:

- **`PRESKIP`**: the skip had been called before `QuietInit`. Nothing was
  generated.
- **`CUT`**: the node was cut by a quiet. The cutting move is the last
  quiet delivered.
- **`COUNT`**: not `CUT`; `skip_quiets()` was called with quiets left,
  and the last move delivered before that call was a quiet.
- **`OTHER`**: the rest (the list ran out, the skip came on a capture,
  the search stopped).

**10. For each subset** `K`, `KK`, `C`, `KC`, `KKC` (A2.3), with `n` its
`ok` slots and `t` its tested slots in the stage:

| The stage | Counted for the subset |
|---|---|
| `CUT`, and the cutting move is an `ok` slot | `ANS_CUT` + 1; `AVOIDED` + `Q`; `LEGAL` + the tested slots up to and including that slot |
| `CUT`, the cutting move is no `ok` slot, and `n >= A` | `LOST` + 1; `LOSTQ` + `Q`; `LEGAL` + `t` |
| `CUT`, otherwise | `MISS` + 1 when `n >= 1`; `LEGAL` + `t` |
| `COUNT`, and `n >= D` | `ANS_COUNT` + 1; `AVOIDED` + `Q`; `LEGAL` + `t` |
| `COUNT` otherwise, `OTHER`, `PRESKIP` | `LEGAL` + `t` |

**11. Counters printed** at exit, one line each as `c45 NAME value`,
beside C.4.5's own lines, which `tools/run_c45_node.py counts` stores as
they are:

- stages: `C83_ELIGIBLE`, `C83_PRESKIP`, `C83_CUT`, `C83_COUNT`,
  `C83_OTHER`; `C83_CUT_Q` and `C83_COUNT_Q`, the quiets scored in those
  classes; `C83_ROOT_STAGES`, the stages of `negamax`'s picker that
  generated at the root, and `C83_INCHECK_STAGES`, those that generated
  in check below it;
- slots, over eligible stages: `C83_PASS_K1`, `C83_PASS_K2`,
  `C83_PASS_CM`; `C83_CM_EQ_KILLER`, the countermove equal to a killer;
  `C83_OK0` to `C83_OK3`, stages by their `ok` slots in `KKC`;
  `C83_CUT_HIT_K1`, `C83_CUT_HIT_K2`, `C83_CUT_HIT_CM`, `CUT` stages
  whose cutting move is that slot's move and passes;
- for each subset `S`: `C83_S_ANS_CUT`, `C83_S_ANS_COUNT`,
  `C83_S_AVOIDED`, `C83_S_LOST`, `C83_S_LOSTQ`, `C83_S_MISS`,
  `C83_S_LEGAL` (`C83_KKC_AVOIDED` and so on);
- the store: `C83_STORED`, `C83_STORE_IN_CHECK` and
  `C83_STORE_ENCODING`, the calls refused for each reason;
- `C83_SHADOW_LEGAL`.

**12. Proofs that the build changed nothing**, all before the cohort is
read:

- `bench 13` is 3,781,256, and `c45 MADE` on it is 3,781,256;
- every C.4.5 counter on `bench 13` equals the port build's, `LEGAL`
  among them;
- on the cohort's first five positions, depth, nodes and best move equal
  the release build's, as the port's did.

And on the cohort run itself:

- `C83_ELIGIBLE` = `C83_PRESKIP` + `C83_CUT` + `C83_COUNT` + `C83_OTHER`;
- `C83_CUT` + `C83_COUNT` + `C83_OTHER` + `C83_INCHECK_STAGES` +
  `C83_ROOT_STAGES` = the sum of every `END_INT_*_B*` counter;
- for each subset, `ANS_CUT` + `LOST` + `MISS` is at most `C83_CUT`, and
  `ANS_COUNT` at most `C83_COUNT`.

A proof that fails stops the read; the figure is not looked at.

**13. The run**, once, with no game on the host:

    .venv/Scripts/python.exe tools/run_c45_node.py counts --engine tools/results/c83/basilisk-c83-shadow.exe --family basilisk --out tools/results/c83/counts-shadow.json

**14. The figure**, in ns a node, for each subset `S`, `MADE` the made
moves:

    net(S) = (15.8 × C83_S_AVOIDED − 12.4 × C83_S_LEGAL) / MADE − 1.5

15.8 ns is a scored quiet of a stage that never runs, 12.4 ns a legality
test (both C.4.5's), 1.5 ns the upkeep and the duplicate filter.

**15. The line.** The largest of the five `net` values is **11.4 ns or
more**, 3.0% of the 378.7 ns node. The subset to build is the one with
the largest `net` at one decimal; among equals, the fewest slots, then
the order `K`, `C`, `KK`, `KC`, `KKC`.

**What to hand back:** the patch and its SHA-256, the proofs' outputs,
`counts-shadow.json`, and the five `net` values. No reading of them
beyond the proofs and the arithmetic of 14.

### A2.13 The ruling after the count

Mechanical, and frozen here:

- **The largest `net` at or over 11.4 ns:** C.8.3 closes
  `READY_FOR_IMPLEMENTATION`. C.8.4 is tickets 2 to 5 of section 9.8 for
  the subset A2.12 names, on section 9 as A2.11 amends it.
- **Under 11.4 ns:** C.8.3 closes `NO_CHANGE`, C.8.4 is dropped, and
  section 12's first retry trigger stands.
- A proof that fails, or a count that cannot be read as specified, is
  neither: it comes back here.
- The record states the figure, where it fell against the band of A2.6,
  and the calibration against A2.9.

**State.** C.8.3 `RESEARCH`, waiting on the count. BAS-S68 is registered
with this amendment, before the count is read.

## Amendment 3 — research, 2026-12-08, before any read: five counter definitions settled

The implementer, building the shadow count from A2.12, asked three
questions and stated two readings. Each was checked against the source.
Nothing was built, run or read. Points 1, 2, 4 and 5 move no input of
`net`. **Point 3, as ruled here, does**, and the reason is given.

### A3.1 `LOST` with no stored move (part 10, row 2)

- **The question.** As written, a `CUT` stage with `n = 0` and `A <= 0`
  counts as `LOST`, though the form would deliver nothing there.
- **Checked.** `A <= 0` can happen. After a capture raises alpha below
  beta, `depth` falls by the fail-high reduction (`search_one`,
  `depth -= KLIT(fh_red_by)`), and the limit with it. The skip is called
  only at the next fetch, which comes after the picker has reached
  `QuietInit`. The rule's unmodelled conditions do the same.
- **Rule.** `LOST` needs `n >= 1` and `n >= A`. A stage that is not
  `PRESKIP` always delivers its first quiet, so the quiet that sets the
  skip is the `A`-th or the first, whichever is later.
- **Completes** part 10's second row, which reads: *`CUT`, the cutting
  move is no `ok` slot, `n >= 1` and `n >= A`*; and part 8's "(the quiet
  that would set the skip is the `A`-th)", which reads: *the `A`-th, or
  the first when `A` is under 1*.
- `MISS` and `LEGAL` are the same either way: a stage with `n = 0` was
  never a `MISS`, and `LEGAL` takes `t` in both rows.

### A3.2 `C83_CM_EQ_KILLER` (part 11)

- **The question.** With every slot empty, `MOVE_NONE` equals
  `MOVE_NONE`.
- **Rule.** Counted when the copied countermove is not `MOVE_NONE` and
  equals the copied killer 1 or killer 2, whether or not it passes the
  tests.
- **Completes** part 11's "`C83_CM_EQ_KILLER`, the countermove equal to
  a killer".

### A3.3 What "reaches" means, and `C83_SHADOW_LEGAL` (part 6)

- **The question.** "The call in 5" can be the `table_move_usable` call
  or the `is_legal` call inside it. The implementer proposed to count
  the `is_legal` calls in `C83_SHADOW_LEGAL` and to leave the subsets'
  `LEGAL` on tests 1 to 4.
- **Checked.** `table_move_usable` (`src/move_picker_core.h`) calls
  `Board::is_legal` only when a piece of the side to move stands on the
  move's origin. C.4.5's `LEGAL` counts inside `is_legal`, and its
  12.4 ns is the time of one such call. A slot stopped at the origin
  costs two loads.
- **Rule, a clerical correction of part 6.** A slot **reaches** when
  tests 1 to 4 hold *and a piece of the side to move stands on its
  origin*: exactly when `is_legal` is called for it. "Tested in a
  subset", and so every `C83_S_LEGAL`, follow that.
- **Why this and not the proposal.** Section 6.1 froze `LEGAL(M)` as "the
  slots of `M` that reach `is_legal`". Part 6's "reaches when 1 to 4
  hold" was my restatement, and it dropped the origin test. Left as it
  was, the count would charge 12.4 ns for calls the build never makes,
  and section 6.2's `saved`, which reads the real `LEGAL`, would not be
  measuring the same thing as its own shadow.
- **What it does to the figure.** It lowers every `C83_S_LEGAL` by the
  tested slots whose origin holds no piece of the side to move, and
  raises `net` by 12.4 ns for each, over `MADE`. My guess is 0.2 to
  0.5 ns. It is a guess, the line does not move, and A2.9's prediction
  stands as registered.
- **`C83_SHADOW_LEGAL`** is the `is_legal` calls the shadow itself
  makes, the ones C.4.5's `LEGAL` would otherwise have counted. Each of
  the three copied slots is tested once a stage, duplicates included.
  So `C83_SHADOW_LEGAL` is at least `C83_KKC_LEGAL`, which is one more
  identity for part 12.
- **Completes** part 6's two bullets, which read: *the slot reaches when
  1 to 4 hold and a piece of the side to move stands on its origin, and
  passes when all five do*; *the `is_legal` call inside test 5 must not
  count in C.4.5's `LEGAL`; it counts in `C83_SHADOW_LEGAL`*.

### A3.4 The store's counters (part 11): the reading is right

- A store call in check with a move that is not a plain quiet encoding
  counts in `C83_STORE_IN_CHECK` alone: the reasons are tested in the
  order part 4 gives them.
- `C83_STORED` is every call not refused, also when killer 1 already is
  that move. The countermove may still be written by such a call.

### A3.5 The slot counters' population (part 11): the reading is right

`C83_PASS_K1`, `C83_PASS_K2`, `C83_PASS_CM`, `C83_CM_EQ_KILLER` and
`C83_OK0` to `C83_OK3` run over every eligible stage, `PRESKIP` among
them. So `C83_OK0` + `C83_OK1` + `C83_OK2` + `C83_OK3` = `C83_ELIGIBLE`.

### A3.6 What moves and what does not

| Point | `AVOIDED` | `LEGAL` | `MADE` | `net` |
|---|---|---|---|---|
| 1, `LOST` | same | same | same | same |
| 2, `C83_CM_EQ_KILLER` | same | same | same | same |
| 3, "reaches" | same | lower | same | higher, by my guess 0.2 to 0.5 ns |
| 4 and 5, the readings | same | same | same | same |

The implementer's claim holds for the three points as they proposed
them. It does not hold for point 3 as ruled.

**State.** C.8.3 `RESEARCH`, waiting on the count. A2.12 with this
amendment is the specification.

## Amendment 4 — research, 2026-12-08, after the read: the count, the ruling and the calibration

### A4.1 The result

The shadow count was built to A2.12 with Amendment 3 and read once, on
the cohort, after every proof of part 12 had passed
(`tools/results/c83/proofs.txt`). I recomputed the five figures from
`counts-shadow.json` (SHA-256 6E7E8A82…E055) with part 14's formula; they
agree with the implementer's to the third decimal. `MADE` is 146,461,589.

| Subset | Stages answered a node | Quiets not scored a node | Legality tests a node | `LOST` | `net` |
|---|---:|---:|---:|---:|---:|
| `K` | 0.0191 | 0.452 | 0.057 | 7,173 | 4.926 ns |
| `KK` | 0.0237 | 0.562 | 0.075 | 18,810 | 6.455 ns |
| `C` | 0.0142 | 0.367 | 0.064 | 10,040 | 3.501 ns |
| `KC` | 0.0300 | 0.739 | 0.110 | 23,349 | 8.813 ns |
| **`KKC`** | **0.0338** | **0.828** | **0.125** | 28,426 | **10.034 ns** |

- The largest is `KKC`: 13.08 ns saved, less 1.55 for legality and 1.5
  for upkeep. It is 2.65% of the 378.7 ns node.
- The head's own rates in the same run are C.4.5's: 4.62 quiets scored,
  0.243 quiet generations and 0.189 legality tests a node. C.6's
  constants did not move the stage.

### A4.2 The ruling

**By A2.13: the largest `net`, 10.034 ns, is under 11.4 ns. C.8.3 closes
`NO_CHANGE`. C.8.4 is dropped. No engine code is written and no game is
played.**

- The read is inside the band A2.6 named (8.4 to 14.4 ns): the unit
  times' convention decides it, not evidence that the form is worth less
  than 3% of the node. It is ruled as frozen, as registered.
- **Do I think the rule gave the wrong answer? No, and I cannot show
  that it did.** The count leans under where a stored move would cut in
  a stage the head cut with another move: 2.21 million cutoff stages had
  a stored move that was not the head's cutting move, and if about a
  quarter of them would cut, the figure crosses the line. It leans over
  by 1 to 3 ns in the generation's fixed cost. The sign of the sum is
  unknown.
- At 2.65% the form is worth about 4 Elo before the order is counted.
  That is an item of "about 5 Elo or less", which is Phase H's by the
  maintainer's rule, and it is what the line was there to sort.
- **The one test that could show otherwise** is the build behind its
  switch read by section 6.2's count, which sees the stages this count
  cannot and the real legality cost. It costs an implementation session
  and no game. It is not run now. Its trigger is A4.5's.

### A4.3 Calibration against A2.9

Bands are 80%. Subset `KKC`.

| Quantity | Predicted | Read | |
|---|---|---|---|
| in-check share of interior quiet stages | 13% [7, 20] | 16.7% | in |
| eligible stages a node | 0.19 [0.175, 0.205] | 0.186 | in |
| `ok` slots an eligible stage | 1.3 [0.9, 1.8] | 0.68 | **out, low** |
| cutoff stages whose cutting move is an `ok` slot | 50% [32, 65] | 47.4% | in |
| count-rule stages answered | 16% [8, 26] | 3.5% | **out, low** |
| stages answered a node | 0.050 [0.027, 0.074] | 0.034 | in |
| quiets not scored a node | 1.08 [0.60, 1.65] | 0.83 | in |
| legality tests added a node | 0.27 [0.20, 0.34] | 0.125 | **out, low** |
| `LOST`, share of cutoff stages | 8% [4, 15] | 0.30% | **out, low** |
| `net`, the best subset | 12.2 ns [4.5, 20] | 10.0 ns | in |
| the best subset | `KKC` 0.45 | `KKC` | as the likeliest |
| at or over the line | 0.53 | under | |

Six of ten banded quantities inside. The four misses are one error.

- **What the model got wrong: how often a stored move exists.** I gave
  each slot about an even chance of passing. Killer 1 passes in 29% of
  eligible stages, killer 2 in 12% and the countermove in 31%; 49% of
  eligible stages have no stored move at all.
- **And where.** With the slots as scarce as they are but spread evenly,
  about 7% of count-rule stages would be answered. 3.5% are. Stored moves
  are scarcest where the allowance is shortest.
- **Why they are scarce is not measured.** The counters do not say which
  test a slot fails: empty, the table move, a capture here, or illegal.
- **What held.** When a stored move exists it is very often the move:
  47% of all cutoff stages are answered from 0.68 slots a stage. The
  cutoff route was priced right. The count-rule route, which I priced at
  a third of the saving, is a tenth of it.
- **Two errors cancelled.** Fewer slots cost less legality (1.55 ns
  against 3.3) and lose almost no cutoff, so `net` landed inside its
  band with half its inputs outside theirs. The band was right for the
  wrong reasons in part; it should not be read as a calibrated model.
- **The order risk I named in A2.5 was overstated.** The stored moves
  spend the allowance, and lose the head's cutoff, in 0.30% of cutoff
  stages, not 8%.
- Section 7's first prediction (11.3 ns) was nearer than A2.9's 12.2.
  The correction for small in-check stages was right in direction (the
  eligible cutoff stages hold 24.1 quiets, not 20.5) and was swamped by
  the missing slots.

### A4.4 What the count teaches, for H.2's item

Evidence, from this one count on the head's tree:

- **The saving is the cutoff route.** About nine tenths of the quiets
  not scored come from stages a stored move would have cut; the count
  rule closes a stage inside the stored moves in 3.5% of count-rule
  stages.
- **The countermove and killer 1 carry it.** Killer 1 alone reads
  4.9 ns; the countermove adds 3.9; killer 2 adds 1.2.
- **A cheaper validator is not the lever.** Legality is 1.55 ns of the
  figure. At half its cost the figure is 10.8 ns, still under the line.
  Section 12 named a validator at half cost as one thing that could
  bring the retry; alone it cannot.
- **The lever is the half of the stages with no stored move.** Any
  retry has to count why a slot is empty or refused before it designs
  anything.
- **The like-for-like gap to Stockfish 16** is 0.060 stages a node
  (0.184 non-check interior stages against its 0.124), not the 0.097
  C.4.5 §9.1 implies. The stored moves, as counted, answer 0.034: a
  little over half of it.
- **Nothing here is strength.** No build exists, so the order's worth is
  as unknown as before.

### A4.5 Retry trigger

Section 12's first trigger stands as written: **a cohort count, by this
specification, on a later classical head in which the best subset's
`net` reaches 3% of that head's node.** From this count: that needs the
stored moves to be present in clearly more than half of the eligible
stages, or the stage's cost a quiet to rise. On the network head the
stage is a smaller share of a dearer node, so I expect no retry there.

The other forms are where section 12 put them: futility ending the stage
is H.2's, with "quiet checks after the skip"; the check test is X1's, in
H.4.

### A4.6 Limits of the read

- One author wrote the shadow patch and the program that recounted its
  counters on `bench 4` and `bench 7`; the two agree on all 59.
- `C83_STORE_ENCODING` is 0 everywhere, so the store's refusal of a
  second encoding was never exercised.
- An earlier shadow build, before Amendment 3, ran `bench 13` and the
  cohort's first five positions for the proofs only. None of its shadow
  counters was printed or kept, and no subset figure was seen before the
  cohort read.
- The files are under `tools/results/c83/`, with their hashes in its
  `SHA256SUMS`: the two patches, `basilisk-c83-shadow.exe`,
  `counts-shadow.json`, `figure.py` and `figure.txt`, `proofs.txt`,
  `recount.py` and its two outputs.

**State.** C.8.3 `CLOSED`, `NO_CHANGE`. BAS-S68 is closed with it.
