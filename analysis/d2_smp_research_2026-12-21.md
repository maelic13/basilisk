# D.2: four threads, priced before anything is designed (2026-12-21)

**2026-12-22:** the reads moved to colosseum-cli 0.7.0 and the shared tools before any was
taken (both entries' amendment 1). Where this packet names `colosseum.ps1`, its
`-ThreadsB` and `-BaseMsB`, read `tools/colosseum.py`, `--threads-b` and `--tc-b`; where it
names the host sampler with `smp_read.py placement` and `sides`, read the runner's
placement of one core a thread and `smp_read.py speed`; and for pooled NPS and the cohort
read, `tools/nps.py`.

State: RESEARCH. The reads are registered and prepared (BAS-R15 without games,
BAS-M45 with them); none is taken. No engine code has changed.

Sources: the head at `273acbb`; Rarog's ledger rows RAR-R29 to RAR-R33 and
RAR-M83, read live at `8205843d` (2026-12-21) because the leaf cites them, as
priors; BAS-X41 for the reference legs.

## 1. Recommendation

**Read first, and build only what the reads name.** Play Basilisk's two
self-relative legs, with about half an hour of reads without games before them.
If four threads are worth as many of Basilisk's own doublings as of Stockfish
18's and Reckless's, helper diversity, shared histories and voting close as
`NO_CHANGE`, and the one piece of work left is the table's coherent layout,
which has its own reason (BAS-C05) and its own bar.

The main argument against: "not deficient" leaves a gap of 0.2 doublings, about
19 Elo at four threads, unseen two times in three (§4). A small gain is worth
Phase H, not a 21-hour gate now.

## 2. What the pool does today

| Piece | Where | Form |
|---|---|---|
| Clock | `Searcher::search`, `clock_play` | The main thread's alone. It ends the search; the helpers run until the pool's stop |
| Shared | `SearchThreadPool::search` | The table; the pool's node and tablebase counters; the root table (each thread's best move an iteration, under a mutex) |
| Per thread | `Searcher` | Every history, every correction table, the pawn cache, the root record, the clock's memory |
| Helper diversity | `start_depth`, `b5::first_width` | Odd helpers start at depth 2; the first aspiration window widens with the thread's number; helpers ignore a depth limit; the root order adds the shared table's score |
| The answer | `merge_results`, `RootMoveTable::best_result` | A proven mate, then the deepest completed iteration, then the higher score |
| Reserve | `compute_time_limit` | Two overheads and 30 ms more with helpers |

**A fault found while reading it.** The rule asks for the deepest thread and
compares iteration *labels*. Since D.1 the main thread repeats a depth when a
deeper iteration would not finish (`root_clock::held_depth`), and its label still
counts up: a smoke at `3+0.03` ended with the main thread at "12", searched to
10, and two helpers that had completed a true 11. The main thread's answer won by
its label. The helpers own no clock, so their labels are true. How often this
decides, and whether it costs anything, is unread; BAS-R15 (c) counts it. It is
the rule against its own words, not yet a defect in play.

## 3. Every design question and the read that settles it

| Question | Settled by | Instrument | What would open work |
|---|---|---|---|
| Is there anything to win | D, four threads in Basilisk's own doublings | `colosseum.ps1 -ThreadsB` and `-BaseMsB`; `smp_read.py scaling` | DEFICIENT (§5) |
| Helper diversity | Time to depth against Stockfish 18's under one protocol, and the main thread's tree M; the depth four threads add in the games | `time_to_depth.py`; `run_suite.py` with `smp_read.py tree`; `smp_read.py sides` | DEFICIENT, with M at 1 or more and a speedup below the reference's: the helpers repeat the main thread's work |
| Shared correction, pawn and continuation histories | The same M and hit rate: do the helpers' results reach the main thread and fail to shrink its tree | the same | DEFICIENT, with the hit rate up and M not below 1 (Rarog's RAR-R33 pattern). Correction first, alone; pawn and continuation only after it, on RAR-R06's advice |
| Speed at four threads: false sharing (TP-3), first touch (D-21) | R, the in-game thread speedup, by fifths | `smp_read.py sides`, `placement` | R below 4.0 with the threads on four cores. This host has one memory node, so D-21 has nothing to show here and stays G.1's |
| The shared table's size (D-45) and the price of a third fewer entries | How much of the table one search fills in game positions | `replay_games.py`, `smp_read.py result` | Nine searches in ten below a third full: TP-1's lost entries cost nothing at this control |
| The table's coherent layout (BAS-C05, TP-1, TP-2), its prefetch, its replacement rules | Not a scaling question: pooled NPS and the cohort read by PROCESS's memory rule, then `run_suite.py` for the tree | `nps_pool.ps1`, `nps_read.ps1`, `cohort_read.py` | Open whatever D reads; §6 |
| Soft-stop voting | Nothing to read: see §4 | none | A helper design that gives helpers a say in the stop |
| The thread-result choice | How often the pool plays another move than the main thread's, and how often a label alone decided | `replay_games.py --option Threads=4`, `smp_read.py result` | Another move in 2% of searches or more: label those positions with a reference, then choose. A label deciding in 2% or more: compare searched depths instead |
| The clock at four threads (from D.1) | Any time loss | the threads leg at `10+0.1`; 400 games at `3+0.03`, where the reserve binds | One time loss |

## 4. Premises of the leaf that did not hold

- **The control as written fails on an unchanged host 42% of the time.** It asks
  a 200-game score to land inside the imported 1,000-game interval, ±8.7 Elo; 200
  games carry about ±19.5 of their own. The control now compares the two
  estimates by the interval of their *difference* (±21) and adds the thread
  speedup R, which 200 games read to about 1% and which is what a changed host
  or placement moves (4.43 sibling-free, 3.47 packed).
- **The wrapper could not play it.** `colosseum.ps1` asked for a Basilisk build
  as arm A, and the control is Stockfish 18 against itself. It now takes one
  reference engine on both arms, by one hash.
- **S6 has no reader left.** The leaf says helpers overwrite the root key the
  main thread takes its first move from. Since B.5 the root takes that move from
  its own record once an iteration completed (`src/search_kernel_core.cpp`, the
  root branch after the table probe), and singular search and the table cutoff
  exclude the root. The counter still prints, at no cost, and decides nothing.
- **There is no vote to withdraw.** Rarog's D.14 counts votes a thread would take
  back. Basilisk's helpers cast none: the main thread's clock alone stops the
  pool. The counter has no subject here. Both priors on letting helpers into the
  stop are losses (RAR-R04 −15.85, RAR-R05 −5.54), so it stays shut unless a
  helper design needs it. The time total scaled by instability across threads is
  the same question and waits with it.
- **Time to depth alone convicts nobody.** Rarog read four threads *slower* than
  one to a fixed depth (0.871) on an engine whose games then read not deficient (D
  1.36). It had no other engine beside it. Here Stockfish 18 is read by the same
  protocol, and the figure only says *which* mechanism, after the games say
  *whether*.
- **"A null pair first" costs as much as the gate.** PROCESS judges a null on a
  95% interval inside ±5 nElo: about 18,500 games, some 15 hours at four threads.
  An SPRT `[0,5]` at four threads runs about 12,800 pairs, 21 hours, at a true 0 or
  5 nElo, and 8 hours at a true 10. Both are priced again, with the maintainer, if
  a defect is found; a gap large enough to find would justify a wider bracket.
  *2026-12-22:* the rules shared with Rarog owe a null pair only after a new host or
  a change of its scheduler or topology, so this gate owes none, and
  `tools/colosseum.py` has no `[0,5]`: the choice is `[0,3]` or `[0,10]`.

## 5. The rule for "a measured defect"

D = G4 / G2 for each engine: the Elo of four threads over one, divided by the Elo
of twice the time over one. Basilisk's legs are the references' own conditions:
1,000 games each, `10+0.1` and `20+0.2`, Hash 256, UHO, no adjudication.

**DEFICIENT** when Basilisk's D less the *mean* of Stockfish 18's (1.54) and
Reckless's (1.49) has its 95% upper bound below 0. Rarog asked for both
differences to be negative; the mean uses the same games and sees more:

| True gap in D | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 |
|---|---:|---:|---:|---:|---:|---:|
| Found by both differences | 0.00 | 0.03 | 0.15 | 0.38 | 0.68 | 0.89 |
| Found by the mean (this rule) | 0.02 | 0.12 | 0.37 | 0.68 | 0.90 | 0.98 |

The half-width is ±0.24. Doubling Basilisk's legs to 2,000 games would make it
±0.20 for four more hours, because the references' error stays: not worth it.
*2026-12-22:* BAS-M45's amendment 2 cuts the threads leg to 400 games, ±0.26, and
plays the control only after DEFICIENT; a gap of 0.3 is then found with 0.62.

Three things are defects whatever D reads: a time loss at four threads, a fault,
and BAS-C05.

## 6. What each outcome leads to

*2026-12-22:* BAS-M45 read DEFICIENT at the edge (−0.247 ± 0.247) with R 4.13, and
BAS-R15 excludes the two causes after speed. So item 2 below names no arm. D.2 closed
the same day without the control or a change (maintainer). H.7 takes the scaling, the
label fault (item 4) and the table (item 3), whose defect is now counted (BAS-C05).

1. **NOT DEFICIENT** (predicted). Helper diversity, shared histories and voting
   close `NO_CHANGE` with D as their retry trigger. Then the table.
2. **DEFICIENT.** The causes are taken in this order, because each explains the
   next one away: speed (R), then repeated work (time to depth and M), then
   results that arrive and do not help (hit rate up, M not down). Each names one
   arm of §3, built behind a switch, read by `time_to_depth.py` and `tree`
   against this head before any gate is priced.
3. **The table, in either case,** as one redesign: TP-1's 16-byte verified entry,
   with TP-2's tag check and the prefetch's cheaper form decided on the new
   layout, since a layout moves the prefetch's cost and payoff both. Its bar is
   BAS-C05's: pooled NPS within ±0.5% of today's. What it interacts with: the
   10-byte entry's third more positions a megabyte (§3's fill read), the
   evaluation-only entries, `penalize`, which edits a payload in place and would
   have to re-verify it, and the replacement rules of the engine audit. Its tests
   are listed in the leaf. It is implementation work of its own.
4. **The label fault** is one line (keep the searched depth beside the label and
   compare that). It changes play at four threads only, so it is not made before
   its count is known. A high count is likely: 29 of 54 searches in the wiring
   smoke's one game. The count is how often a deeper helper was passed over, not how
   often its *move* differed, which no line prints today. So the first step after it
   is the pool's diagnostic line naming each thread's move, and that exposure sizes
   the gate.

Eight threads: prepared and held. There is no reference to judge it by, it plays
one game at a time (300 games, about two and a half hours), and no decision above
reads it. It becomes useful if four threads read DEFICIENT, to see whether the
gap grows.

## 7. Instruments

Used as they were: `colosseum.ps1 -ThreadsB` and `-BaseMsB`, `host_sampler.ps1`,
`smp_read.py sides` and `placement`, `run_suite.py` (it takes `Threads=4` and prints
the main thread's counters alone, which is the question).

Extended: `colosseum.ps1` (one reference on both arms), `replay_games.py` (the
move played, the main thread's own, every thread's depth, the table's fill),
`smp_read.py` (`scaling`, `control`, `tree`, `result`: the rules above as code,
written and tested before any data).

New, one: `time_to_depth.py`. Nothing here times `go depth` at N threads.
`bench N 1 4` comes nearest and fixes a 16 MiB table, sixteen times smaller than the
games'; `run_suite.py` times nothing and refuses another engine; `wallclock.py` has
no depth trial. The new tool borrows `wallclock.py`'s engine driver and
`run_suite.py`'s positions. It starts a process for every trial, takes the arms in
turn and carries its own null arm, which is the method RAR-R07 to RAR-R10 taught.

Looked at and not used: the pricing probes and the decision trace refuse more than
one thread; `nps_read.ps1 -Threads 4` failed its null (BAS-P36), so speed at four
threads is read in the games, as R.

## 8. What must stay true

- One thread is untouched: `bench 13` 3,175,461 at every step.
- Legal, sanitized answers; a proven mate over depth; `go depth` and MultiPV answered
  by the main thread (`tests/test_engine_threading.cpp`).
- Every consumer of a table move validates it (DESIGN §3).
- Multi-thread runs are sibling-free, one pinned harness on the host at a time,
  Rarog's included.
