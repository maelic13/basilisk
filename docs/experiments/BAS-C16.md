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
- Disposition: RETURNED TO RESEARCH. No engine code is written; the tool and
  its tests stay.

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
