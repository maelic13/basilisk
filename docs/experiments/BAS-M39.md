# BAS-M39

**BAS-M39 — C.9: the frozen head against Rarog 2.8.0, Rarog's latest release, 400 games**

- Date / owner / category: registered 2026-12-12, before any game;
  agent-run overnight with the maintainer's leave (2026-12-12), agent-read;
  measurement.
- Arms: the head, `tools/test_engines/basilisk-c9-head-pext-pgo.exe`, `85b0aab`, `bench 13` 3,450,032,
  SHA-256 C3EB2210EF159AB17EB52169EF3DDE9B88437B35F3CBD853162D2B6AABE07729;
  and Rarog 2.8.0, the maintainer's local build
  `rarog-2.8.0-windows-x64-pext.exe`, SHA-256
  4AF183CB3DC3510EBDB8C143956DC56271F73263E3961E959AD5917F41206D8C, the
  newest release tag on 2026-12-12.
- Research question: the head against the sibling's current release. Beside
  the pool, as in BAS-M16; it carries no verdict.
- Conditions: `python tools/run_c9_reads.py --read rarog`.
  Colosseum CLI, UHO `UHO_Lichess_4852_v1.epd` in random order, paired
  colour-reversed, margin 20 ms, 1T, no adjudication, no tablebases, idle host,
  `3+0.03`, Hash 64, concurrency 15, seed 111104, 400 games. One run.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-12

- The head less Rarog 2.8.0: **+105**, 80% band +80 to +132. Basis: +103.7
  in BAS-M35 against Rarog's head of 2026-12-03.

#### RESULT — append after exposure

Run 2026-12-13, 5 minutes, 400 games (`tools/results/c9-rarog/`): no fault, no
time loss, the recount agrees.

- **The head less Rarog 2.8.0: +86.0 Elo ± 21.9**, +139.5 ± 34.0 nElo,
  164-169-67, pentanomial [2, 23, 70, 86, 19].
- **The standing endgame audit:** no family flagged and no trigger; the head
  discards 4 half points, Rarog 3. Conversion: 10 draws and 1 loss a piece up.

#### PREDICTION CALIBRATION

- +105 (band +80 to +132): held, 19 below the point. The basis was Rarog's
  head of 2026-12-03.
- Disposition: COMPLETE. It carries no verdict.
