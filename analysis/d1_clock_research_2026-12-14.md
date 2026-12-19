# D.1: the clock, audited and specified (2026-12-14)

State: CLOSED 2026-12-19: the tune stopped quiet (BAS-S74) and the gate
adopted its theta (BAS-S75); the reads beside it hold nothing (BAS-M43). The clock is the default and the head's is removed
(§13.20); §9's wall-clock read passes (BAS-R14). Step 1 of the fit is settled by amendment 3
(§13.16), after its first read stopped by its own check (§13.15); §13.4 is built;
the unfitted form is cleared (BAS-S73). §1 to §5 are the audit and the
zero-game reads, §6 the direction, §7 to §11 the contract as it was handed
over, §12 the implementation record with amendment 1, which changes the
fail-high stop, and §13 amendment 2, how the constants are fitted and
accepted, with amendment 3 to its step 1 in §13.16.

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

## 13. Amendment 2: how the clock's constants become Basilisk's (2026-12-15)

Research, zero games. It replaces §10's steps 2 to 5 and §9's parameter table.
§8's semantics stand except where §13.4 opens a literal. Rarog was read live at
`ea65970`, at the maintainer's request (RAR-R15, RAR-R35 and RAR-R34's index
line only).

**In one paragraph.** What is fitted is the second clock (`TmForm` 1). Two of
its factors are first re-seeded from recordings of the donor and of Basilisk,
each playing itself, so that each factor sits where it sits for the donor.
Then one tune in self-play at `3+0.03` over ten constants, the overall level
among them. The fitted clock is accepted when it is not worse than the head's
clock, and the head's clock, with `TmForm`, is then deleted.

### 13.1 Decisions (maintainer, 2026-12-15)

1. **The plan above is approved.** A fit is owed: the values that ship are to
   be Basilisk's (2026-11-25), so PROCESS's SPSA item 1, which cancels a tune
   whose plausible gain lies inside its gate's dead zone, is overridden for
   this tune. Its purpose is ownership and the level; it is judged by harm,
   not by gain, and PROCESS item 6's match of theta against the seeds is not
   played (§13.8).
2. **BAS-R02's retry condition is overridden.** It read nine constants of the
   head's clock "in that root model" and waits for the confidence inputs after
   NNUE. The second clock is another root model with other constants, and the
   head's clock is not fitted again.
3. **The tune is in self-play,** not against an external engine as PLAN D.1 and
   TT-3 ask. Colosseum's `spsa` plays an engine against itself; against an
   external engine each arm's score is a separate match, so the same precision
   takes at least four times the games, more where self-play magnifies the
   difference. Stockfish 16 HCE checks the result afterwards (§13.9).
4. **The gate asks "not worse":** SPRT `[−10, 0]` nElo, cap 6,000 pairs
   (§13.9). The head's clock is deleted after the fit whatever the size of the
   gain, so `[0,3]` would decide nothing that is acted on.
5. **The donor's fail-high pair is not built here.** It goes to H.3 with its
   retry trigger (§13.10). Basilisk's stop and full-depth re-search stay.
6. **Constants held off the surface stay the donor's for now** (§13.5), named
   and disclosed, to be dealt with later or kept as Stockfish's inspiration.
7. **The tune waits for the next colosseum-cli,** whose `spsa` mode is to be
   faster. Everything in §13.4 to §13.7 is prepared before it. The tune's
   shape, its tune file and every launcher are §13.11's, written after the
   new runner is adopted, so nothing is prepared for the old one.

### 13.2 What the stored data shows

Exploratory: no prediction was frozen before these reads. Scripts and outputs
are in the ignored `tools/results/d1-fit/` (`factors.py` 06329c68…,
`factors.txt` 8f0757a8…, `pgn_drops.py` 9e50c8b1…, `drops_d1form.txt`
d9b17bae…, `drops_frontier.txt` 1d364d6e…, `gates.py` 8d27e3c5…, `gates.txt`
d768658f…), run with `.venv/Scripts/python.exe` from the repository root.

**Which factor acts.** The last iteration of each of the 4,090 searches of
`tools/results/d1-replay/amended-100.jsonl` (6f354a53…). The share is a
factor's covariance with the logarithm of the product, over that product's
variance.

| Factor | Share | Mean | p10 | Median | p90 | At a limit |
|---|---:|---:|---:|---:|---:|---|
| falling | 30.2% | 0.826 | 0.576 | 0.576 | 1.728 | floor 71.4%, ceiling 17.6%, between 11.0% |
| reduction | 30.1% | 1.171 | 0.774 | 0.984 | 1.847 | both ends reached (0.595, 2.097) |
| instability | 38.1% | 1.496 | 1.077 | 1.077 | 2.519 | at its base 51.5%; largest 13.5 |
| effort | 1.7% | 0.820 | 0.770 | 0.838 | 0.838 | at 0.838 63.5%; never under 0.754 |

- The product: mean 1.365, median 0.725, p10 0.400, p90 2.872.
- Completed depth, mate scores apart: median 15, p10 12, p90 24.
- **Where the time goes.** The 22.4% of searches with instability above 1.5
  take 47.6% of the time. The 17.6% at falling's ceiling take 27.2%. Falling
  is independent of the other three (correlations 0.04 to 0.05); reduction and
  instability move together (0.59).
- **Effort's lower limit cannot be reached.** The factor meets 0.693 at a share
  of 1.069 of the nodes. It moves between 0.754 and 0.838, on 36.5% of
  searches.
- **The maximum binds on 3.6% of searches** (4.8% in own moves 1–20). A search
  ends a median of 1.29 times past its grant in own moves 1–40 (p90 2.5): the
  iteration that starts before the grant runs through it.
- **Instability counts real changes.** Its correlation with the root's
  best-move changes between completed iterations is 0.58, and with the
  re-searches an iteration 0.14. Where the best move never changed (48% of
  searches) the factor's mean is 1.11. The donor's unit carries over.
- **The fail-high re-search is 30.6% of all nodes,** and the stop fired on 6.1%
  of searches (8.8% in own moves 1–20).

**Falling against the score's own movement.** The drop of a search's final
score from the previous own move's, internal units, in positions scored inside
±300:

| Games | Side | Median size | Under 6.1 | 6.1 to 21.4 | 21.4 and more |
|---|---|---:|---:|---:|---:|
| BAS-S73, 2,000 | second clock | 12 | 68.8% | 17.0% | 14.2% |
| BAS-S73, 2,000 | the head's clock | 14 | 65.4% | 17.6% | 17.0% |
| BAS-M36, 3,000 | the head | 13 | 67.6% | 15.4% | 16.9% |
| BAS-M36, 3,000 | Stockfish 16 HCE, printed, against 4.1 and 14.5 | 4 | 78.5% | 13.6% | 8.0% |

- 6.1 and 21.4 are the drops at which falling leaves its floor and meets its
  ceiling when both of its differences are equal; 4.1 and 14.5 are the same
  for the donor in its printed unit.
- **Drops and rises are equally common** in those positions (quartiles −13 and
  +10 for the second clock). Most of what the factor reacts to there is the
  score's noise.
- The moves at 21.4 and more take 26.4% of the second clock's time in those
  positions.
- In the replay the factor follows this drop: at its floor on 94% to 99% of
  searches under 6, at its ceiling on 56% from 21 to 60 and on 97% from 60.
- **The hypothesis, not established:** falling is mis-scaled to Basilisk's
  score noise by about two. Basilisk's score moves 2.3 times as far between
  moves as Stockfish 16's in printed pawns (9 against 4), and it is past the
  top threshold twice as often. Stockfish 16 HCE is not the donor, and its
  printed scale is not a fitted one, so §13.6 reads the donor itself.
  Basilisk's own earlier value points the same way: the head's clock begins to
  lengthen at a drop of 30.
- **Alternatives read.**
  - *Real trends.* In lost positions the drop's median is +32 to +42 and the
    factor is at its ceiling on 50% of searches. That is a trend, and it is
    not a fault: those searches are 10% of the time, and time saved in a lost
    game cannot be spent in another. BAS-S73's side at −300 saved 6.0% of such
    games under the second clock and 6.8% under the head's.
  - *The donor's factor is as much a switch on its own scores.* Open until
    §13.6. Rarog's Stockfish-shaped clock sat at its floor on 66.9% of
    iterations (RAR-R15).

### 13.3 The methods compared

| Method | What it optimises | Cost | What misleads it | How it shows |
|---|---|---|---|---|
| SPSA in self-play | Elo against itself, each constant a match inside the tune | one night; the tooling exists | the level, if self-play rewards spending; a constant worth under about 2.5 Elo across its perturbation is not seen | §13.9's external run and census |
| Conversion from recordings (§13.6) | nothing: it puts a factor at the donor's operating point on Basilisk's own distributions | one tool, about 15 minutes | the donor's point is not Basilisk's optimum | the tune's gradient on the re-seeded constants points back |
| An offline model of when more search changes the move, with constants chosen for a fixed total time | agreement with a longer search of the same engine | a recorder, a judge search and an optimiser; under an hour of host | flips between equal moves; time is not exchangeable between a game's phases; the judge is the engine itself | only by games, which cannot resolve what it would find |
| Targeted matches | Elo on one constant | 60,000 games a constant for the tune's precision | nothing new | – |
| A response-surface or Bayesian search | Elo on two or three constants | the same games, new tooling and a dependency | its surface model at this noise | – |
| SPSA against an external engine | Elo against that engine | at least four times the games; no runner | – | – |

- **Chosen: the conversion, then one tune.** The conversion is PLAN rule 2
  applied to the right quantity. A weight on a score *difference* converts by
  the ratio of the two engines' score movement, not of their win-rate scales.
  A tune moves a constant about a step a night, and the suspected error is
  about three steps, so the seed matters more than the tune.
- **A tune reads every coordinate at once.** Its error on one coordinate over
  2,000 iterations is 0.86 Elo at 8 coordinates and 0.92 at 170 (BAS-S69's
  read of seven tunes). So the surface is bounded by redundancy and by what
  acts, not by a count.
- **The offline model is not built now.** Its link to Elo cannot be checked at
  a cost below the tune's own. It is the first candidate if the tune reads
  quiet and the fit after NNUE wants a cheaper route (§13.12).
- **Priors.** BAS-R02 (nine constants, +0.88 ± 4.03); RAR-R35 (19, quiet at
  423 iterations, −2.3 and +3.6 at two controls); RAR-R15 (13, two movers, the
  scale up 17%, and the whole clock that later replaced it spent more early
  and read +30.0); BAS-S61 and BAS-S69 for what a search tune can pay.

### 13.4 The four literals opened

Four lines join `BASILISK_CLOCK_PARAMS` as `X` lines, and two ranges widen.
Nothing else in `src/root_clock.h` changes.

| Parameter | Seed | Range | Unit | Replaces |
|---|---:|---|---|---|
| `TmFallBase` (`tm_fall_base`) | 1148 | −4000 to 5000 | hundredths of a percent | the literal 11.48 |
| `TmFallMost` (`tm_fall_most`) | 1728 | 1000 to 3000 | thousandths | `kMost`, 1.728 |
| `TmSettleFrom` (`tm_settle_from`) | 496 | 0 to 800 | hundredths of an iteration | the literal 4.96 |
| `TmSettleTo` (`tm_settle_to`) | 1879 | 900 to 2900 | hundredths of an iteration | the literal 18.79 |
| `TmFallAverage` | 511 | **0** to 1500 | as it is | – |
| `TmFallScore` | 244 | **0** to 800 | as it is | – |

- *falling* = clamp((`TmFallBase`/100 + drop) / 100, 0.576,
  `TmFallMost`/1000), drop as in §8. With `last_average` unset the factor is
  `TmFallMost`/1000. The floor stays the literal 0.576.
- *settled*: with `from` = `TmSettleFrom`/100 and `to` = `TmSettleTo`/100,
  `r` = clamp(0.639 + (1.712 − 0.639) × (iterations − `from`) /
  (`to` − `from`), 0.629, 1.544). The two heights and the two limits stay
  literals. The ranges keep `to` at least one iteration above `from`.
- **At the seeds every value is the one computed today,** to the last bit:
  each quotient is the double its literal names.
- The two weights' ranges reach 0 so that a re-seeded weight has room; a
  weight of 0 switches its difference off.

**Tests,** in `tests/test_root_clock.cpp`, each with its negative check:
- at the seeds, `falling`, `settled` and `reduction` return exactly the values
  the present tests hold, over the present grid;
- `TmFallBase`: hand-computed values at −2000, 0 and 3000 for one drop inside
  the band, and the drop at which the factor leaves its floor at each;
- `TmFallMost`: the ceiling, and the value with `last_average` unset, at 1000
  and 2500;
- `TmSettleFrom` and `TmSettleTo`: `r` is 0.639 at `from`, 1.544 from
  `from` + 0.8434 × (`to` − `from`) on, and a hand-computed value between, at
  two pairs of settings;
- a Tune build advertises the four options with these ranges and clamps a
  value outside them;
- `bench 13` is 3,175,461 on the release build and on the Tune build at both
  forms; `clock_census.py check` still agrees on 540 of 540 and 144 of 144.
- **Negative checks:** one deliberate fault for each new parameter, in a copy,
  each caught by a test: the base read in tenths, the ceiling not used for a
  game's first search, `from` and `to` exchanged, a weight's lower clamp left
  at its old value.

### 13.5 The surface, and what stays out

Ten coordinates. Seeds are today's until §13.6 and §13.7 move them; the step
is the generator's, a sixteenth of the range.

| Coordinate | Seed | Range | Why it is in |
|---|---:|---|---|
| `TmOptMult` | 100 | 50–200 | the level: one coordinate for everything below that only scales |
| `TmFallAverage` | 511 | 0–1500 | the gain on the drop from the last move's average |
| `TmFallScore` | 244 | 0–800 | the gain on the drop within the search |
| `TmFallBase` | 1148 | −4000–5000 | where the factor leaves its floor |
| `TmFallMost` | 1728 | 1000–3000 | how much a falling score can buy |
| `TmSettleFrom` | 496 | 0–800 | where a settled move starts to save |
| `TmSettleTo` | 1879 | 900–2900 | how fast it saves |
| `TmChanges` | 223 | 50–500 | the largest single director of time (§13.2) |
| `TmBehind` | 90 | 0–150 | acts whenever the clocks differ |
| `TmDeepen` | 50 | 20–100 | sets how far the last iteration overruns |

**Held, and still the donor's values** (decision 6):
- *The same thing as the level:* falling's floor 0.576, instability's base
  1.077, reduction's 1.468 and 2.284, and the first `last_reduction`, 0.85.
  With several of these on a surface the level's gradient is shared among
  them and none can be read.
- *Redundant with a coordinate while a limit does not bind:* settled's
  heights 0.639 and 1.712 (with `TmSettleTo`, the slope) and its limits 0.629
  and 1.544.
- *Too little effect to read:* effort's five constants (1.7% of the variance,
  a tenth of range); `TmMaxMult` (the maximum binds on 3.6%).
- *Not identifiable at one control:* the budget's formula and the control
  scale (§8). They set the level by clock and by ply. The head's clock has
  shipped the formula's constants since before this leaf, disclosed.
- *Structure, not magnitude:* the halving of the count of changes, the four
  iterations, the three plies in four of `held_depth`, the 500 ms of one legal
  move, the mate stop.
- *A guard with its own fit:* `B5FailHighStop` 200 (BAS-S55).

### 13.6 Step 1: the conversion from recordings

**The tool,** `tools/diag/clock_signals.py`, with `test_clock_signals.py`.

`record --engine <exe> --base-ms <n> --inc-ms <n> --games <n> --workers <n>
--out <rows.jsonl> [--option Name=Value ...]`:
- Game *i* starts from line *i* of `tools/books/UHO_Lichess_4852_v1.epd`. The
  engine plays itself: one process a side, `Threads` 1, `Hash` 64,
  `ucinewgame` first, then for each move `position fen <opening> moves ...`
  and `go wtime <w> btime <b> winc <inc> binc <inc>`.
- The tool keeps the clocks. A move is charged the wall time from `go` sent to
  `bestmove` read, then gains the increment. A game ends by the rules
  (`is_game_over(claim_draw=True)`), at 300 plies, or on a clock below zero,
  which is written as a time loss and ends the read of that game.
- One row a search: game, ply, own move number, material
  (`wdl_fit.material_count`), both clocks before the move, the wall time, and
  every completed iteration as depth, the engine's own time, the printed
  score and the line's first move. A completed iteration is
  `won_battery.completed_iterations`'s.
- It needs no option an engine might lack, so the donor's release binary is
  read like Basilisk's.

`read <donor.jsonl> <own.jsonl> --donor-source <path>`:
- A score becomes internal units as printed × a(material) / 100, with each
  engine's own a: Basilisk's by `score_unit.WinRateScale`, the donor's from
  the polynomial in its own source file, read at run time and never copied
  into this repository. Check: the donor's printed 100 at material 58 is the
  sum of its four coefficients, to rounding.
- **Falling.** Population: searches with a previous own search in the game,
  at least five completed iterations, a final score that is no mate and is
  inside ±200 printed, and a previous final score that is no mate. `d1` is
  the previous own search's final score less this one's; `d2` is the score
  four completed iterations before the last, less the last. The previous
  final score stands in for the previous average, for both engines alike.
  - The donor: `U` = 2.30 × `d1` + 1.10 × `d2`. `q_lo` is the share with `U`
    under 46.12 and `q_hi` the share at 161.32 or more.
  - Basilisk: `U` = 5.11 × `d1` + 2.44 × `d2`, with its own two shares at the
    same lines.
  - **Rule F.** If Basilisk's top share is within 0.75 to 1.33 times the
    donor's and the two under-onset shares are within 5 points, the seeds
    stay. Otherwise, with `t_lo` and `t_hi` the quantiles of Basilisk's `U`
    at `q_lo` and at 1 − `q_hi`: `c` = 115.2 / (`t_hi` − `t_lo`), `b` = 57.6 −
    `c` × `t_lo`, and the seeds are `TmFallAverage` round(511 × `c`),
    `TmFallScore` round(244 × `c`), `TmFallBase` round(100 × `b`).
  - **Stops, back to research:** `c` outside 0.3 to 1.5, `b` outside −25 to
    30, either population under 2,000 searches, or Basilisk's state by `U`
    (floor, between, ceiling) agreeing with the factor its own `tm iter` line
    printed on under 90% of the population. The last is the check that the
    stand-in for the average is good enough.
- **Settled.** Population: searches with at least five completed iterations
  and a final score that is no mate. `k` is the last completed depth less the
  depth at which the line's first move last changed, the first iteration
  counting as a change. `rho` is Basilisk's mean `k` over the donor's.
  - **Rule S.** `rho` within 0.9 to 1.1: the seeds stay. Otherwise
    `TmSettleFrom` round(496 × `rho`) and `TmSettleTo` round(1879 × `rho`).
  - **Stop:** `rho` outside 0.6 to 1.2.
- Reported, deciding nothing: each engine's median depth; the count of
  best-move changes between completed iterations, halved each iteration, as a
  stand-in for the instability count the donor does not print; `c` with its
  95% interval resampled by game.
- `TmChanges`, `TmBehind` and `TmDeepen` have no conversion: nothing the
  donor prints measures them. They start at the donor's values.

**The runs,** on an idle host, with the maintainer's leave (about 15 minutes):

| Run | Engine | Control | Games | Use |
|---|---|---|---:|---|
| donor | `D:\chess\engines\stockfish\stockfish-19-windows-x86-64-universal.exe` | `10+0.1` | 120 | the rules |
| own | BAS-S73's binary (017D811C…), `TmForm=1`, seeds | `3+0.03` | 300 | the rules |
| donor, short | the same | `3+0.03` | 60 | reported |
| own, long | the same | `10+0.1` | 60 | reported |

- Stockfish 19's clock is the donor's in every constant read here (the note
  under *Sources*); the cut when behind is not in it and is not read.
- **Assumption, from memory and not re-read:** the donor's constants were
  tuned at `10+0.1` and longer. The two reported runs show how far the
  shares move with the control; if either rule's verdict changes between the
  donor's two runs, that is reported before the seeds are used.

**Tests of the tool,** each with its negative check: a synthetic engine script
whose scores and first moves are known gives the known `d1`, `d2` and `k`; an
iteration that is a bound is not counted; two synthetic populations whose `U`
differ by a known factor return that `c`; equal populations keep the seeds; a
population under 2,000 stops.

### 13.7 Steps 2 and 3: the level again, and what acts

Both replay BAS-M36's 60 games with `replay_games.py` (the first 20 for
step 3), read by `clock_replay.py`, on the Tune build of §13.4, on an idle
host, every run of a batch at the same time.

**Step 2, the level.** Owed only if step 1 moved a seed. A reference run at
the cleared vector (today's seeds, `TmOptMult` 100) and runs at the new seeds
with `TmOptMult` 100, 115 and 130. `L` is the value at which the time spent
over the reference's on own moves 1–20 is 1.00, interpolated and rounded to
5. It keeps the spending BAS-S73 cleared. `L` outside 80 to 150 stops for
research. `L` is the tune's seed for `TmOptMult`.

**Step 3, what acts.** It stands in for PLAN rule 8's curvature sweep, which
`bench 13` and WAC at fixed nodes cannot make: no clock constant moves either.
- Two runs at the final seeds, and for each coordinate one run at its seed
  less two steps and one at its seed plus two.
- A coordinate **acts** if at either end the time spent over the first seed
  run's, on all moves, has a 95% interval (resampled by game) clear of 1, or
  the mean completed depth differs by more than its interval. One that does
  not act at either end leaves the surface at its seed, and is named.
- **Negative checks:** `TmOptMult` 50 must read under 0.75; the second seed
  run must not act against the first. If it does, the host was not idle and
  the batch is run again.
- **What it shows:** that a coordinate is wired, how much time it moves and
  in which direction. **What it cannot show:** whether moving that time gains
  anything, or any curvature in Elo. No coordinate is dropped for being
  monotone, since every one of them is monotone in time.

### 13.8 The tune

Fixed now, whatever the runner:
- Self-play at `3+0.03`, 1T, Hash 64, paired UHO, no adjudication,
  tablebases off, on a clean final-PGO Tune build of §13.4's head, `TmForm`
  1 on both sides, every other option at its default.
- **Why `3+0.03`.** It is the rated control and every gate's. At `10+0.1`
  60,000 games take about 45 hours on this host (1,330 games an hour, RAR-R35).
  §13.9 reads the result at `10+0.1`.
- **The level is on the surface.** Leaving it out removes the coordinate most
  likely to carry a gain: the second clock has spent 0.69 of its base after
  twenty moves, against 0.74 to 0.81 for the engines of BAS-M41, and it beat
  the head's clock while spending 6% less. That self-play rewards the
  spender is Triumviratus's statement, not a measurement here; §13.9
  measures it.
- **Budget:** one night, about 60,000 games at today's pace. More needs the
  maintainer's word.
- **Theta** is the centres at the registered stop, whole, never chosen among
  checkpoints, and never extended.
- **Before the bake,** the fitted-constant analysis: every coordinate that
  moved a full step, ended within a perturbation of a bound, or moved back
  toward the donor's seed from §13.6's, with what it says about the code.
- No match of theta against the seeds. 2,000 games resolve ±8.6 Elo against
  an expected +2, and the tune's own read of its gain is as sharp as a
  3,000-game match at this surface size (`analysis/b56_spsa_method_2026-11-12.md`
  §5).

### 13.9 Acceptance, frozen

All on the tune's binary, one build on both sides: arm A `TmForm=1` with
theta, arm B the defaults. `3+0.03`, 1T, Hash 64, paired UHO, no
adjudication, unless said. Each is registered in the ledger with its hashes
before its first game.

1. **The gate.** SPRT `[−10, 0]` nElo, α = β = 0.05, cap 6,000 pairs.
   - H1, or the cap: the second clock with theta is adopted.
   - H0: theta is rejected. §13.7's seeds, without the tune, get this same
     gate once. H0 again: the leaf returns to research and the head's clock
     stays.
   - Simulated on BAS-S73's pair distribution (`gates.txt`), true Elo against
     the share adopted and the mean length:

     | True Elo | −9 | −6 | −3 | 0 | +3 | +6 |
     |---|---:|---:|---:|---:|---:|---:|
     | Adopted | 0.5% | 10% | 64% | 96% | 99.7% | 100% |
     | Mean hours | 0.5 | 0.9 | 1.3 | 1.0 | 0.6 | 0.4 |

   - It shows no harm of about 6 Elo or more. It does not show a gain, and
     its estimate at a stop is a first-crossing estimate.
   - For comparison, `[0,3]` with a 10,000-pair cap runs its whole 3.3 hours
     at a true 0 and accepts a true +3 on 24% of runs.
2. **Against Stockfish 16 HCE:** arm A and arm B, 3,000 games each. Adoption
   is held, for research, only if A's Elo less B's has its 95% interval
   wholly below 0 (about −10). Read beside it: `clock_census.py` on both, for
   the time a move and the base spent after 20 and 40 moves.
3. **At `10+0.1`:** A against B, 2,000 games. Held only if the interval lies
   wholly below 0.
4. **Safety,** §10's: 400 games at `3+0.03` 4T and 400 at `40/10` 1T, no time
   loss by arm A on an idle host.
5. A crash, an illegal move or a time loss by arm A on an idle host stops any
   of these until it is explained.
6. **Level, or worse.** Level with the head's clock is an adoption: the
   reasons are the form's (no move at half the clock where the head has
   1,037, 27% of moves under half a second against 39%, the reserve below a
   second) and the values being Basilisk's. Worse is step 1's H0.

**Then the bake and the removal,** as two engine commits.
- *The bake:* the ten defaults become theta and `TmForm` defaults to 1.
  `bench 13` stays 3,175,461; `clock_census.py check` agrees with theta set;
  CTest passes.
- *The removal:* `TmForm`; the branch of `compute_time_limit` for a sudden
  death clock under form 0; the stop after each iteration under form 0 with
  its locals; `TmStability`, `TmScoreDropThr`, `TmScoreDropDiv`, `TmEffortHi`,
  `TmEffortLo`, `TmEffortHiMult`, `TmEffortLoMult` and `TmInstability` (the
  maintainer's list, checked: nothing else reads them but the two counters
  below). Kept: the guards, the cyclic budget, `TmOptMult`, `TmMaxMult`,
  the fail-high stop.
  - **The counters `root_effort_hi` and `root_effort_lo` read `TmEffortHi`
    and `TmEffortLo`.** Their names and units are a contract
    (`src/search_diagnostics.h`), so they stay, with 80 and 25 as named
    literals.
  - Tests bind the one clock: every form-0 branch of a test goes.
    `clock_census.py` keeps the head's budget for reading stored games, and
    loses its form-0 `check`.
  - The generated surfaces are regenerated (`search.tune.toml`,
    `config_search.json`; `test_spsa_surface.py` names `TmInstability` as the
    last line).
  - Checks: `bench 13` 3,175,461; `check` 540 of 540; a replay of five games
    before and after gives the same optimum and maximum on every row; a Tune
    build no longer advertises `TmForm` or the eight; CTest on release, Tune
    and the sanitizer builds.
  - `CHANGELOG.md` gains its entry with the gate's result.

### 13.10 The donor's fail-high pair

Not built (decision 5). Against it: WAC 137 to 119 (BAS-D17), and −10.9 ±
9.4 for the shallower re-search (BAS-S53), whose interval excludes 0. Its
recorded retry, `increaseDepth`, is now met, and the saving it offers is
large in nodes (30.6% are in that re-search). BAS-S53 met the same saving
and lost. The chance that 2,000 games clear §10's rule is under 5%. It is
H.3's, read after the network changes the root's behaviour, or sooner if a
gate's census shows the fail-high stop ending more than 15% of searches.

### 13.11 Owed after the new colosseum-cli is adopted

A numbered amendment here, before any game: the tune's shape (iterations,
games an iteration, perturbation, gain, checkpoints, the stop and its read),
its smoke at both ends of every range, the surface's place in
`generate_spsa_surface.py`, the `[−10, 0]` run file, and every launcher. If
the new mode is not adopted, the shape is PLAN rule 7c's with its ceiling of
6,000 and a pause at the first checkpoint, 2,000 iterations: that schedule
held at 2,000 carries more convergence than one declared for 2,000 (0.92 by
`analysis/b56_spsa_method_2026-11-12.md` §5's measure, against twice a
block's 0.385).

**A tune against an external engine in colosseum-cli** (the maintainer's
question, 2026-12-15). It belongs there if anywhere: pairing, clocks and
core placement are the runner's, and Rarog shares it. It is not asked for
now. It costs at least four times the games for a clock, and only a clock
and a few constants like it need it. Trigger: §13.9's run against Stockfish
16 disagreeing with the gate by more than its interval.

### 13.12 After NNUE

Every coordinate of §13.5 is read again on the network head: the score's
scale and noise set falling, the depth reached sets settled, the speed sets
the level. §13.6's tool repeats in minutes. A night's tune follows only if
this one read a live gradient; if it reads quiet, the conversion and the gate
are the refit. That is why the spending now is one night and one tool.

### 13.13 Prediction, frozen 2026-12-15

Exposure: §12, BAS-S73 with its census, §13.2. No recording of §13.6 and no
game of the tune has been seen.

- Rule F re-seeds (0.7); `c` between 0.4 and 0.8 (0.6). The donor's top share
  at `10+0.1` is under 10% (0.65).
- Rule S re-seeds, with `rho` under 0.9 (0.6).
- Step 3: all ten act (0.6); the likeliest not to is `TmBehind`.
- The tune reads quiet at its first registered read (0.6). `TmOptMult` ends
  above its seed (0.6). No coordinate at a bound (0.85).
- Theta over §13.7's seeds: **+2 Elo**, 80% interval [−2, +6]; nothing
  measurable with 0.33.
- The gate adopts (0.93); its estimate at the stop **+7 Elo**, 80% interval
  [−2, +16].
- Against Stockfish 16 the difference of the arms is inside ±10 (0.85).
- **Most likely failure:** the tune's movement is its own walk, worth −0.5
  Elo, and the values are Basilisk's by that walk alone, as Rarog's were.
- **Falsifiers:** H0 at the gate; a re-seeded constant whose gradient points
  back toward the donor's seed past the familywise line, which says the
  conversion was wrong for it.

### 13.14 The preparation, record (2026-12-17)

**§13.4 is built** (`fbc840a`). `TmFallBase`, `TmFallMost`, `TmSettleFrom`
and `TmSettleTo` join `BASILISK_CLOCK_PARAMS` with §13.4's seeds and ranges,
and `TmFallAverage` and `TmFallScore` reach 0. `root_clock::falling` and
`root_clock::settled` take them. Nothing else in the clock changes.
- At the seeds both factors equal their literal forms bit for bit: 8,280
  falling points (floor, band, ceiling, both weights, the first move) and 43
  settled counts with their reductions.
- `bench 13` is 3,175,461 on the release build and on the Tune build at both
  forms. `clock_census.py check`: 540 of 540 and 144 of 144. CTest passes on
  release (62) and Tune (65), and `test_root_clock` passes on debug.
- **Negative checks:** four faults in a copy, each caught: the base read in
  tenths, the ceiling not used for a game's first search, `from` and `to`
  exchanged (by the settled sections), and `TmFallAverage`'s lower clamp left
  at 100 (by the Tune build's option section). `test_root_clock` now links
  `parameters.cpp` for that section.

**§13.6's tool is built:** `tools/diag/clock_signals.py`, its fake engine and
`test_clock_signals.py` (14 tests).
- **Beyond §13.6's text, none of it moving a rule:**
  - each game's end is written;
  - the opening's move counters reach the engine, as Colosseum CLI 0.6.0
    sends them (UHO's first line is move 4, so the first search is at
    ply 6);
  - a search that lost on time is written and kept out of both populations;
  - a search whose iteration four back is a mate leaves the falling
    population, as one whose final score is a mate does.
- **The tests:** the fake engine's known `d1` −2, `d2` −12 and `k` 3; bound
  lines not counted; a planted time loss; a recording never appended to.
  Rule F returns `c` 1/2 and 1/0.8 for populations scaled by 2 and 0.8,
  keeps the seeds for equal ones, and stops at 1,999 searches but not at
  2,000. Rule S, the agreement count and the donor's scale are tested too.
- **Negative checks:** six faults in a copy, each caught: bound lines
  counted, `d2` taken three iterations back, the two quantiles exchanged,
  the population floor removed, the opening's move counters dropped, and
  the first iteration not counted as a change. The last was caught only
  after a test of a best move that never changes was added.
- **Smoke**, two games of each engine at `3+0.03`, Stockfish 19 and the D.1
  Tune build at `TmForm` 1, read for parsing only. Every search parsed and
  there was no time loss. The donor's printed 100 at material 58 is 304.16
  internal, the sum of its coefficients. Both populations were under 2,000,
  so the read stopped, as it must.
- **Exposure:** the smoke printed figures. On 113 searches the stand-in for
  the last move's average agreed with the factor Basilisk printed on 87.6%,
  under the 90% stop. Two games decide nothing, but this is the stop the
  registered run is likeliest to meet. §13.13 is not rewritten.

**Rarog's fit of the same clock, read beside this** (at the maintainer's
request; live at `8085987`: RAR-R51, RAR-R52 and its card,
`analysis/e174_clock_fit_2026-12-17.md`). Rarog tunes the donor's clock
(Stockfish `feb944e2`) in self-play at `3+0.03` on 0.6.0, over 23 of 50
constants, with no conversion. Its stops take the other gauge: it fixes the
falling base and the settled line's two anchors, and fits the floor, the
ceiling and the two heights. That is equivalent to §13.5's choice. What
carries over:
1. **0.6.0's move counters** reach the clock, and Rarog's seeds spend 20%
   more in their first ten moves than on 0.5.0. The recorder sends them.
   §13.7's two steps compare runs of one replay with each other, so the
   change cancels there.
2. **The cut when behind can take the whole optimum.** The scale is
   `1 − TmBehind/100 × share`, and the optimum's floor is 1 ms. Rarog's
   read 2 found this above its 1,000. Here it happens from a deficit's share
   of 0.667 at `TmBehind` 150, and of 0.92 at the 109 the tune's first
   perturbations reach. Owed to §13.11: theta's audit reads `TmBehind`
   against 100, or the range ends at 100.
3. **`TmFallMost` is mostly the time of a game's first search.** With no
   last move the factor stands at its ceiling, three times a steady move's
   (RAR-R51, read 1). Basilisk's factor does the same, so the tune fits
   `TmFallMost` chiefly as that.
4. **A start measured before the tune.** RAR-R52 plays its candidate starts
   against the seeds first, under the maintainer's direction there that a
   tune starts from the best state known. Here the start is §13.6's
   re-seeds, a model's and unmeasured. Not in this plan; the maintainer's
   question at §13.11.
5. **Rarog opens the budget's shape**: the optimum's growth with the ply,
   its base, and the reserve under one second. §13.5 holds the budget as not
   identifiable at one control. Rarog fixes only the slopes across controls,
   and three budget constants read +17.6 ± 6.1 over its seeds on 0.5.0
   (RAR-R50). A question for research before §13.11's surface: whether
   `TmOptMult` alone should carry the budget.
6. **Rarog's surface generator fails** unless every clock option is on the
   surface or named fixed. §13.11's place in `generate_spsa_surface.py` can
   hold the same check.

Not carried: Rarog's wire read, which counts nodes as time (Basilisk has no
`nodestime`; §13.7's step 3 reads the same on real clocks), and its
launchers. Also found: `clock_replay.py` holds the factor's limits as the
literals 0.576 and 1.728. With `TmFallMost` off its seed, the shares it
reports at a limit are wrong. Step 3 decides by time and depth, not by them.

**Left of the preparation:** §13.6's four recordings (about 15 minutes on an
idle host), then §13.7's steps 2 and 3, then §13.11.

### 13.15 Step 1 read: stopped by its own check (2026-12-17)

**The runs**, on an idle host (0.6% to 2.5% CPU before the start), 15 games at
a time, through `clock_signals.py record`. Outputs are in the ignored
`tools/results/d1-fit/rec/`, read with the donor's source `sf_19:src/uci.cpp`
(`sf19_uci.cpp` a31fa107…).

| Run | Engine | Control | Games | Searches | Time losses | File |
|---|---|---|---:|---:|---:|---|
| donor | Stockfish 19 | `10+0.1` | 120 | 16,069 | 0 | `donor-10s.jsonl` c24869ad… |
| own | 017D811C…, `TmForm` 1 | `3+0.03` | 300 | 36,627 | 0 | `own-3s.jsonl` 5fc4a3d0… |
| donor, short | Stockfish 19 | `3+0.03` | 60 | 7,679 | 0 | `donor-3s.jsonl` b2d0bacc… |
| own, long | 017D811C…, `TmForm` 1 | `10+0.1` | 60 | 7,415 | 0 | `own-10s.jsonl` 4879a044… |

The first attempt at the two own runs started no engine: a relative path does
not always start a process on Windows. The tool now resolves the path. Those
outputs hold a header and nothing else and are kept apart in
`rec/failed-launch/`.

**The read** (`read-main.json`, `read-donor_short.json`, `read-own_long.json`):

| Pairing | Falling populations | Under the onset, donor and own | At the top | `c` [95%] | `b` | Stand-in agrees | Settled `k`, donor and own | `rho` |
|---|---|---|---|---|---:|---:|---|---:|
| the rules': donor `10+0.1`, own `3+0.03` | 10,901; 26,303 | 0.751; 0.689 | 0.061; 0.130 | 0.520 [0.486, 0.559] | 19.75 | **89.8%** | 12.16; 9.49 | 0.781 |
| reported: donor `3+0.03`, own `3+0.03` | 5,416; 26,303 | 0.744; 0.689 | 0.073; 0.130 | 0.592 [0.534, 0.651] | 16.68 | 89.8% | 9.41; 9.49 | 1.009 |
| reported: donor `10+0.1`, own `10+0.1` | 10,901; 5,289 | 0.751; 0.725 | 0.061; 0.092 | 0.623 [0.547, 0.727] | 23.05 | 89.6% | 12.16; 13.17 | 1.083 |

Median completed depth: the donor 16 at `10+0.1` and 14 at `3+0.03`; Basilisk
14 and 17.

**The verdict, by §13.6's frozen rule: stop, back to research.** The stand-in
for the last move's average agrees with the factor Basilisk printed on 89.8%
of the population, under 90%. Every other check passes: both populations are
over 2,000, `c` 0.520 is inside 0.3 to 1.5, and `b` 19.75 is inside −25 to 30.
No seed moves.

**What the rules would have given, not used:**
- Rule F: `TmFallAverage` 266, `TmFallScore` 127, `TmFallBase` 1975.
- Rule S: `TmSettleFrom` 387, `TmSettleTo` 1467.

**Rule S's verdict changes with the donor's control,** which §13.6 asked to be
reported before any seed is used. Against the donor at `3+0.03` `rho` is 1.009
and the seeds stay; at `10+0.1` both engines' `k` is 12 to 13. Between
engines at one control `k` hardly differs. The 0.781 of the rules' pairing is
the two controls' depths (16 against 14), not the engines'. Rule F re-seeds at
every pairing: `c` 0.52 to 0.62, the factor's gain about half. That supports
§13.2's hypothesis that the falling factor is mis-scaled by about two.

**Where the stand-in misses** (`own-3s`, 26,303 searches; the state by `U`
against the state printed):

| By `U` \ printed | floor | between | ceiling |
|---|---:|---:|---:|
| floor | 66.8% | 2.0% | 0.0% |
| between | **5.6%** | 12.1% | 0.5% |
| ceiling | 0.1% | 1.9% | 10.9% |

The largest cell is a drop the stand-in puts between the limits while the
engine's own average left the factor at its floor. The root's average moves
less than its final score, so the stand-in sees drops the engine does not. The
miss is 0.2 points; the rule has no margin, and the stop stands.

**For the research amendment, options with their costs:**
1. **Basilisk's own average.** Basilisk prints `average=` on its `tm iter`
   lines and the donor prints none, so this breaks "for both engines alike".
   The recorder does not keep the line yet: a small change and a new own run
   (about 3 minutes).
2. **The in-search term alone.** `d2` needs no average. Rule F would convert
   the weights by their own drops, and `TmFallAverage` would follow its
   partner's ratio. Zero games: the recordings hold it.
3. **Rule S at one control.** Compare `k` with the donor at the tune's control;
   by the table its seeds stay. Zero games.
4. **No conversion.** The tune starts at today's seeds, and the falling
   factor's gain is left to the tune, a step or so a night from a suspected
   error of three.

**Calibration against §13.13:** "Rule F re-seeds (0.7)": its formula did, and
the read stopped before it. "`c` between 0.4 and 0.8 (0.6)": held, 0.520.
"The donor's top share at `10+0.1` under 10% (0.65)": held, 6.1%. "Rule S
re-seeds, `rho` under 0.9 (0.6)": held at the rules' pairing, 0.781, and
reversed at one control. Not foreseen: the stand-in's check, which the smoke
had flagged at 87.6%.

### 13.16 Amendment 3: step 1 at one control, on Basilisk's own factor (2026-12-17)

Research, zero games. It replaces §13.6's two rules, their pairing and their
stops. §13.6's populations, units and recordings stand, and so does everything
from §13.7 on.

**In one paragraph.** Both rules are read with both engines at one control.
Rule S keeps its seeds: at one control the engines' `k` does not differ. Rule F
no longer needs a stand-in on Basilisk's side: the recordings hold the factor
Basilisk printed at every iteration, which gives its weighted drop exactly
between the limits and, by the scores it also printed, outside them. The
stand-in stays on the donor's side, where nothing else exists, and its effect
is bounded by reading the rule a second way. The stop of §13.15 is not
relaxed: the stand-in it rejected no longer measures Basilisk.

**What was read before this freeze.** §13.15 as written; the head of
`read-main.json`, which adds `t_lo` 72.81 and `t_hi` 294.45 to it; the first
search of `own-3s.jsonl`, for the row's shape; and the sources below. Nothing
was computed from a recording. From §13.15's state table, Basilisk's printed
factor is at its floor on 72.5% of `own-3s` and at its ceiling on 11.4%; the
stand-in says 68.8% and 12.9%.

**A source finding.** Both engines form the root move's average by one rule: a
moving average whose weight on the newest value grows with that search's share
of the move's effort, updated at every search of the move (`sf_19:src/search.cpp`,
the root block of the move loop; `b5::ema_weights` and `root_record_searched`
here). The weight runs from 12 to 24 of 32 in the donor and from 11 to 23 here.
So "for both engines alike" had a basis: the average lags the final score by
the same rule in both. What it lags by still depends on each engine's scores
and re-searches, and the donor prints nothing that would show it.

**Was 90% with no margin the right check? No, for three reasons.**
- *It counts the wrong thing.* The conversion uses two shares and two
  quantiles. The check counts searches whose state agrees one by one, so
  scatter that leaves the quantiles where they are fails it.
- *Its line had no scale.* An instrument that always says "floor" agrees on
  72.5%. Nothing tied 90% to the error a seed can carry, and the statistic's
  own noise was not weighed: 89.8% of 26,303 searches cannot be told from 90%.
- *It looks at one side.* The rule assumed the stand-in errs alike for both
  engines, and the check tested Basilisk only.
- **It did not fire falsely.** In the seeds' own units, roughly and by linear
  interpolation in §13.15's figures: converting Basilisk's stand-in onto
  Basilisk's own printed shares gives `c` about 0.88 and `b` about 3, where a
  true instrument gives 1 and 11.48. That is about 0.6 of a step on the
  weights and 1.5 steps on the base. The stand-in does mis-place Basilisk's
  onset. The stop stands.
- **What the check should be:** an error in the seeds' units against what the
  step is for. §13.3 says a tune moves a constant about a step a night, so a
  seed is good if it is within a step of its place. A step is a sixteenth of
  the range: 93.75 on `TmFallAverage`, 50 on `TmFallScore`, 562.5 on
  `TmFallBase`. The checks below are stated in steps, and each one is measured
  against something the engine printed or against a second reading.

**The options of §13.15, and one more.**
1. *Basilisk's own average.* Its merit is kept without the run it asked for.
   The printed factor is that average's consequence, and it is in the
   recordings. It does break "alike", so the rule is read both ways (below).
2. *The in-search drop alone.* Not the rule. `d2` carries the smaller weight
   (1.10 against 2.30), it cannot place the onset, which is the base, and it
   assumes that scores move between moves as they do within a search. Its
   ratio is reported beside the rule.
3. *Rule S at one control.* Adopted, and for rule F too, for the same reason:
   a conversion corrects a difference between engines. Both engines use one
   set of constants at every control, and a control is not an engine's
   property. §13.6's pairing rested on an assumption it marked as from memory.
4. *No conversion.* What a stop here leaves. Not chosen first: rule F's `c`
   reads 0.52 to 0.62 at every pairing, over two steps on the weights.
5. *A donor that prints its factor* (a local build of `sf_19` with one added
   line). It would remove the last stand-in. It costs a patched build and
   three new recordings, for precision a seed does not need. It is the retry
   if this read stops.

**Rule S, amended.** §13.6's rule, with both engines at one control. The
deciding pairing is `3+0.03`, the tune's; the pairing at `10+0.1` must give
the same verdict or the read stops.
- **This is decided on exposed numbers:** `rho` is 1.009 and 1.083, both
  inside 0.9 to 1.1. `TmSettleFrom` 496 and `TmSettleTo` 1879 stay. It
  reverses §13.13's prediction and what §13.6's rule would have done. The
  reason does not depend on the numbers: the 0.781 compared a deeper search
  with a shallower one.

**Rule F, amended.** Frozen before any of it is computed. Every output below is
unexposed, except where §13.15 already holds it: the donor's two shares, and
the reading by stand-in at `3+0.03` up to the population change below.

*Pairings.* Deciding: `donor-3s.jsonl` and `own-3s.jsonl`. Cross-check:
`donor-10s.jsonl` and `own-10s.jsonl`. The tool refuses two recordings at
different controls.

*Populations.* §13.6's. Basilisk's also needs its `tm iter` lines to match its
completed iterations depth for depth; a search where they do not is left out
and counted.

*The donor's drop.* `U` = 2.30 × `d1` + 1.10 × `d2` with the previous final
score standing in for the average, as in §13.6. `q_lo` is the share under
46.12 and `q_hi` the share at 161.32 or more.

*Basilisk's drop, from its own factor.* `f` is the factor printed at each
completed iteration; an iteration is unclamped when `f` is above 0.5765 and
below 1.7275, and then its drop is 100 × `f` − 11.48.
- The last iteration unclamped: that is `U`, exact.
- Otherwise, with `i` the latest earlier unclamped iteration, `n` the last,
  `s` the printed scores in internal units and `fb` the score four iterations
  back (the previous own search's final score before there is one): `U` =
  `U_i` + 7.55 × (`s_i` − `s_n`) + 2.44 × (`fb_n` − `fb_i`). This is the
  factor's own formula with the unknown average removed. A value on the wrong
  side of the limit the engine printed is set to that limit.
- With no unclamped iteration, the stand-in's `U`, held to the printed side of
  the limit likewise. Their share is reported.

*Two readings.* `t_lo` and `t_hi` are the quantiles of Basilisk's `U` at `q_lo`
and at 1 − `q_hi`; `c` = 115.2 / (`t_hi` − `t_lo`); `b` = 57.6 − `c` × `t_lo`,
as in §13.6.
- **Reading A:** Basilisk's `U` from its own factor. Right if the stand-in is
  exact for the donor.
- **Reading B:** Basilisk's `U` by the stand-in, on the same searches. Right if
  the stand-in errs for the donor as it does for Basilisk.
- The donor's true error is not known. By the source finding it is more likely
  near Basilisk's than near zero.
- **The seeds** are from the mean of the two: `TmFallAverage` round(511 × `c`),
  `TmFallScore` round(244 × `c`), `TmFallBase` round(100 × `b`), with `c` and
  `b` the means of A's and B's. If the truth lies between the readings, the
  mean is at most half their distance from it.
- **Kept without moving,** if on Reading A's shares Basilisk's printed top
  share is within 0.75 to 1.33 times `q_hi` and its printed floor share within
  5 points of `q_lo`. By §13.15 this will not hold at `3+0.03` (11.4% against
  7.3%).

*Stops, back to research. No seed moves on any of them.*
1. A population under 2,000, in either pairing.
2. **The recovery is not good enough.** On searches whose last iteration is
   unclamped and which have an earlier unclamped one, the recovered `U` less
   the exact one has a median outside ±3 or a 90th percentile of its size
   above 23. Three is a third of a step of the base at `c` 0.6; 23 is a fifth
   of the band. Or more than 5% of Basilisk's population is left out for
   unmatched lines.
3. `c` outside 0.3 to 1.5 or `b` outside −25 to 30, on the mean.
4. **The readings are more than two steps apart** on any seed, unrounded.
   Then the mean could be more than a step from the truth.
5. **The controls disagree:** the cross-check keeps where the deciding
   pairing moves, or its seeds are more than two steps from the deciding
   pairing's on any coordinate.
6. **The conversion is not told from none:** the 95% interval of the mean's
   `c`, resampled by game 1,000 times in both recordings, contains 1.

*Reported, deciding nothing:* each reading's `c`, `b` and seeds; the interval
of `b`; the recovery's error and the three shares of Basilisk's population
(exact, recovered, stand-in); Reading A with the unrecovered searches placed
beyond every quantile instead; the stand-in's own error in seeds (Basilisk's
stand-in converted onto its printed shares, 1 and 11.48 if exact); §13.6's
agreement count, no longer a stop; and the ratio by `d2` alone, the spread
from the 0.75 to the 0.94 quantile of 1.10 × `d2` for the donor over that of
2.44 × `d2` for Basilisk.

*If it stops,* the four recordings are not read for a third rule. Research
chooses between option 5 with a recorder that keeps Basilisk's `score=` and
`average=`, and option 4.

**The tool.** `clock_signals.py read` takes the cross-check pair, applies the
rules above and refuses mixed controls. Tests, each with its negative check:
- a synthetic search whose average is known gives that `U` from an earlier
  unclamped iteration, to rounding, and exactly from an unclamped last one;
- a search clamped throughout falls back to the stand-in, held to its side;
- lines that do not match the iterations leave the population;
- populations scaled by a known factor return its inverse from both readings,
  and their mean;
- readings more than two steps apart stop, and two steps exactly do not;
- an interval that contains 1 stops;
- mixed controls are refused; a cross-check that keeps while the deciding
  pairing moves stops.

**Prediction, frozen 2026-12-17.** Rough, from §13.15's figures.
- The recovery passes stop 2 (0.75). Its error's 90th percentile is between 8
  and 20 (0.6). Under 5% of Basilisk's population has no unclamped iteration
  (0.6).
- Reading B at `3+0.03` is within 0.03 of §13.15's 0.592 (0.85).
- Reading A's `c` is above Reading B's (0.75), by under 0.10 (0.7), and its
  `b` is higher by 3 to 9 (0.55).
- The mean: `c` between 0.55 and 0.70 (0.65), `b` between 15 and 25 (0.6).
  Seeds near `TmFallAverage` 315, `TmFallScore` 150, `TmFallBase` 2000.
- Stop 4 does not fire (0.75); the base is the coordinate nearest to it.
- Stop 5 does not fire (0.7); stop 6 does not fire (0.95).
- The stand-in's own error reads `c` 0.80 to 0.95 and `b` 0 to 8 (0.6).
- The ratio by `d2` alone is between 0.45 and 0.75 (0.6).
- **The read ends with seeds (0.5).** The likeliest stop is 2, an instrument
  that has never been run; then 5 on the base.
- **Falsifiers of the amendment,** beyond its stops: §13.13's, unchanged. A
  re-seeded constant whose gradient in the tune points back toward the
  donor's seed past the familywise line says the conversion was wrong for it.

**The read (2026-12-17).** Frozen at `862ede2`; the tool at `a876e9e`, 24
tests, and 17 faults planted in a copy, each caught by its test.

```
.venv/Scripts/python.exe tools/diag/clock_signals.py read tools/results/d1-fit/rec/donor-3s.jsonl tools/results/d1-fit/rec/own-3s.jsonl --cross-donor tools/results/d1-fit/rec/donor-10s.jsonl --cross-own tools/results/d1-fit/rec/own-10s.jsonl --donor-source tools/results/d1-fit/sf19_uci.cpp --json tools/results/d1-fit/rec/read-amendment3.json
```

Run once. Outputs in the ignored `tools/results/d1-fit/rec/`:
`read-amendment3.json` 211f8830…, `read-amendment3.txt` 8036e60b….

| Pairing | Populations | Donor: under the onset, at the top | Basilisk printed: floor, top | Reading A `c`, `b` | Reading B `c`, `b` | Mean `c` [95%] | Mean `b` [95%] | Readings apart | Seeds |
|---|---|---|---|---|---|---|---|---:|---|
| deciding, `3+0.03` | 5,416; 26,303 | 0.744; 0.073 | 0.725; 0.114 | 0.587; 26.61 | 0.592; 16.68 | 0.589 [0.529, 0.654] | 21.65 [16.16, 26.20] | 1.77 steps | 301, 144, 2165 |
| cross-check, `10+0.1` | 10,901; 5,289 | 0.751; 0.061 | 0.779; 0.083 | 0.631; 29.77 | 0.623; 23.05 | 0.627 [0.551, 0.741] | 26.41 [22.20, 29.86] | 1.19 steps | 321, 153, 2641 |

**No stop fired.**
1. Every population is over 2,000.
2. The recovery, checked on 3,338 and on 637 searches: median +0.00 at both
   controls, 90th percentile of its size 9.98 and 9.94. No search was left out.
3. `c` 0.589 and `b` 21.65 are inside their ranges.
4. The readings are 1.77 steps apart, on the base; the line is 2.
5. Both controls move the seeds, and theirs are 0.85 of a step apart, on the
   base.
6. The interval of `c` ends at 0.654.
- Rule S: `rho` 1.009 and 1.083, kept at both controls.

**The verdict: step 1 is settled.** The seeds for §13.7 and the tune:

| Coordinate | Was | Seed | Moved by |
|---|---:|---:|---:|
| `TmFallAverage` | 511 | **301** | 2.2 steps |
| `TmFallScore` | 244 | **144** | 2.0 steps |
| `TmFallBase` | 1148 | **2165** | 1.8 steps |
| `TmSettleFrom` | 496 | 496 | – |
| `TmSettleTo` | 1879 | 1879 | – |

These replace three seeds of §13.5's table. No default in the source changes:
the seeds are options of §13.7's replays and of the tune, and the bake is
§13.9's.

**Reported, deciding nothing** (deciding pairing, then the cross-check):
- Basilisk's drops: exact 16.0% and 13.8%, recovered 51.0% and 58.1%, by the
  stand-in 33.0% and 28.1%.
- Reading A with the unrecovered searches beyond every quantile: `c` 0.516 and
  0.584, `b` 30.33 and 35.55.
- The stand-in converted onto Basilisk's own printed shares: `c` 0.942 and
  0.984, `b` 0.26 and −6.25, where an exact instrument gives 1 and 11.48. That
  is 2.0 and 3.2 steps of the base. §13.15's stop was right, by more than the
  rough figure above.
- §13.6's agreement count: 89.8% and 89.6%.
- By `d2` alone: 0.693 and 0.709.

**Read after the verdict, not frozen** (`tools/results/d1-fit/after_read.py`
ebb86efc…, `after_read.txt` cb09242c…):
- Of the 33.0% taken by the stand-in at `3+0.03`, 29.6 points are at the floor
  at every iteration, under any quantile the rule reads there. 3.4 points are
  at the ceiling at every iteration, and reading A's upper quantile is taken
  among the top 7.3%. So reading A is the engine's own at the onset and partly
  the stand-in's at the top.
- **Where the seeds put the factor,** on Basilisk's own drops: it leaves its
  floor at a weighted drop of 61.0 and meets its ceiling at 256.6. At `3+0.03`
  it is at its floor on 76.4% of searches and at its ceiling on 7.0%. Today
  that is 72.5% and 11.4%, and the donor's by the stand-in is 74.4% and 7.3%.
  At `10+0.1`: 81.9% and 5.0%, today 77.9% and 8.3%, the donor 75.1% and 6.1%.

**What it says.**
- **The gain is settled.** `c` is 0.59 by both readings and 0.63 at the other
  control. The factor's weights were about 1.7 times too large for Basilisk's
  scores; §13.2's "about two" was high.
- **The base is where the stand-in matters.** Reading A puts it at 26.6 and
  reading B at 16.7, close to the line. The seed is their mean, 0.9 of a step
  from either: about two points of floor share each way.
- **Scores move more between moves than within a search,** against the
  donor's: the ratio by `d2` alone is 0.69, not 0.59. One `c` keeps the
  donor's ratio of the two weights. The tune holds both, and `TmFallScore`
  rising alone would be this. A note for §13.8's fitted-constant analysis.
- The retry stands: a donor that prints its factor, if the tune's gradient on
  a re-seeded constant points back past the familywise line.

**Calibration against the freeze.**
- Held: the recovery passes, its 90th percentile 9.98; reading B is §13.15's
  0.592 exactly; the mean's `c` 0.589 and `b` 21.65; stops 4, 5 and 6 quiet,
  the base nearest to stop 4; the stand-in's own error (0.942 and 0.26); the
  ratio by `d2` (0.693); the read ends with seeds, given 0.5.
- **Missed:** "under 5% has no unclamped iteration (0.6)": 33.0%. Most
  searches are at the floor at every iteration, and only the ceiling's were
  counted. It cost nothing at `3+0.03`, where the rule reads no quantile under
  the onset.
- **Missed:** "reading A's `c` is above reading B's (0.75)": 0.587 against
  0.592 at `3+0.03`; it held at `10+0.1`. And "`b` higher by 3 to 9 (0.55)":
  9.93.
- **What the model had wrong:** the engine's own factor was expected to
  steepen the line. It moved the onset and left the slope where it was.

### 13.17 Steps 2 and 3: the replays (2026-12-17)

**The binary.** The recordings' binary (017D811C…, `16bcef3`) predates §13.4:
it has no `TmFallBase`, `TmFallMost` or `TmSettle*`, and its `TmFallAverage`
floor is 100. The replays use the Tune build of `fc81bba`:
`./tools/build_test.ps1 -Suffix d1-fit -Flavor Tune`, a clean tree, PEXT, PGO.
`bench 13` is 3,175,461 at `TmForm` 0 and 1, and it advertises all ten
coordinates with §13.4's ranges. The copy measured is
`tools/results/d1-fit/replay/basilisk-d1-fit-tune.exe`, SHA-256 9bba3c8b….

**The reader.** `clock_replay.py` gains two reads, `level` and `acts`, with
§13.7's rules. Both resample by game 1,000 times (seed 1). Each has tests, and
seven faults were planted in a copy, each caught. The last, own moves 1–20
ignored, was caught only after a test whose later moves differ was added. The
factor's limits stay the literals 0.576 and 1.728. Under another `TmFallMost`,
step 3's floor and ceiling shares are not the factor's, and neither read uses
them.

**The replay.** BAS-M36's games, `tools/results/c9-frontier/games.pgn`
(af1831d1…), Basilisk's side, 4,090 searches in 60 games, `TmForm` 1, Hash 64.
Each game's start FEN carries move counters reset to 1, as its runner wrote
them, and every run of a batch replays the same FEN, so the counters cancel.
`clock_replay.py` refuses runs whose searches or clocks differ.

**The dry run** (two games, `replay/dryrun/`). Each run wrote 75 rows. The wire
is live: `TmOptMult` 50 spends 0.554 of the reference on own moves 1–20, and
`TmFallBase` 5000 takes the floor share from 48% to 40%. Two games give no
level: 0.856, 0.749 and 0.961 at 100, 115 and 130, not monotone.

**Step 2, the batch.** Four runs at once: the reference at the cleared vector
(511, 244, 1148, `TmOptMult` 100), and §13.16's seeds (301, 144, 2165) at
`TmOptMult` 100, 115 and 130. The others are at §13.5's seeds. Read by
`clock_replay.py level`.

**Prediction for step 2, frozen 2026-12-17 before the batch.** Exposure: the
dry run above.
- The new seeds spend less than the reference on own moves 1–20 at
  `TmOptMult` 100, between 0.85 and 0.97 (0.75). The factor reaches its
  ceiling less often under them (§13.16: 7.0% of searches against 11.4%), and
  the ceiling held 27% of the time (§13.2).
- The three ratios rise with `TmOptMult` (0.9).
- **L 120, 80% band [110, 135]**; above 100 (0.9); no stop (0.95).

**Step 2, the read (2026-12-17).** The four runs ran together on an idle host
(0.24 busy cores before the start). Each wrote 4,090 rows, every game done.
Outputs are in the ignored `tools/results/d1-fit/replay/step2/`: `ref.jsonl`
d57854d4…, `m100.jsonl` 310f1271…, `m115.jsonl` f6f46173…, `m130.jsonl`
fca78609…, `level.json` f969d14a…, and `compare.txt` c0cd9c24…, which holds
every band.

| `TmOptMult` | Own moves 1–20 | 1–10 | 11–20 | 21–40 | 41–60 | 61+ | All | Floor; ceiling |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 100 | **0.901** | 0.877 | 0.928 | 0.953 | 0.901 | 1.068 | 0.923 | 72.7%; 12.6% |
| 115 | **1.027** | 1.015 | 1.040 | 1.097 | 1.023 | 1.177 | 1.054 | 72.7%; 13.2% |
| 130 | **1.092** | 1.078 | 1.108 | 1.176 | 1.131 | 1.228 | 1.128 | 73.4%; 13.3% |

Each figure is the time spent over the reference's on the same searches.

**L is 110** (interpolated 111.8, between 100 and 115; not extrapolated; the
three rise). It is inside 80 to 150, so there is no stop. L is the tune's seed
for `TmOptMult`, and step 3 is read at it.
- **What it says.** At the cleared level, the new seeds spend 10% less in the
  first twenty moves and 8% less over the game. A tenth more optimum gives it
  back. The share at the floor hardly moves on the replayed games, 72.7%
  against §13.16's 76.4% on Basilisk's own games, because the replay holds
  the head's positions and clocks.
- **Calibration.** Held: 0.901 inside 0.85 to 0.97 (0.75); the three rise
  (0.9); above 100 (0.9); no stop (0.95). L 110 against 120 frozen: inside
  its 80% band, at its lower end.

**Step 3, the batch.** BAS-M36's first 20 games, `--games 20`, 23 runs at
once:
- two at the final seeds: `TmOptMult` 110, `TmFallAverage` 301,
  `TmFallScore` 144, `TmFallBase` 2165, and §13.5's other six;
- one run at each end of each coordinate, two steps from its seed (a step is
  a sixteenth of the range), rounded half up;
- the floor check, `TmOptMult` 50.

| Coordinate | Seed | Less two steps | Plus two steps |
|---|---:|---:|---:|
| `TmOptMult` | 110 | 91 | 129 |
| `TmFallAverage` | 301 | 114 | 489 |
| `TmFallScore` | 144 | 44 | 244 |
| `TmFallBase` | 2165 | 1040 | 3290 |
| `TmFallMost` | 1728 | 1478 | 1978 |
| `TmSettleFrom` | 496 | 396 | 596 |
| `TmSettleTo` | 1879 | 1629 | 2129 |
| `TmChanges` | 223 | 167 | 279 |
| `TmBehind` | 90 | 71 | 109 |
| `TmDeepen` | 50 | 40 | 60 |

Read by `clock_replay.py acts` against the first seed run.

**The dry run stops the batch as specified** (one game, 23 runs at once,
`replay/step3-dryrun/`). Every run wrote its 20 rows and the read ran. One
game gives no width to an interval, so every run "acts", as expected. But the
engines' speeds were uneven:
- 1.03 to 1.60 Mnps across the 23 runs, where step 2's four ran at 2.43 to
  2.46. Twenty-three engines share 16 cores.
- The runs started first were the slowest: both seed runs (1.08, 1.05), the
  floor run and the `TmOptMult` and `TmFallAverage` ends (1.06 to 1.14). The
  rest ran at 1.19 to 1.60.
- A slower run completes fewer iterations at the same time, which lowers its
  depth and moves the settled and instability factors, so its time moves too.
  Against a slow first seed run, nearly every coordinate would act by depth
  alone. **The second seed run cannot catch this:** both seed runs are slow
  together.

§13.7's "every run of a batch at the same time" assumed each run had a core.
Twenty-three runs do not fit on this host, so the batch is not run until the
method is decided. No output of step 3 exists apart from the dry run, and the
prediction below stands as frozen.

**How the batch runs instead** (maintainer, 2026-12-17, before any game of
step 3). Two waves, each run pinned to its own physical core (logical CPU
2k for k = 1 to 15; core 0 left to the host), the engine inheriting the
replayer's affinity:
- wave 1, 14 runs: the first seed run, the floor run, and both ends of
  `TmOptMult`, `TmFallAverage`, `TmFallScore`, `TmFallBase`, `TmFallMost` and
  `TmSettleFrom`;
- wave 2, 9 runs: the second seed run, and both ends of `TmSettleTo`,
  `TmChanges`, `TmBehind` and `TmDeepen`.

Every run is read against the first seed run, so the second seed run's check
now tests whether the waves compare. What §13.7 decides is unchanged.

**Prediction for step 3, frozen 2026-12-17 before the batch.** Exposure: step
2 above.
- The negative checks hold: `TmOptMult` 50 under 0.75 (0.95), and the second
  seed run quiet (0.8).
- `TmOptMult`, `TmFallBase`, `TmChanges` and `TmDeepen` act (0.85 each).
- `TmFallAverage`, `TmSettleFrom` and `TmSettleTo` act (0.7 each).
- `TmFallScore` acts (0.6). `TmFallMost` acts (0.55): with a last move it
  binds only on a collapsing score, and without one, on a game's first
  search, one in about 70.
- `TmBehind` acts (0.45). Self-play clocks stay close, and two steps move the
  cut by a fifth.
- Eight or more act (0.6); all ten (0.25).

**Step 3, the read (2026-12-17).** Both waves ran on an idle host, each
run pinned to its own physical core. The dry run showed the pinning reaches
the engine (its affinity read 0x40 under a mask of 0x40). Every run wrote
1,366 rows, every game done. Outputs are in the ignored
`tools/results/d1-fit/replay/step3/`: `s1.jsonl` 2aed84a4…, `s2.jsonl`
9813a520…, `mult50.jsonl` fc892b9d…, `acts.json` f8100760…, and one file a
run. Speeds: wave 1 at 2.09 to 2.24 Mnps, wave 2 at 2.33 to 2.40.

Read by `clock_replay.py acts` against the first seed run: time over all
moves, and mean completed depth, each with its 95% interval resampled by game.

| Coordinate | Less two steps: time; depth | Plus two steps: time; depth | Acts |
|---|---|---|---|
| `TmOptMult` | 0.891 [0.845, 0.938]; −1.31 [−2.35, −0.52] | 1.118 [1.057, 1.181]; +0.86 [+0.52, +1.28] | yes |
| `TmFallAverage` | 0.946 [0.900, 0.991]; −0.28 [−1.01, +0.39] | 1.046 [0.999, 1.095]; −0.01 | yes |
| `TmFallScore` | 1.015 [0.968, 1.062]; −0.24 | 1.003 [0.946, 1.062]; −0.06 | **no** |
| `TmFallBase` | 1.012 [0.969, 1.059]; −0.58 [−1.80, +0.32] | 1.023 [0.964, 1.089]; +0.29 [−0.02, +0.56] | **no** |
| `TmFallMost` | 0.987 [0.941, 1.030]; −0.00 | 1.070 [1.017, 1.128]; +0.10 | yes |
| `TmSettleFrom` | 1.038 [0.983, 1.094]; −0.17 | 1.029 [0.989, 1.069]; −0.24 | **no** |
| `TmSettleTo` (wave 2) | 1.033 [0.971, 1.097]; +0.24 [−0.08, +0.52] | 1.029 [0.986, 1.074]; +0.47 [+0.02, +0.90] | yes, by depth |
| `TmChanges` (wave 2) | 0.966 [0.923, 1.007]; +0.38 [+0.10, +0.69] | 1.026 [0.972, 1.087]; +0.20 | yes, by depth |
| `TmBehind` (wave 2) | 1.003 [0.947, 1.059]; +0.46 [+0.21, +0.71] | 1.006 [0.959, 1.067]; −0.06 | yes, by depth |
| `TmDeepen` (wave 2) | 1.001 [0.954, 1.062]; +1.17 [+0.63, +1.76] | 1.064 [1.021, 1.113]; +0.20 | yes |

**The checks held.** `TmOptMult` 50 spends 0.579 [0.560, 0.601], under 0.75.
The second seed run is quiet: 1.005 [0.951, 1.066] in time, +0.12
[−0.34, +0.54] in depth.

**The verdict, by §13.7 as written:** seven coordinates act and stay on the
surface: `TmOptMult` (seed 110), `TmFallAverage` (301), `TmFallMost` (1728),
`TmSettleTo` (1879), `TmChanges` (223), `TmBehind` (90) and `TmDeepen` (50).
Three act at neither end and leave it at their seeds: **`TmFallScore` 144,
`TmFallBase` 2165 and `TmSettleFrom` 496**.

**A confound in the waves, reported, not deciding.** The second wave's
engines ran about 6% faster, with nine cores busy against fourteen, so they
searched deeper. `TmSettleTo`, `TmChanges` and `TmBehind` act by depth alone,
and all with the sign that speed gives. Read against wave 2's own seed run
(`acts-wave2-own-seed.json` c317bfdd…), only `TmDeepen` acts: the other three
read +0.12 to +0.35 in depth with intervals across zero, and time within
[0.915, 1.083]. Their "acts" therefore rests on a comparison between waves
that the second seed run passed (+0.12) but does not prove. The confound can
only make a coordinate look live, so it errs toward keeping coordinates on
the surface. §13.3 prices that: a tune's error on one coordinate hardly
grows with their number. The verdict stands, and §13.11 should know that
these three are unproven, not shown dead.

Twenty runs with two tests each carry about two false "acts" at a true zero.
The step shows wiring and direction, as §13.7 says, and no more.

**What it says.**
- The falling factor's base and in-search weight move nothing measurable at
  two steps, on 20 games. Step 1 placed both. Leaving them at their converted
  seeds keeps that placement, and the tune does not walk them.
- `TmFallMost` acts through its upper end (1.070): a game's first search, and
  a collapsing score, buy time.
- `TmDeepen` acts by depth at its lower end (+1.17 at 40): fewer held
  iterations, deeper searches.

**Calibration against the freeze.**
- Held: both checks (0.95 and 0.8); `TmOptMult` and `TmDeepen` act (0.85
  each); `TmFallAverage` and `TmSettleTo` act (0.7 each); `TmFallMost` acts
  (0.55); `TmBehind` acts (0.45), though only across waves.
- Missed: `TmFallBase` (0.85) and `TmSettleFrom` (0.7) do not act;
  `TmFallScore` does not act (0.6); "eight or more act" (0.6): seven.
- `TmChanges` acts (0.85), only across waves. Its time at the lower end,
  0.966 [0.923, 1.007], just reaches 1.
- **What the model had wrong:** two steps of the falling factor's base and
  in-search weight were expected to move time on 20 games. Under the new
  seeds the factor sits at its floor on about three searches in four, and
  two steps of either barely move that share.

**§13.7 is done.** The surface for §13.11 has seven coordinates, at
`TmOptMult` 110 and the other seeds above; three constants are held at their
seeds. §13.11 is next: the tune's shape on colosseum-cli 0.6.0, with
§13.14's items for it.

### 13.18 Amendment 4: the tune's shape, its surface and its launchers (2026-12-18)

Research, zero games. It settles what §13.11 owes, with §13.14's items 2 to
6. Step 1's seeds, L and §13.17's verdict stand, and §13.9's acceptance is
applied as frozen. Scripts and outputs are in the ignored
`tools/results/d1-fit/shape/` (`first_search.py` f3a71d0f…,
`first_search.txt` f6db2650…, `schedule.py` 138993fc…, `schedule.txt`
88706f88…, `d1.draft.tune.toml` 0e27934c…, `plan.txt` 300913d0…), run with
`.venv/Scripts/python.exe` from the repository root. Rarog was read at
`8085987`, as §13.14 read it: its card and its clock surface's files, as data.

**In one paragraph.** The runner is the one §13.1 waited for. The tune is
rule 7c's shape, unchanged, on its overlapped `spsa`: seven coordinates, 30
games an iteration on 15 slots, read first at 2,000 iterations (60,000 games,
about 10.4 hours), and run on by the rule if that read is live. Theta goes to
§13.9's gate in the same queue, with no hand between. No engine source
changes before the bake: the tune's binary is the replays'.

**Decisions (maintainer, 2026-12-18).**
1. **The start is not measured in games** (§13.14 item 4). The tune starts
   from §13.17's seeds.
   - *The question:* a match of the seeds against the donor's vector (511,
     244, 1148, `TmOptMult` 100), both at `TmForm` 1, before the tune. No game
     has compared them, and BAS-S73's +5.7 was read on 0.5.0, whose games are
     not comparable (D.0).
   - *Its cost:* 2,000 games, about 25 minutes, resolve ±8.6 Elo; 6,000,
     about 70 minutes, ±5.0. Each needs a ledger entry and a launcher mode.
   - *Why not:* the two vectors spend the same on own moves 1–20 by L's
     construction. At or past the donor's values of the two held constants step 3
     read no change (`TmFallScore` 244: time 1.003 [0.946, 1.062];
     `TmFallBase` 1040: 1.012 [0.969, 1.059]). The plausible difference is
     within about 3 Elo, which neither match resolves.
   - *What still reads the start:* §13.9 gates the seeds once if theta fails,
     and a gradient on `TmFallAverage` pointing back to 511 past the
     familywise line is §13.13's falsifier.
   - *The risk accepted:* a mis-seed of 5 to 9 Elo that still clears the gate
     against the head's clock stays unseen until §13.12's refit.
2. **A live read runs on.** The stop is rule 7c's, as PLAN writes it: quiet
   at a checkpoint stops the tune, and live plays the next 1,000 iterations,
   to the ceiling of 6,000. §13.8's night is the tune's expected length (a
   quiet read at 2,000, 0.8 below), not its limit: each further 1,000 costs
   about 5.2 hours, and the ceiling about 31 hours in all.

**1. The runner: it is the faster one.** §13.11's fallback clause does not
fire. The schedule it names is chosen all the same, on its own argument
(part 2).
- **The mode exists in 0.6.0 and not before.** The pinned binary (SHA-256
  8d24e00e…, `colosseum.pin.json`) lists `--overlap` under `spsa`: the next
  iterations' games start while one is still playing, "so no slot waits for
  an iteration's slowest game", and a new tune takes overlap 1 when an
  iteration has at least twice as many games as there are slots. `spsa plan`
  on this surface reports overlap 1, two iterations in flight (`plan.txt`).
  The 0.5.0 binary left in `tools/bin`, the SMT prototype, lists no such
  option.
- **Measured here.** D.0's smoke tune ran 1,800 games in 1,124 seconds, by
  the runner's own record: **5,767 games an hour**, overlap 1, no fault. On
  0.5.0 the same surface's tune (C.6.4) took 12.28 hours for 60,000 games,
  4,886 an hour, and B.6.7's 12.21 hours. **The ratio is 1.18.** It rests on
  60 iterations of another head. Rarog's card gives about 11 hours to its
  first checkpoint on 0.6.0, which is 5,450 an hour.
- **The read is unchanged.** Iteration k's arms stand on the centres after
  k − 1 updates, and the tuner still draws every sign, so z keeps its exact
  null. D.0 read the 60-iteration overlapped tune with `spsa read` and with
  `spsa_read.py`.
- **What it buys:** 60,000 games in about 10.4 hours where the old runner
  took 12.2, so the gate fits behind the tune in one night.

**2. The shape.** Rule 7c's production shape, the one `spsa_colosseum.ps1`
enforces, with nothing lifted.

| | |
|---|---|
| Iterations | ceiling 6,000; first read at 2,000, then every 1,000 |
| Games | 30 an iteration, 15 slots, overlap automatic, which resolves to 1 |
| Perturbation | twice the generator's step where the seed has the room; c at iteration k is c0 × k^−0.102 |
| Gain | a at iteration k is a0 / (600 + k)^0.601, with a/c² 0.00155 at 6,000 (`r_end`) |
| Read | at each checkpoint, the last 1,000 iterations, by `spsa_read.py` |
| Line | any \|z\| past 2.68 (familywise 5% for 7), or Σz² − 7 of 7.48 or more: live |
| Stop | quiet, or the ceiling, or the maintainer's `STOP` file at a checkpoint |
| Theta | that checkpoint's rounded centres, all seven, as `theta-<k>.txt` |

- **Theta is never** a centre between checkpoints, a choice among
  checkpoints, a subset of coordinates, or a run extended after its stop
  (§13.8). A rail or a fault stops the tune with no theta.
- **The overlap is the runner's automatic one.** The launcher passes no
  `-Overlap`, and the wrapper then requires the resolved value to be the
  smallest that keeps the slots full. For 30 games on 15 slots that is 1. A
  larger one would add no pace, since the slots are already full, and would
  put each iteration's arms one more update behind the centres.
- **Why this schedule and not one declared for 2,000.** Held at 2,000 it
  carries a convergence of 0.92 (`schedule.txt`, by
  `analysis/b56_spsa_method_2026-11-12.md` §5's measure), 1.20 at 3,000 and
  1.85 at the ceiling. A coordinate one step from its optimum, at a curvature
  of 1 Elo a step squared, has 40% of the distance left at 2,000. A live read
  can continue only on a schedule declared to the ceiling.
- **Per coordinate** (`schedule.txt`; the runner's own `plan.txt` agrees on
  the first and last values):

| Coordinate | Seed | Range | Step | c: first; at 2,000; at 6,000 | a: first; at 2,000 | Dead walk by 2,000 |
|---|---:|---|---:|---|---|---:|
| `TmOptMult` | 110 | 50–200 | 9 | 18; 8.3; 7.4 | 0.359; 0.149 | 3.3 |
| `TmFallAverage` | 301 | 0–1500 | 94 | 188; 86.6; 77.4 | 39.2; 16.3 | 35 |
| `TmFallMost` | 1728 | 1000–3000 | 125 | 250; 115; 103 | 69.3; 28.7 | 46 |
| `TmSettleTo` | 1879 | 900–2900 | 125 | 250; 115; 103 | 69.3; 28.7 | 46 |
| `TmChanges` | 223 | 50–500 | 28 | 56; 25.8; 23.1 | 3.48; 1.44 | 10 |
| `TmBehind` | 90 | 0–**100** | 6 | 10; 4.6; 4.1 | 0.111; 0.046 | 1.9 |
| `TmDeepen` | 50 | 20–100 | 5 | 10; 4.6; 4.1 | 0.111; 0.046 | 1.9 |

- **The walk.** A centre moves a × D / c an iteration, D the plus arm's wins
  less its losses (checked on D.0's tune). D's spread is 3.2 (C.6.4's and
  C.8.6's journals), so a coordinate with no gradient stands 0.37 of a step
  from its seed at 2,000, one standard deviation. A full step is then 2.7 of
  them: about 1 in 150.
- **What a read can see.** Over a window of 1,000 the line needs a mean 3.1
  Elo between a coordinate's two arms, and a z of 2 needs 2.3. Over the whole
  2,000 they need 2.2 and 1.7. A gradient of 1 Elo a step moves a centre 0.92
  of a step by 2,000.
- **Length.** 10.4 hours to the first read; the gate after it runs 1.0 hour
  at a true zero and 2.0 at its cap (§13.9).

**3. The surface.** Seven coordinates, at §13.17's seeds and §13.4's ranges,
but for `TmBehind`'s upper end. The step is the generator's, a sixteenth of
the range, and the table above carries it.

- **The three unproven coordinates stay** (`TmSettleTo`, `TmChanges`,
  `TmBehind`). *The rule:* a coordinate leaves the surface only on a read
  that could have seen it and saw nothing at either end. A read that can only
  err toward "live" removes nothing. *The reason* is what each error costs. A
  dead coordinate costs the other six almost nothing (§13.3: 0.86 Elo of
  error at 8 coordinates, 0.92 at 170), and its own walk, 0.37 of a step,
  changes no game. A live coordinate left off keeps the donor's value and
  loses what it holds. Each of the three is wired by §13.4's tests.
  `TmChanges` scales the factor that directs the most time (38.1% of the
  variance, §13.2), and its lower end read 0.966 [0.923, 1.007]. A quiet z
  does not show any of them dead, and before the bake their movement is
  called a walk unless its whole-run z reaches 2. A pinned re-read in one
  wave would take minutes and is not owed: neither outcome removes one.
- **§13.14 item 2: `TmBehind`'s range ends at 100.** The cut's scale is
  1 − `TmBehind`/100 × share, and the share, (other − own) / (1 + own +
  other), is always under 1. At 100 or below the scale is above zero for
  every pair of clocks. Above 100 the cut passes the whole optimum and the
  1 ms floor makes the move.
  - Under 0–150 the first arms reach 108, where a clock a twenty-sixth of
    the opponent's is already enough. Those games would read the floor, not
    the cut.
  - An audit against 100 could only clip one coordinate of a theta that
    §13.8 takes whole. The range decides it instead, and no audit is owed.
  - *Cost:* the seed has 1.67 steps of room, so its perturbation is 10, not
    18, and its convergence at 2,000 is 0.64, not 0.92. Its centre starts
    within a perturbation of the bound. An outward z past the line there
    stops the tune by rule 7c's rail with no theta (0.01 below). That stop
    would be a finding: the cut wants to pass the optimum.
  - Only the surface narrows. The header's range becomes 0–100 at the bake.
- **§13.14 item 3: `TmFallMost` keeps its range; its reading changes.**
  Rarog's reading is not Basilisk's. In the seed runs of step 3 a game's
  first search takes 3.7% of the thinking time (152 ms against a later
  median of 33), and later searches at the ceiling take 17.8% and 19.6%, on
  14.6% of searches (`first_search.txt`). The first search is about a sixth
  of what the coordinate governs, not most of it.
  - The replay's games are Basilisk's against a stronger engine, where
    scores fall more often. On its own games the ceiling is rarer (7.0% of
    searches, §13.16), so the first search's part is larger there, perhaps a
    third. That is an estimate, not a measurement.
  - **The reading:** a move of `TmFallMost` is two things at once, a falling
    score's time and the first move's. Before the bake the gate's games give
    the first search's time over a later move's at theta, and the move is
    not called "a falling score buys more" without it.
  - Parting the two would be a new constant and a form of Basilisk's own. It
    is a candidate for §13.12, not for this tune.
- **§13.14 item 5: `TmOptMult` alone carries the level; every budget
  constant is named fixed.** They are literals of §8, not options.

  | Class | Constants | Why fixed |
  |---|---|---|
  | A slope across controls | `control_scale`'s 0.3272 and −0.4141; the optimum's 0.00033554; the maximum's 3.0608 | at one control a slope and its offset are one number, and where a tune stopped on their line would set every other control unplayed |
  | The shape over the ply | 0.012112, 0.0029869, 3.22713, 0.46866 | identifiable in a game, and held: see below |
  | Dead at this control | the cap 0.004905; the share 0.19404 × own / left | neither binds at `3+0.03`: on clocks from 40 ms to 3.6 s and plies to 396 the share's cap is never under 1.6 times the optimum |
  | The maximum | 6.873, 3.3744, 3.1441, 12.352, 0.8097, `TmMaxMult` | binds on 3.6% of searches (§13.2) |
  | A regime | the horizon 50, and 0.05 × own under one second | acts only under a second; fitted here it reaches no longer clock |
  | Not played | the ponder 1.25 | no game ponders |

  - **§13.5 was too coarse on one point.** It held the whole formula as "not
    identifiable at one control". The slopes are not. The growth with the ply
    is: it varies inside every game.
  - **Why the shape over the ply stays held all the same.**
    - Opening it is an engine step, with §13.4's kind of tests, and a new
      read of what acts, before any tune: a day, and a second binary.
    - `TmOptMult` already moves earlier against later: a higher level spends
      the base sooner. What it cannot change is how the share grows with the
      ply.
    - The evidence that the growth is misfit is Rarog's, on another engine's
      seeds (+17.6 ± 6.1 for three budget constants on 0.5.0), and 0.6.0's
      move counters took a third to a half of that by themselves. Basilisk's
      own figure, 0.69 of the base after twenty moves against 0.74 to 0.81,
      is from 0.5.0 too.
    - Decision 6 of §13.1 holds these constants for now.
  - **What reads it at no cost:** §13.9 item 2's census on the gate's games
    gives the base spent after 20 and 40 moves at theta, on 0.6.0.
  - **Trigger:** theta's `TmOptMult` a full step or more above 110, with the
    base spent after twenty moves still under 0.74. The three constants of
    the growth are then §13.12's first candidate, or sooner at the
    maintainer's word.
  - **The counter-argument** is RAR-R50's size. If Basilisk's budget is as
    misfit as Rarog's was, this tune leaves most of the clock's gain
    unfitted, and the level will show it by moving up.

**4. Specification for implementation.** Nothing here is built by this
amendment. No file under `src/` changes.

*The binary.* `tools/test_engines/basilisk-d1-fit-pext-tune-pgo.exe`, SHA-256
9bba3c8b…, the clean PGO Tune build of `fc81bba`, `bench 13` 3,175,461, with
its manifest. `git diff fc81bba -- src/` is empty at this amendment. The
launcher pins the hash, the revision and the bench, and refuses another.

*The surface file,* `tools/spsa_configs/d1_surface.txt`, one option a line.
A surface line is a name, its seed and its range. `SET` holds an option at a
value off the header's default, on both arms. `FIXED` holds one at the
header's default.

```
TmOptMult      110    50   200
TmFallAverage  301     0  1500
TmFallMost    1728  1000  3000
TmSettleTo    1879   900  2900
TmChanges      223    50   500
TmBehind        90     0   100
TmDeepen        50    20   100
SET   TmForm         1
SET   TmFallScore  144
SET   TmFallBase  2165
FIXED TmSettleFrom
FIXED TmMaxMult
FIXED TmStability
FIXED TmScoreDropThr
FIXED TmScoreDropDiv
FIXED TmEffortHi
FIXED TmEffortLo
FIXED TmEffortHiMult
FIXED TmEffortLoMult
FIXED TmInstability
```

Each `SET` and `FIXED` line carries its reason as a comment: the clock under
fit; held at its seed by §13.17 (three); the maximum (§13.5); the head's
clock, unread at `TmForm` 1 and deleted after the gate (eight).

*The generator,* `generate_spsa_surface.py --rule7c d1`:
- **The check, as Rarog's:** every line of `src/search_params.h` whose option
  name begins `Tm`, of any kind, is in the file exactly once. It fails naming
  an option that is unclassified, unknown or listed twice. The literals of
  part 3's table are not options and no check can see them; this section
  names them.
- It also fails on a seed outside its range, a range outside the header's, a
  `SET` value outside the header's range or equal to its default, and a
  `FIXED` name with a value.
- It writes `tools/spsa_configs/colosseum/d1.rule7c.tune.toml` (rule 7c's
  graded perturbation, from the file's seeds and ranges) and `d1.run.toml`,
  which extends `spsa-tune.toml` and sets `option` to `Hash=64`, `Threads=1`
  and the three `SET` lines. Its room report names `TmBehind`, 1.67 steps.
- `--rule7c d1 --ceiling 6000 --check` fails when either committed file
  differs from a fresh render.
- **Tests,** in `tools/diag/test_spsa_surface.py`: the surface is these seven
  at these seeds and ranges; the tune file's `c_end` values are part 2's;
  the run file's options are the three; and one planted fault for each
  refusal above, each caught. `test_the_second_clock_stays_off_every_surface`
  names six clock lines and has failed since §13.4 added four. It is
  corrected to the table's ten in its own commit, before the surface's
  (`agents/implementation.md`, *Code and commits*).

*The tune wrapper,* `spsa_colosseum.ps1`: a `-RunFile` parameter (default
`search.run.toml`). Every option the run file sets must be advertised by the
engine, and the dry run's resolved engine options must equal the run file's
list. Guard-suite cases: the generated run file passes; one without
`TmForm=1` is refused by the launcher; an option the engine does not
advertise is refused by the wrapper.

*The gate's run file,* `tools/colosseum/sprt-notworse.toml`: it extends
`sprt-default.toml` with `elo0 = -10` and `elo1 = 0`. `colosseum.ps1` takes
`-Bracket notworse`, and its README gains the row.
- **A gap found:** the wrapper checks an SPRT's model and cap in the resolved
  configuration and not its bounds, α or β. It checks all four against the
  bracket from now on, for every bracket, with a guard-suite case in which a
  run file of other bounds under that name is refused.

*The launcher,* `tools/run_d1_fit.py` (Python, on the pattern of
`run_d1_form.py`), each run with `--dry-run`. A finished run is never
extended or replaced; an interrupted one resumes by the same command.

| `--run` | What it plays | Refuses unless |
|---|---|---|
| `ends` | 16 matches at `3+0.03`: each coordinate at each end of its range against the seeds, 30 games each; then the corner that spends most and the one that spends least, 100 games each | – |
| `tune-smoke` | 60 iterations with `-AllowShortRun`, on a temporary surface generated for a ceiling of 60 | – |
| `wire` | the two proofs below | – |
| `tune` | the registered tune | `ends`, `tune-smoke` and `wire` passed on this binary and surface |
| `gate` | §13.9 item 1: arm A `TmForm=1`, the `SET` lines and theta; arm B the defaults | guard 1 |
| `gate-seeds` | the same gate with the seeds in theta's place | guard 2 says H0 |
| `queue` | `tune`, then `gate`, then `gate-seeds` if owed | each guard in turn |
| `beside` | §13.9 items 2 to 4 | an adoption is recorded |

- **`ends` passes** when every game ends by the rules of chess, with no
  crash, illegal move or time loss by either side, and the wrapper's recount
  agrees. Both arms carry `TmForm=1` and the `SET` lines. The corner that
  spends most is `TmOptMult` 200, `TmFallAverage` 1500, `TmFallMost` 3000,
  `TmSettleTo` 2900, `TmChanges` 500, `TmBehind` 0 and `TmDeepen` 100; the
  other is the opposite ends. A time loss at an end stops for research on
  that range.
- **`tune-smoke` passes** on zero faults, the reader's verdict at its
  checkpoint, no arm clamped at a bound on any iteration, and resolved engine
  options equal to the run file's.
- **`wire`, the live proofs** (an absurd value must move the numbers):
  - *the gate's path:* 30 pairs, arm A the seeds with `TmOptMult` 50, arm B
    the seeds. Arm A's time on own moves 1–20 must be under 0.75 of arm B's,
    from the PGN's clocks (§13.7 read 0.579).
  - *the tune's path:* a 20-iteration smoke tune from a temporary surface
    file in which `TmOptMult` is a `SET` line at 50. Its time on own moves
    1–20 must be under 0.75 of `tune-smoke`'s.
  - If no census tool gives time by own move number from a PGN, that read is
    added with its test.
- **Guard 1, the tune to the gate.** It proceeds only when the last recorded
  read's verdict is `STOP_QUIET`, `STOP_CEILING` or `STOP_MAINTAINER`, the
  wrapper exited 0, `theta-<k>.txt` exists for that read's checkpoint, and it
  holds exactly the seven names, each a whole number inside its range. It
  halts on `STOP_RAIL`, `FAULT`, a paused or interrupted run, a missing or
  partial theta, or a value outside a range. It writes theta's SHA-256 into
  the gate's manifest before the first game.
- **Guard 2, the gate onward.** Read from the run's durable result, never
  from an exit code alone. H1, or the cap without a decision: `ADOPT theta`,
  and the queue ends. H0: `gate-seeds` runs. A crash, illegal move or time
  loss by arm A, an infrastructure fault, or an unfinished run: halt (§13.9
  item 5).
- **Guard 3, the seeds' gate.** H1 or the cap: `ADOPT seeds`. H0: `RETURN TO
  RESEARCH`. Faults as guard 2.
- The queue writes one line, `queue-verdict.txt`: the step it ended at and
  why.
- **The guards are tested on synthetic results before any unattended run**
  (`tools/diag/test_run_d1_fit.py`), from fixture directories shaped as the
  runner writes them, with no engine:
  - the tune: a quiet stop, a ceiling stop and the maintainer's stop
    (proceed); a rail, a fault, a pause, a theta short of a name, a theta
    past a range (halt);
  - the gate, both signs: H1 with a positive estimate and H0 with a negative
    one; the cap with an estimate of each sign (both adopt, as §13.9 says); a
    time loss by arm A; a killed run's lone crash record; an unfinished
    directory;
  - arm A's options, built from a theta fixture, are exactly `TmForm=1`, the
    two `SET` values and the seven; arm B's are empty;
  - **planted faults, each caught:** H0 read as an adoption; the cap read as
    H0; the arms exchanged; a `SET` line dropped from arm A; the gate started
    after a rail; `gate-seeds` started after H1.

*Registration,* before the first game of each (the ledger, by
`agents/records.md`): the tune, and the gate with its seeds' leg.
- The tune's entry names the surface file and the generated files with their
  hashes, the binary, 15 slots, 30 games, the overlap as the runner
  resolved it (automatic, 1), the ceiling, `r_end`,
  the checkpoints, the estimator, the seed, and this section's prediction.
- The gate's entry is written before the queue starts and so before theta
  exists. It freezes the bracket, the cap, the seed, the binary, the book and
  the arms' rule; theta's hash is the launcher's line in the manifest. This
  is the one place §13.9's "with its hashes" is met by the launcher, and an
  unattended queue is why.

*The hand-over.* One command, in the maintainer's console:
`.venv/Scripts/python.exe tools/run_d1_fit.py --run queue`.
- **Windows Update is paused first, for seven days:** the tune may run 31
  hours, and a restart after active hours kills a run.
- No other pinned harness runs meanwhile, Rarog's included.
- A file named `STOP` in the tune's directory stops it at its next
  checkpoint, and the queue gates that checkpoint's theta.
- The three smokes load the host for about 45 minutes. They are asked for
  and run on an idle host before the hand-over.

*Before the bake,* §13.8's analysis, with part 3's two readings. §13.9's
"the ten defaults become theta" reads: theta's seven and the three held
seeds, 144, 2165 and 496.

**5. Prediction, frozen 2026-12-18.** Exposure: §13.15 to §13.17; D.0's smoke
tune, on another surface; Rarog's card and its own prediction (+9 at
`3+0.03`), with no result of its tune. No game of this tune, its smokes or
its gate has been seen. §13.13 stands as frozen and is scored beside this.

- **The read.** Quiet at 2,000 (0.80); stopped by 3,000 (0.93). A fault at a
  checkpoint, from a time loss in a perturbed arm (0.05). A rail (0.01).
  2,000 iterations take 10 to 11.5 hours (0.8).
- **A full step from its seed at the stop:**

  | `TmOptMult` | `TmChanges` | `TmDeepen` | `TmFallMost` | `TmFallAverage` | `TmSettleTo` | `TmBehind` |
  |---:|---:|---:|---:|---:|---:|---:|
  | 0.30 | 0.20 | 0.20 | 0.15 | 0.12 | 0.10 | 0.05 |

  None moves a full step (0.30); exactly one (0.40); two or more (0.30).
- **`TmOptMult` lands at 114,** 80% interval [104, 124]; above 110 (0.65); a
  full step up (0.25), down (0.05). `TmChanges`, if it moves, moves down
  (0.6): Basilisk's root changes its move more often than the donor's.
- **Near a bound** (a centre within one perturbation of it at the stop): none
  (0.94). The likeliest is `TmBehind` at 100 (0.04).
- **The whole run's z** passes 2.68 for some coordinate (0.30), most likely
  `TmOptMult`. `TmFallAverage`'s points back to 511 past the line (0.04).
- **Theta over the seeds: +1.5 Elo,** 80% interval [−1.5, +5]; nothing
  measurable (0.4).
- **The gate,** given a theta: adopts (0.93), as H1 before the cap (0.90) or
  at the cap (0.03); H0 (0.07). Its estimate at the stop **+6 Elo**, 80%
  interval [−3, +15]. The queue ends with theta adopted and no hand (0.87),
  or with the seeds adopted after an H0 (0.03).
- **Most likely failure:** the movement is the tune's own walk, no whole-run
  z reaching 2 (0.4), and the values are Basilisk's by that walk alone.
  Next: a time loss stops the tune at its first checkpoint with no theta.
- **Falsifiers:** H0 at the gate; `TmFallAverage` back toward 511 past the
  line; a time loss at a range's end in `ends`.

**What could measure this section's inferences.** The pace: the tune's own
rate. The first search's part of `TmFallMost`, and the base spent after
twenty moves: `clock_census.py` on the gate's games. The three unproven
coordinates: the tune's z, or a pinned replay in one wave.

**READY_FOR_IMPLEMENTATION.** Next: part 4, built and dry-run, then the
smokes, then the hand-over.

### 13.19 Amendment 4's tooling, record (2026-12-18)

Implementation, zero games. Part 4 of §13.18 is built as specified, and no file
under `src/` changed. Registered: BAS-S74 (the tune) and BAS-S75 (the gate with
its seeds' leg).

**Built.**
- `tools/spsa_configs/d1_surface.txt` classes all 20 `Tm` options of the header.
  `generate_spsa_surface.py --rule7c d1` writes the tune file and its run file,
  and `--check` fails when either differs from a fresh render. The `c_end`
  values are part 2's. For a smoke, `--surface` and `--output-dir` name another
  file and place; the committed pair is written at the ceiling of 6,000 alone.
- `spsa_colosseum.ps1 -RunFile`, with the resolved engine options held to the
  file's list. `colosseum.ps1 -Bracket notworse`, and every SPRT's model,
  bounds, α, β and cap held to its bracket.
- `tools/run_d1_fit.py`, and its guards' tests in `tools/diag/test_run_d1_fit.py`.

**Choices the specification left open.**
- *The maintainer's stop.* §13.18 reads `STOP_MAINTAINER` as a recorded read's
  verdict. The reader never records it: it keeps `CONTINUE` and writes that
  checkpoint's theta, and only the wrapper's manifest names the stop. Guard 1
  takes the pair, a `CONTINUE` with its theta beside it, as the wrapper itself
  does when it refuses to go on. A `CONTINUE` with no theta is a pause, and halts.
- *Theta's hash* enters the gate's manifest by a new `-ManifestNote` of
  `colosseum.ps1`.
- *The smokes' passes* carry the hash of the binary and the surface in their
  directory's name, so no pass outlives either.
- *`wire`'s gate leg* plays the gate's own path, an SPRT `[−10, 0]` with a cap of
  30 pairs, and it needs `tune-smoke`'s games. `clock_census.py` already gives
  time by own move on 0.6.0's games, so no read was added.
- *Guard 2* also holds the played bounds, cap and both arms' options to the
  registration, and recounts the PGN. Arm B's time losses halt it past 0.5% of
  the games, the wrapper's own ceiling.
- *Between two runs* the launcher waits up to 30 minutes for an idle host, so a
  short load does not end a night's queue.
- *`beside`* plays arm A and arm B against Stockfish 16 on the same openings, and
  its 4T run at Hash 64, as §10 has it. Its ledger entry is owed after an
  adoption.

**Checks.**
- `test_spsa_surface.py` 39 of 39. Its stale list of clock options was corrected
  first, in its own commit. Each refusal of the generator is tested on a planted
  fault.
- `test_run_d1_fit.py`: 34 whole queues on synthetic run directories of both
  signs, each ending at its stated verdict with its stated runs and arms, and 20
  planted faults, the specification's six among them, each changing at least one.
- The guard suite, 74 of 74: the five brackets, a run file of other bounds and
  one of another α; the tune on its own run file, on one with an unknown option,
  on one without `Threads`; the launcher on a run file that lost `TmForm=1`.
- A copy of the tune wrapper that expected one `SET` line less refused the dry
  run on the resolved options.
- Every mode of the launcher was dry-run. The tune's dry run resolves to overlap
  1 and the run file's five options. Both gates' arms resolve to arm A's ten
  options over an arm B with none.

**A side effect.** `run_a1134_tb_gate.ps1`, finished and closed in BAS-S39, names
a `[−5, 5]` run file without its bracket. The bounds check would now refuse it.
It is not run again, and it is left as it is.

**The smokes passed** the same day, maintainer-run; BAS-S74 holds them.

**The queue ran** that night. BAS-S74 holds the tune, with §13.8's analysis of
the constants, and BAS-S75 the gate, with §13.18 part 3's two readings. Theta is
adopted: 113, 308, 1726, 1884, 204, 91 and 49 in §13.18's order.

**§13.9 is cut** (maintainer 2026-12-19): its item 3, the run at `10+0.1`,
stays, and items 2 and 4 are dropped. BAS-M43's amendment 1 gives each reason
and what had been seen. The census item 2 asked for is read on the gate's games
(BAS-S75).

**Amendment 2 of BAS-M43** adds 1,000 games at 40 moves in 1 s, read for time
losses alone.

**Both are read** the same day (BAS-M43), and nothing holds the adoption: +12.2 ±
7.9 Elo at `10+0.1` and no time loss at `40/1`. §13.9 item 6's two reasons from the
census, no move at half the clock and fewer moves under half a second, are facts
of `3+0.03` and turn round at `10+0.1`. BAS-M43 has the table.

**Next:** the bake and the removal, §13.9's two engine commits.

### 13.20 The bake, the removal, and Rarog's clock beside it (2026-12-19)

**The bake.** Theta and the three held seeds are the defaults, with `TmForm` 1
and `TmBehind` ending at 100. **The removal** is §13.9's list as written. What
it did not foresee:

- *One timed test held the old budget.* `test_engine_threading` asked the won
  ending at `30000+300` to be played within 8 s, about half of the head's
  maximum. The head's clock takes 2.5 s of 15.7 there and this one 6.5 s of
  17.2, and 8.9 s beside a parallel CTest. The bound is now 0.75 of the maximum
  the engine prints, in its own commit before the bake. The position no longer
  reaches the fail-high stop under either clock: both take the same time with
  it off. The test is an upper bound on time and no longer that stop's test.
- *The fitted surface cannot be rendered again* over the new defaults, and its
  launcher refuses to start, as it should. `d1_clock_options.h` keeps the 20
  options as fitted, for the tests of both.
- *`clock_census.py`* reads games against the engine's own clock, and against
  the first one for an engine named by `--first-form`.

**Checks,** on release and Tune builds: `bench 13` 3,175,461 at each commit; 540
of 540 budgets; CTest whole, and on ASan and UBSan after the removal; five of
the gate's games replayed before and after, the same optimum and maximum on
all 343 moves; the two effort counters equal at a fixed depth.

**Rarog's clock, from its stored games** (read live at `8a246f9` on the
maintainer's request; no game played). Rarog ports Stockfish's clock too, from
`feb944e2`, and fitted 23 of its constants in one tune at `3+0.03` (RAR-R51).
Both engines' matches are self-play on colosseum-cli 0.6.0 with one book, Hash
64 and margin 20 ms, 15 games at once here and 14 there, so what a side spends
is comparable. The Elo is not: Basilisk's is against its old clock, and
Rarog's against the port's own seeds.

| | Basilisk, theta | Rarog, theta | Rarog, seeds |
|---|---:|---:|---:|
| `3+0.03`: base spent after 10, 20 and 40 moves | 0.418; 0.760; 1.210 | 0.440; 0.794; 1.235 | 0.376; 0.689; 1.140 |
| Moves begun under 0.5 s | 35% | 44% | 26% |
| Moves that took half the clock or more | 0 | 0.8% | 0 |
| `10+0.1`: base spent after 10, 20 and 40 moves | 0.455; 0.820; 1.299 | 0.478; 0.858; 1.298 | 0.405; 0.742; 1.220 |
| Moves begun under 0.5 s | 22% | 16% | 16% |
| Moves that took half the clock or more | 4.4% | 4.7% | 4.8% |

| Score | `3+0.03` | `10+0.1` | `40/1` |
|---|---:|---:|---:|
| Basilisk, theta against its old clock | +13.8 ± 10.7, first crossing (BAS-S75) | +12.2 ± 7.9 (BAS-M43) | +11.1 ± 13.6 |
| Rarog, theta against its seeds | +10.6 ± 4.8 (RAR-R53) | +1.4 ± 5.6 (RAR-R53) | none |

- **The two fitted clocks spend alike,** Rarog's 4 to 5% more of the base
  over the first twenty moves at both controls.
- **Taking half the clock at `10+0.1` is the form's,** not a fault of this fit:
  Rarog's port does it as often, at its seeds and fitted.
- **No reason to spend earlier.** Rarog gained at `3+0.03` by moving from 0.69 of
  the base after twenty moves to 0.79, and read +1.4 ± 5.6 for the same change at
  `10+0.1`. Basilisk stood at 0.77 before its tune, and the tune, free to raise
  `TmOptMult`, left it.
- Neither port lost a game on time at `40/1`: Basilisk in 1,000 games, Rarog in
  2,000 (RAR-R46, before its fit).

**§9's wall-clock read** passes on this head the same day (BAS-R14). D.1 is
closed.
