# BAS-S75

**BAS-S75 — D.1's gate: the second clock with BAS-S74's theta against the head's clock, SPRT `[−10, 0]`, and the seeds' leg after an H0**

- Date / owner / category: registered 2026-12-18, before any game and before
  theta exists; maintainer-run, unattended, behind BAS-S74 in one queue; time
  management, Elo layer. The acceptance is
  `analysis/d1_clock_research_2026-12-14.md` §13.9's, frozen there 2026-12-15.
- **One binary, both sides:** BAS-S74's, SHA-256
  `9BBA3C8B00B4B07801DAE51BFA9E6D522662EAFAC6A4A3EE8A048719CA8551AB`, revision
  `fc81bba`, `bench 13` 3,175,461 at both forms.
- **Arm A:** `TmForm` 1, `TmFallScore` 144, `TmFallBase` 2165, and BAS-S74's
  theta, all seven. **Arm B:** the defaults, the head's clock.
- **Theta's hash is the launcher's line in the run's manifest**
  (`theta_sha256`), written before the first game. The registration cannot hold
  it, because the queue runs unattended; the arms' rule is what is frozen here.
- Research question: does the second clock, fitted, cost strength against the
  head's?
- **Why "not worse" and not `[0,3]`:** the head's clock is deleted after the fit
  whatever the gain (maintainer 2026-12-15), so a gain's proof decides nothing.
  It shows no harm of about 6 Elo or more. It does not show a gain.
- Competing explanation of a gain: one side spending more of its clock, which
  self-play rewards. The run against Stockfish 16 HCE beside an adoption reads it.

#### CONDITIONS

- SPRT `[−10, 0]` nElo, α = β = 0.05 (`tools/colosseum/sprt-notworse.toml`), cap
  6,000 pairs. By simulation on BAS-S73's pairs it adopts a true −9 in 0.5% of
  runs, −6 in 10%, −3 in 64%, 0 in 96% and +3 in 99.7%, in 0.5 to 1.3 hours.
- `3+0.03`, margin 20 ms, 1T, Hash 64, `UHO_Lichess_4852_v1.epd` in random order,
  paired, no adjudication, tablebases off, 15 concurrent games, colosseum-cli
  0.6.0. Idle host.
- **The gate:** seed `40111`, `tools/results/d1-gate`.
- **The seeds' leg,** only after the gate's H0: the same gate, once, with the
  seeds 110, 301, 1728, 1879, 223, 90 and 50 in theta's place; seed `40112`,
  `tools/results/d1-gate-seeds`.
- Launcher: `.venv/Scripts/python.exe tools/run_d1_fit.py --run queue`. Its
  verdict is one line, `tools/results/d1-fit/queue-verdict.txt`.
- Nothing changes after a game is seen.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-18, before any game

Packet §13.18 part 5.

- Given a theta: adopts (0.93), as H1 before the cap (0.90) or at the cap (0.03);
  H0 (0.07).
- The estimate at the stop +6 Elo, 80% interval [−3, +15].
- The queue ends with theta adopted and no hand (0.87), or with the seeds
  adopted after an H0 (0.03).
- Falsifier of the fit: H0 at the gate.

#### Registered rule

- **H1, or the cap without a decision:** theta is adopted.
- **H0:** theta is rejected, and the seeds' leg is played. H1 or its cap adopts
  the seeds; H0 returns the leaf to research, and the head's clock stays.
- **A crash, an illegal move or a time loss by arm A, an infrastructure fault or
  an unfinished run:** no verdict; the queue halts until it is explained. Arm
  B's time losses are the head's, and halt it only past 0.5% of the games.
- Level is an adoption. The estimate at a stop is a first-crossing estimate.
- **Owed after an adoption,** registered in its own entry before its first game:
  packet §13.9's items 2 to 4 (`--run beside`). Then the bake and the removal.

#### RESULT — append after exposure

2026-12-19, maintainer-run in the queue, 09:14 to 09:27 (752 s), idle host at the
start (1.1%), `tools/results/d1-gate`, `games.pgn` `9759C5EB…`, theta
`A4529DAF…`: no fault, no time loss, the PGN recount agrees.

- **H1 at 604 pairs, LLR +2.99: theta is adopted.** `queue-verdict.txt`: "ADOPT
  theta: the tune STOP_QUIET at 2000; the gate H1, +13.8 Elo over 1208 games".
  The seeds' leg is not owed.
- **First-crossing estimate +13.8 ± 10.7 Elo** (nElo +25.2 ± 19.6): 339 wins, 578
  draws, 291 losses, pentanomial [10, 120, 295, 170, 9]. The bracket asked
  whether the clock harms, so this is no measurement of a gain.
- **Both guards were derived again** from the durable files, with both arms'
  options, and agree.

The census, scores in internal units:

| | Second clock, theta | The head's |
|---|---:|---:|
| ms a move | 66.7 | 70.7 |
| Nodes a move | 127,873 | 137,890 |
| Base clock spent after 20 and 40 moves | 0.760; 1.210 | 0.769; 1.276 |
| Moves made under 0.5 s of clock | 25,849 (33%) | 34,635 (44%) |
| Moves that took half the clock or more | 0 | 1,750 |
| Decided at 300, not won | 16 of 365 | 26 of 324 |
| A game's first move, ms; share of the time | 239; 5.6% | 124; 2.7% |

The last three rows count all 1,240 games but for the first move's.

- **It is not a gain from spending more:** the second clock used 6% less time a
  move, as in BAS-S73.
- **What the gain, if it is one, belongs to:** the second clock with its
  converted seeds, not the tune, whose own read is +0.2 Elo.
- **The trigger for the budget's growth did not fire** (§13.18 part 3):
  `TmOptMult` moved 0.28 of a step, and 0.760 of the base is spent after twenty
  moves, over its 0.74.

#### PREDICTION CALIBRATION — preserve the original prediction above

- Adopts, as H1 before the cap (0.90): hit.
- +6 [−3, +15] at the stop: inside, high. §13.13's +7 [−2, +16]: inside, high.
- The queue ended with theta adopted and no hand (0.87): hit.
