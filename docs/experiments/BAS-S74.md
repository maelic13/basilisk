# BAS-S74

**BAS-S74 — D.1: the clock's tune, seven coordinates of the second clock in self-play, one run under rule 7c**

- Date / owner / category: registered 2026-12-18, before any game of it or of
  its smokes; maintainer-run; time management, parameter fit. It chooses values
  and accepts nothing: BAS-S75 is its gate.
- The argument, the shape and the surface are
  `analysis/d1_clock_research_2026-12-14.md` §13.8 and §13.18; what is here is
  what is frozen.
- **Binary:** `tools/test_engines/basilisk-d1-fit-pext-tune-pgo.exe`, SHA-256
  `9BBA3C8B00B4B07801DAE51BFA9E6D522662EAFAC6A4A3EE8A048719CA8551AB`, the clean
  final-PGO PEXT Tune build of `fc81bba`, `bench 13` 3,175,461 at both forms.
- Research question: which values of the second clock's level and shape does
  Basilisk's own play prefer at `3+0.03`?
- Hypothesis: the seeds are a conversion of the donor's (BAS-S73's form) and
  lie within about a step of Basilisk's optimum.
- Interacting mechanisms: the fail-high stop, the aspiration window's
  re-searches, `searched_depth`, the reserve under `Move Overhead` (packet §7).
- Competing hypotheses: the movement is the tune's own walk; or the level moves
  because self-play rewards the side that spends more.
- **Departures,** by the maintainer on 2026-12-15: PROCESS's SPSA item 1 (the
  gain expected lies inside any gate's dead zone; the purpose is that the values
  are Basilisk's) and item 6 (no match of theta against the seeds); BAS-R02's
  retry condition; a tune against an external engine (TT-3). On 2026-12-18: the
  start is not measured in games.

#### CONDITIONS

- **Surface:** `tools/spsa_configs/d1_surface.txt`, which classes every clock
  option of the header: `TmOptMult` 110 in 50–200, `TmFallAverage` 301 in
  0–1500, `TmFallMost` 1728 in 1000–3000, `TmSettleTo` 1879 in 900–2900,
  `TmChanges` 223 in 50–500, `TmBehind` 90 in 0–100, `TmDeepen` 50 in 20–100.
  Both arms hold `TmForm` 1, `TmFallScore` 144 and `TmFallBase` 2165; the other
  ten options stay at their defaults.
- **Files,** SHA-256 of their text with LF line ends, as git holds it:

  | File | SHA-256 |
  |---|---|
  | `tools/spsa_configs/d1_surface.txt` | `5711F66E1358C831E7847EC6FCF42D92EADB9427401E8DA41166EAF1A640C472` |
  | `tools/spsa_configs/colosseum/d1.rule7c.tune.toml` | `B7886D63994109C54C06A9C4B2E1EB84B170391B21A2A023561658E17BFEE478` |
  | `tools/spsa_configs/colosseum/d1.run.toml` | `CBBC27FB0812543FC3313EF322B730C5A783F6A7BA96DE3891E0B81456A116C9` |

- **Shape,** rule 7c's: a ceiling of 6,000 iterations, 30 games an iteration on
  15 slots, `r_end` 0.00155, the perturbation twice a step where the seed has the
  room (`TmBehind` 1.67 steps), overlap the runner's automatic one, which the
  dry run resolved to 1. Read at 2,000 iterations and every 1,000 after it, over
  the last 1,000, by `tools/spsa_read.py`.
- **Estimator:** the checkpoint's rounded centres, all seven, at the stop.
- `3+0.03`, margin 20 ms, 1T, Hash 64, `UHO_Lichess_4852_v1.epd` in random order,
  paired, no adjudication, tablebases off, seed `40110`, colosseum-cli 0.6.0
  (`colosseum.pin.json`), run directory `tools/results/d1-tune`. Idle host, no
  other pinned harness, Windows Update paused for seven days.
- Launcher: `.venv/Scripts/python.exe tools/run_d1_fit.py --run queue`, which
  plays BAS-S75 behind it. It refuses the tune until its three smokes passed on
  this binary and this surface:
  - `ends`: each coordinate at each end of its range against the seeds, 30
    games each (seeds `40120` to `40133`), and two corners, 100 games each
    (`40134`, `40135`). No fault and no time loss by either side.
  - `tune-smoke`: 60 iterations (seed `40113`). No fault, no arm clamped.
  - `wire`: `TmOptMult` 50 through the gate's path (30 pairs, seed `40114`) and
    through the tune's (20 iterations, seed `40115`) must spend under 0.75 of the
    time on own moves 1 to 20.
- About 10.4 hours to the first read, 5.2 for each 1,000 iterations after it.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-18, before any game

Packet §13.18 part 5, with its exposure. §13.13's stands and is scored beside it.

- Quiet at 2,000 (0.80); stopped by 3,000 (0.93). A fault at a checkpoint (0.05).
  A rail (0.01). 2,000 iterations take 10 to 11.5 hours (0.8).
- A full step from its seed at the stop: `TmOptMult` 0.30, `TmChanges` 0.20,
  `TmDeepen` 0.20, `TmFallMost` 0.15, `TmFallAverage` 0.12, `TmSettleTo` 0.10,
  `TmBehind` 0.05. None (0.30), exactly one (0.40), two or more (0.30).
- `TmOptMult` lands at 114, 80% interval [104, 124]. No centre within a
  perturbation of a bound (0.94).
- The whole run's z passes 2.68 for some coordinate (0.30).
- Theta over the seeds +1.5 Elo, 80% interval [−1.5, +5].
- Most likely failure: no whole-run z reaches 2 (0.4), and the movement is a walk.
- Falsifiers: `TmFallAverage` back toward 511 past the line; a time loss at a
  range's end in `ends`.

#### Registered rule

- **Quiet, the ceiling, or the maintainer's `STOP` file at a checkpoint:** theta
  is that checkpoint's centres, whole, and goes to BAS-S75.
- **Live:** the next 1,000 iterations, to the ceiling.
- **A rail or a fault:** no theta. The tune stops, and the queue with it.
- Theta is never a centre between checkpoints, a choice among checkpoints, a
  subset of coordinates or a run extended after its stop.
- Nothing changes after a game is seen.

#### THE SMOKES — 2026-12-18, before the tune's first game

Maintainer-run, idle host (busy 0.8% to 6.6% at each start),
`tools/results/d1-fit/smoke-0c0b5f52`. All three pass, and each was read again
from its durable files. They are instrument reads, change nothing above and
accept nothing.

- **`ends`:** 16 matches, 620 games, no fault and no time loss by either side;
  every game ended by the rules and every recount agrees. §13.18's falsifier, a
  time loss at a range's end, did not fire.
- **`tune-smoke`:** 60 iterations, 1,800 games, no fault, no arm clamped, both
  arms on the run file's five options, overlap 1; `games.pgn` `AF756791…`.
  6,227 games an hour, which would put 60,000 games at 9.6 hours. The frozen
  prediction of 10 to 11.5 hours stands as written.
- **`wire`:** 0.696 of the time on own moves 1 to 20 through the gate's path and
  0.641 through the tune's, against the limit of 0.75. `games.pgn` `BC70EF33…`
  and `F4BD49D2…`.
- **Seen beside them, deciding nothing.** Both corners lost to the seeds: the one
  that spends most −63 ± 37 Elo at 1.41 times the time on own moves 1 to 20, the
  one that spends least −119 ± 45 at 0.44 times. Seven coordinates move at once
  there, so neither says which. The 30-game matches resolve about ±60 Elo.

#### RESULT — append after exposure

2026-12-18 to 19, maintainer-run, 23:39 to 09:14, idle host at the start (2.4%),
`tools/results/d1-tune`, `games.pgn` `B07826EB…`: 60,000 games, no fault, no arm
clamped.

- **STOP_QUIET at 2,000, the first checkpoint.** Largest |z| 1.54 against 2.68;
  Σz² − 7 of +0.8 against 7.5. No coordinate holds more than 3.0 Elo across its
  perturbation.
- **The tune's own read of its gain: +0.2 Elo** (null SD 1.1).
- **Theta** (`theta-2000.txt`, SHA-256 `A4529DAF…`), in steps from the seed:

  | Coordinate | Seed | Theta | Steps | z, last 1,000 | z, whole run |
  |---|---:|---:|---:|---:|---:|
  | `TmOptMult` | 110 | 113 | +0.28 | −1.18 | +0.46 |
  | `TmFallAverage` | 301 | 308 | +0.08 | +0.85 | +0.24 |
  | `TmFallMost` | 1728 | 1726 | −0.02 | −0.56 | −0.20 |
  | `TmSettleTo` | 1879 | 1884 | +0.04 | −0.29 | +0.04 |
  | `TmChanges` | 223 | 204 | −0.68 | −1.54 | −1.92 |
  | `TmBehind` | 90 | 91 | +0.21 | +1.45 | +0.78 |
  | `TmDeepen` | 50 | 49 | −0.19 | −0.87 | −0.59 |

- **The fitted-constant analysis** (packet §13.8): no coordinate moved a full
  step and none ended within a perturbation of a bound. `TmFallAverage` moved
  0.08 of a step toward the donor's 511, which is no signal. No whole-run z
  reaches 2, so by §13.18 part 3 every movement here is called a walk.
- **What it says:** near the seeds the surface is flat, to about 3 Elo a
  coordinate. The tune confirms the seeds. It did not improve them measurably.

#### PREDICTION CALIBRATION — preserve the original prediction above

- Quiet at 2,000 (0.80): hit. No fault, no rail: hit.
- 10 to 11.5 hours (0.8): **missed,** 9.6 hours. The runner kept 6,258 games an
  hour against the 5,767 the estimate took from a 60-iteration tune.
- No coordinate moved a full step (0.30): it happened; one was the likelier.
- `TmOptMult` at 114 [104, 124]: hit, 113. No centre near a bound: hit.
- Some whole-run z past 2.68 (0.30): no; `TmChanges` is the largest at 1.92.
- The most likely failure, a walk with no whole-run z at 2 (0.4): **it is what
  happened.** Theta over the seeds reads +0.2, inside [−1.5, +5].
- No falsifier fired.
