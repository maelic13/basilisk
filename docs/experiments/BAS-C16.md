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
