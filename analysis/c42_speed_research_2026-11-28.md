# C.4.2 — Speed research: the gap to the donors, split (2026-11-28)

- State / class: `READY_FOR_IMPLEMENTATION` for C.4.3 / `R3`
- Owner / date: research, 2026-11-28, on the head `f549ebe` (`bench 13`
  3,525,148). No engine code changed in this leaf, and no timed read was
  taken: the evidence is kept runs, kept profiles and the source.
- Decision needed from the maintainer: one profile read on an idle host
  (§6.1), which opens C.4.3, and the pass's size (§9).

**Recommendation.** Run a short pass on the evaluation's own overhead:
keep material and the tables in the board, and put everything that
depends on material alone behind one cached entry. Expect +2% to +6%
nodes a second, 3 to 9 Elo against the frontier. Do not expect the pass to
close the gap to Stockfish 16: about three quarters of it is the search's
own work a node, which B.7 and B.8 took to where reads stopped paying.

Labels: **evidence** is measured, **inference** interprets it,
**hypothesis** is prospective, **decision** is the current action.

## 1. Questions

PLAN's five:

1. Are Stockfish's node count and Basilisk's the same count?
2. How does the gap split between the evaluation and the rest of a node?
3. What do the donors do that Basilisk does not?
4. Which calculations are made twice across a seam?
5. Is there an idea no donor uses that the evidence supports?

## 2. Evidence

### 2.1 The counts are the same count

- Classical Stockfish counts a node in its make (`position.cpp:692` at the
  `oracle/hybrid` tag, `thisThread->nodes.fetch_add` inside `do_move`).
  Basilisk counts a move made (`analysis/b88_speed_packet_2026-11-15.md`
  §1.2; B.8.7 put it on Stockfish's definition).
- So the nodes a second of the two engines compare, and so do the nodes
  a move BAS-M31's odds equalised.

### 2.2 The gap, split with the oracle (kept games, no new read)

Nodes a second from games at `3+0.03`, fourteen at once on one host:

| Engine | Search | Evaluation | Nodes a second | Time a node |
|---|---|---|---:|---:|
| The head (BAS-M31) | Basilisk's | the head's | 1.96M | 510 ns |
| The oracle (BAS-O21) | `9587eeeb`'s | the head's, through the bridge | 2.43M | 412 ns |
| The oracle (BAS-O21) | `9587eeeb`'s | `9587eeeb`'s | 2.76M | 362 ns |
| Stockfish 16 HCE (BAS-M31) | its own | its own | 2.72M | 368 ns |

- **Evidence.** In one search the head's evaluation costs 50 ns a node
  more than the donor's, of which the bridge is 7 (BAS-O07, 2.07%). The
  forms are the same, so about 43 ns a node is implementation.
- **Evidence.** With one evaluation, Basilisk's node costs 98 ns more than
  the oracle's, whose search is not even built with PGO.
- **Inference.** Of the 142 ns between the head and Stockfish 16, about
  a third is the evaluation's implementation and two thirds the rest of
  the node.
- Limits: the four figures come from different games; the two searches
  call the evaluation at different rates; the oracle is not a PGO build.
  This ranks the two parts. It does not size an item.

### 2.3 Where a game's node goes (kept profile, read again)

`tools/results/b89-profile-games`, the game cohort on B.8.9's head. The
search and the board have not changed since; the evaluation has.

| Region | Share then |
|---|---:|
| ordering (picker, histories) | 23.4% |
| board | 23.3% |
| search | 15.8% |
| evaluation | 15.3% |
| table | 13.7% |
| attacks | 5.8% |

- **Inference.** The rebuild cost −3.88% pooled (BAS-E65) and C.1 −0.71%,
  so the evaluation is about 19% of a game's node now, near 95 ns of the
  510. No profile of the rebuilt evaluation exists; §6.1 takes one.
- **Evidence, DESIGN §5.** The board is level with classical Stockfish's
  on Basilisk's call mix: 60.7 ns a node against 61.9 (BAS-P32). The
  board is not where the gap is.
- **Evidence, B.8.8 to B.8.10.** Ordering and the table are waits on
  memory. Their pass kept the build flags, two code items and the
  predicted-key prefetch (+6.05% and +1.32%), and every other item read
  flat or lost. Its closed list stands (§8).

### 2.4 What the evaluation does on every call that the donor does not

Read at `f549ebe`, against `9587eeeb`'s source at the `oracle/hybrid` tag.

| Basilisk, every call | The donor |
|---|---|
| `material()` walks every piece: a mailbox load, a table load and two adds each (`eval_rb_material.h`) | `pos.psq_score()`, kept by the make (`evaluate.cpp:841`) |
| The ten piece counts are counted to key the imbalance cache; non-pawn material is counted again for the phase, again for the lazy thresholds, again in `winnable` and up to four times in `general_scale_factor`; `piece_count_phase` counts six more (`eval_rb_material.h`, `eval_rb.h`) | One `Material::Entry` by a key the make keeps: the imbalance, the phase, the scaling and the specialised-evaluation functions (`material.h`) |
| `winnable`, the general scale factor, the mate drive and the endgame layer run on the lazy path and the full one | The entry says whether a specialised evaluation or scale exists at all |
| `slider_blockers` for both kings on every full evaluation (`eval_rb.h:200`) | The position's own, set in its make |
| A draw-verdict query is a second whole evaluation (`eval.cpp`, `draw_verdict`; asked at `search_worker.h:478` when a raw score is 0) | No such query |
| A pawn table of 16,384 entries | 131,072 (`pawns.h:66`) |

- The first three rows are work whose result is a function of the board's
  material and squares alone, recomputed where the donor reads a kept
  value. They are instructions, not waits: every bitboard read is in the
  first-level cache.
- B.8.8 closed "material and PST incremental" as the evaluation's and
  Phase C's, and found the verdict query on a table hit at 1.5% of
  evaluations and called it Phase C's as well. Both are this leaf's.

### 2.5 The same value computed twice across a seam

- **The pins, between the picker and the board.** `gen_legal_impl`
  (`board.cpp:1094`) builds the check mask and the pinned set on every
  call. A node that generates captures and then quiets builds them twice.
  Quiets are generated at 0.237 of nodes (B.8.8 §1.2).
- **The blockers, between the generator and the evaluation.** The
  generator finds the side to move's pinned pieces; the evaluation finds
  both kings' blockers again. Keeping check information in the board per
  node was refused twice (BAS-P04, BAS-P31 at −0.49%), so this is not
  proposed again here.
- **Non-pawn material**, inside the evaluation: §2.4's second row.

### 2.6 An idea no donor uses

None that the kept evidence supports at an identical tree. The one lever
outside the donors' designs that this phase measured is not speed: the
time a move by phase, which went to D.1.

## 3. Hypotheses

- **H1 (leading).** The evaluation's overhead is instructions, not waits.
  An item that removes it gains on `bench` and on the game cohort alike,
  and the two reads agree to within the quarter B.8.8's Amendment 1 found
  for code items.
- **H2.** The rest of the gap is the search's design a node: a Stockfish
  of today's shape carries more history and correction tables than
  `9587eeeb`'s and waits on them. Nothing at an identical tree recovers
  it. A lighter search is a behaviour change and belongs to C.8 or Phase
  H, not to this pass.
- **H3 (against H1).** Work added to the make costs more than the loop it
  removes: the make runs once a node and the evaluation half as often.
  B.7.5 found that every board change which only moved work lost. E1's
  read decides it.

## 4. The items, ranked

By the work at stake a node, then by the prior. Shares are bounds from
§2 until the profile of §6.1 replaces them.

| # | Item | At stake | Prior | Verdict |
|---|---|---|---|---|
| E1 | Material and the tables kept by the board | the piece walk of every evaluation, up to 32 loads; 0.5 evaluations a node | the donor's form; B.7.5: removing a whole path gained | **kept, first** |
| E2 | One cached entry for what depends on material alone | about fifty counts and the branches on them, every evaluation | the donor's form | **kept, second** |
| E3 | The draw verdict without a second evaluation | 1.5% to 2.3% of evaluations (B.8.8), about 0.4% of a node | exact only if the verdict does not read the score | **kept if exact, under D-17** |
| D1 | The check mask and pins built once a node | one pin search at 0.24 of nodes | B.7.5: skipping slider lookups never gained | **only if the profile holds it at 0.5% or more** |
| M1 | A larger pawn table | the pawn family's recomputation on a miss | the donor's size is eight times ours; a memory item | **only if the counted hit rate is under 98%** |
| X | A hot line inside a family | unknown until §6.1 | none | **only at 1% of cohort samples or more, and returned to research first** |

## 5. Interactions and invariants

- **The board is copied per searcher and restored by snapshot.** Any
  state E1 adds is part of `PositionSnapshot`, of the undo path, and of
  `assert_ok`'s recompute-and-compare. `set_fen` and `restore_position`
  rebuild it.
- **The tables can be rebaked.** `init_eval_tables` runs again after a
  parameter load in Tune builds and in the Texel tuner. A sum kept by a
  board is valid only for the tables it was built on. The evaluation
  must never serve a stale sum: the board's sum carries the tables'
  generation, or is rebuilt when they change.
- **The Texel trace needs every coefficient.** A `TEXEL_TRACE` build
  keeps the piece walk; the tuner's `--verify` and played hash are the
  proof that it and the release path agree.
- **The oracle builds a board without `set_fen`.** Its bridge writes the
  board's fields directly (`tools/oracle/bridge-board-access.patch`). New
  board state that the evaluation reads must be set by the bridge too,
  or every oracle score is silently wrong. The oracle is rebuilt and its
  conformance test held to 0 mismatches as part of E1's proof.
- **Both evaluation paths.** The endgame layer, `winnable` and the scale
  factor run on the lazy path as well as the full one (DESIGN §3). An
  entry of E2 serves both.
- **Cache purity (C-105).** An entry of E2 holds functions of its key
  alone, under the tables' generation, as the imbalance cache does now.
- **Per-node rules** (`agents/implementation.md`): no allocation, no
  lock, no large copy; `tests/test_allocation_guard.cpp` and
  `tools/diag/hot_path_calls.py` hold.
- **PGO trains on `bench 13`**, which the pooled read also measures. The
  cohort read is the held-out workload.
- **C.1's watch.** The cost of C.1's restructure tracked the instruction
  count of `Evaluator::evaluate_full` in the PGO build. Report that count
  for every kept item.

## 6. Method

### 6.1 Step 0, before any item

- **The profile, on an idle host (the maintainer's word first).** The
  Profile build of the head is ready:
  `tools/test_engines/basilisk-c42-prof-pext-profile-pgo.exe`, `f549ebe`,
  `bench 13` 3,525,148. Two profiles, as B.8.5's: the game cohort at
  150,000 nodes a position, and `bench 13`.
- **Read by line** inside the evaluation region, as B.8.8 read the
  search (`tools/results/b88/prof_lines.py` and `prof_view.py` are its
  scratch tools): the piece walk, the counts, the tail (winnable, scale
  factor, layer), `slider_blockers`, the pawn probe, each family.
- **The counts, deterministic, from a Diag build:** evaluations a node,
  each lazy exit's share, pawn probes and hits, verdict queries. Read
  with the committed tools.
- **The base's identities:** `bench 13`, the cohort fingerprint
  (`python tools/cohort_read.py fingerprint`), the tuner's `--verify` and
  played hash on corpus C's validation rows (fb1ed67763bb0dac at C.3.6's
  close), the oracle's bench (967,578).

### 6.2 What the profile decides, frozen

- An item whose lines hold under 0.5% of the cohort's samples is not
  built (H.4's rule). E1 and E2 are held to it as well.
- A line of the evaluation at 1% or more that no item covers is reported
  to research before anything is built on it (item X).
- The profile ranks; it does not accept. Pooled reads accept.

### 6.3 Exactness, for every item

- `bench 13` 3,525,148 on the Release, Tune, Diag and Ablate builds.
- The cohort fingerprint of the base.
- The tuner's `--verify` exact and the played hash unchanged.
- CTest whole, with `assert_ok` extended to any new board state, the
  allocation guard and `hot_path_calls.py`.
- For an item that touches the board: the oracle rebuilt, conformance at
  0 mismatches, its bench unchanged.

### 6.4 The reads, by kind of item

- **A code item (E1, E2, E3, D1):** PROCESS *NPS*, the pooled `bench`
  read, four final-PGO builds an arm: accepted at +0.9% in two cycles, or
  at +0.5% with a lower bound above 0 in six.
- **An item that adds work to the make (E1):** the one-engine cohort read
  beside it (`cohort_read.py --engines 1`), no resolved loss: an estimate
  above −0.5% with an upper bound at 0 or above. The make runs where no
  evaluation follows, and `bench` alone cannot price that.
- **An item that only removes work and adds no state (E3, D1):** B.8.8's
  D-17 rule: kept under the bar at −0.1% or above alone, if the kept
  sub-bar items together read +0.5% with a lower bound above 0.
- **A memory item (M1):** PROCESS *NPS*'s memory rule, decided on the
  loaded cohort read.
- Each read is registered as a `BAS-P` entry before it runs, with this
  packet's prediction for its item.

### 6.5 Order and stop rule

- Order: step 0; E1; E2 on E1's head; then E3, D1, M1 only as §4 and §6.2
  allow, each alone on the kept head.
- The pass stops when two consecutive items fail their reads, or when the
  list is done.
- A reverted item is recorded with its figure.

## 7. Predictions, frozen

Pooled `bench` read, with an 80% band:

| Item | Point | 80% band | Accepted |
|---|---:|---|---:|
| E1 | +2.0% | +0.6% to +3.5% | 0.75 |
| E2, on E1's head | +1.0% | +0.2% to +2.2% | 0.55 |
| E3 | +0.3% | 0.0% to +0.7% | 0.3 |
| D1 | +0.2% | −0.2% to +0.6% | 0.2 |
| The pass | +3.5% | +1.5% to +6.0% | |

- The one-engine cohort read gives about three quarters of the `bench`
  figure for each code item (B.8.8, Am1.8).
- At BAS-M31's rate, about 1.5 Elo a percent against the frontier, the
  pass is worth 3 to 9 Elo there.

Falsifiers:
- **E1 under +0.5% on `bench`.** H3 holds over H1: the make's added work
  costs what the walk saved. E2 is then read once on the base, and the
  pass stops if it fails as well.
- **A code item that gains on `bench` and shows a resolved loss on the
  one-engine cohort.** The model of §2.4 as instructions is wrong for it.

## 8. Not proposed, and why

| Candidate | Why not | Retry |
|---|---|---|
| Any item of B.8.8's closed list | Its negatives stand (TB-16); the search and the board are unchanged since | that packet's triggers |
| Check information kept per node, for the generator and the evaluation | BAS-P04 and BAS-P31, the last at −0.49% | B.8.8's |
| Pseudo-legal generation with late legality, the donor's form | A change of the board's contract, not a pass item; DESIGN §5 holds the board level with the donor's | a board step of its own |
| A lighter search: fewer history or correction tables | A behaviour change | C.8, Phase H |
| The lazy thresholds | They change scores | C.7 |
| The evaluation's safe-check loop | Rebuilt in the donor's form since B.8.8 named it | item X, if the profile shows it |
| An evaluation cache | The table already holds the static score; no donor has one | — |

## 9. Handoff to C.4.3

Frozen semantics. Each item is one commit; nothing here changes a score.

**E1 — material and the tables kept by the board.**
- The board holds the two sums `material()` returns now: over every
  piece, the middlegame and endgame entries of the baked piece-square
  table, in the form's units.
- They change in the primitives that put, remove and move a piece, and
  are restored on unmake. `set_fen` and `restore_position` rebuild them.
- The baked table is read by the board and written by
  `init_eval_tables`. A rebake invalidates every kept sum (§5).
- The evaluation reads the kept sums; a `TEXEL_TRACE` build still walks
  the pieces.
- `assert_ok` recomputes and compares. The oracle's bridge patch sets the
  state, and the oracle is rebuilt and checked (§6.3).
- Reads: pooled `bench` and the one-engine cohort guard (§6.4).

**E2 — one cached entry for what depends on material alone.**
- The imbalance cache's entry, keyed as now by the ten counts under the
  tables' generation, also holds every quantity the evaluation derives
  from those counts alone: at least each side's non-pawn material, the
  game phase, the piece-count phase and what `winnable` and the general
  scale factor read from the counts.
- Whether the endgame layer can be skipped from the entry is decided by
  proof, not by sampling: only for a material configuration on which its
  dispatch returns silent for every position. Without that proof the
  layer is called as now.
- Whether the key itself is kept by the board is the implementer's call
  after E1's read; it adds board state and is then read as E1 is.
- A unit test compares every field of an entry with its direct
  computation over a corpus of positions.

**E3 — the draw verdict without a second evaluation.**
- Only if the verdict is a function of the position and not of the score
  the layer is given. Then a verdict-only path runs what it reads. If it
  reads the score, the item closes as not exact.

**D1, M1, X** as §4 and §6.2 condition them.

**False premises.** If the board's primitives cannot carry E1 without
touching the make's fast path in a way B.7's contract forbids, or the
profile contradicts §2.4, the leaf returns to this packet with the
evidence, and research amends it.

## 10. Findings outside the leaf

- **The gap to Stockfish 16 is not closable at an identical tree.** On
  this evidence a pass recovers a tenth of it. The frontier pair after the
  pass (C.4.4) will still show most of the 39%.
- **The evaluation items do not carry into the network releases.** They
  serve 1.12.0 and 1.13.0. That is part of why the pass is kept short.
- **The pawn table is an eighth of the donor's.** Counted, not timed,
  here; M1 reads it only if the hit rate says so.

## Amendment 1 — M1's contract, and what step 0 returned (research, 2026-11-30)

Asked by implementation after E1 and E2 were kept (BAS-P62, BAS-P64):
§4's condition for M1 is met, and the packet fixed neither its size nor
its prediction. No engine code and no timed read here: the counts are
implementation's (`tools/results/c43-m1/`), and the profile is step 0's
game cohort (`tools/results/c42-profile-games`, 63,042 samples, the base
before E1), read again by line (`tools/results/c42-amend1/`).

### Am1.1 Evidence

- **The table misses about one probe in twenty.** 95.21% of probes hit
  on a position's first search and 96.01% on its second; per position
  the median is 97.56% and the tenth percentile 91.28%.
- **What a miss costs, in samples.** `pawn_structure` and everything
  under it hold 0.53% of the cohort's samples; all of that is on a miss.
- **A miss also empties the entry's king cache** (`pawn_probe` sets both
  king squares to none), so both kings' shelters are computed again.
  `king_pawns` and everything under it hold 1.34%, the shelter 0.86% of
  it. That work also runs when a king moves over unchanged pawns, which
  no table size changes.
- **The probe itself waits.** The entry's first load,
  `eval_rb_pawns.h:124`, holds 0.45% at 1.8 MB. A larger table can only
  lengthen it.
- **Inference.** With f the share of misses a size removes and g the
  share of king-pawn recomputations that follow a pawn miss, the most a
  larger table can save is f × (0.53% + g × 1.34%) of a node. Neither f
  nor g is known. The saving is instructions; the cost is a wait, and
  waits grow under the gates' load (B.8.8, Amendment 1).

### Am1.2 A count gates it (the request's third question: yes)

Deterministic, from a Diag scratch build, before any pool is built:

- **f, by size.** The first-search hit rate of `pawn_warm.py`'s protocol
  at 32,768, 65,536 and 131,072 entries, beside the 16,384 already
  counted. m(S) is the misses a probe.
- **g.** Two counters in the same build: `king_pawns` calls that miss
  their cache, and those of them whose entry this probe has just
  computed.
- **The ceiling.** ceiling(S) = (1 − m(S) / m(16,384)) × (0.53% + g ×
  1.34%).
- **The rule.** M1 is built at S*, the smallest of the three sizes whose
  ceiling is 0.5% or more (§6.2's bar). If none reaches it, M1 closes
  `NO_CHANGE` on the counts, with no read.
- **A wire check with it.** Count how often a pawn table is constructed
  or cleared in one `bench 13` run and by one cohort engine. If it is
  more than once a run, report it before any read: the clear of a larger
  table would be charged to the read, and a game pays it once.

### Am1.3 M1's semantics, if the gate passes

- `PAWN_TABLE_SIZE` becomes S*. Nothing else changes: one entry a slot,
  the index `key & (size − 1)`, the entry and its king cache as they
  are, one table an evaluator.
- No second size, no bucket, no prefetch and no repacking of the entry.
  Each is another item and returns to research.
- Exactness is §6.3's: a cache's size cannot change a score.
- The record states the table's bytes a thread at S*.

### Am1.4 Reads and the keep rule

PROCESS *NPS*'s memory rule, unchanged, each read a `BAS-P` entry
registered before it runs:

1. **The pooled `bench` read first.** M1 is kept if it accepts.
2. **Otherwise the cohort reads decide**, if the pooled estimate is
   above −1.0%: kept when the loaded read, fourteen engines, is +1.0% or
   more with its lower bound above 0 and the one-engine read shows no
   resolved loss.
3. **One economy.** The loaded read is taken only when ceiling(S*) is
   1.0% or more. Below that the decider cannot be met by a saving of
   instructions, and M1 stands or falls on the pooled read alone.

### Am1.5 Predictions, frozen

| Quantity | Point | 80% band |
|---|---:|---|
| g | 0.5 | 0.3 to 0.7 |
| m(131,072) / m(16,384) | 0.55 | 0.35 to 0.80 |
| ceiling(131,072) | 0.5% | 0.2% to 0.9% |
| Pooled `bench`, if built | +0.2% | −0.3% to +0.7% |
| One-engine cohort, if built | +0.3% | −0.3% to +0.8% |
| Loaded cohort, if read | +0.1% | −0.8% to +0.9% |

- The gate passes at some size: 0.45. M1 is kept, given it is built:
  0.25. M1 is kept: about 0.1.
- Falsifier of Am1.1's model: a built M1 that reads above ceiling(S*) on
  the one-engine cohort by more than its interval. A miss then costs
  more than its samples show, and the item returns here.

### Am1.6 E2 above its band

- BAS-P64 read +2.34% [+1.87, +2.82] for a predicted +1.0% (+0.2% to
  +2.2%). The miss is this packet's: §7 priced the counts, and §9 left
  the skip of the endgame layer and the mate drive to a proof without
  pricing it. The proof was found, and the tail it skips was the larger
  part.
- It is inside the contract (§9, E2's second bullet) and changes no
  rule. E3 and D1 stay unbuilt on step 0's shares. M1 is independent of
  the tail.
- Calibration: a skip of whole calls was priced as zero because it was
  conditional. A conditional item still needs a prediction for the case
  where its condition holds.

### Am1.7 Item X: nothing is built

- **The `Score` add, 1.24% over about ten sites.** No site holds more
  than 0.17%, so none reaches §6.2's bar. One packed word for both
  halves, the donor's form, would touch every family's arithmetic, and
  `eval_rb_common.h` gives the reason the pair is two ints: the packed
  halves would wrap. Closed.
- **Line 0 inside `piece_terms`, 1.19%.** Code the compiler attributes
  to no source line. It names nothing to change. Closed.

### Am1.8 After M1

The pass ends when M1 is decided: the list is then done (§6.5), and the
next leaf is the pass's pooled read, gate and close.

## Implementation record (C.4.3, 2026-11-30)

Branch `c43-speed-pass`. Each kept item is one engine commit. Raw runs are
in `tools/results/` under the paths named.

### Step 0

- **The profile** (maintainer-run on the Profile build of the C.4.2 head;
  `c42-profile-games`, 63,042 samples; `c42-profile-bench`, 7,660):
  - the evaluation holds 17.7% of the cohort's samples and 22.0% of
    `bench`'s;
  - E1's piece walk: 0.91% and 1.34%;
  - E2's count work about 0.8% of the cohort: the imbalance counts and key
    0.30%, non-pawn material 0.41%, the phase 0.07%;
  - E3's verdict path 0.01%, so it is not built;
  - D1: the check-mask and pin prologue is 1.09%, of which the duplicate
    is about 0.3% by B.7's mix, so it is not built;
  - item X: two lines at 1% or more that no item covers, returned and
    closed (Am1.7).
- **The counts** (Diag, cohort at depth 10, Hash 16; `c43-base/diag-cohort`):
  0.472 evaluations a node; the pawn table hits 94.45% of probes from a
  cold table a position.
- **The base's identities** (`c43-base/`):
  - `bench 13` 3,525,148 on four flavours;
  - the fingerprint 22,674,178 01b26df21d9f5031;
  - the played hash fb1ed67763bb0dac with `--verify` exact;
  - the oracle's bench 967,578.
- No finding contradicted §2.4.

### The items

| Item | Commit | Read | Result | Decision |
|---|---|---|---|---|
| E1 | `bc77d79` | BAS-P62, BAS-P63 | +1.20% [+0.61, +1.80]; guard +0.74% [−0.39, +1.87] | kept |
| E2 | `8a4f5f6` | BAS-P64 | +2.34% [+1.87, +2.82] | kept |
| E3 | — | — | 0.01% of samples | not built |
| D1 | — | — | about 0.3% of samples | not built |
| M1 | — | the count gate (Am1.2) | ceiling 0.052% at 131,072 | `NO_CHANGE` |

- **Together** the kept items are about +3.6% on `bench`, the product of
  the two reads, near §7's +3.5%. C.4.4's pooled read of the pass against
  its base decides the figure.
- **E1 needed three attempts.** Two were voided by the disturbance rules,
  the first on a busy host and the second by a level shift between step 1
  and its extension. Both are recorded in BAS-P62.
- **E2's layer skip is the proof §9 asked for.** Where both sides have a
  pawn and a knight, bishop or queen is on the board, the endgame layer is
  silent and the mate drive is 0 on every position. `test_eval` runs the
  layer and the drive on every such position of its corpus, and a planted
  widening of the condition fails it.
- **The evaluation's PGO code** (`rb::Evaluation<false, true>::value`, which
  holds `evaluate_full`): 7,233 instructions on the base, 7,210 with E1,
  6,941 with E2.
- **A tooling fix on the way.** `tools/diag/hot_path_calls.py` named
  `evaluate_full` as the evaluation's root, which the PGO build inlines into
  `evaluate`, so the check exited 2 on every build. Its root now accepts
  either (`078d4d1`).

### M1's count gate (Am1.2)

- **Recipe.** A local clone at `c433e12` with the scratch patch
  `tools/results/c43-m1/m1_scratch.patch` (content hash 037e03529ba38e17).
  It adds a compile-time table size, two `king_pawns` counters, a count of
  table clears, and turns off the Diag audit's second evaluation, which
  would fill the king cache itself.
- **The run.** Four Diag builds, one a size. `pawn_warm_m1.py` runs one
  process each: Hash 64, one `ucinewgame`, the 1,000 cohort positions at
  150,000 nodes, first search then again.
- **Faithful.** Every size reads `bench` 3,525,148, and every size made the
  same 75,896,150 first-search probes. At 16,384 the probes and hits match
  the unpatched count exactly.

| Entries | First-search hits | m(S) | f | ceiling |
|---:|---:|---:|---:|---:|
| 16,384 | 95.205% | 0.04795 | — | — |
| 32,768 | 95.383% | 0.04617 | 0.037 | 0.028% |
| 65,536 | 95.478% | 0.04522 | 0.057 | 0.043% |
| 131,072 | 95.537% | 0.04463 | 0.069 | 0.052% |

- **g = 0.164** (6,755,086 of 41,142,126 `king_pawns` cache misses follow
  a pawn miss). Over five in six of the king terms' recomputations
  follow a king move or a change of castling rights over a structure
  already in the table.
- **Decision.** No size reaches 0.5%, so M1 closes `NO_CHANGE` on the
  counts, with no read. The misses are first sightings of a structure:
  eight times the table removes 7% of them.
- **Calibration against Am1.5:**
  - g 0.16, under its band 0.3 to 0.7;
  - m(131,072)/m(16,384) 0.93, over its band 0.35 to 0.80;
  - ceiling(131,072) 0.052%, under its band 0.2% to 0.9%;
  - the gate passing was given 0.45.

  Am1.1's model was right that a miss's cost is bounded by its samples,
  and wrong about the mix: compulsory misses, not capacity, and king moves,
  not pawn misses.
- **The wire check.**
  - A cohort engine clears its table once.
  - `bench 13` clears two: the engine's own searcher at start-up and the
    bench's own pool.
  - Both are at construction, outside bench's clock, which times the
    searches alone. Neither reached a read.

### Findings outside the leaf, reported, not built

- **The king cache misses on most evaluations.** In the first searches
  `king_pawns` missed its cache 41.1 million times against 75.9 million
  pawn probes, and 84% of those misses were on a pawn entry that hit. The
  entry keeps one king square and castling state a colour. Positions that
  share a pawn structure but not a king's square or rights overwrite each
  other's term, and the search moves between such positions all the time.
  `king_pawns` holds 1.34% of the cohort's samples.
  Whether a different king cache can save a share of it at 0.5% or more
  is research's question; nothing here measures it.

## Amendment 2 — the king cache: judged, not opened (research, 2026-11-30)

The implementation record's finding outside the leaf, sent to research:
`king_pawns` misses its cache 41.1 million times against 75.9 million
pawn probes, and 84% of those misses are on a pawn entry that hit. No
engine code and no read here; the shares are step 0's game-cohort
profile by line (`tools/results/c42-amend1/`).

### Am2.1 What is at stake

- `king_pawns` holds 1.34% of the cohort's samples: the shelter 0.86%,
  and 0.48% of its own. About 0.27% of that is the cache test and the
  rights it reads, paid on every call whether it hits or not.
- So a miss costs about 1.07% of a node in all, and the 84% that follow
  a king move or a change of rights over unchanged pawns cost about
  0.90%.
- **Inference.** A cache that caught a share h of those would save
  0.90% × h, less what a larger entry and a second test cost. To reach
  §6.2's bar of 0.5% it needs h at 0.6 or more after that cost.
- The donor keeps the same single king square a colour. This would be an
  idea no donor uses, with no prior.

### Am2.2 Decision: not opened

- **The ceiling is at the bar, not over it.** Even at h = 0.7 the saving
  is 0.6% of a node before its cost, under 1 Elo at this phase's rate.
- **It adds state to an entry every evaluation loads.** The entry
  already spans two cache lines, and its first load is 0.45% of samples
  (Am1.1). A second slot a colour makes it larger for every probe to
  pay for.
- **It falls where the head already leads.** Kings move over unchanged
  pawns mostly in the endings, and the head leads from phase 17 down
  against the frontier (`analysis/c511_residual_2026-11-27.md` §11.3).
- **It leaves with the classical evaluation.** The network releases do
  not call it.
- C.4.3 stays closed and the pass's list stays done.

### Am2.3 What would change this

The cheapest test is a count, not a read: in the scratch build that
counted g, simulate a second king slot a colour and count the misses it
would have caught. The item is worth a read only if that h is 0.6 or
more **and** the classical evaluation is still the one shipped when a
speed step is next taken. Until then it is closed.

### Am2.4 Calibration of Amendment 1

Am1.5 predicted g at 0.5, the miss ratio at 131,072 entries at 0.55 and
a ceiling of 0.5%. The counts read 0.164, 0.93 and 0.052%: all three
outside their bands, on the side of "no item". The model took the
misses for capacity misses, as the donor's larger table suggests. They
are first visits to a structure, which no size removes. The gate cost a
few minutes of counting and no read, which is what it was for.
