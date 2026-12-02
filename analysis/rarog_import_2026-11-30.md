# Rarog import, 2026-11-30: the node's cost, the cyclic clock and the joint test

- State / class: delivered; the source of the PLAN changes of 2026-11-30, `R3`
- Owner / date: agent, 2026-11-30, at the maintainer's request, from a note
  the maintainer supplied in the session and from Rarog's live repository
  at `b7c06c0` (branch `d12`), under the exception in `agents/research.md`
  (an import the maintainer asks for). Records only: no Rarog source was
  read, and its uncommitted board changes were left alone.
- Decision taken: maintainer, 2026-11-30: §5's four proposals are written
  into PLAN, with two reads added to C.4.4 (§7). No Rarog result is
  adopted: every figure of its is a prior.

**Recommendation.** Add one zero-game leaf after C.4.4 that profiles
Basilisk's node beside Stockfish 16's under one rule, and take the
`movestogo` time-loss read out of turn. The first because two thirds of the
gap to Stockfish 16 (98 ns a node, near 40 Elo if all of it went) was closed
in C.4.2 on a hypothesis and has no owner before Phase H. The second because
Basilisk has never played a cyclic control and the joint test waits on it.
Most of the rest Basilisk already has.

Labels: **evidence** is measured or read in a record, **inference**
interprets it, **hypothesis** is prospective.

## 1. Scope and method

- **Rarog, read at `b7c06c0`:** `docs/experiments/RAR-M92.md` and
  `RAR-M93.md`; `analysis/d1631_node_profile_2026-11-23.md`;
  `analysis/d120_board_interactions_2026-11-30.md`; PLAN's D.20, D.21, D.22
  and E.5; one table of `analysis/d163_history_prefetch_2026-11-24.md` and
  the registration of `analysis/d162_bench_vs_play_2026-11-23.md`.
  RAR-P63 and RAR-R36 to RAR-R38 were taken through those texts.
- **The note's figures were checked against those records** and agree, with
  one exception: "history tables laid out as aligned lines, −2.9%" was not
  found in the files read and stays the note's. Its "pre-tests lost three
  times" is C.12's three threat-based exits (−0.86%, −0.58%, −1.54%).
- **Basilisk:** the records named in §2 and the source at the head of
  `c43-speed-pass`, whose clock files are master's (`b5b8817`; the diff over
  `search_worker.cpp`, `search_worker.h`, `search_root.cpp`,
  `parameters.cpp` and `engine.cpp` is empty). Stockfish's cyclic branch was
  read in the local checkout at `1e7e6bde` (`src/timeman.cpp`).
- Nothing was built, timed or played.

## 2. Each item against Basilisk's records

| # | Rarog's item | Basilisk's record | Status |
|---|---|---|---|
| 1 | Build `41d952f` reads −25.2 [−42.9, −7.6] against Stockfish 16 HCE, 1.35 times slower | BAS-M27 on that evaluation, −39.8 [−48.0, −31.6]; BAS-M31 on master's head, −28.4 [−36.5, −20.4]; 1.39 to 1.41 times slower | **Have** |
| 2 | Node rate priced at 1.67 Elo a percent; measure Basilisk's own | BAS-M31's odds read: +61.7 ± 11.3 for 39.4% of nodes a move, 1.57 Elo a percent, 129 a doubling | **Have** |
| 3 | A profile beside Stockfish 16 under one rule, split in four, with the quiescence share of both trees | C.4.2's split by the oracle's hybrids: evaluation 43 to 50 ns, the rest 98 ns; no profile of Stockfish beside it | **New** (§3.1) |
| 4 | What Rarog's search side was | Another search: Stockfish 19's shape, not Reckless's | **Differs** (§3.2) |
| 5a | Waste: the quiet stage, evaluations a node, key hints for pruned moves | B.8.8 §1.2 counted most of it; the exact part is already the donor's form | **Have, one count missing** (§3.3) |
| 5b | Trades: each table, term and slot priced both ways | Clusters were gated whole on the clock; no table was priced alone | **New as a method** (§3.4) |
| 6a | The exchange test asks its limit before it looks for a recapturer | `see_ge` is the donor's swap form already | **Have** (§3.5) |
| 6b | State kept by the make that nothing reads | None found | **Have** (§3.5) |
| 6c | Repeated exchange tests and capture generations (20.5% repeat, 5.4% settled; 9.5%) | 20.6%, 10.2% and 8.7% here (`analysis/rarog_board_handoff_2026-11-14.md` §5); closed in B.8.8 §7 | **Have, closed** |
| 6d | Counters at call sites before a replay | B.8.8 §1.2 and C.4.3's step 0 did it this way | **Have** |
| 7 | Negatives | B.8.8 §7 holds the same ones; BAS-P04, BAS-P31; B.8.8's Return 1 | **Have**, priors added |
| 8 | Cyclic controls | The budget is Stockfish's, never played | **New** (§3.6) |
| 9 | The joint test | None | **New**; Rarog registers it (§3.7) |

Items 1 and 2 in one line each:

- **1.** Rarog's 622 games agree with Basilisk's 3,000 inside both
  intervals. Its 1.44M against 1.95M nodes a second are the GUI's per-game
  means; Basilisk's own runs read 2.01M against 2.79M and 1.96M against
  2.72M. New and small: +28.0 [+8.5, +47.7] against Stockfish 11.
- **2.** BAS-M31 priced the same gap the other way round, by shortening
  Stockfish's clock, on 3,000 games an arm. Its retry trigger already takes
  the pair again on both clocks after the pass (C.4.4).

## 3. The items that need more than a line

### 3.1 The profile beside Stockfish 16 (item 3)

- **Evidence, Rarog.** One sampled profile of each engine on 281 game
  positions at 150,000 nodes, charged function by function under one rule:
  +101.5 ns a node, of it search side +76.7, evaluation +31.5, table −7.3,
  board +0.2. Quiescence nodes are 32.7% of its tree and 46.9% of
  Stockfish 16's, so a node is not one unit of work across the two.
- **Evidence, Basilisk.** C.4.2 (§2.2) split 142 ns with the oracle's
  hybrids on kept games: the evaluation's implementation 43 ns, the rest of
  the node 98 ns. The board is level with classical Stockfish's on
  Basilisk's call mix (BAS-P32). Basilisk's own node is profiled by region
  and by line (B.8.5, B.8.8, C.4.3's step 0).
- **What is missing.** Nothing splits the 98 ns. C.4.2 closed it on H2, a
  hypothesis: "the search's design a node … Nothing at an identical tree
  recovers it". No profile of Stockfish sits beside Basilisk's, and
  Stockfish's quiescence share, quiets a node and table cost were never
  read. Rarog's split moved two of its own packet's figures (the
  evaluation from a sixth to a third, the table from +19 to −7.3 ns).
- **Inference.** At BAS-M31's price the 98 ns are near 40 Elo if all of
  them went (510 to 412 ns is 0.31 of a doubling). They cannot all go; how
  much can is what the profile says.

### 3.2 The search side (item 4)

Rarog's figures describe a Reckless-shaped kernel. Read in Basilisk's
source:

- **A quiet's score** (`src/move_picker_core.cpp:80`) reads seven tables
  (the main history, the pawn history, continuations 0, 1, 2, 3 and 5) and
  the low-ply history near the root, with two context terms: a check bonus
  that runs an exchange test for a checking quiet, and the threat-escape
  term. Rarog's reads six tables and five terms at 9.73 ns; Stockfish 16's
  five and one at 3.31.
- **Quiets scored a node:** 4.49 on the cohort (0.237 generations of 18.93,
  B.8.8 §1.2), against Rarog's 5.00 and Stockfish 16's 3.27.
- **Correction:** five slots, read once a node (`correction_value`,
  `src/search_history_core.cpp:271`), 1.74% of cohort samples (B.8.8 §1.1).
  Stockfish 16 has none.
- **Threat maps are not built at every node.** They are built once a quiet
  stage, at its first quiet of a knight, bishop, rook or queen (the
  donor's form). Rarog's 7.7 ns item does not exist here.
- **Quiescence entries:** 0.407 a node on the cohort (B.8.8 §1.2,
  razoring's re-entries not taken out). Not the same count on the same
  positions as Rarog's two figures.
- **Inference, a lead and not a measurement.** At B.8.8's 400 ns a node the
  quiet scoring's history loads (5.14% of samples) are about 21 ns and the
  correction read about 7, against 10.8 ns for all of Stockfish 16's quiet
  scoring in Rarog's profile. That names perhaps 15 to 20 of the 98 ns.
  The rest is unattributed.

### 3.3 Waste (item 5a)

- **Have.** B.8.8 §1.2 on the cohort: 18.93 quiets scored a generation and
  5.21 delivered, so 72% are never delivered; a generation delivers no
  quiet in 1.5% of cases, one in 39.0% and two in 13.1%. Evaluations a
  node: 0.499.
- **The exact part is already here.** Only the count rule ends the stage
  (`picker.skip_quiets()`, `src/search_kernel_core.cpp:1328`); a stage
  entered after it generates and scores nothing
  (`src/move_picker_core.cpp:180`). Quiet futility prunes one move and
  goes on (`src/search_kernel_core.cpp:1434`), as the donor's does. In
  Rarog futility drops every quiet left, which is where half of its
  stages end.
- **Key hints for pruned moves do not exist here.** The predicted key is
  computed in `do_move` (`src/search_worker.h:385`), after every pruning
  test. Rarog's 31.6% has no counterpart.
- **Missing.** What ends a stage (a cutoff, the count rule, the list) and
  at which quiet, and how many delivered quiets are pruned before the
  make, by rule.
- **Closed here, and Rarog agrees on why.** B.8.8 §7 closed "scoring fewer
  quiets": the best is unknown until all are scored, so no exact form
  exists and the item is a playing change. New is one prior Rarog
  carries: Trinity's record of a like change, 18% faster on game
  positions and +18.6 ± 3.9 Elo. It is unverified here.

### 3.4 Trades (item 5b)

- **Evidence.** Every cluster of Phase B passed a gate on the clock, so
  each cluster's time is paid for as a whole. No single table, term or
  slot was priced alone.
- **Differs from the note on timing.** The note says Basilisk's
  evaluation is settled. Its form is; its values are not until C.9, and
  C.5 to C.7 still move its cost and scale. The search is frozen through
  Phase C until C.8, which refits it once. A mechanism removed before
  that fit is refitted with it; one removed after needs a second fit. So
  the pricing belongs at C.8's entry.
- **The counter-argument.** These verdicts are the classical line's only.
  Under the network the node is dearer and the same tables a smaller
  share of it, so Phase F prices them again (Rarog's E.5 says the same of
  its own). That is two releases of use, 1.12.0 and 1.13.0.

### 3.5 The board (items 6a, 6b)

- **The exchange test** (`src/board.cpp:1755`) is Stockfish's swap form:
  two value exits before any lookup (`:1781`, `:1797`), one attackers
  lookup, and inside the loop the value test right after each attacker is
  chosen and before the slider lookups (`:1882`). A round that finds no
  attacker ends before the answer flips and one that fails the value test
  ends after it, so the two outcomes differ and Rarog's skip has nothing
  to remove. A count would read zero by construction.
- **State without a reader.** The make keeps four derived keys (pawn,
  minor, two non-pawn) and each is read by `correction_value`
  (`src/search_history_core.cpp:275`); the piece-square sums are read by
  the evaluation since E1; the checkers by the search. None is unread.
  This was a scan of the board's fields (`src/board.h:53`), not an audit
  of every helper.

### 3.6 The cyclic clock (item 8)

**Evidence, read in source** (`src/search_worker.cpp:80`):

- the horizon is `movestogo`, at most 50;
- the planning clock is the clock plus the increments to come, less
  `Move Overhead` times the moves to go plus two, at least 1 ms;
- the optimum is that clock times the smaller of
  `(0.88 + ply / 116.4) / movestogo` and `0.88 × clock / planning clock`;
- the maximum is `1.3 + 0.11 × movestogo` times the optimum, at most
  `0.8097 × clock − overhead`, and never under the optimum;
- Basilisk's own reserve then holds the maximum two overheads under the
  clock (and 30 ms more with helpers).

The formula and its constants are Stockfish's cyclic branch at `1e7e6bde`
(`src/timeman.cpp:140`). Absent beside it is the donor's cut when behind on
the clock, which D.1 already lists.

**Inference, no game played:**

- The share factor passes 1 at ply 14 and is 1.55 at ply 78. From move 8
  each optimum is more than an even share of what is left, before the
  root's factors (the low effort step, ×1.20, is in force on about 56% of
  iterations, D.1) and up to 5.7 times that at the maximum with 40 to go.
- On a period's last move the optimum and the maximum are both 0.88 of the
  clock, capped at the clock less 20 ms. With 100 ms left the hard limit
  is 80 ms.
- So Rarog's finding is to be expected here at least as strongly: little
  clock at a period's end, where a host stall forfeits.

**Evidence, the record:** no ledger entry was played under `movestogo`, and
the only test is a parse test (`tests/test_uci_protocol.cpp:439`).
Colosseum CLI has no moves-per-period control; fastchess 1.8.0 is on the
host (`D:\chess\fastchess`). `tools/diag/pgn_time_census.py` takes each
side from the board, so it does not have the fault Rarog's scripts had
(sides by ply, mixing the arms in 593 of 1,363 games), but it reads
Colosseum's comments and not fastchess's.

**Rarog's priors for D.1:** two repairs of its budget bought nothing
(−32 nElo at `40/10` and −279 at `40/1` for a cap on long thinks; the
second repair read level), and its twelve time losses were an uninstall
running on the host. D.1 already holds Triumviratus's like negative, a
lower cap on the longest thinks at −27.1 ± 17.0.

### 3.7 The joint test (item 9)

Rarog registers it (its D.22): one field, one runner, played at `3+0.03`
and at a cyclic control of like length (`40/3` the candidate), each
engine's rating against the field compared between the two. Basilisk
supplies one build and nothing else. Its result enters here as an
observation and an input to D.1.

**The build I would enter:** master's head as BAS-M31 rated it,
`tools/test_engines/basilisk-c511-head-pext-pgo.exe`, SHA-256
31E63F9A59A2FA2ED3E9235E4123B7609C6198CBE6CE5E0320EF995E240EE989 (the file
on disk matches). Its standing at `3+0.03` is known, and its clock code is
the branch's. It is reported to the maintainer once §5's read B has run on
it without a time loss.

## 4. Not worth doing here

- **The 1,600-game price read** (item 2). BAS-M31 has the figure, tighter,
  and C.4.4 takes it again.
- **A count of unneeded recapturer searches** (6a). The donor's order is in
  place.
- **Exchange answers kept a node, and ProbCut's captures handed on** (6c).
  Closed in B.8.8 §7 under their ceilings; Rarog's counts now agree.
- **History prefetch, an aligned history layout, a branch that skips a
  lookup** (7). Closed; this record adds Rarog's −4.74% [−6.49, −2.99] on
  its rebuilt search to the prefetch's closure.
- **Lazy threat maps, and key hints only for moves that are made** (4, 5a).
  Both are already the form here.
- **A repair of the cyclic budget before a loss is seen** (8). Rarog's two
  bought nothing.
- **A Basilisk registration of the joint test** (9). It is Rarog's.

## 5. Proposed steps

Written into PLAN on 2026-11-30, as §7 lists. B and A each need an idle
host.

**B. The clock under `movestogo`: a time-loss read — `[V]`, out of turn.**

- *Place.* Before C.10.5's cut, and now if the joint test is to run soon.
  C.10.2 is a retired number, so the choices are a leaf C.10.6 marked
  `(ANY TIME)` with the cut as its deadline, or a renumber of C.10.3 to
  C.10.5. I would take the first: this is work genuinely done out of turn.
- *The read.* Self-play of §3.7's build on fastchess: 400 games at `40/1`,
  then a longer one at `40/10` (Rarog played 2,000). Registered as a
  `BAS-R` entry before any game. Read: time losses, the clock left at each
  period's last move (median and least), the share of moves past three
  shares. Sides from the board, never from ply parity.
- *Host.* Idle, updates paused, nothing installing. The maintainer's run.
- *Rule.* A time loss on a host shown idle is a defect and is repaired
  before the cut, in the cyclic branch only, so that sudden death and
  `bench 13` stay exact. With none, the control is recorded as read and
  the small clock at a period's end as a known property.
- *Then* the build's name and hash go to the maintainer for Rarog's D.22.
- *Cost.* A small Python launcher and a reader for fastchess's comments;
  under an hour of host time.

**A. C.4.5 `[R3]` The rest of the node beside Stockfish 16's — after C.4.4.**

- *Question.* How do the 98 ns split between the tree's shape, mechanisms
  Stockfish 16 lacks, and everything else? H2 is tested, not assumed.
- *Instrument.* The pass's head as a Profile build and `sf_16` built with
  debug information from the local checkout, both on the game cohort at
  150,000 nodes, both charged function by function under one written rule
  into search side, evaluation, table and board. The rated binary's rate
  is applied to the debug build's shares. Quiescence nodes are counted at
  the same point in both trees, and quiets scored a node and the time a
  quiet in both. The oracle's hybrids stay the check on the evaluation's
  block.
- *Counts on Basilisk,* by throwaway counters in a scratch build as B.8.8
  §1.2 took its own: §3.3's missing ones.
- *Output.* The split, and a list in three kinds: exact items of 0.5% of
  cohort samples or more, waste that changes play, and trades. It decides
  whether C and D below happen.
- *Falsifier of H2.* The search side holds under half of the 98 ns.
- *Stop rule, to freeze at registration.* If mechanisms and waste together
  are under 3% of the node, the list goes to H.1 and C.8 gains nothing.
- *My prior (hypothesis).* Search side 60 to 80 of the 98 ns; mechanisms
  Stockfish 16 lacks 25 to 45; the tree's shape 10 to 25.
- *Cost.* About a day of tooling (the rule for two engines, in Python; a
  counting copy of `sf_16` kept under `tools/results/foreign-patches/`),
  one idle-host session, no games.
- *Why here and not at C.8.* The search is frozen until C.8, so its block
  of the split stays true through C.5 to C.7; only the price and the
  evaluation's block are read again. And C.8's leaves must be known
  before C.8.1 chooses its surface. Against: a read belongs in its
  consumer, and C.8.1 is the consumer. The maintainer's call; I would
  take it at C.4.5.

**C. C.8.1 gains an input: mechanisms priced both ways.**

- From A's list, each trade candidate gets a switch that removes it
  alone: a continuation table of the quiet score, the pawn history in
  ordering, the low-ply history, the check bonus's exchange test, each
  correction slot.
- Its price is its tree value at equal nodes beside its cost in node
  rate, at the price read on that head.
- The mechanisms whose cost exceeds their value leave together before the
  joint fit, which refits what they fed. One gate, the fit's.
- Stop rule: with no mechanism whose cost exceeds its value by 2 Elo,
  nothing is removed.
- If A's list holds such candidates, C.8 gains a switch leaf and a
  pricing leaf ahead of the fit, decided at A's close. No leaf is added
  now.

**D. H.2 gains an input: the quiet stage's unread work.**

- B.8.8 §7's closed item with Rarog's D.21 and Trinity's prior beside it.
- A's counts decide its place: at a ceiling of 3% of the node or more it
  joins C.8's cluster as one gated item; under that it stays in H.2.

**Order.** C.4.3 and C.4.4 as planned; B whenever the host is free; A as
C.4.5, before C.5 (the note's "find where the node goes before more
evaluation work"); C and D at C.8, if A's list supports them.

## 6. Unknowns

- How Basilisk's 98 ns split. §3.2's 15 to 20 ns pairs two profiles from
  different positions and is a lead only.
- The clock Basilisk really leaves at a period's end. §3.6 reasons from
  the formula; the search's own stops are not in it.
- Whether fastchess's margin and Colosseum's treat an overrun alike.
- Whether Trinity's quiet-stage record describes a search near enough to
  Basilisk's to be a prior at all. It was not read here.

## 7. Addendum, 2026-11-30: what was decided, and the levers

**Decided by the maintainer, the same day:**

| Proposal | In PLAN |
|---|---|
| B, the `movestogo` time-loss read | C.10.6 `[V]`, marked `(ANY TIME)`, before C.10.5's cut |
| A, the profile beside Stockfish 16 | C.4.5 `[R3]`, after C.4.4 |
| C, mechanisms priced both ways | an input to C.8.1 |
| D, the quiet stage's unread work | an input to H.2 |
| The cyclic clock's priors and the joint test | inputs to D.1 |
| Two reads beside C.4.4's frontier pair | the pair at `10+0.1`, and time by phase on its games |

**Why the two reads.** The maintainer asked whether the import gives the
levers to pass Stockfish 16 HCE. It does not: C.10.6 is a check and C.4.5
an instrument. The figures are Basilisk's own:

- The gap is −28.4 [−36.5, −20.4] at equal time and +33.2 when both
  engines search the same nodes a move (BAS-M31). The deficit is
  throughput, and closing it on speed alone needs about 17% more nodes a
  second at 129 Elo a doubling.
- The pass kept E1 at +1.20% and E2 at +2.34% on `bench` (BAS-P62,
  BAS-P64): about a fifth of that, and not yet read in games (C.4.4).
- Closing the rest on speed would take about 60 of the 98 ns. Rarog found
  almost none of its own search-side gap removable at an identical tree.

| Lever | Step | Size |
|---|---|---|
| The speed pass | C.4.4 | 4 to 5 Elo at BAS-M31's price; built, not yet gated |
| The 98 ns: waste and trades | C.4.5, then C.8 or H.2 | unknown; the profile decides |
| King danger and the structure constants fitted in games | C.7 | unsized: the king-danger knobs sit where a static fit left them, and no game has priced them |
| The search refitted on the new evaluation | C.8 | unsized; the last joint fit was attributed +28.2 in self-play (`analysis/b111_checkpoint_2026-11-18.md`) |
| Time by phase | D.1 | unsized; the head spends 43% of its time at phase 18–24, where the whole deficit is realised, and Stockfish 48%; Rarog's whole-form clock read +30.0 ± 8.8 |
| The endgame cluster and the refit cycles | C.5, C.6 | about zero against the frontier |

- **Inference.** C.7, C.8 and D.1 may hold more than the 23 Elo left
  between them. None is priced on Basilisk, and BAS-E68 shows how such
  priors fail: the donor's king and passer values were worth 30 and 67
  in the donor's search and −5 in Basilisk's.
- **Why the pair at `10+0.1`.** Every frontier read is `3+0.03`, one
  thread, one host. On other hosts the same field read −13.9 [−36.1,
  +8.2] (BAS-M29) and −2.6 [−24.8, +19.5] (BAS-M30), observations both.
  A deficit that is throughput moves with the hardware and, by
  hypothesis, with the clock.
- **Why the census.** It is free on games C.4.4 plays anyway, and it
  sizes in time the one unpriced lever aimed at the phase where the
  deficit is realised. It is not Elo evidence.
