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
