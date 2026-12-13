# BAS-P71

**BAS-P71 — C.10.11: the new board in the engine, pooled-PGO NPS against the board it replaces**

- Date / owner / category: registered 2026-12-13, before either pool was
  built; agent-run on the maintainer's word that the host is idle, agent-read;
  performance.
- Arms (`tools/nps_pool.ps1`, four final-PGO PEXT builds of one clean revision
  each, one Clang for both):
  - `c10-old`: `91ae659`, the old board, `bench 13` 3,450,032;
  - `c10-new`: the new board, `bench 13` 3,175,461, at the revision its
    independent review leaves; the hash goes into the record below before the
    read. Registered at 3,940,255; amended the same day, before any build or
    read of the new arm, when the review's fix moved the tree.
- Research question: does the new board's speed arrive in the engine's nodes a
  second?
- The trees differ, because the new board lists moves in Stockfish's order
  (`analysis/c108_new_board_2026-12-13.md`). The read says what a node costs
  in the tree each engine searches. The same comparison at an identical tree is
  the packet's §6, on single builds.
- Conditions: `pwsh -NoProfile -File tools/nps_read.ps1 -Base
  tools/test_engines/c10-old.pool.json -Cand
  tools/test_engines/c10-new.pool.json -Out tools/results/c10-nps -Label
  "C.10 new board against old"`; gain form, extended only if the tool says
  EXTEND.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-13

- The new board over the old: **+9%**, 80% band +6.5% to +11%. Basis: +8.6%
  at an identical tree on one PGO build of each, and +0.6% to +0.8% since for
  the inlined exchange test.
- Falsifier: under +5%. The single-build screens then chose by luck, and the
  board is read again before any game.
- Decides: a board that does not read faster here does not ship (PLAN
  C.10.11). ACCEPT sends it to BAS-S71.

#### RESULT — append after exposure

- The arms: `c10-old` at `91ae659`, `c10-new` at `c6f12b3`, Clang 23.1.7.
- Read 2026-12-13 on an idle host (`tools/results/c10-nps/`): two cycles, host
  load 0.3% and 0.8%, none disturbed, every reading at its arm's fingerprint.
- The old board **2.505M** (builds 2.501M to 2.509M); the new one **2.812M**
  (2.799M to 2.823M). **+12.27%** [+11.68%, +12.86%], ACCEPT.
- Disposition: ACCEPT; the board goes to BAS-S71. About +9% of it is the
  board, as the identical tree reads (the packet's §6). The rest is the tree:
  `bench` searches another one in the new order, and its nodes are cheaper on
  average.

#### PREDICTION CALIBRATION

- +9% (band +6.5% to +11%): missed, 1.3 above the band. The prediction was the
  identical tree's, and left out that the trees differ, which the registration
  itself says.
- `CLOSED`.
