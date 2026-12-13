# BAS-P72

**BAS-P72 — C.10.11: the new board under load on the game cohort**

- Date / owner / category: registered 2026-12-13 with BAS-P71 and before
  either read; agent-run on the idle host, agent-read; performance.
- Arms, as amended 2026-12-13 before any reading: the instrument refuses
  engines that search different trees, so it reads both boards on one tree,
  which is also the cleaner question. Four final-PGO PEXT builds each,
  `bench 13` 3,764,080 on both:
  - `c10-same-old`: `91ae659` with each generated list sorted by the moves'
    16 bits;
  - `c10-same-new`: `c6f12b3` with the same sort, and every promotion in the
    capture stage as in the old engine.
  Registered on BAS-P71's two pools, which the tool turned down.
- Read: `tools/cohort_read.py run` (BAS-P37's instrument): fourteen engines at
  once, seven from each arm, the game cohort at 150,000 nodes a position,
  Hash 64, one `gain` contrast, into `tools/results/c10-loaded`. Beside it
  `tools/nps_read.ps1` reads the same pools on `bench`, into
  `tools/results/c10-same`: the identical-tree figure on four builds an arm,
  predicted at +9%, 80% band +8% to +10%.
- Research question: how much of the gain is left when fifteen engines share
  the host, as in a match.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-13

- **+7%**, 80% band +4.5% to +9%. Basis: the loaded read kept 0.77 of the
  `bench` figure for B.8's pass (BAS-P53) and 0.75 for C.4.4's (BAS-P66).
- Falsifier: a resolved loss. BAS-P71's gain is then not the game's.
- Decides nothing. It is the speed BAS-S71's games are read against.
