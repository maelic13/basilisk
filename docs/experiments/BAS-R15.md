# BAS-R15

**BAS-R15 — D.2: what four threads do to the main thread, read without games:
time to depth, its tree and hit rate, and the pool's choice of answer**

- Date / owner / category: registered 2026-12-21, before the reads;
  maintainer-run; measurement. It accepts nothing and opens no work alone.
- **Binaries,** both of `273acbb`, `bench 13` 3,175,461, Clang 23.1.7, PEXT,
  final PGO: Release `basilisk-d2-head-pext-pgo.exe`, SHA-256
  `52584708A0EF6273326ED290C92D7CED302B18D283240445D513861E3F26D8E8`, for the
  timed read; Diag `basilisk-d2-diag-pext-diag-pgo.exe`,
  `634B3C41A4D7DB6E3C06492018F6F8ECD5FC5AE11B6A876FBB1A0E5FB800CD75`, for the
  counters. **Reference:** BAS-X41's Stockfish 18, `BF2D8BF6…`.
- Research question: if four threads turn out worth less than they should
  (BAS-M45), which cause is it: helpers that repeat the main thread's work, or
  helpers whose work arrives and does not help? And does the pool pick its answer
  by the rule it states?
- Design and the map from question to read:
  `analysis/d2_smp_research_2026-12-21.md`.

#### CONDITIONS

Launcher: `.venv/Scripts/python.exe tools/run_d2_reads.py --run zero`. Hash 256
everywhere, the scaling legs' table. The host check runs before and after each
part; a part whose check fails after it is repeated whole.

| Part | What runs | Read by |
|---|---|---|
| (a) `ttd` | `go depth` from an empty table, a process a trial, on `suite_v2.epd` (106 positions), two rounds, arms in turn: Basilisk to depth 17 at one thread, at four, and at four again (the null); Stockfish 18 to depth 18 at one and at four. All pinned to CPUs 2, 4, 6 and 8 | `time_to_depth.py` |
| (b) `tree` | The same positions to depth 17 on the Diag build: one thread once (it is deterministic), four threads four times. CPUs 2 to 10, one a core | `smp_read.py tree` |
| (c) `replay` | The first 20 games of BAS-M43's `10+0.1` run (`6BCBED06…`), arm A's moves searched again at their own clocks with the table kept through a game, at four threads and at one. The same CPUs | `smp_read.py result` |

**Exposure before registration.** One four-thread search of the Diag build at
`3+0.03`, seen whole: the main thread labelled 12, searched to 10, helpers at 10,
11 and 11; table move not the last best at 2 of 9 first windows. It raised part
(c)'s last question. Twelve positions at one thread fixed the depths: Basilisk's 17
takes 0.26 s at the median, about its mean move at `10+0.1`. The launcher's three
parts ran in miniature, eight positions at depth 13 and one game, to prove the
wiring; their figures were seen (four threads 1.9 [1.1, 3.0] times as fast as one
on five positions; the tree 0.98 [0.73, 1.32] and the hit rate up 6.5 points on
eight; in the game's 54 searches no other move played, a deeper helper label in 10
and a deeper helper passed over in 29). They moved no prediction below: those
were written before any of them and committed before the game was replayed
(`a82de29`). The last figure is far above its prediction and is left so.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-21, before the reads

- (a) The null's interval holds 1 and lies inside ±10% (0.85). Four threads'
  speedup for Basilisk 1.2 (0.9 to 1.6), at 3.5 times the nodes (3.0 to 4.2); for
  Stockfish 18 1.7 (1.2 to 2.4). Basilisk's below Stockfish's: 0.75.
- (b) The main thread's tree at four threads 1.00 of its tree alone (0.85 to
  1.15); its hit rate up 5 points (3 to 8).
- (c) The pool plays another move than the main thread's in 4% of searches (1.5 to
  8). A helper has a deeper label in 12% (5 to 25). A deeper helper passed over for
  the label alone in 15% (6 to 30). One search fills 10% of the table at the median
  and under a third at the 90th percentile (0.9).
- Most likely failure: the time to depth is too noisy at four threads for the two
  engines' speedups to be told apart.

#### Registered rule

- **The instrument, first.** (a) is read only if the null's interval holds 1. If it
  does not, the part is void and the driver is at fault.
- **Which cause** is asked only after BAS-M45 reads DEFICIENT. Then, in this order:
  - *speed*: BAS-M45's R below 4.0;
  - *repeated work*: Basilisk's speedup interval wholly below Stockfish 18's, and
    the tree ratio's interval not wholly below 1;
  - *results that do not help*: the hit rate's interval wholly above 0 while the
    tree ratio's is not wholly below 1. This one names shared correction as the
    first arm.
- **The answer's choice** stands on its own. Another move in under 2% of searches:
  no reader of the choice can matter, `NO_CHANGE`. In 2% or more: those positions
  are labelled by a reference before any other rule is proposed. A deeper helper
  passed over for the label in 2% or more: comparing searched depths is prepared as
  a change, and its gate is priced then.
- The root table move's share is printed and decides nothing (packet §4).
- Not a claim about Elo, and not a comparison of the two engines' speed.

#### AMENDMENT 1 — 2026-12-22, before any read (clerical)

The host check before and after each part is the one of `tools/harness.py`: no engine,
runner or build process, and a load of 15% or less, read by colosseum-cli 0.7.0 in place
of 0.6.0. No part is played or timed by the runner. Everything else stands.

#### RESULT — append after exposure

2026-12-22, 13:38 to 13:58, maintainer-run. All three parts are whole and passed the
host check at both ends: 1,060 trials (`d2-ttd/trials.jsonl`, `180CF8CB…`), five reports of
106 positions (`d2-tree`), 1,402 searches at each thread count (`d2-replay`, `2C536960…` and
`579267F9…`). Every figure was computed again from the archives.

| (a) Time to a fixed depth | Speedup | Nodes |
|---|---:|---:|
| Null, four threads against four | 1.086 [0.982, 1.200] | 0.92 [0.83, 1.02] |
| Basilisk, four against one | **1.48 [1.27, 1.73]** | 2.67 [2.27, 3.14] |
| Stockfish 18, four against one | **0.92 [0.79, 1.07]** | 4.55 [3.91, 5.29] |

| (b) The main thread at depth 17 | Four threads against one |
|---|---:|
| Its tree | **0.70 [0.64, 0.78]** |
| Its hit rate, points | +7.1 [+6.2, +8.0] |

| (c) The answer, on game positions | Share of 1,402 searches |
|---|---:|
| Another move than the main thread's played | **2.9% [2.2, 3.9]** |
| A helper's label deeper than the main thread's | 20.5% [18.4, 22.7] |
| A deeper helper passed over for the label alone | **52.4% [49.7, 55.0]** |
| The table one search fills, median and 90th percentile | 3.0%, 8.8% |

- **The instrument holds:** the null's interval contains 1. It reaches 1.20, so the read
  tells speedups apart only when they differ by about a fifth. These do.
- **Two of the three causes are excluded** before BAS-M45 asks for one. *Repeated work*
  needs a speedup below Stockfish 18's; it is above it. *Results that do not help* needs a
  tree that does not shrink; it shrinks by 30%. If BAS-M45 reads DEFICIENT, only *speed*
  is left of the registered causes, and a deficit with R at 4 or more would have none.
- **It is not a verdict.** Stockfish 18 gains no time to a fixed depth here and is one of
  the two good scalers of BAS-X41: its extra threads buy something else than depth. Time
  to depth does not measure what four threads are worth (packet §4).
- **The answer's choice, both rules met.** Another move is played in 2% of searches or
  more, so those 41 positions are labelled by a reference before another rule is
  proposed. The label alone passed over a deeper helper in half of all searches, so
  comparing the searched depths is prepared as a change. How often the *move* would
  differ is not known, and the pool's diagnostic line has to name each thread's move first.
- One search fills under a third of a 256 MiB table nine times in ten. TP-1's lost
  entries would cost nothing at this control and table.
- Disposition: COMPLETE.

#### PREDICTION CALIBRATION — preserve the original prediction above

- (a) The null holds 1: hit; inside ±10%: missed, 1.20. Basilisk's speedup, 0.9 to 1.6:
  hit. Its nodes, 3.0 to 4.2: missed, 2.67. Stockfish 18's speedup, 1.2 to 2.4: missed,
  0.92. Basilisk below Stockfish 18 (0.75): missed, the other way round.
- (b) The tree, 0.85 to 1.15: missed, 0.70. The hit rate, 3 to 8 points: hit.
- (c) Another move, 1.5 to 8%: hit. A deeper helper's label, 5 to 25%: hit. The label
  alone, 6 to 30%: missed, 52%, as the wiring smoke had warned. The fill: the 90th
  percentile hit; the median, 10%, missed at 3%.
- **What was wrong:** the prior was Rarog's, whose helpers did not shrink its main
  thread's tree. Basilisk's do.
