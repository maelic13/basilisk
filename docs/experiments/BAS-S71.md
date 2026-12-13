# BAS-S71

**BAS-S71 — C.10.11's gate: the new board and Stockfish's move order against the old board, SPRT `[0,3]`, release against release**

- Date / owner / category: registered 2026-12-13, before any game; search
  order and performance, Elo layer. Agent-run on the maintainer's word of
  2026-12-13 ("PC is idle, you are allowed long commands and can measure what
  you need").
- Base: `91ae659`, the old board, `bench 13` 3,450,032. Candidate: BAS-P71's
  new arm, `bench 13` 3,175,461 (3,940,255 until the review's fix, before any
  game). Of each pool's four builds the one nearest
  the pool's mean in BAS-P71 plays, so neither side brings a lucky build. Both
  are pinned by SHA-256 in the pre-game record.
- Research question: does the engine play stronger with the new board, whose
  lists come in another order, than with the old one?
- **Two things change at once, and the games read their sum.** The speed is
  read on its own by BAS-P71 and BAS-P72. The order has no read of its own:
  it decides only between moves the search scores alike, and the search's
  constants were fitted on the old one (BAS-S69). With the order comes
  Stockfish's split of the stages: a push that promotes to a rook, bishop or
  knight is now a quiet move to the whole search.
- Competing hypotheses: the new order costs what the speed wins, the fit
  having absorbed the old one; or the speed under load is smaller than
  BAS-P72 reads.

#### CONDITIONS

- SPRT `[0,3]` nElo (`tools/colosseum/sprt-default.toml`, α = β = 0.05), cap
  12,070 pairs: BAS-S70's, sized by the same drift model. It accepts a true +5
  Elo nine times in ten and a true zero once in two hundred; a null runs to
  the cap, about four hours.
- `3+0.03`, margin 20 ms, 1 thread, Hash 64, `UHO_Lichess_4852_v1.epd` in
  random paired order, no adjudication, tablebases off, seed `710011`,
  concurrency 15 with automatic placement, run directory
  `tools/results/c10-sprt`. Idle host.
- The standing endgame audit (PLAN §2) reads both arms' games before the
  verdict is recorded.
- Nothing changes after a game is seen.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-13, before any game

- **+9 Elo**, 80% band +2 to +16. Basis: PROCESS's 2 Elo for each 1% of nodes
  a second at about +7% under load would give +14; the order is taken to cost
  a few, its sign unknown.
- H1 inside the cap 0.80, the cap unresolved 0.15, H0 0.05.
- Falsifier: an estimate under +4 Elo with BAS-P72 at +5% or more says the
  order costs strength.

#### Registered rule

- **H1 with no hold:** the board and its order stay, `bench 13` 3,175,461 is
  the head's fingerprint, and C.10.8 to C.10.11 close.
- **H0, or the cap without H1:** the branch is not merged. The order goes back
  to research and is read apart from the speed.
- A crash, an illegal move, a time loss on an idle host or a flagged endgame
  family goes to research before the verdict is recorded.
- One run, never extended or scored again. The estimate at a stop is a
  first-crossing estimate, not the effect size.

#### PRE-GAME RECORD — 2026-12-13, before the first game

- **Candidate:** revision `c6f12b3`, `bench 13` 3,175,461,
  `tools/test_engines/basilisk-c10-new-pgo2-pext-pgo.exe`, SHA-256
  `5E9929A4604C93FE34624E98690146BC11A0C1689DB0A2ED34A6061785FF0159`
  (2.814M on `bench`, its pool's mean 2.812M).
- **Base:** revision `91ae659`, `bench 13` 3,450,032,
  `tools/test_engines/basilisk-c10-old-pgo3-pext-pgo.exe`, SHA-256
  `F6270E1096775BA1EAD5D141C2DC9C973C66B594CC0B8CB7D2E9AA19CFAE4686`
  (2.508M, its pool's mean 2.505M).
- Both: clean final-PGO PEXT release builds, Clang 23.1.7, one compiler
  build.
- Release CTest 61 of 61, the independent review accepted, BAS-P71 ACCEPT,
  BAS-P72 +7.16% under load.
- Dry run accepted: runner pin, manifests, fingerprints and the resolved
  configuration.

#### RESULT — appended 2026-12-13, after exposure

- **The games** (agent-run 2026-12-13, one hour and one minute;
  `tools/results/c10-sprt/`, `games.pgn` SHA-256 `870F6D03…E74F`): **H1
  accepted** at game **6,064** (3,032 pairs), LLR +2.947 in [−2.944, +2.944].
  First-crossing estimate **+11.9 ± 4.9 Elo**, +21.1 ± 8.7 nElo. W/D/L 1,697 /
  2,877 / 1,490; pentanomial [41, 667, 1439, 814, 71]. No engine fault and no
  time loss; the independent recount agrees. Thirty games finished after the
  boundary are kept and not counted.
- **In the games** the new board searched 2.16M nodes a second against 1.98M
  (+9%), 150,393 nodes a move against 138,101, at 69.7 and 69.9 ms a move;
  mean depth without mate scores 16.70 against 16.42.
- **The standing endgame audit** (`tools/diag/endgame_game_audit.py
  --candidate`, both Syzygy sets): `flagged: none`. Of 6,064 games 3,776 reach
  seven men. The new board discarded 114 half points and the old one 127. One
  game of the new one's ended drawn by repetition from a won position; the old
  one had none. The new board is furthest behind in `KQP-KQ`, 4 half points
  over 4 games, swap p = 0.062 and so unflagged; the evaluation is the same on
  both sides.
- **Disposition: `ACCEPTED`.** H1 with no hold: the board and its order stay,
  `bench 13` 3,175,461 is the head's fingerprint, and C.10.8 to C.10.11 close.

#### PREDICTION CALIBRATION

- +9 Elo (band +2 to +16): held, 2.9 above the point. H1 inside the cap
  (0.80): held.
- The falsifier did not fire. The order's own effect stays unread: the sum is
  a little under what the speed alone would give at 2 Elo for each 1%, so a
  small cost is possible and a large one is not.
- `CLOSED`.
