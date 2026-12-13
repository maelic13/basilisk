# BAS-S72

**BAS-S72 — C.10.12's release licence: the 1.12.0 candidate against 1.11.0, SPRT `[0,3]`**

- Date / owner / category: registered 2026-12-13, before any game;
  maintainer-run; release licence, Elo layer. PLAN §5 licenses a classical
  release by an accepted SPRT over the previous release at `3+0.03` 1T, with
  [BAS-M40](BAS-M40.md)'s direction checks beside it.
- **Candidate:** the release branch's head, revision `a704122`, `bench 13`
  3,175,461, `tools/test_engines/basilisk-c1012-v1120-pext-pgo.exe`, SHA-256
  `182D2ED2B36331B65FA87B952913DC8E15509B74E1190F002A6E1F168B20B916`.
  - Its `src/`, `external/` and build files are those of `c6f12b3`, the
    binary BAS-S71 accepted.
  - The release commit changes only the version's text and the documents. The
    release workflow checks the fingerprint on every asset.
- **Baseline:** the tag `v1.11.0`, revision `f1e31f4`, `bench 13` 4,777,412,
  `tools/test_engines/basilisk-c9-v1110-pgo2-pext-pgo.exe`, SHA-256
  `91D3112C55BFAA967DFD0174C9EB1B5D1F17914F0DCD908455E3AA215F872874`. Of
  BAS-P70's four builds it is the one nearest the pool's mean (2.534M against
  2.535M).
- Both: clean final-PGO PEXT release builds, Clang 23.1.7, one compiler build.
  The candidate is one build whose speed was not read; builds of one source
  differ by a few tenths of a percent, under 1 Elo.
- Research question: is 1.12.0 stronger than 1.11.0?
- Competing hypothesis: the gates accepted since 1.11.0 were each read against
  the head before them, and their sum does not carry to the release.

#### CONDITIONS

- SPRT `[0,3]` nElo (`tools/colosseum/sprt-default.toml`, α = β = 0.05),
  `3+0.03`, margin 20 ms, 1T, Hash 64, `UHO_Lichess_4852_v1.epd` in random
  paired order, no adjudication, tablebases off, seed `101201`, concurrency
  15 with automatic placement, run directory `tools/results/c1012-sprt`. Idle
  host.
- **Cap 1,200 pairs**, sized for this comparison by simulating the runner's
  statistic, which reproduces BAS-S67's and BAS-S71's final LLRs from their
  pentanomials (2.952 and 2.947):

  | True gain, Elo | Pairs to a decision, median | Longest of 60 |
  |---:|---:|---:|
  | +40 | 900 | 1,080 |
  | +60 | 640 | 740 |
  | +100 | 500 | 520 |
  | +200 | 340 | 360 |

  It decides any gain of +40 or more. One below that contradicts every read
  since 1.11.0 and goes to the maintainer.
- About 7 minutes as predicted; 25 minutes at the cap.
- Launcher: `python tools/run_c1012_gates.py --run sprt`; the dry run is
  accepted.
- The standing endgame audit (PLAN §2) reads both arms' games before the
  verdict is recorded.
- Nothing changes after a game is seen.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-13, before any game

- **+205 Elo**, 80% band +175 to +235. Basis: the head after C.3 read +171.3
  over 1.11.0 head to head (BAS-M28, 622 games), and the gates since sum to
  +51, which self-play stops overstate; the frozen head read +199 in the
  frontier field (BAS-M37), before the board's +11.9.
- H1: 0.99, in 280 to 440 pairs: 0.80.
- No crash, illegal move or time loss by the candidate: 0.97.
- Falsifier: H0, the cap without a decision, or an estimate under +120. Both
  binaries are then checked before anything is read.

#### Registered rule

- **H1 with no hold:** the SPRT's part of the licence is met.
- H0, or the cap without H1: no release; to the maintainer.
- A crash, an illegal move, a time loss on an idle host or a flagged endgame
  family goes to research before the verdict is recorded.
- One run, never extended or scored again. The estimate at a stop is a
  first-crossing estimate, not the effect size.

#### RESULT — appended 2026-12-13, after exposure

- **The games** (maintainer-run 2026-12-13, 6 min 51 s;
  `tools/results/c1012-sprt/`, `games.pgn` SHA-256 `2B2E3EB7…C3F8`, manifest
  `colosseum_sprt_c1012-sprt_20261213_211457.manifest.txt`): **H1 accepted**
  at game **674** (337 pairs), LLR +2.953 in [−2.944, +2.944]. First-crossing
  estimate **+207.0 ± 20.7 Elo**, +329.8 ± 26.2 nElo. W/D/L 417 / 200 / 57;
  pentanomial [2, 9, 57, 165, 104]. No engine fault and no time loss on either
  side; every game ended normally and the independent recount agrees.
  Twenty-eight games finished after the boundary are kept and not counted.
- **In the games** 1.12.0 searched 2.17M nodes a second against 1.96M,
  156,968 nodes a move against 144,368, at 72.2 and 73.8 ms a move; mean depth
  without mate scores 16.51 against 16.01.
- **The standing endgame audit** (`tools/diag/endgame_game_audit.py
  --candidate`, both Syzygy sets): `flagged: none`. Of 674 games 319 reach
  seven men; each side discarded one half point, both in KRPP-KRP. So few
  endings say little about any one family.
- **Disposition: `COMPLETE`.** H1 with no hold: the SPRT's part of 1.12.0's
  licence is met. BAS-M40's two checks remain.

#### PREDICTION CALIBRATION

- +205 Elo (band +175 to +235): held, 2 above the point.
- H1 in 280 to 440 pairs: held, 337 against the model's 340. No candidate
  fault (0.97): held.
- The gates since BAS-M28 sum to +51, and 36 of that shows here over the
  +171.3 it read, inside both intervals.
