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

Run 2026-12-13, 78 minutes, 7,200 games (`tools/results/c9-field/`): no
fault by any engine.

- **The head's rating: 3602.5** [3596.6, 3609.2], the maximum-likelihood fit
  against the twelve fixed ratings, 1,000 resamples of the pairs. The head
  scored 4086-2196-918. In BAS-M18 it read 3403: **+199 in this field.**
- It stands 2.5 below Stockfish 16 HCE's 3605 and 57 above the third.

  | Opponent (rating) | W-D-L | Elo, 95% interval | BAS-M18 | Implied |
  |---|---|---|---:|---:|
  | Stockfish 16 HCE (3605) | 164-265-171 | −4.1 [−20.9, +12.7] | −193.2 | 3601 |
  | Berserk 4.7.0 HCE (3545) | 252-219-129 | +72.2 [+54.0, +90.9] | −145.1 | 3617 |
  | Stockfish 11 (3532) | 246-227-127 | +69.8 [+52.1, +87.9] | −127.0 | 3602 |
  | Houdini 6.03 (3499) | 326-199-75 | +154.8 [+135.7, +174.9] | −44.8 | 3654 |
  | Ethereal 14.40 HCE (3467) | 322-188-90 | +141.7 [+120.9, +163.5] | −71.0 | 3609 |
  | Rarog 2.7.0 (3445) | 317-228-55 | +162.6 [+144.1, +182.1] | −37.8 | 3608 |
  | Dragon 3.3 HCE (3425) | 368-161-71 | +188.5 [+166.8, +211.8] | −7.5 | 3614 |
  | Fire 8.3 (3423) | 396-150-54 | +225.0 [+202.8, +248.8] | +16.2 | 3648 |
  | Ethereal 13.07 (3356) | 359-174-67 | +184.7 [+162.8, +208.0] | −9.3 | 3541 |
  | rofChade 2.3 (3281) | 428-144-28 | +279.6 [+256.6, +304.9] | +130.3 | 3561 |
  | Rarog 2.5.0 (3281) | 424-142-34 | +269.4 [+245.5, +295.6] | +97.4 | 3550 |
  | Koivisto 4.83 (3196) | 484-99-17 | +361.7 [+333.1, +394.5] | +209.9 | 3558 |

- **The falsifier did not fire:** the largest distance from the fit is
  Ethereal 13.07's 62, against 80. Houdini 6.03 and Fire 8.3 read 45 to 51
  high and Ethereal 13.07 reads low, as BAS-M18's own scale check found.
- The 2.5 to Stockfish 16 HCE is the field's, with the opponents' ratings
  fixed and their error left out. Head to head, BAS-M36's −15.6 is the better
  read.
- **The standing endgame audit:** no family flagged. The head discards 55 half
  points in 7,200 games, its opponents 103. The retry triggers are read in
  [BAS-M36](BAS-M36.md): no hold.
- **Conversion**, BAS-M08's settings: 60 draws and 5 losses a piece up, 8.3
  and 0.7 per 1,000; BAS-M18's head read 10.6 and 5.4 in its round robin.
- **Deviation.** The wrapper stopped after the last game: its independent
  recount ran on a Python without `python-chess`. The same recount was then
  run on the project's Python: 7,200 finished games, every row balanced, the
  counts the runner's. No game was replayed. The same holds for BAS-M38 and
  BAS-O27.

#### PREDICTION CALIBRATION

- Rating 3600 (band 3580 to 3622): held, 2.5 above the point.
- Gap to Stockfish 16 HCE −5 (band −25 to +17): held. Second or first (0.97):
  second.
- Against Berserk +40 (band +20 to +60): missed, 12 above the band.
- Disposition: COMPLETE, the aim's meter in the field.
