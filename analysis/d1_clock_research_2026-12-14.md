# D.1: the clock, audited (2026-12-14)

State: RESEARCH, open. It holds the audit and the zero-game reads. The contract
for implementation is written once the maintainer has chosen the direction and
BAS-M42 is read.

Sources: `Searcher::compute_time_limit`, the fail-high stop and the soft stop
in `src/search_worker.cpp`; Stockfish at `sf_19` (`src/timeman.cpp`,
`src/search.cpp`), the pinned donor; Stockfish 16 (`sf_16`, the same files),
the opponent of BAS-M36.

## 1. The budget before the search

| Piece | `sf_19` | Basilisk | Status |
|---|---|---|---|
| Optimum and maximum, two budgets | yes | yes | present |
| Scale by control, set once a game | `0.3272 log10(timeLeft) − 0.4141` on the optimum: 0.76 at `3+0.03`, 0.95 at `10+0.1`, 1.20 at `60+0.6` | none | absent |
| Horizon below one second | `0.05 × clock` moves instead of 50 | always 50 | absent |
| Logarithm's argument | the clock | the clock plus 49 increments less the overheads | different |
| Cyclic branch | yes | the same constants | present, kept (BAS-X42) |
| Ponder | optimum +25% | none | absent |
| Reserve under the overhead | none | two overheads, 30 ms more with helpers | Basilisk's, a guard |

`sf_19` never reads the opponent's clock. PLAN's "cut when behind on the
clock" came into Stockfish after that tag (it is in `84eda064`, 2026-12-13:
the optimum times `1 + 0.9 × min(0, advantage)`, the advantage being the
clocks' difference over their sum). It is not part of the pinned donor's form.

**The donors disagree about this head's clocks.** Each formula's base optimum,
computed at the clocks the head had in the first 600 `frontier` games, over
Basilisk's:

| The head's own moves | `sf_19` | `sf_16` |
|---|---:|---:|
| 1–10 | 0.76 | 1.20 |
| 11–20 | 0.75 | 1.22 |
| 21–40 | 0.67 | 1.24 |
| 41–60 | 0.36 | 1.22 |
| 61 and later | 0.30 | 1.17 |

These are bases, not spending: each is multiplied by its engine's own factors
during the search, whose means differ, and a smaller early budget would have
left a larger clock later. They show the two pull in opposite directions at
`3+0.03`, so "Stockfish's shape" does not name one candidate.

## 2. The stop during the search

| Factor | `sf_19` | Basilisk | Status |
|---|---|---|---|
| Score | against the last move's average and the score four iterations ago, 0.576 to 1.728 | lengthens only, on a drop of over 30 from the last iteration | different: never shortens |
| Best move stable | by depths since it changed, 0.629 to 1.544 as a divisor | 6% an iteration, to 0.64 | different |
| The last move's reduction | carried into this one | none | absent |
| Best move changing | `1.077 + 2.229 × changes / threads` | `1 + 0.35 × changes`, changes capped at 2 | different, six times weaker |
| Effort on the best move | over the whole search, 0.693 to 0.838 | over the last iteration, two steps, ×0.80 and ×1.20 | different; the long step is in force on 57% of iterations |
| Next iteration not deepened past half the time | `increaseDepth` | none | absent |
| One legal move | at most 500 ms | the whole budget | absent |
| Proved mate | stops at mate in 3 | at mate in 1 | different |
| Fail high past the optimum | none | stops at twice the optimum (BAS-S55) | Basilisk's |

## 3. Manta's checklist (ADR-0065)

Distinct budgets: present. The maximum counted from `go`: present
(`go_recv_time`). Ponder time counted once: present. The optimum adjusted only
by completed iterations: present, the fail-high stop apart. An easy root spends
less: absent. A minimum completed depth: the first iteration only. Helper
contributions: D.2's.

## 4. Guard or shape

- **Guards, kept with their tests:** the reserve, the first-iteration rule, the
  proved-mate stop, the tablebase box, the `go` semantics and the cyclic
  branch. The single-move rule is a new guard; it must not fire for a one-move
  `searchmoves`.
- **Shape, replaced whole by the arm:** the budget formula outside the cyclic
  branch and every factor of §2. The fail-high stop is shape too, but it earned
  +9.3 ± 4.4 (BAS-S55), so an arm without it has to carry that loss.

## 5. What the games say

BAS-M41: the head has spent 0.71 of its base clock after twenty moves and
Stockfish 16 0.81; 27.8% of its time is past the optimum and 1.8% of its moves
reach three times it; 43% of its moves are made with under half a second left.
BAS-M42, registered and not run, asks at which clock it loses more than
Stockfish 16 does.

## 6. Proposal

Two whole-form arms against the head rather than one, because §1 shows two
different answers:

- **A, `sf_19` whole:** both tables above in the donor's form, under the guards.
- **B, the early spend:** `sf_16`'s budget with the same factors as A.

`sf_16`'s clock is not yet a donor here, so B needs the maintainer's leave.
They share every factor and differ only in the budget, so building the second
is cheap. BAS-M42's rule says which is fitted and played first. Both are
fitted before they are judged (H.6's rule), at the control they act at and
against an external engine (TT-3). The main objection is cost: two fits where
PLAN budgets one. If BAS-M42 points clearly, the other arm can be dropped.
