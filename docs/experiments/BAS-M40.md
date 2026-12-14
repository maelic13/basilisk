# BAS-M40

**BAS-M40 — C.10.12's direction checks: the 1.12.0 candidate against 1.11.0 at `10+0.1` 1T and at 4T**

- Date / owner / category: registered 2026-12-13, before any game;
  maintainer-run; release licence. PLAN §5 asks for `10+0.1` and 4T checks
  whose 95% intervals exclude a loss, beside [BAS-S72](BAS-S72.md)'s SPRT.
- Arms: BAS-S72's candidate (`182D2ED2…`, `bench 13` 3,175,461) and baseline
  (`91D3112C…`, `bench 13` 4,777,412).
- Research question: does the gain hold at a longer clock and at four
  threads? A head-to-head cannot see a thread-scaling loss both versions
  share; D.2 reads that.

#### CONDITIONS

- **(a) `ltc`:** 400 games in 200 colour-reversed pairs, `10+0.1`, margin
  20 ms, 1T, Hash 64, concurrency 15, seed `101202`, run file
  `match-fixed-ltc.toml`, run directory `tools/results/c1012-ltc`. About 13
  minutes at BAS-M19's rate.
- **(b) `4t`:** 400 games in 200 pairs, `3+0.03`, 4 threads a side, Hash 512,
  seed `101203`, run directory `tools/results/c1012-4t`. Sibling-free: three
  games at a time on explicit cores, one logical CPU a physical core, four
  cores a game (PROCESS *Harness*, BAS-X41). About 20 minutes.
- **Why 400 games.** The question is whether the interval excludes a loss, not
  the gain's size. At the expected gain 400 games read about ±25 Elo. They
  exclude a loss 98% of the time if the true gain is only +40, a fifth of
  what is expected. BAS-M19's 1,000 games would not change the answer.
- Both: paired reversed UHO in random order, no adjudication, tablebases off,
  idle host. Launchers: `python tools/run_c1012_gates.py --run ltc` and
  `--run 4t`; both dry runs are accepted. The runner stops past five engine
  faults or time losses; the rule below is stricter.
- Nothing changes after a game is seen. One run each, never extended.
- The standing endgame audit (PLAN §2) reads both runs' games.

#### Registered rule

- **Pass:** each read's 95% interval has its lower bound above 0 Elo.
- A read whose interval reaches 0 blocks the release and goes to the
  maintainer.
- Any crash, illegal move or time loss by the candidate goes to research
  before the release.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-13, before any game

- (a) `ltc`: **+205**, 80% band +165 to +245. Basis: BAS-S72's, and the
  rebuilt evaluation's gain held at `10+0.1` (BAS-M26's +95.1 against +85.3).
- (b) `4t`: **+200**, 80% band +155 to +245. No change since 1.11.0 touched
  the threads, and no 4T read exists since.
- Both pass: 0.99. No fault by the candidate: 0.96.

#### RESULT — appended 2026-12-13, after exposure

**(a) `ltc`: +223.7 Elo, 95% interval [+200.3, +249.0]. It passes.**

- Maintainer-run 2026-12-13, 13 minutes; `tools/results/c1012-ltc/`,
  `games.pgn` SHA-256 `BF110D30…2618`, manifest
  `colosseum_match_c1012-ltc_20261213_212919.manifest.txt`.
- 400 games in 200 complete pairs: W/D/L 251 / 125 / 24, pentanomial
  [0, 2, 29, 109, 60], +408.1 ± 34.0 nElo. The interval is recomputed from the
  pentanomial and the PGN recount agrees.
- No engine fault and no time loss on either side; every game ended normally.
- 1.12.0 searched 2.25M nodes a second against 1.99M, 541,342 nodes a move
  against 489,875; mean depth without mate scores 20.58 against 20.25.
- **The standing endgame audit:** `flagged: none`. Of 400 games 167 reach
  seven men; 1.12.0 discards 3 half points and 1.11.0 2, all in KRPP-KRP.

**(b) `4t`: +208.7 Elo, 95% interval [+184.9, +234.3]. It passes.**

- Maintainer-run 2026-12-13, 19 minutes; `tools/results/c1012-4t/`,
  `games.pgn` SHA-256 `8BC99EB1…13D0`, manifest
  `colosseum_match_c1012-4t_20261213_214432.manifest.txt`. Placement was
  explicit and sibling-free: twelve even logical CPUs, one a physical core.
- 400 games in 200 complete pairs: W/D/L 243 / 129 / 28, pentanomial
  [0, 2, 40, 99, 59], +363.0 ± 34.0 nElo. The interval is recomputed from the
  pentanomial and the PGN recount agrees.
- No engine fault and no time loss on either side; every game ended normally.
- 1.12.0 searched 9.89M nodes a second against 8.79M, 693,604 nodes a move
  against 634,347; mean depth without mate scores 18.48 against 18.02.
- **The standing endgame audit:** `flagged: none`. Of 400 games 156 reach
  seven men; 1.12.0 discards 3 half points and 1.11.0 4.

**Disposition: `COMPLETE`.** Both checks pass. With BAS-S72 they are the whole
of 1.12.0's licence.

#### PREDICTION CALIBRATION

- (a) +205 (band +165 to +245): held, 19 above the point.
- (b) +200 (band +155 to +245): held, 9 above the point.
- Both pass (0.99), no fault (0.96): held.
- The three reads, +207, +224 and +209, agree inside their intervals: the gain
  shows no dependence on the clock or on four threads.
