# BAS-R13

**BAS-R13 — C.10.7: the even share's gate, SPRT `[0,3]` at `40/3`**

- **Registration.** 2026-12-02, C.10.7, before any game. The maintainer's
  run. It runs only after BAS-R12, and only when none of BAS-R12's
  falsifiers fired.
- **Question.** Does the even share under `movestogo` play stronger than
  the budget it replaces, at a cyclic control? Nothing else changes:
  sudden death and increments are bit-identical
  (`tests/test_time_budget.cpp`) and `bench 13` is 3,525,148 in both arms.
- **Arms.** Clean final-PGO PEXT release builds by `build_test.ps1`, one
  compiler:
  - A, `EvenShare`: `tools/test_engines/basilisk-c107-fix-pext-pgo.exe`,
    BAS-R12's build, SHA-256
    041FB0359227ACE7D79B0BD5D03D205F35A0893EE0024F5E031D80CB7B0962B9.
  - B, `Pass`: `tools/test_engines/basilisk-c44-pass-pext-pgo.exe`, SHA-256
    40E1E6F6C46768232466E7BED067F51EBDEB3AC35339D4056727E25290F4249C,
    BAS-P68's arm A and BAS-R11's build.
- **Conditions.** `tools/sprt.ps1`, the fastchess path, since Colosseum
  CLI has no moves-per-period control (agents/measurement.md, the
  backup path): `-TC 40/3`, `-Elo0 0 -Elo1 3` (nElo), α = β = 0.05,
  1 thread, Hash 64, `timemargin` 20 ms, paired reversed UHO openings
  (`UHO_Lichess_4852_v1.epd`) in random order, no adjudication, seed
  107001, affinity at one game a physical core, cap `-MaxPairs 12000`.
  A one-pair smoke on 2026-12-02 (seed 107999, outside the gate's games)
  played both games, no time loss, and stopped at the cap.
- **Why this control.** Rarog's joint test reads `3+0.03` against a
  cyclic control of like length. At `40/3` a game of 60 moves a side
  gives each about 4.5 seconds, against about 4.8 at `3+0.03`. At `40/3`
  the planning clock keeps back 0.14 of a period, so the old share still
  drains, by about 1.2 times the even share; at `40/1` it did not.
- **Why this bracket and cap.** A strength claim, the default bracket. The
  drift model (BAS-P68's) expects about 5,200 pairs at the predicted
  +8 Elo (+13 nElo at BAS-S65's 1.675 nElo an Elo) and 11,400 at +4; the
  cap of 12,000 pairs holds a gain down to about +4 Elo. At about 80 games
  a minute: 2.2 hours expected, 5 hours at the cap.
- **Prediction (80%, frozen).** +8 Elo, band 0 to +16; H1 before the cap,
  P = 0.65. Basis: in BAS-R11's games the last eight moves of each period
  had a third to a fifth of their even share and the first thirty about
  1.4 times it; evening it costs the early moves about a fifth of their
  time and gives the late ones two to five times theirs, worth about
  +0.08 of a doubling at 129 Elo a doubling (BAS-M31). Self-play
  conversion is not discounted. P is held under 0.7 by Rarog's two
  repairs of its cyclic budget that bought nothing (D.1), though neither
  was this change.
- **Verdict rule (frozen).**
  - H1: the even share is kept, C.10.7 closes, and the build goes to
    Rarog's joint test beside C.10.6's.
  - H0, or the cap without a decision: the even share is not kept on
    master. The build is still entered beside C.10.6's, as the maintainer
    set on 2026-12-02, and the pair's reading goes to D.1.
  - Any time loss on the idle host stops the gate and is a finding.
  - The estimate at the stop is a first-crossing estimate, not the effect
    size.

#### RESULT — appended 2026-12-02

- Run by the maintainer on 2026-12-02 from 10:58 UTC,
  `tools/results/sprt_EvenShare_vs_Pass_20261202_115850.*`, 1 h 05 min.
- **H0 accepted at 2,882 pairs (5,764 games), LLR −2.96: −10.1 ± 4.7 Elo
  (−19.2 ± 9.0 nElo)**, the even share against the pass. W/D/L
  1471/2655/1638, pentanomial [50, 690, 1557, 547, 38]. No time loss,
  crash or fault line in the log.
- At 2,676 games it read −12.1 ± 6.8: the estimate held its sign from
  early on, and the stop is a first-crossing estimate.
- Reading: the old share, which spends about 1.4 times the even share
  early in each period and leaves the last moves a third to a half of
  theirs, is worth about 10 Elo at `40/3` over spending evenly. The
  moves it pays for are the period's early ones, in the first period the
  opening and middle game, where BAS-M34 has the pass two plies behind
  Stockfish already; the late moves it starves matter less. A period
  ending on the reserve lost no game here or in BAS-R11.

#### PREDICTION CALIBRATION

- +8 Elo, band 0 to +16, P(H1) 0.65: missed, 18 Elo below the point and
  10 below the band, of the wrong sign.
- The basis was wrong: it priced the late moves' lost time at the even
  share's worth and treated every move of a period as worth the same.
  Rarog's two flat repairs and its cap on long thinks (D.1) pointed the
  same way and held P under 0.7, not low enough.
- Conditional lesson: a move's time is not worth the same across a
  period; before moving time between moves, price where in the game the
  moves fall (BAS-M34's census by phase), not only whether the clock is
  spent evenly.
- Verdict, by the frozen rule: the even share is not kept on master.
- Disposition: COMPLETE, H0.
