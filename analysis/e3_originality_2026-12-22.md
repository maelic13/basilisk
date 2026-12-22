# E.3 — originality scan and disclosure for 1.13.0 (2026-12-22)

B.11.3's scan (`analysis/b113_originality_2026-11-18.md`) repeated on the 1.13.0
candidate, as C.10.12 repeated it on 1.12.0 (`analysis/c1012_originality_2026-12-13.md`).
**Verdict: the same in kind as 1.12.0.** What is new is the clock. README needed one
correction.

## 1. Method

- `tools/diag/originality_scan.py`, unchanged, on `src/` exported by `git archive`: the
  candidate `42dbb32` (90 files, 133,011 tokens, `bench 13` 3,175,461) and `v1.12.0`.
- Donors: `sf_19` (`edb0d9db`), as before, and `84eda064`, Stockfish's master of
  2026-12-13, which D.1's clock follows. Classical Stockfish and `feb944e2` are not
  scanned again: the evaluation and the move generator are 1.12.0's.

| Candidate, against | Non-trivial numeric runs | Scaled tables | Raw token runs (≥ 20) | Normalised token runs (≥ 40) |
|---|---:|---:|---:|---:|
| 1.13.0, `sf_19` | 130 | 5 | 15 | 35 |
| 1.12.0, `sf_19` | 125 | 5 | 15 | 35 |
| 1.13.0, `84eda064` | 110 | 5 | 14 | 33 |
| 1.12.0, `84eda064` | 106 | 5 | 14 | 33 |

## 2. What is new since 1.12.0

- **The clock** (`src/root_clock.h`). It is Stockfish's time manager at `84eda064`,
  written as Basilisk's own pure functions. The budget's thirteen constants stand in one
  run (`src/root_clock.h:52`, `src/timeman.cpp:126`) and are Stockfish's, unchanged. So
  are the shapes of the four factors. Ten constants were converted or tuned on Basilisk's
  own games, nine clock options and the optimum's multiplier (BAS-S74, BAS-S75), and some
  of them stay near Stockfish's.
- **The rest is noise:** the other new numeric runs are zeros and small integers beside
  network code, and the one new token run is a list of includes. No run of code matches
  Stockfish's time manager.
- **The tablebase repair** (`src/syzygy.cpp`, `dtz_counts_to_mate`) states a rule of the
  tables that Stockfish and Rarog state too, in its own words.
- **After the scan** only the win-rate model's eight constants changed (BAS-C16), fitted on
  Basilisk's own games.
- **Licences:** `LICENSE` and `external/` are unchanged since 1.12.0. This is not legal
  advice.

## 3. What changed in README

The acknowledgements said that the time management follows Stockfish 19. It follows the
development version of December 2026.

## 4. Donor list for a registration

1.12.0's (`analysis/c1012_originality_2026-12-13.md` §5), with the time manager taken from
Stockfish's master at `84eda064` instead of `sf_19`.

Repeat the scan at F.9.
