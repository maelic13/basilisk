# BAS-M43

**BAS-M43 — D.1: the reads beside the adopted clock: Stockfish 16 HCE against each arm, `10+0.1`, and the two safety runs**

- Date / owner / category: registered 2026-12-19, before any game, after
  BAS-S75 adopted theta; maintainer-run; time management, Elo and safety
  layers. The rules are `analysis/d1_clock_research_2026-12-14.md` §13.9's items
  2 to 5, frozen there 2026-12-15.
- **Binary:** BAS-S75's, SHA-256
  `9BBA3C8B00B4B07801DAE51BFA9E6D522662EAFAC6A4A3EE8A048719CA8551AB`, revision
  `fc81bba`, `bench 13` 3,175,461.
- **Arm A,** the second clock with BAS-S74's theta: `TmForm` 1, `TmFallScore`
  144, `TmFallBase` 2165, `TmOptMult` 113, `TmFallAverage` 308, `TmFallMost` 1726,
  `TmSettleTo` 1884, `TmChanges` 204, `TmBehind` 91, `TmDeepen` 49. **Arm B,** the
  defaults, the head's clock.
- **Stockfish 16 HCE:** `stockfish-16-x64-bmi2-classical-pgo.exe`, SHA-256
  `041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442`,
  `Use NNUE` false, `Move Overhead` 10, as in BAS-M18's field.
- Research question: does the self-play verdict hold against another engine and
  at a longer clock, and is the clock safe at four threads and under
  `movestogo`?

#### CONDITIONS

| Run | Games | Control | Threads | Seed | Directory |
|---|---:|---|---:|---:|---|
| Arm A against Stockfish 16 | 3,000 | `3+0.03` | 1 | `40140` | `tools/results/d1-sf16-second` |
| Arm B against Stockfish 16 | 3,000 | `3+0.03` | 1 | `40140` | `tools/results/d1-sf16-head` |
| A against B | 2,000 | `10+0.1` | 1 | `40141` | `tools/results/d1-ltc` |
| A against B | 400 | `3+0.03` | 4 | `40142` | `tools/results/d1-4t` |
| A against B | 400 | 40 moves in 10 s | 1 | `40143` | `tools/results/d1-40x10` |

- Both runs against Stockfish play the same openings. Margin 20 ms, Hash 64,
  `UHO_Lichess_4852_v1.epd` in random order, paired, no adjudication, tablebases
  off, colosseum-cli 0.6.0, idle host. The 4T run is sibling-free.
- About three hours in all. Launcher:
  `.venv/Scripts/python.exe tools/run_d1_fit.py --run beside`. It plays them in
  this order, skips a finished one and stops at a fault by arm A. The dry run
  resolved every arm to its options.
- Beside the first two, deciding nothing: `clock_census.py` on both, for the time
  a move and the base spent after 20 and 40 moves.

#### AMENDMENT 1 — 2026-12-19, maintainer: cut to the one run that can change the decision

The table above is cut to its third row: **A against B, 2,000 games at
`10+0.1`, seed `40141`, `tools/results/d1-ltc`,** about 65 minutes. Its
conditions and its rule are unchanged. The launcher's `--run beside` plays it
alone.

- **The occasion:** the maintainer judged five runs too many. Rarog's fit of the
  same clock (read live at `8a246f9`) was baked after its gate at `3+0.03` and one
  run at `10+0.1` that could only veto it (RAR-R53), and its last gate was cut to
  the reads that decide something (RAR-S151 and RAR-M99, amendments 1).
- **Dropped, each for what it could still decide:**
  - *Both runs against Stockfish 16.* They guard against a self-play gain that
    is one side spending more. Arm A spent 6% less a move in BAS-S73 and in
    BAS-S75.
  - *Four threads.* D.2 is next and plays this clock at 4T. The reserve that
    keeps a move inside the clock is the same code under both forms.
  - *40 moves in 10 s.* The same reserve caps every move there. This is the
    weakest of the three drops: the second clock has not played `movestogo` in
    games, and no later step is scheduled to.
- **Exposure.** The first run against Stockfish had started. It was stopped at
  693 games with no fault, and its score was seen in passing at about 110 games,
  level. It is void and is not read. No game at `10+0.1` had been played.
- The predictions and rules for the dropped runs are void and never scored.

#### AMENDMENT 2 — 2026-12-19, maintainer: 40 moves in one second, for time losses

Made while the run at `10+0.1` was playing, at about 500 of its 2,000 games, with
its score unseen. Nothing about that run changes.

- **Added:** A against B, **1,000 games at 40 moves in 1 s** with no increment,
  1T, Hash 64, margin 20 ms, seed `40143`, `tools/results/d1-40x1`, after the run at
  `10+0.1`. A few minutes. It replaces the dropped run at 40 moves in 10 s, whose
  question it asks under more pressure and in less time.
- **Why:** the second clock had played no `movestogo` game, and nothing later was
  scheduled to. The head's clock lost none of 400 games at this control
  (BAS-R11).
- **Rule:** no time loss by arm A. One stops the bake until it is explained. The
  score decides nothing.
- **Prediction:** no time loss by arm A (0.95).
- **A pause.** The maintainer stopped the run at `10+0.1` at 578 games, with no
  fault, so that one command plays both. It resumes from its own directory, at
  its seed and configuration, by the runner's own resume. The launcher took the
  stopped run's result file for a finished one; that was corrected first.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-19, before any game

Exposure: BAS-S74, BAS-S75 and their census.

- Against Stockfish 16 the arms' difference is inside ±10 Elo (0.85). Frozen in
  §13.13 on 2026-12-15 and unchanged.
- The implementer's, made today: that difference is above 0 (0.7); at `10+0.1` A
  is above 0 (0.65) and not held (0.97); no time loss by arm A in any run (0.95).
- Most likely failure: part of BAS-S75's gain is the two clocks' own interplay
  in self-play, and the difference against Stockfish reads near 0.

#### Registered rule

- **Against Stockfish 16:** adoption is held, for research, only if A's Elo less
  B's has its 95% interval wholly below 0.
- **At `10+0.1`:** held only if the interval lies wholly below 0.
- **Safety:** no time loss by arm A in either run.
- A crash, an illegal move or a time loss by arm A stops the rest until it is
  explained.
- None of these shows a gain, and none re-opens BAS-S75.

#### RESULT — append after exposure

2026-12-19, maintainer-run, the binary and arms above. Every check was derived
again from the durable files: both runs complete, both arms' options as
registered, the PGN recounts agree, every game ended by the rules. No fault and
no time loss by either arm in 3,000 games.

| | `10+0.1` | `40/1` |
|---|---:|---:|
| Games; directory | 2,000; `d1-ltc` | 1,000; `d1-40x1` |
| `games.pgn` | `6BCBED06…` | `4A4D4CBB…` |
| A's wins, draws, losses | 515, 1,040, 445 | 318, 396, 286 |
| Pentanomial | [8, 197, 525, 257, 13] | [19, 111, 206, 147, 17] |
| Elo | +12.2 ± 7.9 | +11.1 ± 13.6 |
| nElo | +23.6 ± 15.2 | +17.6 ± 21.5 |

- **At `10+0.1` nothing holds the adoption:** the interval is not below 0. It
  lies wholly above it, [+4.3, +20.0], at a length fixed beforehand, so it carries
  no first-crossing bias. By its rule this run still shows no gain: it could
  only veto.
- **At `40/1` the clock is safe:** no time loss. The least clock left after a move
  was 23 ms for A and 22 ms for B, before the margin of 20.
- The `10+0.1` run resumed once, from 578 games, in its own directory (`run.log`,
  event `resumed`).

The census of the `10+0.1` games:

| | Second clock, theta | The head's |
|---|---:|---:|
| ms a move | 230.5 | 233.0 |
| Base clock spent after 20 and 40 moves | 0.820; 1.299 | 0.780; 1.301 |
| Moves at three times the optimum | 7.39% | 1.06% |
| Moves made under 0.5 s of clock | 26,100 (20%) | 18,225 (14%) |
| Moves that took half the clock or more | 5,940 (4.4%) | 1,744 (1.3%) |
| Least clock left after a move, ms | 135 | 136 |

- **The score is not bought with time:** A used 1% less a move.
- **Two of §13.9 item 6's reasons do not carry to this control.** At `3+0.03` the
  second clock never took half its clock and was under 0.5 s less often than the
  head's. Here both are the other way round. It is the
  form's own: its scale grows with the control (0.76 to 0.95) and lifts the
  maximum with the optimum, and Rarog's port of the same clock does the same
  (none at `3+0.03`, 4.8% at `10+0.1`; packet §13.20). Those
  reasons were for adopting a level clock. This one scored above the head's, and
  its least clock is the same, so they are corrected and nothing is held.

- *Corrected 2026-12-19, the day it was written:* the share of moves at three
  times the optimum was first given as 6.22%. The census had been read without
  `--second-form`, so A's moves were set against the head's budget. The other
  rows need no budget and stand.

#### PREDICTION CALIBRATION — preserve the original prediction above

- At `10+0.1`, A above 0 (0.65): hit. Not held (0.97): hit.
- No time loss by arm A (0.95, and 0.95 in amendment 2): hit, over the two runs
  played.
- The predictions against Stockfish 16 are void (amendment 1), and so is the
  failure named as most likely, which only those runs could show.
