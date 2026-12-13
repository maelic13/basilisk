# BAS-P72

**BAS-P72 — C.10.11: the new board under load on the game cohort**

- Date / owner / category: registered 2026-12-13 with BAS-P71 and before
  either read; agent-run on the idle host, agent-read; performance.
- Arms: BAS-P71's two pools, `c10-old` and `c10-new`.
- Read: `tools/cohort_read.py run` (BAS-P37's instrument): fourteen engines at
  once, seven from each arm, the game cohort at 150,000 nodes a position,
  Hash 64, one `report` contrast `c10-old` against `c10-new`, into
  `tools/results/c10-loaded`.
- Research question: how much of the gain is left when fifteen engines share
  the host, as in a match.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-13

- **+7%**, 80% band +4.5% to +9%. Basis: the loaded read kept 0.77 of the
  `bench` figure for B.8's pass (BAS-P53) and 0.75 for C.4.4's (BAS-P66).
- Falsifier: a resolved loss. BAS-P71's gain is then not the game's.
- Decides nothing. It is the speed BAS-S71's games are read against.
