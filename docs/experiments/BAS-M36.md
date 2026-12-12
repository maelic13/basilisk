# BAS-M36

**BAS-M36 — C.9: the frontier pair on the frozen head, against Stockfish 16 HCE at `3+0.03`**

- Date / owner / category: registered 2026-12-12, before any game;
  agent-run overnight with the maintainer's leave (2026-12-12), agent-read;
  measurement.
- Arms: the head, `tools/test_engines/basilisk-c9-head-pext-pgo.exe`, `85b0aab`, `bench 13` 3,450,032,
  SHA-256 C3EB2210EF159AB17EB52169EF3DDE9B88437B35F3CBD853162D2B6AABE07729;
  and Stockfish 16 HCE, BAS-M18's binary (`041396A4…`), `Use NNUE=false`.
- Research question: how far is the head from the aim's target at the end of
  the evaluation programme?
- Conditions: `python tools/run_c9_reads.py --read frontier`. BAS-M32's
  match: Colosseum CLI, UHO `UHO_Lichess_4852_v1.epd` in random order, paired
  colour-reversed, margin 20 ms, 1T, no adjudication, no tablebases, idle host,
  `3+0.03`, Hash 64, concurrency 14, seed 511002, 3,000 games, so the same
  openings in the same order. One run, never extended or replaced.
- Read afterwards: the standing endgame audit (PLAN §2) and the conversion
  audit (`tools/diag/conversion_audit.py`, BAS-M08's settings).

#### PRE-REGISTERED PREDICTION — frozen 2026-12-12

- Elo, the head less Stockfish 16 HCE: **0**, 80% band −11 to +11. Basis:
  BAS-M32's −12.9, with C.6's +4.9 and C.8's +13.1, both first-crossing
  estimates from self-play, carried at about two thirds.
- The head ahead at all (a point estimate above 0): 0.5.
- No Basilisk fault or time loss: 0.97.
- Falsifier: a read under −20.8, BAS-M32's lower bound: the two accepted
  gains did not reach this opponent.

#### RESULT — append after exposure
