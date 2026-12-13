# BAS-M38

**BAS-M38 — C.9: the 1T pool gauntlet on the frozen head, BAS-M16 re-read**

- Date / owner / category: registered 2026-12-12, before any game;
  agent-run overnight with the maintainer's leave (2026-12-12), agent-read;
  measurement.
- Head: `tools/test_engines/basilisk-c9-head-pext-pgo.exe`, `85b0aab`, `bench 13` 3,450,032,
  SHA-256 C3EB2210EF159AB17EB52169EF3DDE9B88437B35F3CBD853162D2B6AABE07729.
- Field: BAS-M16's four targets at their fixed ratings: Houdini 3 (3287),
  Critter 1.6a (3192), Fritz 16 (3173), Rybka 4.1 (3111), the same binaries
  and options.
- Research question: the pool score at the end of the evaluation programme.
  Its games carry every move's clock and nodes and are one of D.1's
  loss-analysis sources.
- Conditions: `python tools/run_c9_reads.py --read pool`.
  Colosseum CLI, UHO `UHO_Lichess_4852_v1.epd` in random order, paired
  colour-reversed, margin 20 ms, 1T, no adjudication, no tablebases, idle host,
  `3+0.03`, Hash 64, concurrency 15, seed 111103, 400 games an opponent.
  BAS-M16's run on this head. One run, never extended.
- Read afterwards: the standing endgame audit (PLAN §2) and the conversion
  audit (`tools/diag/conversion_audit.py`, BAS-M08's settings).

#### PRE-REGISTERED PREDICTION — frozen 2026-12-12

- Performance: **3575**, 80% band 3535 to 3625. Basis: BAS-M16's 3416 and
  about +190 in the frontier field since, compressed against engines 300
  points weaker.
- No Basilisk crash, illegal move or forfeit: 0.97.
- Conversion: at most BAS-M16's 11.3 games thrown per 1,000: 0.7.
- Falsifier: a performance under 3500.

#### RESULT — append after exposure

Run 2026-12-13, 22 minutes, 1,600 games (`tools/results/c9-pool/`): no fault,
no time loss.

- **Performance 3607.0** [3584.2, 3630.1], 1352-215-33. BAS-M16 read 3416.3:
  **+191.**

  | Opponent (rating) | W-D-L | Elo, 95% interval | BAS-M16 | Implied |
  |---|---|---|---:|---:|
  | Houdini 3 (3287) | 338-48-14 | +391.6 [+350.5, +442.4] | +161.9 | 3679 |
  | Critter 1.6a (3192) | 333-59-8 | +394.1 [+355.6, +441.2] | +207.5 | 3586 |
  | Fritz 16 (3173) | 332-60-8 | +391.6 [+353.9, +437.4] | +238.1 | 3565 |
  | Rybka 4.1 (3111) | 349-48-3 | +456.1 [+413.4, +510.5] | +289.7 | 3567 |

- The pool no longer measures the head well: it scores 90.5% to 93.3%, and
  the rating rests on the opponents' few points. BAS-M37 is the better meter.
- **Conversion**, BAS-M08's settings and within this pool only: 10 draws and
  no loss a piece up, **6.3 per 1,000** against BAS-M16's 11.3 and 1.10.0's
  23.3. Against Critter 1.6a and Fritz 16: 6 in 800 games, as in BAS-M16.
- **The standing endgame audit:** no family flagged and no trigger. The head
  discards 6 half points, its opponents 16.
- The recount was run after the wrapper stopped, as in
  [BAS-M37](BAS-M37.md): 1,600 finished games, every row balanced.

#### PREDICTION CALIBRATION

- Performance 3575 (band 3535 to 3625): held, 32 above the point. The
  compression expected against weaker engines did not show.
- No fault (0.97): held. At most 11.3 thrown per 1,000 (0.7): held.
- Disposition: COMPLETE. Its games are one of D.1's loss-analysis sources;
  with 33 losses in them, the field's 918 and the frontier's 941 hold more.
