# BAS-C16

**BAS-C16 — C.10.1: the printed score's scale and the win rates, fitted on the frozen head's games; zero games**

- Date / owner / category: registered 2026-12-13, before the fit; agent-run,
  agent-read; output only, no playing change.
- Why: the maintainer asked for it on 2026-11-21 (PLAN C.10.1), which
  supersedes BAS-C14's NO_CHANGE of 2026-10-08. That entry's reason, the tools
  that read the printed score as internal units, is answered below.
- Form: Stockfish's whole (`sf_19`, `src/uci.cpp`): the material count, its
  clamp to [17, 78], the anchor 58, the cubics, `round(100 v / a)` and the
  logistic rates. Only the constants are Basilisk's own.
- Data: BAS-M36's games, `tools/results/c9-frontier/games.pgn` (SHA-256
  `af1831d1…`), 3,000 games at `3+0.03` against Stockfish 16 HCE, and the
  head's own moves only. The other reads of C.9 are left out: their opponents
  are weaker, and the form assumes an even match (PLAN C.10.1).
- Instrument: `tools/wdl_fit.py`, `--min-positions 1000 --bootstrap 200`.
  Left out: mates, scores of `KNOWN_WIN` (10,000) or more, material outside
  [17, 78]. `a` and `b` by maximum likelihood for each material count, then a
  cubic through each weighted by the positions. Intervals resample opening
  pairs.
- What is already known of these games: C.9 read an even chance at about 123
  internal units at material 55 to 61 and 303 at 17 and below, by another
  tool. The prediction rests on it, so its first two lines are weak tests.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-13

- `a` at material 58: 123, 80% band 116 to 130. At 17: 290, 80% band 250 to
  330.
- All 62 material counts hold 1,000 positions: 0.6.
- The band +75 to +125 of the printed score wins within 0.03 of the predicted
  share: 0.8.
- Draws next to zero run above the prediction by 0.02 or more: 0.8 (the model
  has no term for a proven draw; Rarog read 0.045).

#### Registered rule

- The constants ship as fitted, with no constant moved by hand.
- The leaf returns to research if the tool refuses the fit, or if a band
  between −200 and +200 holding 2,000 positions misses its observed win or
  loss share by more than 0.05.
- No games: the change cannot alter a move. It is accepted by `bench 13`
  unchanged at 3,450,032 and by the tests PLAN names.

#### RESULT — append after exposure

Run 2026-12-13 at `4004bab` (`tools/results/c101/fit.json`), 24 seconds:
149,405 of the head's 207,316 moves fitted; left out 13,282 mates, 5,556
known wins and 39,073 positions outside the material range.

- **The registered rule fired: no constant ships.** The observed loss share
  misses the prediction by more than 0.05 in four bands.

  | Printed score | Positions | Losses observed | Predicted | Wins observed | Predicted |
  |---|---:|---:|---:|---:|---:|
  | −125 to −100 | 7,951 | 0.605 | 0.553 | 0.043 | 0.042 |
  | −100 to −75 | 8,839 | 0.516 | 0.444 | 0.060 | 0.056 |
  | −75 to −50 | 7,464 | 0.414 | 0.337 | 0.063 | 0.069 |
  | −50 to −25 | 6,298 | 0.299 | 0.234 | 0.062 | 0.082 |
  | +75 to +100 | 9,101 | 0.060 | 0.059 | 0.428 | 0.448 |
  | +100 to +125 | 8,449 | 0.051 | 0.047 | 0.519 | 0.549 |

- `a` at material 17, 58 and 78: 223.5 [204.3, 250.8], 123.8 [117.4, 130.2]
  and 122.3 [110.2, 136.1]. `b` at 58: 78.6 [73.0, 83.0].

#### DIAGNOSIS — zero games, exploratory, 2026-12-13

`tools/results/c101/offset.py`, `options.py`, `shifted.py`.

- **The false premise is the even match.** The model is symmetric: it has no
  term for one side being stronger. Each pairing was refitted with a shift `c`
  between the two thresholds (a win needs `a + c`, a loss `a − c`), and the
  shift follows the opponent's strength, through zero:

  | Opponent | The head's Elo | `c`, internal units | `a`, against the fit above |
  |---|---:|---:|---:|
  | Stockfish 16 HCE, BAS-M36 | −15.6 | +12.9 ± 3.4 | × 1.00 |
  | Stockfish 16 HCE, BAS-M37 | −4.1 | −1.0 ± 5.8 | × 1.00 |
  | Stockfish 11, BAS-M37 | +69.8 | −35.8 ± 6.2 | × 0.96 |
  | Rarog 2.8.0, BAS-M39 | +86.0 | −47.9 ± 7.5 | × 1.10 |
  | Ethereal 14.40 HCE, BAS-M37 | +141.7 | −75.4 ± 6.4 | × 0.87 |
  | rofChade 2.3, BAS-M37 | +279.6 | −138.4 ± 8.6 | × 0.94 |

  (± one standard error, 40 draws of opening pairs.) About half a unit an Elo:
  a 16 Elo deficit is enough to fail the rule.
- C.9 read the field's lower even chance as a different scale. It is this
  shift, not a scale: freed of it, `a` keeps within about 18% of the frontier
  fit in the eleven field pairings that fitted.
- With the shift taken out, the frontier fit's worst miss in a band is 0.042.
- **Two repairs**, both inside Stockfish's form in the engine:
  - **A. The same games, less the shift.** The fit subtracts `c` and the
    engine ships `a` and `b`. `a` at 58: 122.8; `b`: 77.8. 61 of 62 counts.
  - **B. BAS-S70's games, both arms** (`tools/results/c86-sprt/games.pgn`,
    `97f76b55…`, 5,544 games begun; the candidate is the frozen head, the base the
    same evaluation with other search constants). Both sides are read, so the
    two shifts (+7.9 and −2.8) all but cancel. 528,565 positions, all 62 counts,
    worst miss 0.036. `a` at 58: 138.1; `b`: 61.7.
  - On the 600 field games against Stockfish 16 HCE, which neither used, the
    two are level: mean log loss 0.5470 (A) and 0.5489 (B).
- **What separates them is the opponent they describe.** B's is the engine
  itself, which shares its errors, so `b` is a fifth smaller and more scores
  near zero are draws; at printed −100 to −75 it lost 0.507 of those field
  games against 0.433 predicted. A's is another engine.

#### PREDICTION CALIBRATION

- `a` at 58: 123.8 against 123 (band 116 to 130), held. At 17: 223.5 against
  290 (250 to 330), **missed**: C.9's 303 pooled every lighter position into
  that count, and the registration did not see that it was no reading of 17.
- All 62 counts at 1,000 positions (0.6): no, 61.
- The band +75 to +125 within 0.03 (0.8): held at its edge, 0.020 and 0.030.
- Draws next to zero above the prediction by 0.02 or more (0.8): held, 0.888
  against 0.824.
- Conditional lesson: "even" is a premise with a number. The registration
  used a match the head lost by 15.6 Elo as an even one without asking how
  much of that the symmetric form can carry.
- Disposition of this fit: returned to research. No constant of it ships.

#### RESEARCH AMENDMENT 1 — 2026-12-13, before its fit is run by the tool

The maintainer chose repair B the same day.

- **Data:** BAS-S70's games, `tools/results/c86-sprt/games.pgn` (SHA-256
  `97f76b55…`), both players read: `basilisk-c86-cand-pext-pgo`, the frozen
  head's search and evaluation (`bench 13` 3,450,032), and
  `basilisk-c86-base-pext-pgo`, the same evaluation with the search constants
  before C.8.6's bake. `3+0.03`, 1T, Hash 64, no adjudication.
- **Instrument:** `tools/wdl_fit.py --engine` with both names; everything else
  as registered above.
- **Rule:** unchanged. Every band between −200 and +200 with 2,000 positions
  stays within 0.05 of its observed win and loss share, or the leaf returns
  again. The diagnosis has already seen this fit (worst miss 0.036), so the
  rule guards the tool's own run; it is no new evidence for B.
- **Known limit, accepted with B:** the rates describe a game against an equal
  that shares the head's errors. Against other engines losses run higher at
  the same score.

#### RESULT OF AMENDMENT 1 — 2026-12-13

Run at `b3bd98a` (`tools/results/c101/fit-b.json`): 5,544 games, 714,497 moves
of the two players, 528,565 positions fitted; left out 45,697 mates, 20,821
known wins and 119,414 positions outside the material range. All 62 material
counts are filled, the thinnest with 3,126.

- `a`: −344.69988689, 977.21149533, −913.33160462, 418.89711849; `b`:
  −23.55823663, 125.29100992, −133.34028715, 93.31633172, highest power first.

  | Material | 17 | 30 | 45 | 58 | 70 | 78 |
  |---|---:|---:|---:|---:|---:|---:|
  | `a`, the units +1.00 stands for | 226.5 | 160.2 | 137.5 | 138.1 | 134.0 | 119.6 |
  | 95% interval | 213.1–239.4 | 155.3–166.2 | 133.5–142.0 | 134.5–142.6 | 129.9–138.7 | 112.4–126.6 |
  | `b` | 64.4 | 54.6 | 54.3 | 61.7 | 73.5 | 83.3 |

- **The rule passes.** The worst miss in a band is 0.037, the loss share from
  −100 to −75 (0.467 observed, 0.430 predicted). The band +100 to +125 wins
  0.569 against 0.567.

  | Printed score | Positions | Observed W / D / L | Predicted W / D / L |
  |---|---:|---|---|
  | −100 to −75 | 35,948 | 0.024 / 0.509 / 0.467 | 0.023 / 0.547 / 0.430 |
  | −5 to +5 | 44,642 | 0.027 / 0.941 / 0.032 | 0.060 / 0.880 / 0.060 |
  | +75 to +100 | 36,093 | 0.444 / 0.530 / 0.026 | 0.430 / 0.547 / 0.023 |
  | +100 to +125 | 32,195 | 0.569 / 0.412 / 0.019 | 0.567 / 0.418 / 0.015 |
  | +150 to +200 | 26,405 | 0.837 / 0.158 / 0.005 | 0.850 / 0.147 / 0.003 |

- **Known limits, recorded and not repaired.** Next to zero 0.941 are drawn
  against 0.880 predicted: the model has no term for a proven draw. At equal
  size a minus score loses a little more often than a plus score wins.
- **Output only:** `bench 13` 3,450,032, and `tests/test_win_rate.cpp` finds
  nodes, score, move and every other field of every line equal with the rates
  shown or not.
- Disposition: ACCEPTED. The constants ship in `src/win_rate.cpp`;
  `tools/wdl_fit.py --check` finds them equal to the fit.

#### CHECKED ON 1.13.0'S CLOCK — 2026-12-22, for the release: kept, with a known drift

`tools/wdl_fit.py --check` on 3,240 self-play games at `3+0.03` with D.1's clock on one side
(BAS-S73's and BAS-S75's, 307,342 positions; `tools/results/e-wdl/`). Zero new games.

- **The shipped constants miss the rule's 0.05 in two bands,** on the losing side: from −100
  to −75, 0.492 observed against 0.432 predicted, and from −125 to −100, 0.624 against
  0.569. Every other band holds; the winning side's worst miss is 0.036.
- **What moved.** The score that wins half the games fell from 138 to 132 [127, 137] units
  in the middlegame, and from 227 to 197 [183, 209] with 17 points of material left. So a
  printed +1.00 now wins about 53% of such games in the middlegame and 64% late on. A
  score is turned into a win more often than it was. The likely causes came after the
  first fit: the faster board, and a clock that keeps more time for the end. They were not
  separated.
- **Kept.** It changes what is printed and no move, the drift is small, and F.6 fits the
  constants again for the first network. README says "about".

#### AMENDMENT 2 — 2026-12-22, before its fit: the constants fitted again for 1.13.0

The maintainer chose the refit over keeping the drift the check above found.

- **Data:** BAS-S74's tune, `tools/results/d1-tune/games.pgn` (SHA-256 `b07826eb…`), both
  sides on D.1's clock and the released search and evaluation, 60,000 games at `3+0.03`,
  one thread, Hash 64, no adjudication. The sides differ only by the tune's small
  steps, so the match is even. **Fitted on games 54,001 to 60,000,** the last ones, whose
  settings are nearest the adopted. **Held out: games 48,001 to 54,000.**
- **Instrument:** `tools/wdl_fit.py`, both names, `--printed-with` 1.12.0's source,
  `--min-positions 1000 --bootstrap 200`: the registered settings.
- **Rule:** the constants ship as fitted, none moved by hand, if every band between −200
  and +200 with 2,000 positions stays within 0.05 of its observed win and loss share, on the
  fitted games **and on the held-out ones.** Otherwise 1.12.0's constants stay. No games:
  output only, accepted by `bench 13` unchanged at 3,175,461 and by the tests.
- **Exposure:** the check above, on 3,240 other games. No game of the tune was read for this.
- **Prediction:** `a` at material 58: 131, 80% band 127 to 135; at 17: 196, band 184 to
  208. The rule passes: 0.9. 1.12.0's constants miss it on the held-out games: 0.8.

#### RESULT OF AMENDMENT 2 — 2026-12-22: the rule passes, 1.13.0 ships new constants

`tools/results/e-wdl/` (`fit-113.json`): 6,000 games, 564,066 positions fitted; left out
49,246 mates, 23,188 known wins and 136,473 positions outside the material range. All 62
material counts are filled, the thinnest with 3,394.

- `a`: −202.16901416, 600.00020543, −600.21695619, 333.95331420; `b`: 1.69818078,
  60.20256309, −78.31405839, 75.56071356, highest power first.

  | Material | 17 | 30 | 45 | 58 | 70 | 78 |
  |---|---:|---:|---:|---:|---:|---:|
  | `a`, the units +1.00 stands for | 204.5 | 156.0 | 135.0 | 131.6 | 128.1 | 120.2 |
  | 95% interval | 193.7–213.8 | 151.4–160.5 | 131.6–138.7 | 126.6–135.2 | 123.2–131.8 | 114.0–125.6 |
  | 1.12.0's `a` | 226.5 | 160.2 | 137.5 | 138.1 | 134.0 | 119.6 |
  | Games 1.12.0's +1.00 wins, by this fit | 59% | 52% | 51% | 53% | 52% | 50% |

- **On the fitted games** the worst miss is 0.046, the loss share from −75 to −50. **On the
  6,000 held-out games** it is 0.035 (the win share next to zero), and 0.027 on the losing
  side.
- **1.12.0's constants pass the rule on the held-out games too,** worst 0.045. So the check
  above overstated the drift: its games had the old clock on one side. What is left is
  small and one-sided, a few percent in most positions and more in late endings. The new
  constants fit better there (mean log loss 0.52253 against 0.52286).
- **Output only:** `bench 13` 3,175,461, the same nodes at every position, and the suite
  passes with the expected lines worked out by hand.
- **For the readers:** a game played before this release prints 1.12.0's scale. Its scores
  are turned back with `v1.12.0`'s `src/win_rate.cpp` (`tools/diag/score_unit.py`).
- Prediction: `a` at 58 131 (band 127 to 135), hit; at 17 196 (184 to 208), hit; the rule
  passes (0.9), hit; 1.12.0's constants miss it on the held-out games (0.8), **missed**.
- Disposition: ACCEPTED. The constants ship in 1.13.0; F.6 fits them for each network.
