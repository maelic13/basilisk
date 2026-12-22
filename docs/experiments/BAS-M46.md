# BAS-M46

**BAS-M46 — 1.13.0 against Stockfish 16 HCE, 2,000 games at `3+0.03`: where the
last classical release stands**

- Date / owner / category: registered 2026-12-22, before any game; maintainer-run;
  measurement. It decides nothing: 1.13.0 is released whatever it reads.
- **Basilisk:** `tools/test_engines/basilisk-1.13.0-rc-pext-pgo.exe`, Release PEXT
  final PGO, Clang 23.1.8, commit `42dbb32`, `bench 13` 3,175,461, SHA-256
  `51EFE0B0CFA30EB9086CB74DAA787EDD1B1F6687746548D60DE6997650CBB078`.
- **Stockfish 16 HCE:** `D:/chess/engines/stockfish-16-x64-bmi2-classical-pgo.exe`,
  `041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442`,
  `Use NNUE=false`, `Move Overhead=10`: BAS-M18's file, the meter's opponent in every
  read since.
- Research question: does the last classical Basilisk beat the last Stockfish with a
  classical evaluation?
- **Why this opponent alone** (maintainer, 2026-12-22): the stage may close without
  first place, so the reads against Rarog and `SF_classical` are not played. *Later the
  same day the maintainer added Rarog: BAS-M47.*

#### CONDITIONS

- 2,000 games, about 22 minutes; `3+0.03`, one thread, Hash 64, margin 20 ms,
  `UHO_Lichess_4852_v1.epd` in random order, paired, no adjudication, tablebases off,
  colosseum-cli 0.7.0, automatic placement, idle host. Seed 511002, BAS-M32's and
  BAS-M36's.
- Its half-width is about ±9.6. One run, never extended or replaced; stopped, it
  resumes by the same command.
- The dry run passed on 2026-12-22 (`tools/results/colosseum_match_e-sf16_20261222_175133`).
- The command, one line:

```powershell
.venv\Scripts\python.exe tools/colosseum.py match tools/test_engines/basilisk-1.13.0-rc-pext-pgo.exe D:/chess/engines/stockfish-16-x64-bmi2-classical-pgo.exe --name-a "Basilisk 1.13.0" --name-b "Stockfish 16 HCE" --bench-a 3175461 --expect-revision 42dbb327cb578602d82bcb13859992aeb0519541 --foreign-b 041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442 --option-b "Use NNUE=false" --option-b "Move Overhead=10" --games 2000 --seed 511002 --dir tools/results/e-sf16
```

#### PRE-REGISTERED PREDICTION — frozen 2026-12-22, before any game

- Elo, Basilisk less Stockfish 16 HCE: **+14**, 80% band +3 to +25. Basis: about +7
  for 1.12.0 (BAS-M36's −15.6 with the board's +11.9 after it; +11.3 in BAS-M44's fit;
  Rarog's +28.6 over Stockfish less its +20.0 over 1.12.0, RAR-M99), and half to two
  thirds of the clock's self-play +12 to +14.
- The interval wholly above 0: 0.7. Wholly below 0: 0.01.
- No fault or time loss by Basilisk: 0.97.
- Most likely failure: the clock's gain is smaller against another engine than in
  self-play, as C.6's and C.8's were in BAS-M36.

#### Registered rule

- The interval above 0: Stockfish 16 HCE is beaten at this control, and PLAN §1 says so.
- The interval holds 0: level within the read. Below 0: behind, by the figure.
- A time loss or fault by Basilisk is explained before the release.
- It claims nothing about `10+0.1`, four threads or first place.

#### RESULT — append after exposure

2026-12-22, 18:05 to 18:26, maintainer-run in one piece (`tools/results/e-sf16/`,
`games.pgn` `C0FD1356…`): 2,000 games, no fault, no time loss. The pentanomial and the Elo
were counted again from the games and agree.

- **1.13.0 less Stockfish 16 HCE: +28.0 ± 9.3 Elo** [+18.8, +37.3], +46.3 ± 15.2 nElo,
  668-825-507, pentanomial [23, 178, 465, 283, 51]. **Beaten at this control,** by the
  registered rule. It is the first long read of the pair with the lead on Basilisk's side:
  the frozen head stood at −15.6 ± 8.0 on the same seed (BAS-M36).
- **Speeds, as expected.** By the move comments Stockfish searches 1.28 times Basilisk's
  nodes a second, against 1.364 in BAS-M36: the new board's +7% under load (BAS-P72). By
  the engines' own time it is 1.158, level over the fifths (1.152 to 1.162).
- **The standing endgame audit:** no family flagged. Basilisk discards 27 half points in
  tablebase endings, Stockfish 37.
- **Conversion:** Basilisk throws 58 games a piece up (43 draws, 15 losses), Stockfish 62
  (61 and 1). Basilisk's losses from there are the more numerous, as in BAS-M36 (15 and
  6); no cause is known.
- Not read here: `10+0.1` and four threads.

#### PREDICTION CALIBRATION — preserve the original prediction above

- +14, 80% band +3 to +25: **missed**, 3 above the band. The interval above 0 (0.7): hit.
  No fault (0.97): hit.
- What was wrong: the prior took half to two thirds of the self-play gains, because
  BAS-M36 had shown less. The board's and the clock's gains carried whole: −15.6 with
  +11.9 and about +13 makes +9, and the read is some 19 above even that, with ±12 of the two
  reads' own error.
- The released build differs from this one in the printed score alone (BAS-C16, amendment
  2): the same nodes at every `bench 13` position. This run's scores, and BAS-M47's, are on
  1.12.0's scale.
- Disposition: COMPLETE.
