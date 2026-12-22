# BAS-M45

**BAS-M45 — D.2: Basilisk's four threads in its own doublings of time, against
Stockfish 18's and Reckless's, and the new clock's time losses at four threads**

- Date / owner / category: registered 2026-12-21, before any game;
  maintainer-run; measurement, Elo and safety layers.
- **Binary:** `basilisk-d2-head-pext-pgo.exe`, Release PEXT final-PGO, Clang
  23.1.7, revision `273acbb`, `bench 13` 3,175,461, SHA-256
  `52584708A0EF6273326ED290C92D7CED302B18D283240445D513861E3F26D8E8`, on both arms
  of every Basilisk run. **Control:** BAS-X41's Stockfish 18 bmi2,
  `BF2D8BF60AC6F3BA58DF08B1B0C5F4DEC759B994D8F4532B07FE62986DC03288`, on both arms.
- Research question: are four threads worth fewer of Basilisk's own doublings of
  time than of the references' theirs? D.2 designs nothing unless they are.
- Hypothesis: they are not. The pool is the plain shared-table form with the first
  window widened by thread, close to the references' own; Rarog's read 1.36 and
  was not deficient.
- Competing: helpers that repeat the main thread's work, a shared table that loses
  their results, or time lost to shared cache lines. BAS-R15 tells them apart.

#### CONDITIONS

| Run | Arm A | Arm B | Games | Control | Hash | Seed | About |
|---|---|---|---:|---|---:|---:|---:|
| `control` | Stockfish 18, 1T | Stockfish 18, 4T | 200 | `10+0.1` | 256 | 40151 | 40 min |
| `threads` | Basilisk, 1T | Basilisk, 4T | 1,000 | `10+0.1` | 256 | 40152 | 2 h 50 min |
| `odds` | Basilisk, 1T | the same at `20+0.2` | 1,000 | `10+0.1` | 256 | 40153 | 1 h |
| `safety` | Basilisk, 4T | the same | 400 | `3+0.03` | 64 | 40154 | 20 min |
| `threads8` (held) | Basilisk, 1T | Basilisk, 8T | 300 | `10+0.1` | 256 | 40155 | 2 h 30 min |

- `UHO_Lichess_4852_v1.epd` in random order, paired, margin 20 ms, no adjudication,
  tablebases off, colosseum-cli 0.6.0, automatic placement, idle host. Every run
  with more than one thread is sibling-free, three games at a time (one at eight
  threads), with `tools/host_sampler.ps1` beside it.
- Launcher: `.venv/Scripts/python.exe tools/run_d2_reads.py --run games` plays the
  first four in this order and prints each reader; about five hours. A fault or a
  time loss stops it. A stopped match resumes by the same command.
- The conditions are the references' (BAS-X41) but for the runner, which was 0.5.0
  and 0.4.0. The control covers that.

**The control is not the leaf's.** The leaf asked 200 games to land inside the
imported ±8.7. An unchanged host fails that 42% of the time. The control now passes
when both hold:

- the two Elo estimates differ by no more than the 95% interval of their
  difference, about ±21;
- R, the in-game thread speedup, is within 5% of the imported 4.43. A slot packed on
  siblings read 3.47.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-21, before any game

Exposure: BAS-X41's legs; one four-thread search (BAS-R15). Basilisk has played no
thread-odds game.

- NOT DEFICIENT 0.75; DEFICIENT 0.20; a leg void 0.05.
- G4 +132 (+112 to +152), G2 +93 (+80 to +106), D 1.42 (1.20 to 1.64). R 4.1 (3.8
  to 4.4). Non-mate depth +0.9 plies at four threads (+0.3 to +1.6), below Stockfish
  18's +2.5.
- The control passes (0.93).
- No time loss by either arm in any Basilisk run (0.95).
- Most likely failure: a gap of 0.1 to 0.2 doublings that the rule cannot see.

#### Registered rule

- **Validity, read first.** `threads` is void when a slot has its threads on four
  distinct cores in under 90% of its four-thread seconds. R under 3.5, in the run or
  in any fifth, voids it too. R from 3.5 to 4.0 is a finding on speed, not a void.
- **A failed control** voids no game of Basilisk's. The references are played again
  before D is compared.
- **DEFICIENT** when D less the mean of the references' D has its 95% upper bound
  below 0 (`smp_read.py scaling`; the half-width is about ±0.24). Anything else is
  **NOT DEFICIENT**, which does not exclude a gap of 0.2.
- **NOT DEFICIENT:** helper diversity, shared histories and soft-stop voting close
  `NO_CHANGE`. **DEFICIENT:** BAS-R15's rule names the cause.
- **Safety:** one time loss or fault by Basilisk at four threads is a defect in
  itself and is explained before anything else. `safety`'s score is not read.
- `threads8` is played only after DEFICIENT, or on the maintainer's word. It decides
  nothing.
- No run here shows a gain, and none is an acceptance.

#### AMENDMENT 1 — 2026-12-22, before any game (the maintainer's decision)

The harness moved to colosseum-cli 0.7.0 and the tools shared with Rarog (PLAN D.5)
before a game was played, so the runs use it. Engines, controls, seeds, games, Hash,
book, margin, order and every prediction stand as they were.

- **The runner:** colosseum-cli 0.7.0 (`cab6d1045ca0`), through `tools/colosseum.py`. It
  plays, scores and places games as 0.6.0 did (its own project's statement). The control
  covers the step to it as it covered the one from 0.5.0. The launcher and its commands
  keep their names.
- **Substantive, the placement half of the validity rule.** The host sampler is gone,
  and with it "four distinct cores in 90% of the four-thread seconds". The plan now
  gives each of a game's four threads one logical CPU of a core of its own, which
  `colosseum.py` checks before play, so threads cannot be packed on siblings. The other
  half stands and decides: `threads` is void when R is under 3.5 in the run or in any
  fifth. The launcher stops the queue on it, for `control` and `threads8` as well.
- **R and the Elo of a leg are the runner's figures** (`colosseum-cli stats`), for these
  runs and for the references. On the six imported legs it gives BAS-X41's Elo, intervals
  and D to the last digit printed, and R 4.418 where our own reader gave 4.430 for
  Stockfish 18's threads. The control compares two figures of the one reader.
- **Faults:** each run is played with `--max-time-loss-percent 0`, so one time loss by
  Basilisk voids it, as registered. For the control, the launcher refuses any fault of
  either arm.
- **Exposure by the wiring checks,** after the predictions were frozen and with none of
  them moved: Basilisk against itself at `1+0.01`, Hash 64, four threads against one,
  twelve games, R 4.41 (fifths 4.08 to 4.62), and a six-game null pair at four threads. No
  time loss in either. Neither run's score was looked at.
- **Reviewed the same day, before any game,** by the session that registered the entry.
  The amendment stands: its figures for the imported legs were reproduced. One fault was
  corrected in the launcher, which called a leg void whenever its speeds could not be
  read; it now says void only for R under 3.5. At eight threads that bound is weak, since
  threads packed on siblings would still read about 5; `threads8` decides nothing.

#### AMENDMENT 2 — 2026-12-22, before any game (the maintainer's decision): two hours

Five hours kept the maintainer from their PC for runs that could not change the decision.
No game had been played. `--run games` now plays two runs, about 2 h 10 min:

| Run | Was | Now |
|---|---:|---:|
| `threads` | 1,000 games | **400** |
| `odds` | 1,000 games | 1,000 |
| `control` | 200 games, first | only after DEFICIENT |
| `safety` | 400 games | not played here |

- **`threads` is cut, and not `odds`,** because the time-odds leg carries most of D's
  error. The half-width of the verdict goes from ±0.23 to about ±0.26. A true gap of 0.3
  is found with probability 0.62 (it was 0.72), one of 0.4 with 0.86 (0.93), one of
  0.2 with 0.33 (0.40). These use the predicted G4 and G2.
- **`control` waits.** `threads`'s own R shows the placement and the speed on this host.
  What it cannot show is a change in the references' own score, which matters only to a
  verdict that would start work. After DEFICIENT it is played, and must pass, before
  the verdict is acted on. Under NOT DEFICIENT it is not played, and the record says so.
- **`safety` moves to the release** (PLAN E.3), whose four-thread run plays `3+0.03`.
  Until then the clock's check at four threads is `threads`: any time loss in its 400
  games is still a defect. BAS-R14's slowest trial cost 1.76 ms of a 50 ms reserve.
- A run may be stopped and resumed by the same command as often as wanted. The PC is
  not otherwise used while it plays.
- The verdict's rule, the void rule, controls, seeds and predictions stand.

#### RESULT — append after exposure

2026-12-22, 13:58 to 16:07, maintainer-run, `threads` stopped once at 134 games and resumed.
Both runs are whole: 400 and 1,000 games, no fault, no time loss (`games.jsonl`: `d2-threads`
`061948E6…`, `d2-odds` `4CF5F2DA…`). The pentanomials and Elo were counted again from the games.

| | G4, four threads | G2, twice the time | D |
|---|---:|---:|---:|
| **Basilisk** | **+141.0 ± 17.8** | **+111.0 ± 10.8** | **1.27 [1.07, 1.47]** |
| Stockfish 18 (BAS-X41) | +134.1 ± 8.7 | +86.9 ± 9.9 | 1.54 [1.34, 1.75] |
| Reckless (BAS-X41) | +128.6 ± 8.9 | +86.2 ± 9.8 | 1.49 [1.29, 1.69] |

- **Valid:** R 4.13, by fifths 4.11 to 4.18. The two sides of `odds` ran at the same speed
  (0.997).
- **DEFICIENT, by the registered rule and at its edge.** D less the references' mean is
  −0.2473 ± 0.2470: the upper bound is −0.0003. Half a point more for the four threads
  in one pair puts it at +0.01. The verdict stands as registered, and carries no more weight than z = −1.96 does.
- **No games are added to firm it up.** The rule fixed the number of games, and playing on
  after a look at the edge would make a different rule.
- **What the gap is made of.** Basilisk's four threads win no less Elo than the references'.
  Its D is low because it gains more from *time*: +111 against +87. The defect, if real,
  is Elo that a second doubling would bring and four threads do not.
- **No registered cause fits.** *Speed* needs R under 4.0. BAS-R15 had already excluded
  *repeated work* and *results that do not help*. No helper design follows from this read.
- **Depth, not registered as a decision.** Without mate scores, four threads add 3.1 plies
  and twice the time 3.3. For Stockfish 18 it is 2.4 and 3.2, for Reckless 1.6 and 2.5. So
  Basilisk's threads buy the most depth of the three and the least of what a doubling is
  worth. The references' threads buy something besides depth, as BAS-R15 (a) also showed.
- **Not seen by the rule.** In the imported `odds` legs the side with twice the time also
  ran faster, by 8.1% (Stockfish 18) and 4.9% (Reckless); Basilisk's did not. That raises the
  references' G2 and lowers their D, so it does not explain the gap.
- **Load from outside the run** passed 5% of a slot in some part of 94 and 516 games. Split
  on that, the pairs give G4 137 and 148, G2 121 and 107, each inside the other's error.
- **`safety`'s part played here:** four threads lost no game on time in 400.
- **Next, as registered:** `control` is due and must pass before the verdict is acted on. It
  tests the references on this host and cannot make the margin wider. If it passes, D.2
  takes a research amendment that names a cause first. If it fails, the references' legs
  are played again before D is compared.
- **Closed the same day without the control** (maintainer). It had to pass before the
  verdict was acted on, and nothing will be: PLAN D.2 closes without a change and H.7
  reads D again on the network head. So the verdict stands unconfirmed on this host.
  Rarog's rebuilt threads read 1.40 [1.26, 1.55] with a hand-crafted evaluation (its
  RAR-M97, read at `fb617de`): Basilisk less Rarog is −0.13 ± 0.25.
- Disposition: COMPLETE, DEFICIENT at the edge, not acted on.

#### PREDICTION CALIBRATION — preserve the original prediction above

- NOT DEFICIENT (0.75): missed, by the smallest margin the rule can show.
- G4, +112 to +152: hit. G2, +80 to +106: missed, +111. D, 1.20 to 1.64: hit, low in it.
  R, 3.8 to 4.4: hit.
- Depth at four threads, +0.3 to +1.6 plies and below Stockfish 18's: missed twice, +3.1
  against +2.4.
- No time loss (0.95): hit. The control: not played.
- **What was wrong:** the depth prior was Rarog's again (+0.5 plies), as in BAS-R15. And G2
  was taken near the references', without a reason to expect Basilisk to gain no more from
  time than they do.
