# BAS-M37

**BAS-M37 — C.9: BAS-M18's frontier field re-read with the frozen head, a gauntlet of 7,200 games**

- Date / owner / category: registered 2026-12-12, before any game;
  agent-run overnight with the maintainer's leave (2026-12-12), agent-read;
  measurement.
- Head: `tools/test_engines/basilisk-c9-head-pext-pgo.exe`, `85b0aab`, `bench 13` 3,450,032,
  SHA-256 C3EB2210EF159AB17EB52169EF3DDE9B88437B35F3CBD853162D2B6AABE07729.
- Field: BAS-M18's, the same binaries by SHA-256 and the same options
  (pinned in `tools/run_c9_reads.py`), less Booot 6.5, which the maintainer
  removed on 2026-11-18. Twelve opponents, each fixed at its rating in
  BAS-M18's five-anchor fit.
- **Why a gauntlet and not the round robin.** The opponents have not changed
  since BAS-M18 rated them over 7,800 games each. Replaying their games
  against one another would take about ten hours and move only the numbers
  this read holds fixed.
- Research question: where does the head stand in the hand-crafted field, and
  against each engine of it?
- Conditions: `python tools/run_c9_reads.py --read field`.
  Colosseum CLI, UHO `UHO_Lichess_4852_v1.epd` in random order, paired
  colour-reversed, margin 20 ms, 1T, no adjudication, no tablebases, idle host,
  `3+0.03`, Hash 128 and concurrency 14 as in BAS-M18, seed 900037, 300
  cycles of 2 games: 600 games an opponent. One run, never extended.
- Reading: the head's maximum-likelihood rating against the twelve fixed
  ratings with a 95% interval; W-D-L and Elo by opponent beside BAS-M18's.
  A foreign engine's faults are allowed to 1% of the games and listed.
- Limits: BAS-M18's scale caveat carries over. Its anchors moved by up to
  about 50 between fits, so distances inside the field are the robust
  reading.
- Read afterwards: the standing endgame audit (PLAN §2) and the conversion
  audit (`tools/diag/conversion_audit.py`, BAS-M08's settings).

#### PRE-REGISTERED PREDICTION — frozen 2026-12-12

- The head's rating: **3600**, 80% band 3580 to 3622. Basis: 3593 in
  BAS-M35, before C.6 and C.8, in a field of six.
- Gap to Stockfish 16 HCE's 3605: −5, band −25 to +17.
- The head second of thirteen or first: 0.97.
- Against Berserk 4.7.0 HCE: +40, band +20 to +60 (+32.2 in BAS-M35).
- Falsifier: an opponent whose implied rating for the head is more than 80
  away from the fit; the pairing is then looked at before the rating is used.

#### RESULT — append after exposure
