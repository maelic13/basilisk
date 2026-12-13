# BAS-P70

**BAS-P70 — C.9: pooled-PGO NPS, the frozen head against 1.11.0**

- Date / owner / category: registered 2026-12-12, before the read; agent-run
  on an idle host with the maintainer's leave, agent-read; measurement.
- Arms (`tools/nps_pool.ps1`, four final-PGO builds of one clean revision
  each, Clang 23.1.7 for both):
  - `c9-head`: `85b0aab`, `bench 13` 3,450,032;
  - `c9-v1110`: `v1.11.0`, `bench 13` 4,777,412.
- Research question: what the evaluation programme cost or won in nodes a
  second. The trees differ, so this is not time to depth and accepts nothing.
- Conditions: `pwsh -NoProfile -File tools/nps_read.ps1 -Base
  tools/test_engines/c9-v1110.pool.json -Cand
  tools/test_engines/c9-head.pool.json -Out tools/results/c9-nps -Label "C.9
  head against 1.11.0"`; gain form, extended only if the tool says EXTEND.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-12

- The head against 1.11.0: **−2%**, 80% band −7% to +3%. Basis: the rebuilt
  evaluation read −3.9% (BAS-E65), the speed pass +3.7% (BAS-P65), C.8's fit
  −1.0% in its games, the refit's tree unread.
- Falsifier: beyond ±15% points at a build first.

#### RESULT — append after exposure

- Read 2026-12-12 on an idle host (`tools/results/c9-nps/`): two cycles, host
  load 0.3% and 0.2%, none disturbed, every reading at its arm's fingerprint.
- 1.11.0 **2.535M** (builds 2.528M to 2.541M); the head **2.507M** (2.501M to
  2.511M). **−1.09%** [−1.44%, −0.74%]; the tool's word for the gain form is
  `NO_CHANGE`.
- Disposition: COMPLETE, a measurement. The rebuilt evaluation and the search
  fit cost 1.1% of nodes a second in all, and the bench tree is 27.8% smaller.

#### PREDICTION CALIBRATION

- −2% (band −7% to +3%): held, 0.9 above the point. The three earlier reads
  summed to −1.3%.
- `CLOSED`.
