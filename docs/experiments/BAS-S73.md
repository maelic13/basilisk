# BAS-S73

**BAS-S73 — D.1: the second clock, unfitted, against the head's clock, 2,000 games**

- Date / owner / category: registered 2026-12-14, before any game;
  maintainer-run; a cluster screen (PLAN rule 8), Elo layer. It clears the form
  for its fit or returns it to research, and accepts nothing.
- **One binary, both sides:** revision `16bcef3`, `bench 13` 3,175,461 at both
  forms, `tools/test_engines/basilisk-d1-clock-pext-tune-pgo.exe`, SHA-256
  `017D811C15A1569D806330D895E1B293DC03902D2392A5C73FCB7AB4716485E6`, a clean
  final-PGO Tune build, Clang 23.1.7.
- **Arm A** `TmForm=1`: Stockfish's clock at `84eda064` under Basilisk's guards,
  at its seeds (`analysis/d1_clock_research_2026-12-14.md` §8 and amendment 1).
  **Arm B**: the defaults, the head's clock.
- Research question: does the donor's clock, unfitted, hold its own against the
  fitted one here?
- Competing explanations of a gain: one side spending more of its clock, which
  self-play rewards. The census reads both sides' time, and D.1's gate has an
  external run beside it.
- Interactions: the fail-high stop, the aspiration window, `searched_depth`
  (packet §7).

#### CONDITIONS

- Fixed match, 2,000 games (1,000 paired openings), `3+0.03`, margin 20 ms, 1T,
  Hash 64, `UHO_Lichess_4852_v1.epd`, no adjudication, tablebases off, seed
  `40101`, 15 concurrent games (the wrapper's placement), run directory `tools/results/d1-form`. Idle
  host. `TmOptMult` is 100: the replay put the level there (packet §12), so the
  contract's second run at another level is not owed.
- About 25 minutes. The interval will be about ±10 Elo.
- Launcher: `python tools/run_d1_form.py`.
- A four-game smoke at seed 999 (`tools/results/d1-form-smoke`) ended without a
  fault. It is no part of the run, and it corrected the concurrency and the
  arms' names here.
- Nothing changes after a game is seen.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-14, before any game

Exposure: packet §11's, and since then the replay of 60 games under both forms.

- Above 0 (0.65); **+8 Elo**, 80% interval [−10, +24]. Frozen in the packet
  before the code and unchanged by the replay.
- Arm A has more clock left than arm B at its 40th move, on the mean (0.85).
- No time loss and no fault by either arm (0.95).
- Most likely failure: the score factor leaves its floor on Basilisk's noise,
  and the time goes there.

#### Registered rule

- −10 or less with the interval below 0: the form returns to research.
- Otherwise it goes on to the fail-high pair and the fit (packet §10).
- A crash, an illegal move, or a time loss by arm A on an idle host: no read
  until it is explained.
- Beside it, deciding nothing: `clock_census.py read` with
  `--second-form "(A)"` and `pgn_time_census.py`, both with the printed scores
  turned back by `--win-rate`. The PGN names the arms by the binary and
  `(A)` or `(B)`.

#### RESULT — append after exposure
