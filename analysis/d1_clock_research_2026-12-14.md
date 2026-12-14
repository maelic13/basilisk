# D.1: the clock, audited and specified (2026-12-14)

State: LOCAL_QUALIFIED; the first games are registered (BAS-S73). §1 to §5 are
the audit and the zero-game reads, §6 the direction, §7 to §11 the contract as
it was handed over, and §12 the implementation record with amendment 1, which
changes the fail-high stop.

Sources: `Searcher::compute_time_limit`, the fail-high stop and the soft stop
in `src/search_worker.cpp`; Stockfish's master at `84eda064` (2026-12-13;
`src/timeman.cpp`, `src/search.cpp`), the donor of the clock since 2026-12-14
(maintainer; pinned in the search programme packet); `sf_19`, the donor of the
rest of the search. "The donor" below is `84eda064`.

**`sf_19` against the donor.** Every formula and constant of `sf_19`'s clock is
unchanged. At one thread, one line and a sudden-death clock the donor differs
in one thing, the cut when behind on the clock (§1). Its other changes act
under MultiPV and `nodestime` only. Stockfish's copy here is a shallow clone,
so the commit that brought the cut is not known, only that it came after
`sf_19`.

## 1. The budget before the search

| Piece | Donor | Basilisk | Status |
|---|---|---|---|
| Optimum and maximum, two budgets | yes | yes | present |
| Scale by control, set once a game | `0.3272 log10(timeLeft) − 0.4141` on the optimum: 0.76 at `3+0.03`, 0.95 at `10+0.1`, 1.20 at `60+0.6` | none | absent |
| Horizon below one second | `0.05 × clock` moves instead of 50 | always 50 | absent |
| Logarithm's argument | the clock | the clock plus 49 increments less the overheads | different |
| Cut when behind on the clock | optimum × `1 + 0.9 × min(0, (own − other) / (1 + own + other))`: 0.90 at 0.8 of the opponent's clock, 0.70 at half | none | absent |
| Cyclic branch | yes | the same constants | present, kept (BAS-X42) |
| Ponder | optimum +25% | none | absent |
| Reserve under the overhead | none | two overheads, 30 ms more with helpers | Basilisk's, a guard |

The base optimum at the clocks the head had in the first 600 `frontier` games,
over Basilisk's, without the cut: 0.76 for the head's own moves 1–10, 0.75 for
11–20, 0.67 for 21–40, 0.36 for 41–60 and 0.30 later. These are bases, not
spending: each engine multiplies them by its own factors during the search, and
a smaller early budget would have left a larger clock later.

**Where a long game settles.** The clock at which a move costs its increment,
at ply 160 and level clocks:

| Control | Time spent over optimum | Head | Donor |
|---|---:|---:|---:|
| `3+0.03` | 1.00 | 155 ms | 480 ms |
| `3+0.03` | 1.11, the head's mean | 140 ms | 440 ms |
| `10+0.1` | 1.00 | 516 ms | 545 ms |

The head's 155 ms is the drift A-45 describes. The donor's horizon holds three
times that at `3+0.03` and changes nothing at `10+0.1`.

## 2. The stop during the search

| Factor | Donor | Basilisk | Status |
|---|---|---|---|
| Score | against the last move's average and the score four iterations ago, 0.576 to 1.728 | lengthens only, on a drop of over 30 from the last iteration | different: never shortens |
| Best move stable | by depths since it changed, 0.629 to 1.544 as a divisor | 6% an iteration, to 0.64 | different |
| The last move's reduction | carried into this one | none | absent |
| Best move changing | `1.077 + 2.229 × changes / threads`, a change being a later root move that raised alpha in any search | `1 + 0.35 × changes`, a change being another best move than the last iteration's, capped at 2 | different in slope and in unit |
| Effort on the best move | over the whole search, 0.693 to 0.838 | over the last iteration, two steps, ×0.80 and ×1.20 | different; the long step is in force on 57% of iterations |
| Next iteration not deepened past half the time | `increaseDepth` | none | absent |
| One legal move | at most 500 ms | the whole budget | absent |
| Proved mate | stops at a mate in 3 plies or mated in 2 | at mate in 1 | different |
| Fail high past the optimum | no stop; each re-search is one ply shallower | stops at twice the optimum (BAS-S55), re-searches at full depth | different |

**A calm root is played fast.** With a level score and a settled best move the
donor's factors multiply to 0.37 to 0.44 of an optimum that is already 0.76 of
Basilisk's early. The donor spends its time on roots that are not calm, and how
often Basilisk's are calm by this measure is not known. §9's replay reads it.

## 3. Manta's checklist (ADR-0065)

Distinct budgets: present. The maximum counted from `go`: present
(`go_recv_time`). Ponder time counted once: present. The optimum adjusted only
by completed iterations: present, the fail-high stop apart. An easy root spends
less: absent. A minimum completed depth: the first iteration only. Helper
contributions: D.2's.

## 4. Guard or shape

- **Guards, kept with their tests under both forms:** the reserve, the
  first-iteration rule, the mate-in-1 stop, the tablebase box, the `go`
  semantics, the cyclic branch's budget, and the fail-high stop.
- **Shape, replaced whole:** the budget formula outside the cyclic branch and
  every other factor of §2.

The fail-high stop was listed as shape on the first draft. It is kept because
it and the full-depth re-search are one pair, as the donor's shallower
re-search and missing stop are. Dropping the stop alone leaves the long
re-searches of BAS-S55 with nothing to end them. The donor's pair has two
readings against it here: BAS-D17 (WAC 137 to 119) and BAS-S53 (−10.9 ± 9.4).
BAS-S53's recorded retry needs the clock half, `increaseDepth`, which this form
brings, so the donor's pair is §10's second read and not part of the first.

## 5. What the games say

BAS-M41: the head has spent 0.71 of its base clock after twenty moves and
Stockfish 16 0.81; 27.8% of its time is past the optimum and 1.8% of its moves
reach three times it; 43% of its moves are made with under half a second left.

## 6. Direction (maintainer, 2026-12-14)

- One candidate: the donor's clock whole, from `84eda064`, under §4's guards.
- Stockfish 16's budget is not a source.
- BAS-M42, the loss read by clock, is withdrawn unrun. It existed to order two
  candidates, and there is one.

## 7. The four questions

1. **Mechanism.** Time goes to the roots where more search can change the move:
   a falling score, a best move that keeps changing, effort spread over several
   moves. A calm root is cut short, a long game keeps a reserve, and a side
   behind on the clock plays faster. The measured defects: 43% of moves are
   made under 0.5 s of clock, and the long effort step is near a constant.
2. **Interactions.** The root record's average and effort (`RootMove`,
   `src/search_root.h`; `root_record_searched`, `src/search_kernel_core.cpp`),
   read and not changed; the aspiration window (`B5AspBase`, `B5AspGrowth`),
   which sets how often a root search repeats and so the count of changes; the
   fail-high stop; `root_search`'s `searched_depth`, which `increaseDepth`
   uses; the table's generation, unaffected; ponderhit (`check_stop`); the
   tablebase root, whose printed score is not the score the factors read.
3. **Invariants.** §8's last list.
4. **Falsifier.** §10's paired run and gate.

## 8. Semantics

One switch, `TmForm`: 0 the head's clock, 1 the donor's. It is registered
beside the `Tm*` lines and defaults to 0. Everything below is at 1. Times are
in milliseconds, scores raw internal units from the root mover's side.

**Memory between moves,** held by the main searcher, reset by
`Searcher::clear()` (`ucinewgame`, `Clear Hash`): `control_scale` unset,
`last_average` and `last_score` unset, `last_reduction` 0.85. The two scores
are the answer's: the first line's average and score as its last completed
iteration left them. Every search writes them; only a clock search reads them.

**Budget,** sudden death (`movestogo` 0):
- `horizon` = 50, or `int(0.05 × own)` when the own clock is under 1,000.
- `left` = max(1, own + inc × (horizon − 1) − overhead × (2 + horizon)).
- `control_scale`, when unset: 0.3272 × log10(left) − 0.4141.
- `lg` = log10(max(1, own) / 1000).
- optimum scale = min(0.012112 + (ply + 3.22713)^0.46866 ×
  min(0.0029869 + 0.00033554 × lg, 0.004905), 0.19404 × own / left)
  × `control_scale`.
- maximum scale = min(6.873, max(3.3744 + 3.0608 × lg, 3.1441) + ply / 12.352).
- The cut: optimum scale × (1 + `TmBehind`/100 × min(0, (own − other) /
  (1 + own + other))). An opponent's clock that `go` did not name reads 0 and
  cuts nothing.
- optimum = max(1, scale × left); maximum = max(optimum, min(0.8097 × own −
  overhead, maximum scale × optimum)); then optimum × 1.25 when the `Ponder`
  option is on; then `TmOptMult`, `TmMaxMult` and the reserve, as today.

**Budget, cyclic:** the branch as it stands, without the cut. The donor applies
the cut there too, except at `movestogo` 1; BAS-X42 keeps the branch until its
own trigger fires. The factors below do apply.

**After each completed iteration** on the main thread, with a clock and not
pondering, `s` the first line's score and `d` the iteration:
- *falling* = clamp((11.48 + `TmFallAverage`/100 × (`last_average` − s) +
  `TmFallScore`/100 × (four_back − s)) / 100, 0.576, 1.728). `four_back` is
  the score four iterations earlier in this search, or `last_score` before
  there is one. With `last_average` unset the factor is 1.728.
- *reduction*: `r` = clamp(0.639 + 1.073 × ((d − last_change) − 4.96) / 13.83,
  0.629, 1.544), `last_change` being the iteration at which the first move last
  changed; the factor is (1.468 + `last_reduction`) / (2.284 × r). The search's
  last `r` becomes `last_reduction`.
- *instability*: `changes` is halved, then gains the number of root moves after
  the first that raised alpha in any search of line 1 this iteration; the
  factor is 1.077 + `TmChanges`/100 × changes. Main thread only, not divided:
  the sum over threads is D.2's.
- *effort*: e = the first move's `RootMove::effort` over the thread's nodes
  when line 1 finished; the factor is clamp(0.969 − 0.255 × (e − 0.758) /
  0.2871, 0.693, 0.838).
- `total` = optimum × the four factors; at most 500 when the position has
  exactly one legal move. A one-move `searchmoves` is not that.
- Stop when elapsed ≥ min(total, maximum), at a score of at least
  `MATE_SCORE − 3`, or at exactly `−MATE_SCORE + 2`.
- Otherwise the next iteration deepens if elapsed ≤ `TmDeepen`/100 × total.

**Not deepening.** `held` starts at 0 and gains 1 at the start of an iteration
that does not deepen. Every window of the iteration passes
`max(1, d − 3 × (held + 1) / 4)`, in integers, as `searched_depth`. The
iteration keeps its number `d` for the window rule, `last_change` and the
printed depth.

**Pondering.** The factors are kept through a ponder search and the iterations
deepen. At ponderhit the budget is computed as today, and the search stops if
elapsed ≥ optimum × the last completed iteration's factors.

**What must stay true:**
- `bench 13` is 3,175,461 at `TmForm` 0 and at 1: without a clock nothing above
  runs, and `held` stays 0.
- The maximum counts from `go` receipt and nothing extends it.
- At `TmForm` 0 every budget and every stop is the head's.
- A `movetime`, `nodes`, `depth`, `mate` or `infinite` search is the same under
  both forms.

## 9. Parameters, instruments and cheap checks

| Parameter | Seed | Range | Source |
|---|---:|---|---|
| `TmOptMult`, `TmMaxMult` | 100 | 50–200 | present |
| `TmFallAverage` | 511 | 100–1500 | donor's 2.30 over 0.45 |
| `TmFallScore` | 244 | 50–800 | donor's 1.10 over 0.45 |
| `TmChanges` | 223 | 50–500 | donor |
| `TmBehind` | 90 | 0–150 | donor |
| `TmDeepen` | 50 | 20–100 | donor |

The other constants above are literals. They are named in one place, with
their donor, so a later tune can open them.

**The score scale.** PLAN rule 2 converts through B.0's ratio, 0.282. That was
read on an evaluation Phase C has since rebuilt. The two engines' printed
scales now share one definition, 100 for an even chance to win, so the ratio of
their models is a current one: 0.45 at material 58, 0.42 to 0.66 over its
range. The seeds use 0.45, and B.0's seeds, 816 and 390, lie inside the ranges.

**Instrument.** With `TM_Debug` on, one line an iteration: depth, elapsed,
each factor, `total`, `held`. `clock_census.py` learns the form-1 budget, and
its `check` must agree on every clock of its grid, with unequal clocks, clocks
under one second and a second search of one game added.

**Tests,** each with a negative check: every budget line against hand-computed
values; the scale set once and reset by `ucinewgame`; the cut absent when
ahead, level, cyclic or without the opponent's clock; one legal move against a
one-move `searchmoves`; each factor as a pure function at its clamps; the
ponder stop; both forms' `bench 13`.

**The replay,** before any game: 400 positions of BAS-M36's games at their own
clocks, drawn over the bands of BAS-M41, both forms, on an idle host. Each is
reached by first searching the head's previous move of that game at its own
clock, so the memory between moves is filled; only the second search counts. It
reports time spent over the head's optimum, by band, and the share of calm
roots. It sets the level for §10: L is the `TmOptMult` at which form 1 spends
the head's time over the head's own moves 1–20, rounded to 5.

**Also owed:** `wallclock.py` on this head (about seven minutes, idle host),
which sizes the overhead the reserve must cover.

## 10. The games

Registered with the binaries' hashes before the first game. All at `3+0.03`,
1T, Hash 64, paired UHO, no adjudication, unless said.

1. **Unfitted, against the head:** form 1 at `TmOptMult` 100 and at L, 2,000
   games each; one run if L is within 10 of 100. The better one goes on. If
   both read −10 or less with their intervals below 0, the form returns to
   research.
2. **The donor's fail-high pair,** on the one kept: no stop and a ply less for
   each fail high, against §4's pair, 2,000 games. It replaces ours only with
   its interval above 0.
3. **The fit,** once 1 clears: the seven parameters of §9.
4. **The gate:** SPRT `[0,3]` nElo against the head. Its cap is proposed with
   the fit's result. H1 flips the default and removes form 0.
5. **Beside the gate,** direction and safety: 400 games at `10+0.1`; 400 at
   `3+0.03` 4T and 400 at `40/10` 1T with no time loss allowed; and a
   `frontier` run against Stockfish 16 HCE, since a clock can win in self-play
   by spending more.

**Open before step 3: the fit's opponent.** PLAN asks for a tune against an
external engine (TT-3). Colosseum 0.5.0's `spsa` has no opponent option: its
two arms are the same engine. The choices are an opponent option in
colosseum-cli, or a self-play tune of the shape with `TmOptMult` held, whose
level is then set by matches against Stockfish 16. The first is recommended.
Nothing before step 3 depends on it.

## 11. Prediction, frozen 2026-12-14

Exposure: BAS-M41, §1's table, Rarog's RAR-R34 (+30.0 ± 8.8 for another donor's
whole clock over a hybrid). No form-1 search has run.

- The replay: at `TmOptMult` 100 form 1 spends less than the head over the
  head's own moves 1–20 (0.75), so L is above 110 (0.65).
- Step 1's better run reads above 0 (0.65); +8, 80% interval [−10, +24].
- The fail-high pair does not replace ours (0.8).
- The gate reads H1 (0.6); +12, 80% interval [−2, +26]. Less than Rarog's,
  because Basilisk's budget already has this shape.
- Most likely failure: the factors were fitted to a steadier evaluation, and
  Basilisk's noisier score keeps *falling* off its floor, so the time goes to
  noise.

## 12. Implementation record (2026-12-14)

**What exists.** `src/root_clock.h` holds the formulas; the budget, the factors
and the stop are in `src/search_worker.cpp`, the count of root changes in
`root_record_searched`. `TmForm` and the five new parameters are in their own
table, `BASILISK_CLOCK_PARAMS`, which no existing tuning surface reads. The
default is the head's clock. Commits `bd96b1c`, `c47bcbe`, `16bcef3`.

**Checks.**
- `bench 13` is 3,175,461 on the release build and on the Tune build at both
  forms.
- `clock_census.py check`: 540 of 540 budgets of form 1 agree (two moves of one
  game at each point, level and unequal clocks, down to 5 ms), and 144 of 144
  of form 0.
- CTest passes on release (62) and Tune (65). `test_root_clock`, `test_search`,
  `test_engine_ponder` and `test_engine_threading` pass under the address and
  undefined-behaviour sanitizers.
- **Negative checks:** 19 one-line faults in a copy, each caught by
  `test_root_clock`. One survived first, a score judged against the last
  iteration instead of the fourth before it; the test that now catches it
  proves that its position can tell the two apart.

**The replay, done another way.** §9 asked for 400 pairs of positions. The
existing `replay_games.py` replays whole games at their own clocks, so the
memory between moves and the table fill as in play, and it was used instead: 60
games of BAS-M36, 4,090 searches a run, read by `clock_replay.py`. The runs
shared the host with each other and, at the one look taken, a Windows task on
one core. No other job slowed them: every run of form 0
searched at the same speed, in blocks of ten games within 3.3% of the first.

Time spent over the head's, on the same moves at the same clocks:

| Own moves | Form 0 again | Form 1 before the amendment | Form 1 | Form 1, `TmOptMult` 120 |
|---|---:|---:|---:|---:|
| 1–20 | 1.005 | 0.864 | **1.021** [0.972, 1.070] | 1.120 [1.069, 1.171] |
| 21–40 | 0.992 | 0.801 | 0.910 | 1.036 |
| 41–60 | 1.009 | 0.446 | 0.487 | 0.548 |
| 61 and later | 0.986 | 0.368 | 0.359 | 0.419 |
| all | 1.000 | 0.736 | 0.846 | 0.944 |

The intervals are 95%, resampled by game. After the amendment the score factor
ends at its floor on 71% of searches and at its ceiling on 18%. The ceiling is
common where the head is losing (51% of those searches, before the amendment)
and present where the score is even (12%).

### Amendment 1: the fail-high stop and the time granted

- **The premise that failed.** §4 kept the fail-high stop as a guard, at twice
  the optimum, as if it were the same rule under both forms. The head rarely
  grants a move more than twice its optimum. Form 1 does on 25% of the head's
  moves 1–20, and there the stop fell inside the time just granted: it fired on
  25.2% of those searches against the head's 5.3%, and in 82% of them before
  that time was used.
- **The rule now.** Under form 1 the stop waits for the later of twice the
  optimum and the time the last completed iteration granted
  (`root_clock::fail_high_limit`). Form 0 is unchanged. It fires on 8.8% of the
  same searches.
- **Why not the donor's none.** §4's reason stands: the re-search here is at
  full depth, and the donor's pair is §10's second read.
- Decided on the replay alone, before any game.

### What the replay decides

- **L is 100.** The amended form spends the head's time over moves 1–20 as it
  stands, so §10's step 1 is one run, at `TmOptMult` 100.
- **§11's first prediction misses** for the form that plays: 1.021, not below
  the head, and L is not above 110. It held before the amendment (0.864, L near
  120). The other predictions stand as frozen, with this replay now seen.
- The large cut after move 40 is the donor's reserve (§1). The replay holds the
  head's low clocks, so it overstates the cut: in its own games form 1 would
  arrive there with more time.
