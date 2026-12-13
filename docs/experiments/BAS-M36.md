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

Run 2026-12-12 to 2026-12-13, 34 minutes, 3,000 games
(`tools/results/c9-frontier/`): no fault, no time loss, the recount agrees.

- **The head less Stockfish 16 HCE: −15.6 Elo ± 8.0** [−23.6, −7.7],
  −24.4 ± 12.4 nElo, 806-1253-941, pentanomial [76, 406, 648, 317, 53].
- Less BAS-M32, the same openings: −2.7 ± 11.3. The two gains accepted
  since, +4.9 and +13.1 in self-play, do not show against this opponent.
- From the move comments: the head 2.04M nodes a second and 138,082 nodes a
  move; Stockfish 2.79M and 190,135. Stockfish searches 1.364 times the
  head's nodes a second, against 1.340 in BAS-M32.
- BAS-M37's 600 games of this pairing read −4.1 [−20.9, +12.7], inside this
  interval. This read stays the meter's value.
- **The standing endgame audit** (`endgame-audit.json` beside the games):
  no family flagged. The head discards 36 half points, Stockfish 49; in
  BAS-M31 it was 47 and 63, in BAS-M32 40 and 50.
- **Conversion**, BAS-M08's settings: the head throws 91 games a piece up
  (76 draws, 15 losses), Stockfish 91 (85 and 6).

#### RESEARCH READ OF THE RETRY TRIGGERS — 2026-12-13

**Ruling: no hold, for this read and for BAS-M37 to BAS-M39.** Zero games;
read by the agent that ran C.9 (Opus), not by a second one.
`tools/results/c9/analysis/trigger_read.txt`.

- **BAS-D25's family trigger fires on the count,** three or more half points
  in a family against a foreign engine. A pairing's games hold a discard in
  many families, and the count reads no exposure.

  | Read | Family | Games | Head, half points (games) | Opponent |
  |---|---|---:|---|---|
  | BAS-M36 | KRPP-KRP | 302 | 11 (8) | 16 (12) |
  | BAS-M36 | KRB-KB | 11 | 4 (1) | 3 (1) |
  | BAS-M36 | KRPP-KR | 137 | 3 (2) | 5 (4) |
  | BAS-M36 | KQP-KQ | 27 | 3 (3) | 7 (5) |
  | BAS-M36 | KRR-KR | 10 | 3 (1) | 2 (1) |
  | BAS-M37 | KRPP-KRP | 563 | 12 (10) | 23 (19) |
  | BAS-M37 | KRP-KNP | 50 | 6 (2) | 9 (4) |
  | BAS-M37 | KRP-KR | 386 | 5 (4) | 8 (6) |
  | BAS-M37 | KBB-KN | 1 | 5 (1) | 6 (1) |
  | BAS-M37 | KBP-KP | 79 | 4 (2) | 6 (3) |
  | BAS-M37 | KRP-KRP | 270 | 3 (3) | 7 (7) |
  | BAS-M37 | KR-KB | 66 | 3 (3) | 3 (3) |
  | BAS-M37 | KQ-KRP | 32 | 3 (2) | 3 (2) |

  BAS-M37's rows add its twelve pairings; four families reach three against
  one opponent there (KBB-KN, KRPP-KRP, KBP-KP and KRP-KNP).
- **In none of these families does the head discard in more games than its
  opponents.** Where its half points are higher (KRB-KB, KRR-KR), one game
  passes a verdict back and forth.
- **The kind is BAS-D25's:** wrong moves in positions the score already calls
  right. In the frontier games one move kept the verdict at 25 of the 36
  discards. The head's own score is +376 at the median when it lets a win go
  and −399 when it lets a draw go. No scale repairs that.
- **C.5.3's trigger fires once:** a KPP-KPP win drawn in BAS-M37 (game 938),
  at a score of +287, one discard in 96 games of the family. No
  opposite-bishop ending lost one.
- **KQ-KRP**, held by C.9's truth bracket (EG0691 and EG0699, out of moves at
  21,000 and 64,000 nodes, won at 190,000): five half points by the head in 55
  games over the four reads, four by its opponents; 34 wins entered by either
  side, 33 won. It holds nothing.

#### PREDICTION CALIBRATION

- Elo 0 (band −11 to +11): **missed**, 4.6 below the band. The point assumed
  two thirds of the self-play gains would carry. The falsifier (under −20.8)
  did not fire.
- Ahead at all (0.5): no. No fault (0.97): held.
- Conditional lesson: a first-crossing self-play gain predicts poorly what a
  pairing with a different engine reads. No cause is established.
- Disposition: COMPLETE, a measurement. The frozen head is about 16 Elo below
  the aim's target.
