# The hand-crafted field survey of 2026-12-16: where each finding goes in Basilisk

On 2026-12-16 the maintainer handed Basilisk Rarog's survey of TCEC Season
30's hand-crafted division (Rarog's `analysis/hce_field_survey_2026-12-16.md`,
read in the live repository at `6674023bea` at the maintainer's request, the
import exception of `agents/research.md`), with a direction: Basilisk tries
these ideas too, to get above Stockfish 16 HCE. The survey reads four
engines, Weiss, Lynx, Clockwork and Sirius, and lists eight findings, F1 to
F8. This packet restates what Basilisk needs from it in Basilisk's own
words, so that no leaf depends on the Rarog repository; sets Basilisk's own
evidence beside each finding; and places each one with its cheapest kill
read, its prior and its gate. Zero games, no engine change.

*2026-12-22:* D.4 was withdrawn before it opened (maintainer), on Rarog's results with
most of these forms. PLAN's D.4 note gives them, and H.1 holds the ideas nobody tried.

## 1. Recommendation

Place the survey's evaluation forms in one new cluster, **D.4**, after D.3
and before Phase E's checkpoint, opened by a zero-game card; send the four
engines to **E.1**, which next reads the aim's meter in the field; refuse
F5 by C.7.2's boundary; take nothing from F7. F2 and the passer item are
already Basilisk's.

The counter-argument is Basilisk's own record since the freeze: a refit
cycle on unchanged forms read −0.5 ± 1.9 (BAS-E71), five relational tables
+1.5 ± 3.1 and not kept for their cost (BAS-E72), and the reference's own
king and passer values gained nothing in Basilisk's search (BAS-E68). The
gap to Stockfish 16 HCE may also close without the evaluation: it was
−15.6 ± 8.0 head to head at the freeze (BAS-M36), and C.10.11's board
(+11.9 ± 4.9, BAS-S71) and D.1's clock came after it. The answer is the
order: every family meets a zero-game kill read before any engine code, so
a wrong prior costs a read in the tools, not a gate.

Lifting C.9's freeze for D.4 is the maintainer's direction of 2026-12-16.
It covers D.4's admitted forms and their fit only; any other strength idea
for the evaluation still goes to Phase H.

## 2. The source and its boundary

| Engine | Read at (the survey's §2) | Licence | For Basilisk |
|---|---|---|---|
| Weiss 2.1-dev | master `c735b8f` (2026-08-13) | GPL-3.0 | ideas only |
| Lynx 1.11.0-dev | main `85f0be30` (2026-12-15) | MIT | ideas only |
| Clockwork | main `4194bd68` (2026-12-09) | AGPL-3.0 | ideas only |
| Sirius 9.0 | main `c2abbc57` (2026-11-26) | none, all rights reserved | ideas only |

- No code, formula, table or constant from Clockwork or Sirius
  (maintainer, 2026-12-16). Weiss's and Lynx's licences would permit more;
  the own-values rule (maintainer, 2026-11-25) and PROCESS's boundary keep
  them at ideas too, so one rule covers all four.
- A source read, where the card needs one, is read-only at these commits,
  then closed before design (PROCESS, *The independence boundary*).
- Every Elo figure below is another engine's own test against its own
  earlier version, mostly at `8+0.08` or `10+0.1`, and in the areas that
  matter here from bases weaker than Stockfish's classical evaluation. It
  orders reads and accepts nothing.
- C.7.2's boundary (maintainer, 2026-12-05) binds every form: each table
  is indexed by a chess relation a person names; no piece-square table is
  selected by the king's square or a zone of king squares; no index, zone
  or grouping comes from a network; game-result labels only.

## 3. What Basilisk already holds

- **The fitting recipe (F2).** `tools/texel/extract.py`'s contract
  (`basilisk-texel-rows-v1`, C.2.1.1) labels by game result alone and only
  games ended by the rules, keeps quiet rows by default, and fills five
  equal material-phase reservoirs by default (`--natural-phase-mix` is the
  exception). The start was C.2.5's read; corpora are Basilisk's own games.
- **Passers graded by their path (F4).** `passer_terms`
  (`src/eval_rb_threats.h`) indexes `PassedPath` by rank, by four path
  classes (unattacked, the queening line free, the block square free,
  none) and by whether the block square is held; the values are fitted.
- **Threats.** `ThreatByMinor` and `ThreatByRook` by the victim's type,
  `ThreatByKing`, `Hanging`, `WeakQueenProtection`, `RestrictedPiece`,
  `ThreatBySafePawn`, `ThreatByPawnPush`, `KnightOnQueen` and
  `SliderOnQueen` (`src/eval_rb_threats.h`). Attackers come in two classes,
  minor and rook; a victim is split only by "weak" (attacked and not
  strongly protected) and by hanging.
- **King danger** (`king_terms`, `src/eval_rb_king.h`): a linear sum of
  inputs (ring attacks, weak ring squares, unsafe checks, an untyped count
  of `blockers_for_king`, the flank attack squared over 64, shelter, flank
  defence, offsets), squared above `kd_threshold`. Its 22 knobs were fitted
  statically in C.3.4's king-safety stages (BAS-O17), frozen in C.3.6's
  refit and tuned in games among C.6.4's 53 coordinates (BAS-E70,
  +4.9 ± 3.0 for the whole vector).
- **Imbalance.** 36 knobs (`ImbOurs` 21, `ImbTheirs` 15), fitted in C.3.4's
  king-safety stages and pinned since C.3.6, with a retry trigger: the
  stage on the whole training set from small first steps, a bootstrap
  interval on its validation gain, and a null pass that does not move.
  `ImbOurs[19]` (queen with rook) settled on opposite sides in C.3.4's two
  arms: poorly identified.
- **Winnable and the scale factors**: tuned in games at C.6.4.
- **The tuner alternates.** King-safety passes and linear epochs in turn
  (KS1, linear, KS3, polish; BAS-O17). This is the scheme F1 replaces.
- **Relational forms tried.** C.7's fifteen families (pawn pairs,
  king-pawn geometry, queenless mobility and piece-square tables, a
  passer's blocker, pieces by a king's file or wing) were screened in the
  tools alone (BAS-O26); five were admitted and gated, +1.5 ± 3.1 over
  8,000 pairs at 2.07% of nodes a second, not kept (BAS-E72); H.1 holds the
  retry. None of the survey's F4 families was among them.

## 4. Evidence that bounds the priors

- Room: Stockfish 16's classical evaluation leads the head's by
  **+27.7 ± 8.0 at equal nodes** inside Stockfish's own search (BAS-O27).
- Against easy gains: BAS-E71, BAS-E72 and BAS-E68 above; a static screen
  is a weak predictor of games (BAS-O14); C.3.6's refit of 1,244 slots
  moved the loss by 0.13%.
- The price of time: 1.5 Elo a percent of nodes a second (BAS-M31).

## 5. Placements

| Finding | Already in Basilisk | Placed | Cheapest kill read | Prior | Gate |
|---|---|---|---|---|---|
| F1 joint fit | alternating stages; king danger, scales by games; imbalance pinned | D.4.2 builds it, D.4.3 reads it | joint against alternating from one start, validation gain, zero games | 0 to +5 on unchanged forms | the cluster's |
| F2 recipe | all of it | not placed | — | — | — |
| F3 bounded king-danger curve | the square | D.4.3 | the curve against the square on the tuner's dumps, every other value held | 0 to +8 | the cluster's |
| F4 threats by attacker, victim, defended | two attacker classes | D.4.3 | BAS-O26's static screen | 0 to +6 | the cluster's |
| F4 typed pins and blockers | untyped count | inside F3's read | the split count inside the curve read | ≤ 5, Phase H's line | the cluster's, else H.1 |
| F4 fitted imbalance table | fitted, pinned | D.4.3 | the pin's own retry trigger | 0 to +5 | the cluster's |
| F4 threats by side to move | none | inside the threat read | a second arm of the same screen | ≤ 5, Phase H's line | the cluster's, else H.1 |
| F4 second mobility for rooks and queens | none | D.4.3 | BAS-O26's static screen | 0 to +3, no figure | the cluster's |
| F4 passers by path covered | `PassedPath` | not placed | — | — | — |
| F5 king-bucketed tables | — | refused | — | — | — |
| F6 incremental attack tables | none | D.4.4, conditional | one profile's share of building the maps | unknown | its own speed gate |
| F7 search, trend, .NET speed | — | not taken | — | — | — |
| F8 the four engines | — | E.1 | a time-loss smoke, then a rating gauntlet | — | — |

### F1. Fit the whole evaluation in one differentiable pass

Clockwork writes its evaluation once over a value type that records its
operations, so one backward pass gives the gradient of every constant: the
linear terms, king danger's inputs and the bounded curve they pass
through, the imbalance table, the winnable term and the scale factors.
Sirius fits king safety with the exact derivative through its square.
Weiss keeps king danger out of its fit and tunes it in games.

- **Placement.** D.4.2 builds a joint mode in `tools/texel/tuner.cpp`: one
  gradient over the linear surface, king danger's inputs and curve, the
  imbalance, and every winnable and scale number the trace carries. Its
  wire check is the derivative against finite differences on the engine's
  integer arithmetic, which the tuner already recomputes and fails on.
  Where a term cannot be differentiated (a clamp that binds, an override),
  the card says how it is handled or why it stays out of the fit.
- **Kill read (D.4.3).** On corpus D's train and validation splits
  (BAS-O24), the joint fit against the tuner's alternating stages from the
  same start over the same free set; the validation gain of joint over
  alternating, with a bootstrap over games, against a line registered at
  D.4.1. No gain: F1 is no better a method here and stays only as the
  vehicle for F3's curve and the typed inputs.
- **Prior.** The survey gives no figure for the method itself. 0 to +5 on
  unchanged forms: a linear cycle read −0.5 (BAS-E71), and C.6.4's game
  tune of the same knobs +4.9.
- **The interaction to settle at D.4.1.** King danger's knobs now carry a
  game tune. A static fit may move them away from what games chose, as
  Weiss's choice suggests. If the card cannot settle it, freezing C.6.4's
  knobs becomes a categorical switch (PROCESS, *Cluster delivery shape*),
  never an SPSA coordinate.
- **Gate.** None of its own: it is the cluster's fit.

### F2. The recipe

Result labels, quiet rows and rows resampled to a set spread of phases:
Basilisk's corpora have been built so since C.2.1.1 (§3). Clockwork's
optimiser (AdamW with a cosine schedule, from zero) is a tuner choice;
C.2.5 read the start question on Basilisk's data. **Not placed.**

### F3. A bounded curve for king danger

Clockwork sums linear features (the king's two rings attacked, by attacker
type; the flank's squares attacked and defended once and twice; shelter
and storm) and passes the sum through a fitted S-curve whose height and
offset are fitted per phase, in place of an unbounded square with fixed
weights: +9.6 ± 4.5 at `8+0.08` and +9.8 ± 4.4 at `40+0.4`, over its own
earlier form.

- **Kill read (D.4.3), in the tools alone.** From the tuner's dumps
  (`--dump-columns`), the head's danger sum for each side of each row; then
  (a) the head's square above its threshold with its scale refitted
  against (b) a bounded S-curve with height and offset for each half of the
  taper, every other value held. The validation gain of (b) over (a), with
  a bootstrap over games, against BAS-O26's line for a family of its size.
  If it passes, the inputs restated (rings by attacker type, flank once
  and twice) are its second read.
- **Interactions** (`src/eval_rb_king.h`): `kd_shelter` reads the
  middlegame score; `kd_eg_scale` takes the endgame share; the mobility
  difference enters the sum; king danger runs after the first lazy exit,
  so a bounded curve changes what that exit's threshold must cover.
- **Cost.** About nothing: a lookup or a rational function in place of the
  square.
- **Prior.** 0 to +8. **Gate.** The cluster's; it is fitted only by F1.

### F4. Forms that price two things together

Each family is read on its net over the slots it overlaps, by BAS-O26's
method (features from a FEN in the tools, a correction fitted with every
value held, its method gates, its line), unless stated otherwise.

- **Threats by attacker, victim and whether the victim is defended.**
  Sirius +16.6 ± 7.7 and Lynx +7.0, both over threat terms weaker than
  Stockfish's. Basilisk's form has two attacker classes and a weak split
  (§3); the table is attacker (pawn, knight, bishop, rook, queen, king) by
  victim by defended or not, for each half of the taper. The per-type
  attack maps exist (`attacked_by`), so the cost is a few counts after the
  first lazy exit, budgeted at D.4.1. Prior 0 to +6.
- **Threats priced by the side to move.** Clockwork +2.0 and +2.4: under
  Phase H's line. Read only as a second arm of the threat screen, an index
  the threat form chooses anyway; if the threat family is not admitted, it
  goes to H.1.
- **Pins and discovered-check blockers by type, inside king safety.**
  Sirius +4.6 ± 2.9: under Phase H's line. The untyped `kd_blockers` count
  split by the blocker's type and the slider's, read inside F3's read as an
  input of the curve, a form D.4 chooses anyway; otherwise H.1.
- **A fully fitted imbalance table** over count differences and count
  totals, Stockfish's quadratic reparametrised. Clockwork +9.5 ± 4.5 over
  its own earlier form. The kill read is the pin's own retry trigger
  (§3), on the head's form and on the reparametrised one. Prior 0 to +5:
  Rarog read no signal in material and imbalance rows (C.0's priors), and
  `ImbOurs[19]` is poorly identified.
- **A second mobility table for rooks and queens** over the mobility area
  less the squares lesser enemy pieces attack. No figure published. Its
  overlap is the mobility tables and C.7's `MOBILITY_QUEENLESS`, admitted
  and not kept. Prior 0 to +3.
- **Passers graded by how much of their path is covered.** Held by
  `PassedPath` (§3). **Not placed.** Its retry: a residual read that puts
  the loss in passer positions by path class.

### F5. Piece-square tables bucketed by each king's square

Lynx prices each piece on each square by the bucket of its own king and of
the enemy king: its largest evaluation gains (+38.7 for the enemy king's
buckets, +20.9 and +17.6 for the first layouts), from a base without them.
It is close to a linear network.

**Refused** by C.7.2's boundary: no piece-square table is selected by the
king's square or a zone of king squares. Rarog placed it in its classical
refit on large data; Basilisk's equivalent, F.2.6, is bound by the same
boundary, so it is not a candidate there either. The idea's natural home is
the network, where F.7's ladder already holds king buckets with mirroring.
Its retry: the maintainer changes the boundary.

### F6. Incremental attack tables

Clockwork keeps its attack tables incrementally with vector instructions;
its AVX-512 path read +21 at `8+0.08`. Ideas only (AGPL).

- **Kill read.** One profile of the head at `bench 13` (PROCESS, *Build,
  bench and NPS*): the share of node time spent building the evaluation's
  maps (`attacked_by`, `attacked_by2`, the king rings). The most it can
  return is that share at 1.5 Elo a percent, less what keeping the tables
  through make and unmake costs. It needs an idle host and the
  maintainer's leave.
- **Placement.** D.4.4, and only if the admitted forms cost more than
  their budget, as C.7's tables did. A read that clears the line becomes a
  speed sub-step by amendment: behaviour-neutral, `bench 13` exact, judged
  by the pooled read and C.4.4's gate shape. The network does not build
  these maps, so the item has no place after Phase F.

### F7. Not taken

Their searches: Basilisk's is Stockfish-shaped and ended 70.7 past the
classical oracle's at B.11.1. Weiss's trend term is dynamic contempt, and
contempt is already E.2's registered lever. Lynx's .NET speed work does
not apply.

### F8. The field

The four engines are built in `D:\chess\engines` and registered in
Colosseum with seed ratings on Rarog's scale, where Stockfish 16 HCE stands
at 3,600 against 3,604 on Basilisk's (BAS-M18): near enough for seeds,
which the gauntlet replaces.

| Engine | File | Seed | Options |
|---|---|---|---|
| Weiss | `weiss-2.1-dev-c735b8f-pext-pgo.exe` | 3,500 | none; it keeps 6 ms itself |
| Lynx | `lynx-1.11.0-dev-85f0be30-win-x64.exe` | 3,470 | `MoveOverhead` 10 |
| Clockwork | `clockwork-dev-20261209-4194bd68-native.exe` | 3,500 | none; a fixed 50 ms reserve no option changes |
| Sirius | `sirius-dev-c2abbc57-native-pgo.exe` | 3,490 | `MoveOverhead` 10 |

**Placement: E.1**, which reads every deficit meter, the aim's in the
field included. Before the head's field read: a `3+0.03` smoke of each
engine for time losses and faults (Lynx's runtime and Clockwork's reserve
are the risks), then a gauntlet against the field's fixed ratings that
rates the four, then the head's read with them in. The binaries are
recorded by SHA-256 when E.1 registers. No game is due now: the read runs
in the step that consumes it.

## 6. D.4's shape

D.4 is a cluster in PROCESS's shape: one umbrella switch, off by default
with the fingerprint exact, an independent review, one gate.

1. **D.4.1 `[R3]` card and registration.** Zero games, no engine code. The
   four questions per family with file and symbol; where each term is
   computed, its place against the two lazy exits and its budget in ns a
   node at 1.5 Elo a percent; each kill read with its line, frozen before
   it runs; the cluster's prior, frozen. It loads no host, so the
   maintainer may start it out of its order. It closes with a handoff or
   `NO_CHANGE`.
2. **D.4.2 `[I2]` the instruments.** The tuner's joint mode with its wire
   check; the new families' features from a FEN; the danger-sum dump and
   the curve fit in the tools. `src/` unchanged.
3. **D.4.3 `[V]` the kill reads.** Zero games. A cluster admitted, or D.4
   closes `NO_CHANGE` and the rest drops.
4. **D.4.4 `[I2]` the build.** The admitted forms behind one switch; their
   cost in nodes a second, read with the maintainer's leave; F6's profile
   only past the budget.
5. **D.4.5 `[R2]` independent review**, recorded before any fit.
6. **D.4.6 `[V]` the fit and the gate.** The joint fit on Basilisk's own
   corpus, the pre-game check (`tools/texel/pregame_check.py`), then the
   gate: an SPRT, release against release, `3+0.03` 1T, `[0,3]` by
   default, its bracket, cap and expected length at zero put to the
   maintainer before any game (BAS-E71 spent its whole cap on a null). The
   standing endgame audit reads both arms. Then BAS-M36's recipe against
   Stockfish 16 HCE, the aim's meter, which accepts nothing.

**The cluster's planning prior:** +4 Elo, 80% band −1 to +10, net of its
cost; D.4.1 freezes its own before any read. A form that lands names its
source in `README.md`'s acknowledgements at E.3.
