# BAS-R16

**BAS-R16 — D.3: what the root's tablebase ranking costs in simple wins, and what
the probes cost the search**

- Date / owner / category: 2026-12-22, agent-run in a few minutes; diagnosis and the
  qualification of a repair. Not registered: exploratory. It claims no strength.
- **Tables:** the 3- to 6-man Syzygy set, from the local disk.

#### THE ROOT'S RANKING (A-59)

Twelve random won positions for each ending (python-chess, seeded by the ending's
name), White to move. The engine plays at 20,000 nodes a move, Hash 16, one thread; the
defender plays the longest DTZ. A game ends at mate, stalemate, a third repetition or
100 plies of the counter.

| Ending | Before: plies over the DTZ, mean and most | After |
|---|---:|---:|
| KQ-K | 2.7, 10 | **0, 0** |
| KR-K | 12.8, 38 | **0, 0** |
| KBB-K | 5.0, 13 | **1.0, 1** |
| KBN-K | 10.7, 31 | **1.0, 1** |

- All 48 were mated before and after: the old ranking cost moves, never a win. The one
  ply left is DTZ's own rounding.
- **Before** is `basilisk-d2-head-pext-pgo.exe` (`52584708…`); **after** is commit
  `7d3f7d3`, Release PEXT without PGO, `bench 13` 3,175,461. Node-limited play does
  not depend on the build's speed.
- **The test** is `test_tb_root_rank`. Each of three planted bugs fails it: the new
  condition dropped, the old one dropped, every win ranked by distance.
  Correctness suite 59 of 59.
- **Side effects:** the root keeps only its best-ranked moves, so in these endings MultiPV
  shows only the fastest wins. The losing side still ranks all losses alike; the donor
  ranks them by distance too.

#### THE PROBES' COST

A throwaway copy timed every table read inside the search (one thread, Hash 64, 1.5
seconds a position, each searched twice after a load; no PGO):

| Position | Share of time, first and second search | Cycles a read, second | Depth, second, and without tables |
|---|---:|---:|---:|
| Middlegame, 30 men | 0, 0 | no read | 22, 22 |
| KRPPPP-KRPPPP | 48%, 25% | 9,994 | 76, 70 |
| KRPP-KRPP | 33%, 16% | 1,858 | 53, 29 |
| KRPP-KRP | 24%, 15% | 1,399 | 74, 66 |
| KBPP-KNP | 42%, 13% | 5,751 | 64, 61 |
| KQPP-KQPP | 32%, 18% | 1,622 | 74, 70 |

- The first search pays for the disk. In KBPP-KNP and KQPP-KQPP it ended shallower than
  without tables (50 against 61, 69 against 70); the second did not.
- One search each, so the depths are an indication and not a measurement. Speed in games
  with tables is E.1's.
- Artifacts: `tools/results/d3-tablebases/` (the two scripts, the timing patch).
- Disposition: OBSERVATION. A-59 repaired, Fathom and the probe policy kept (PLAN D.3).
