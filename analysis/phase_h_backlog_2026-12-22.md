# Phase H's backlog: what each leaf starts from

Moved word for word out of PLAN's Phase H on 2026-12-22, when the classical stage
closed: these leaves open only after the network (F.10, G.3), and PLAN keeps their
titles, triggers and one line for each item. Everything here is a candidate with its
source and evidence, not a commitment. A leaf opens by reading its section, and first
asks of each item whether the network has already answered it. A later finding for one of
these leaves is added here, dated.

"This leaf" is the leaf of the section. Steps A to E are closed: their text is in
`docs/archive/`.

## H.1 — Refinement backlog triage

From C.7.6 (2026-12-08; BAS-O26, BAS-E72), the relational tables' retry
record:
- **The five tables** (F6, F10, F11, F12, F15), built behind
  `EVAL_RELATIONAL` with their fitted values and not kept: +1.5 ± 3.1
  Elo over 8,000 pairs, one-sided 95% bound −1.06, at a cost of 2.07% in
  nodes a second. With every existing value held the screen read
  +3.04e-4 of static gain, and the fitted vector reads +2.88e-4 on the
  validation and test splits.
- **The cost is the retry's condition.** Either a cheaper form, at about
  1% or less, or a refit of the old values beside the tables. One
  rewrite that read the tables less often did not make them cheaper
  (2.46%), and what they cost is not profiled.
- **F4 and F5** pass the static screen and did not fit the cluster's
  5 ns a node: F4 `KING_PAWN_OWN`, an own pawn by its place from its own
  king, net +1.20e-4, and F5 `KING_PAWN_ENEMY`, from the enemy king,
  +6.4e-5, each read alone and about 2.25 ns by estimate.
- **F14**, pieces by the enemy king's wing, is a near miss and not an
  item: net +3.77e-5 against a line of 4.0e-5. It is named so that a
  retry of the cluster knows it.
From C.4.1 (2026-11-28): the Rarog note's candidates C (a rook on
its seventh in the endgame) and D (several pieces attacked at once),
each expected under 5 Elo, and the concept residual screen (TE-1),
which had no evaluation deficit left to explain in Basilisk's own
search (`analysis/rarog_import_2026-11-26.md` §5 to §7;
`analysis/c511_residual_2026-11-27.md` §20.1).
From C.5.2 (2026-12-04, maintainer;
`analysis/c52_endgame_occurrence_2026-12-04.md` §10 and §11.6): queen
endings with pawns, only-move precision. An open item with no
mechanism known, here or in the donor: 73 of the head's 318 half
points discarded in tablebase endings (KQP-KQ 57), level with
Stockfish 16 HCE in the frontier games, and at most 1.0 Elo.
From C.7.1 (2026-12-07; BAS-E71, *Research read of the trigger*), one
position and not a rate: from `3k4/8/4K2P/3P4/8/6p1/8/8 b` the only
drawing move leads to a drawn KQP-KQ, and the head scores that line −323 to
−459 for the defender at 106,567 to 2,000,000 nodes, so the defender
cannot tell the draw from a loss. The first reading is how often drawn
KQP-KQ positions score so, before any scale rule is proposed.
From D.4 (2026-12-16; `analysis/hce_survey_placement_2026-12-16.md`
§5), which D.4's withdrawal on 2026-12-22 left untried: typed pins and
discovered-check blockers inside king danger (Sirius +4.6 ± 2.9);
threats priced by the side to move (Clockwork +2.0 and +2.4); a fully
fitted imbalance table (Clockwork +9.5 ± 4.5; the C.3.6 pin's retry); a
second mobility table for rooks and queens (no figure). Each is a
self-test prior, and each is a term of the hand-crafted evaluation, so
the triage first asks whether that evaluator still ships. Threats by
attacker, victim and defence stay out: their nearest form failed Rarog's
screen (RAR-E85). From the same packet, a retry and not an item: passers
graded by how many path squares are covered, held by `PassedPath`, opens
only on a residual read that puts the loss in passer positions by path
class.
Opens when F.10 and G.3 have closed, or earlier by maintainer decision
once two consecutive programme steps have each read under +5 Elo.
Re-ranks the backlog of H.2 and H.3 against the NNUE head: which items its
evaluation or search already covers, which need a network with buckets,
what each would cost to screen, and the screening order, registered
before any game. Sources: the items the Triumviratus review marks small
(`analysis/triumviratus_review_2026-11-03.md`) and any later donor read.
Added 2026-11-17 (B.11.1 declined its hybrid arms): whether Stockfish's
search has moved far enough past `sf_19`, a later release or master, to
re-read the donor's shape on the head's evaluation; RAR-O08's method
applies, Stockfish only.

## H.2 — Search refinements, one at a time

Each item alone against the head on the same binary, SPRT `[0,3]` run to
a decision with no early stop on a lean (Triumviratus's stopped leans
added up to nothing, TM-4); levers that tune together enter one SPSA
rather than many SPRTs.
Reverse futility's seek-mate cap (`B4RfpSeekMate`, B.6.6 row 16) is
this leaf's, on the network. Its switch leaves in B.8.2 and is rebuilt
here from `55e3010` (`search_kernel_core.cpp:1108`;
`analysis/b82_switch_inventory_2026-11-14.md` §3).
Rarog import input (2026-11-21, `analysis/rarog_import_2026-11-21.md`
§2.5):
- **Quiet checks after the skip.** Once late-move pruning or futility
  fires, the picker skips every quiet move left, direct checks among
  them (Stockfish's `skip_quiet_moves`, Reckless's alike).
  - On WAC positions and their continuations, Rarog's kernel with the
    skip then played a move allowing a mate in one in 1 of 123
    positions where a move avoids one, at every depth to 7. Without the
    skip it did not.
  - First a zero-game count of the same on Basilisk; then, if it fires,
    the skip that keeps direct checks, as one item.
Rarog import input (2026-11-30, `analysis/rarog_import_2026-11-30.md`
§3.3 and §5 D, after Rarog's D.21):
- **The quiet stage's unread work** moved to C.8.3 on 2026-12-03
  (maintainer, at C.4.5's close). The line set here was a ceiling of
  3% of the node, and C.4.5 read both of the item's wastes over it:
  13.2% and 3.4%.
  - **Back here since 2026-12-08** (C.8.3, `NO_CHANGE`; BAS-S68;
    `analysis/c83_quiet_stage_2026-12-08.md`, Amendment 4). The
    ceilings stand, but the one form with a mechanism reads under
    the line: a refutation stage (two killers and a countermove)
    would save 10.0 ns a node, 2.65%, by a count on the head's tree
    that delivers nothing.
  - **The record.** Half of the eligible stages have no stored move
    that passes; where one exists it is the cutting move in 47% of
    cutoff stages. The count rule closes a stage inside the stored
    moves in 3.5% of its stages. A legality test at half its cost
    leaves the figure at 10.8 ns.
  - **Retry trigger:** the same count on a later classical head
    reading 3% of that head's node or more. A retry first counts why
    a slot is empty or refused. On the network head the stage is a
    smaller share of a dearer node.
  - **Not read:** futility ending the stage, about 2% of the node
    and a pruning change. It is one item with "quiet checks after
    the skip" above, since each undoes part of the other.
Triumviratus review inputs (2026-11-03,
`analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
- Causal reduction: quiet siblings that touch none of a sibling's
  refutation squares reduced half a ply more (+4.27 ± 4.13) (TS-3).
- TT cutoff value damped toward beta (+2.2 ± 3.2 over 11,774) (TS-4);
  a softmax-gradient history update (+0.9 ± 3.4) (TS-5); a
  discovered-check ordering bonus (TS-6); the late-move count scaled by
  the continuous two-ply eval change (TS-8); no null move with a minor
  piece or less (+1.3 ± 2.3 in endgames) (TS-9).
- A low-depth hash-move extension with its per-line cap (+4.5 at 10 s,
  −9.4 at 40 s together with time rules) (TS-2); passed-pawn pushes in
  endgames reduced less and never pruned (+4.4 ± 6.8) (TS-10); a
  continuation correction six plies back with all correction weights
  rebalanced (TS-11); a draw value in defence (TS-18).
- Chess-knowledge ordering terms (outposts, safe attacks, king shield,
  passed pushes, promotion, bishop-pair capture): worth nothing alone,
  baked through an SPSA, then removing them gained +4.21 ± 2.79 on the
  next network (TS-7). Read only as SPSA coordinates beside the
  histories they compete with.
- Corrections and margins per network bucket (`CorrPhase` +3.2 ± 3.8,
  per-bucket pruning offsets +1.6 ± 4.3, piece values per bucket
  unbaked) (TS-12): only if F.7's network has buckets the search can key
  on.
B.3.4 input (maintainer decision 2026-11-04):
- Basilisk's kept forms against the donor's, each arm fitted: today
  `CoreHistoryFills` 0, `B3ProbCutTt` 0 and `B3ExtBudget` 1 (the
  fail-low store went to B.4). B.3.2 read the first two at −0.5 and
  +0.9 with the donor's form unfitted.
  - A paired run on one fitted arm is tilted toward whichever form the
    fit was made with, so the comparison refits each arm: the donor's
    forms switched on and refitted, against the current fitted arm,
    then one SPRT.
  - Until then Basilisk's forms stay, since they work.
B.6.6 input (2026-11-05): a departures row that reads under +5 there is
not cleared by a run on one fitted arm; it waits for the fair re-read
with both arms refitted, which was H.6's until it was dropped on 2026-12-23, as were the
B.3.4 forms above.
B.4.3 input (2026-11-06, `analysis/b43_cluster3_research_2026-11-06.md`,
research amendment 1 §4):
- A queen capture exempt from quiescence's gain rules. On the B.4.2
  head, of the queen captures that are not recaptures, 45.9% of those
  futility prunes and 27.3% of those the alpha-relative SEE rule prunes
  beat alpha when searched. The population is 26,810 decisions in
  31.2M nodes, about a twentieth of what the recapture exemption
  recovers, which is why it waits here.
  - The cause is unmeasured. The leading hypothesis is the evaluation's
    king-safety swing when a queen leaves the board; an even queen
    trade has an SEE of 0 on any value vector.
  - First reading: B.4.5's pricing by class on Cluster 3's arm, which
    exempts the recaptures. The item is worth a game only if the
    remaining queen captures still beat either rule more than 10% of
    the time there.
  - Cheapest test of the cause, before any game: the same pricing
    split by whether the capturing side's king is under attack.
  - The figure belongs to this evaluation: re-read after C.3 rebuilds
    king safety, and again on the network.
B.5 input, listed here from 2026-12-07
(`analysis/b5_cluster4_research_2026-11-08.md` §14 sent it here):
- **An iteration a stop interrupts.** Basilisk discards it whole
  (`src/search_worker.cpp`, the `stopped` break before the iteration's
  result is taken). The donor keeps a new best move the iteration had
  finished searching.
  - A case from C.7.1 (BAS-E71, KP-KP/EG0663) shows how long one
    iteration can run: the eleventh ends at node 5,007 and the twelfth
    at node 362,368 with the winning move. Budgets of 21,000, 64,000
    and 190,000 nodes all play the eleventh's drawing move. Whether the
    winning move was already the best at those stops was not read.
  - The most it can reach (2026-12-22, from BAS-R15's searches at `10+0.1`, one thread):
    99 of 1,402 end inside an iteration, 7.1%, 57 at the maximum and 44 by the fail-high
    stop, two by both. In how many of them a new best stood finished is not read.
  - First a zero-game count: how often a stop discards a finished new
    best, and how often that move is the better one.
  - It meets the fail-high stop, which plays the previous best, so it
    is read on the clock D.1 leaves.
B.6.4 inputs (2026-11-12, `analysis/b64_engine_audit_2026-11-12.md`
§5; each is the donor's behaviour, copied faithfully, with its
counter on the four-cluster head):
- The frame a re-entry rewrites. An exclusion search's own fail high
  counts in `cutoff_cnt` as a child's and moves 1.3 to 3.1% of all
  reduction decisions; 22 to 25% of exclusion searches leave the
  grandchildren's count above 1 for the table move's child; the
  leaked `move_count` misdates about 1% of fail-low bonuses
  (Triumviratus read the move count alone at about ±0.5). One switch
  that saves and restores the three fields around the exclusion
  search and the verification, each arm refitted on the three
  cutoff-count coordinates.
- IIR at a revisited fail-low node: 13 to 18% of IIR's reductions
  fall on a searched fail-low entry that has no move because the
  store keeps none. A switch exempting those; Rarog's −14.7 ± 13.8
  is the prior. First reading: B.16.2's pricing with a cell for it,
  which says whether the item deserves a game.
- The null verification that is a quiescence search: 19 to 38% of
  verifications, because the reduction's eval term has no cap. A
  floor on the verification's depth.
- The capture stage's under-promotions (F5): at most 0.19% of nodes
  in quiescence for a handful of fail highs; the donor's class is
  the re-read.

## H.3 — Time-management refinements at their own control

Each measured at the time control it acts at, never only at `3+0.03`,
and tuned against an external engine at release speed (TT-3); every
rule here was about zero at short controls on Triumviratus.
Triumviratus review inputs (2026-11-03,
`analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
- The surprise rule: ×1.2 time when the opponent does not play the
  predicted reply, silent while behind on the clock (+6.23 ± 6.75 at
  40+0.4, +0.7 ± 7.1 at 16+0.16) (TT-7).
- Less time while behind on the clock (+5.23 ± 4.72 at 6+0.06, +0.36 ±
  5.13 at 30+0.3) (TT-8).
- More time in a defence that is not lost, less with 24 or more pieces
  (+7.27 ± 7.08 at 40+0.4, the two never separated) (TT-9).
- A guard against saving time on an unconfirmed score jump, a graded
  surprise, more time when the PV trades into another bucket, a time
  share by phase (TT-10).
From D.1 (2026-12-15, maintainer; `analysis/d1_clock_research_2026-12-14.md`
§13.10):
- The donor's fail-high pair: no stop on a fail high past the optimum,
  and each re-search a ply shallower, against Basilisk's stop and
  full-depth re-search. Against it: WAC 137 to 119 (BAS-D17) and −10.9 ±
  9.4 (BAS-S53). For it: the re-search after a fail high is 30.6% of the
  nodes under the fitted clock's form, and BAS-S53's retry condition,
  `increaseDepth`, is met. Read on the network head, or sooner if a
  gate's census shows the fail-high stop ending more than 15% of
  searches.
- A tune against an external engine in colosseum-cli, if D.1's run
  against Stockfish 16 disagrees with its self-play gate by more than its
  interval (packet §13.11).

## H.4 — Throughput at an identical tree on the network head

Added 2026-11-11 (Rarog's H.4; `analysis/rarog_import_2026-11-11.md`).
B.8.5 and C.4.2 profile the classical engine, and F.5 covers the
network's inference. On the network head's profile, the leads that did
not pay there, or were never read, are read again where the network
changed what is hot: the board, SEE, picker, prefetch and layout items
of B.8.5's list (TB-4 to TB-8, TB-12, TB-14; TB-16 holds the
negatives). The profile is the first reading, and an item under 0.5%
of samples is not built. Each change is behaviour-neutral: the exact
fingerprint and the pooled read.
Added 2026-11-14 (`analysis/b7_frontier_review_2026-11-14.md` §3, §5):
the board forms that removed slider lookups and gained nothing on the
classical head are read again here, where the network's weights and
accumulators take the cache the slider tables sit in: `gives_check`
and make's checkers without lookups, SEE attackers from aligned
sliders, the generator's pins from aligned sliders, BAS-P26's
compressed tables. Their kernels are in the review's patch. They are
read first on B.7.5's replay and engine screen.
Added 2026-12-03 (C.4.5's close,
`analysis/c45_node_split_2026-12-02.md` §14.3; the maintainer's
decision: the classical pass is not reopened for them): four exact
candidates, each over the 0.5% line on the classical node and read
again on the network head's profile before any is built (superseded
2026-12-23, maintainer: E2.4 reads them on the classical head). They are
search and board work, which the network does not replace:
- the check test worked out per move (13.4 ns a node, a ceiling of
  about 7). C.4.2's D1 and B.7.5 are priors against it;
- the exchange test (19.5 ns against Stockfish 16's 13.8; the cause
  is not isolated);
- the picker's copy of the generated list (5.2 ns);
- the table's store, which scans its cluster again (5.5 ns against
  1.2).
The classical head's place, for the comparison (2026-12-22): Stockfish 16 HCE searches
1.158 times 1.13.0's nodes a second by the engines' own time (BAS-M46), and Rarog 1.066
times (BAS-M47). Each engine counts its own nodes.

## H.5 — The Linux host: what is left of the harness

Added 2026-11-12 at the maintainer's request, so that development can
move to Linux, or run on a second Linux host, when the maintainer
decides; the move itself is not scheduled. D.5 rewrote the harness in
Python on 2026-12-22, and the engine already builds and passes CI on
Linux. What is left:
- `tools/profile.ps1` samples through the Windows API, and
  `tools/oracle/build_oracle.ps1` builds the oracle. The historical
  `run_*.ps1` scripts are not ported.
- Linux acceptance: `tools/build_test.py` reproduces the bench fingerprint
  there, the byte-hash fixtures pass in a Linux checkout, and the shared
  tools' dry runs pass with Basilisk's builds.
- A pool's builds are likely the same bytes on Linux, and the runner refuses
  equal files in one arm, so a speed read there needs a way to state
  replicates (D.5).
- WSL2 tests function: dry runs, process handling. It is not a measurement
  host, because its virtual CPUs float over the host's cores, so placement
  checks and speed reads need native Linux.
- Windows-only opponents (Rybka and the other old gauntlet `.exe`
  engines) under Wine are Colosseum's to support, not Basilisk's.
  H.5 only reads those opponents' fault rate and time losses at
  `3+0.03` before a Linux gauntlet is trusted.
- Speed reads become specific to host and OS: both arms of a read or a
  gate run on one host under one OS.

## H.6 — Donor-form re-reads, both arms refitted — DROPPED 2026-12-23

Dropped by the maintainer: it could only bring the search nearer to Stockfish's, against
E2.12's aim. Basilisk's forms stay. The text below is kept as the record of the departures
and what was read of them; nothing here is work.

Added 2026-11-13 at the maintainer's request: every place the search
still keeps a form that is not the donor's is checked against `sf_19`
and tested, so that no departure stays a choice nobody measured
fairly. It runs last in the phase, on the search H.2's refinements
leave. The rows earlier leaves sent to "H.2 for the fair re-read" are
this leaf's; H.2 keeps the new mechanisms.
- **The check.** One census of the head against the donor, read afresh
  and not only from the departures tables: each place where the forms
  differ, Basilisk's form, the donor's, the prerequisite and whether it
  has landed, and the population counter on `bench 13` and the gate
  games. The tables and readings so far are the input:
  `analysis/b66_reconciliation_2026-11-12.md` §3 and §8 (B.6.6's 39
  rows), BAS-S59 and BAS-S60, and every later packet's departures table.
  Rows the network or time management owns go to F and H.3.
- **The testing.** For each row whose population can carry a game: a
  switch for the donor's form, then both arms refitted on the
  coordinates the row moves, the same SPSA budget each, then one SPRT
  `[0,3]` of the refitted donor arm against the refitted head (the
  maintainer's 2026-11-04 rule: a run on one fitted arm can confirm the
  donor's form, never clear it). Rows that share coordinates are
  refitted and read together. H1 adopts the donor's form; anything else
  keeps Basilisk's, recorded with the reading as a measured choice.
- Known rows today (B.6.6, BAS-S59): the TT-cutoff bonus whole, the
  donor's slope 112 with its cap 695 (BAS-S59 read the cap alone on the
  fitted slope 151: +8.0 ± 9.1 at `3+0.03`, −0.5 ± 8.6 at `10+0.1`); the
  rule-50 key (−4.5 ± 8.4); `CoreHistoryFills`, `B3ProbCutTt`,
  `B3ExtBudget`; the stand-pat store; the evasion order; the SEE vector;
  the capture stage's promotions (F5); razoring and reverse futility in
  the exclusion search and its estimate (R2a, R2b); the verification's
  frame (R7, with H.2's frame item); razoring in the donor's form and
  the kings in the non-pawn key (+10.6 ± 9.4 and +11.6 ± 9.3 alone,
  +2.2 ± 4.2 together over 10,000 games, BAS-S60). Their switches
  and `B6_DONOR_FORMS` leave in B.8.2 (maintainer, 2026-11-14). Each
  form is rebuilt here from `55e3010` at the place
  `analysis/b82_switch_inventory_2026-11-14.md` §3 names, with
  `B5NegExtMax`'s other two values.
- The draw jitter (B.6.6 row 20; added 2026-11-15 at the maintainer's
  request): the donor scores a draw `VALUE_DRAW - 1 + (nodes & 2)`
  (`value_draw`, `search.cpp:134` at `sf_19`), Basilisk 0. B.6.6 kept 0
  with no card: B.5.3's blindness read found 0 of 885 repetition draws
  with the repeating side at +150 or better, and Rarog's jitter read
  −1.2. Since B.8.7 its input, the node count, is the donor's, so the
  form ports exactly. Its population counter is the draw returns
  (repetition, rule 50, the ply cap in check) on `bench 13` and the
  gate games; a small expected value, so it is read here and not
  earlier.

## H.7 — Four threads again, on the network's search

Added 2026-12-22 from D.2, closed the same day (maintainer). It starts with D
read again on the network head, by D.2's method and references
(`tools/run_d2_reads.py`, `tools/diag/smp_read.py scaling`; BAS-M45), the
control of Stockfish 18 first. Nothing is designed until a deficit is read there
and a cause is found.
- **Moved to E2.2 (2026-12-23, maintainer):** the next item, with the 41 positions.
- **The pool's choice of answer** compares iteration labels. Since D.1's clock the
  main thread repeats a depth under a new label, so its label can pass the depth it
  searched; a deeper helper was passed over for that alone in 52.4% of 1,402
  searches (BAS-R15).
  - *The repair, sized 2026-12-22:* the searched depth is kept beside the label in
    `SearchResult` and `RootMoveTable`, and results compare by searched depth, then
    label, then score. One thread plays the same, because its searched depth
    never falls from one iteration to the next.
  - *Its exposure:* about 5% of searches at four threads would play another move
    (52.4% of them, at the 9.4% rate at which a helper that is chosen now differs).
  - *Its gate:* PROCESS's repair rule 3, SPRT `[-10,0]` at four threads, about 3,000
    pairs at a true zero and 6,000 at the cap.
  - *Not needed before the network (read 2026-12-22):* the helper passed over led by
    one or two plies in 676 of the 734 searches, and no loss is measured. Rarog
    has no such fault (read at `fb617de`): its threads hold a depth together, and
    they vote by move and score, with no depth in the vote. So this leaf first
    chooses between the repair, one hold for all threads, and that vote.
  - The 41 positions where the pool played another move than the main thread's are
    labelled by a reference before any other rule of choice is proposed.
- **BAS-C05's repair is dropped** (maintainer, 2026-12-22; *Known defects*), and is
  not this leaf's work. A new entry format wanted for another reason, a wider key
  first, would take it along.
- **The inputs below** were D.2's. Its packet's §4 corrects them where they no
  longer hold.
Speed pass input (2026-11-16, B.8.10, `analysis/b88_speed_packet_2026-11-15.md`
§13): the table prefetch across the make (X0, kept) predicts the child's
key at every make and costs about 1% of a node where it buys nothing
(−1.02% at Hash 1, +0.56% at Hash 64, +1.13% at Hash 256, one engine;
+1.32% with fourteen engines). A form that keeps the lead and pays less
(the key or the prefetch only where the probe is likely to miss the
cache) is a question for the table's redesign, read by PROCESS *NPS*'s
rule for a memory item; a new layout moves the cost and the payoff both.
Rarog import inputs (2026-11-21, `analysis/rarog_import_2026-11-21.md`
§2.3; priors only):
- **Shared correction** (Rarog's D.13 card, Reckless's form): the pawn
  and non-pawn correction tables shared per NUMA node.
  - A read is a relaxed 16-bit load and an update a relaxed load and
    store, so a racing update may be lost, never torn.
  - One thread plays the same, bench exact, for a pointer load a node.
  - The four-thread acceptance is costed at 13 to 18 hours for an SPRT
    `[0,5]`, or 1 hour 45 minutes for a no-harm read.
  - Stockfish shares correction, pawn and continuation histories per
    NUMA node (`SharedHistories`).
- **Soft-stop voting, at zero games first** (Rarog's D.14): a `diag`
  counter at 4T, on 300 positions at `3000+30`, counts the searches in
  which a thread that voted to stop would have withdrawn its vote before
  the pool stopped. Under 2% of searches, withdrawal is `NO_CHANGE`.
- **The prefetch's place** (Rarog's D.7.8.12, pooled PGO NPS):
  - prefetching the child's cluster before the make, from the key the
    move will produce, read +1.09%;
  - moving it up to where the move is picked, before the pruning
    rules, read a further +1.12%;
  - prefetching the correction and pawn entries as well read nothing
    once the table's line was hidden.

  A candidate for the cheaper form asked above, read by the same rule.
Engine audit inputs (2026-11-12,
`analysis/b64_engine_audit_2026-11-12.md` §6): the table's rules
where they differ from the donor's and no record says why, read at
the hash and control this leaf measures at:
- Replacement ages an entry by 2 a search (plus 2 for an exact
  bound); the donor by 64. A current entry was evicted beside a
  stale one in 0.02% of live evictions at Hash 64 over 610 self-play
  searches and in 1.9% at Hash 16 in `bench 17`: nothing at the
  gate's conditions, something when the search outgrows the table.
- A declined same-key store drops its move (the donor writes the
  move first): 0.28 to 0.36% of same-key stores.
- No PV bonus in the overwrite test and no secondary aging of a
  decisive inexact entry; nothing stored at a node without moves
  (the donor stores at `depth + 6`).
Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
are its items):
- Self-relative 1/2/4/8T scaling and hash adequacy (D-44, D-45); the first
  touch of per-thread tables before the first `go` (D-21).
- Code audit 2026-10-27 (S6's helper side): helpers overwrite the root
  key the main thread reads its first move from; read with B.5's S6
  counter at 4T.
- From B.5.2's review (2026-11-09; the B.5 packet, *Review* §3): on
  Cluster 4's arm the helper's root filter numbers the moves that
  pass `searchmoves` and the tablebase filter, in generation order;
  the old root numbers them in the picker's order, before the
  tablebase filter. `multipv_lines` is counted without the filter, so
  a filtered main thread with more lines than its record would index
  past it. The pool sets no filter today, so neither is reachable;
  the helper design this leaf settles takes one form.
Triumviratus review inputs (2026-11-03,
`analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
- A candidate for BAS-C05's coherent layout (TP-1): 16-byte entries, four
  per 64-byte bucket, each verified by XOR (a 48-bit key tag and the
  static eval in one word, XORed with the data word, so a torn write
  fails the check), the bucket chosen by multiply-high so a Hash that is
  not a power of two is used whole. It read +6.30 ± 5.06 at Hash 16
  against its own 24-byte layout. Here it trades about a third of the
  entries per MB for coherence; BAS-C05's retry trigger names exactly
  such a redesign, priced against the −3.91% and −1.22% repairs.
- The store race (TP-2): reusing an entry's old move and eval after
  another thread rewrote it; re-check the tag first.
- Per-thread state aligned against false sharing at every make and
  unmake (TP-3).
- Priors (TP-4): a fine-grained helper LMR bias +4.91 ± 7.97 at 8
  threads (from Reckless); thread vote −3.5 and optimism per thread
  +0.9; a helper one iteration ahead on the PV, no gain.
- Contracts (TP-5): tested in B.9.1 since 2026-11-05.
- Tests that land with the layout decision (2026-11-11; Rarog's
  D.5.17, TT-12): a deterministic torn pair the validation must
  reject; a false-hit bound from a seeded key set on a small filled
  table (at 5,000 entries in 16 MiB an 8-bit tag would pass unseen);
  a four-thread hammer on one cluster. B.9.1's ThreadSanitizer cell
  drops its one suppression if the layout becomes coherent.
Restructure and Rarog sweep inputs (2026-11-05,
`analysis/rarog_sweep_2026-11-04.md`):
- The total time scaled by best-move instability across threads, from
  D.1, fitted after the helper design, with D.1's RAR-R05 prior.
- The thread-result choice: Basilisk takes the deepest thread, then the
  higher score (`search_thread_pool.cpp`, `merge_results`); Rarog keeps
  a score- and depth-weighted vote it judged stronger, unmeasured;
  Triumviratus's thread vote read −3.5 (TP-4). Read, not assumed.
- Rarog's legacy SMP negatives, not in this leaf until now (the
  2026-10-24 audit read them; the mapping was lost): a symmetric early
  stop vote at 2T lost −15.85, because taking the first of the votes'
  expiry estimates biases time downward, so the soft target is an
  estimate and the maximum is the budget (RAR-R04); helper-history
  blending read −0.52 and its ordering jitter was reverted, with the
  advice not to escalate to sharing continuation or pawn histories on
  that prior (RAR-R06); helper iteration staggering showed nothing once
  read with enough samples, NPS scaling 1.81/3.95/7.88/12.31 at
  2/4/8/16T beside a depth at fixed time 0.8 to 1.0 ply shallower and
  usable TT cutoffs per probe +76% from 1T to 16T (RAR-R07 to RAR-R10).
- The method those reads taught: one engine process per cell, arms
  alternating, 40 to 80 pairs, and a null run under the identical
  protocol; an n = 6 cross-process time-to-depth read swung 21.6%.
