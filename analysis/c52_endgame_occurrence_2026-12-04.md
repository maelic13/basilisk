# C.5.2 — Endgame occurrence, classification and ranking (2026-12-04)

- State / class: research complete; §11 was accepted whole by the
  maintainer on 2026-12-04 and is applied in PLAN. `R3`.
- Owner: agent. No game was played for this leaf: every read uses kept
  games, kept rows or a fixed-node search.
- Ledger: [BAS-D25](../docs/experiments/BAS-D25.md).
- Head: master's `76dd5f9` (engine source last changed in `d74d917`),
  `bench 13` 3,525,148.
- Evidence: `tools/results/c52/` (ignored). §14 has the recipes and
  hashes.
- Status of the reads: **exploratory.** Nothing was registered before
  exposure, the instruments were built with their first numbers on
  screen, and the game audit was corrected after its first read (§3.1).
  The reads rank work. They accept nothing.

**Recommendation.** Do not build C.5.3, C.5.5 or C.5.6. Close them as
no-change with §11's retry triggers, keep V3, V4 and V6 as the known
limitations they already are, give C.5.4 one bounded question (§11.2),
and let C.5.7 close the cluster on a record instead of a gate. Run the new
game audit on every later gate's games; it takes a minute.

Why:

- **The whole cluster's ceiling is under the bar.** Perfect play from
  the first tablebase position of every game would have gained the head
  at most 4.6 Elo against Stockfish 16 HCE at `3+0.03` and 1.5 at
  `10+0.1`, all families together (§3). On the score sheet the head's
  results fell short of the first verdict by 0.9 and 0.7 Elo.
- **The head gives away no more than Stockfish does.** 40 half points
  against 50 in 3,000 games at `3+0.03`, 13 against 12 at `10+0.1`; 21
  against 23 in rook endings with pawns, 14 against 15 in queen endings
  with pawns.
- **What it gives away is move quality, not scale.** 79% of its 318
  discards were played where one or two moves kept the result, in 86%
  every keeping move was quiet, and it played them at its own score of
  ±270 to ±670 (§4). The routed scale rules do not show at those roots.
- **The routed truth defects cost nothing that games show.** V6's two
  families lost 3 half points in 254 games and converted all 72 won
  entries. KRP-KR lost 11 in 973, ten of them at one-move nodes. KRP-KB,
  KQ-KP, KBP-K and the pawn endings of six men: 3, 0, 0 and 0 (§9).
- **A class multiplier is identifiable and small.** Candidate A's three
  classes take 0.022% off the held-out loss (§7).

The main counter-argument: the tables see six men and KRPP-KRP. Rook
against rook is on the board in 23% of games for forty plies, most of
them with more men than that, and this read cannot see them. Two things
answer it in part. C.4.1's phase read covers that range from the other
side: from phase 17 down the head leads Stockfish 16 HCE, and the
endings give up 0.000 [−0.006, 0.006] of a point a game. And the one
family with seven-man truth, KRPP-KRP, is where both engines discard
most, and they discard the same: 19 half points each in the 6,000
frontier games. §12 has the limits and what would overturn this.

## 1. What was read

| Read | Instrument | Input |
|---|---|---|
| Board occurrence, entries, discards | `tools/diag/endgame_game_audit.py` (new; C-134) | 15,788 kept games |
| Kind of node at a discard | `tools/results/c52/narrow.py` over the audit's events | the 318 + 62 discards |
| Static evaluation against the tables | the audit's `--positions`, `basilisk-texel --dump-eval` | 302,303 game positions with a verdict |
| Tree occurrence by root | `tools/diag/endgame_search_occurrence.py` (`--nodes`, the split by root; C-138) | 1,200 roots from the head's games, 150,000 nodes each |
| Scale by ending class | `tools/results/c52/class_scale.py`, `--dump-row-lines` | corpus C's validation split, 197,304 quiet rows |

The games:

- **Self-play:** BAS-P68's 9,788 games, the speed pass against the head it
  started from. Both sides have the head's evaluation and search
  (`bench 13` 3,525,148), so both are counted as Basilisk: 19,576
  engine-games.
- **Frontier, `3+0.03`:** BAS-M32's 3,000 games against Stockfish 16 HCE.
- **Frontier, `10+0.1`:** BAS-M33's 3,000 games against the same.
- All were played on the UHO book, one thread, Hash 64, without
  tablebases and without adjudication, so each engine's own evaluation
  and search played every ending (C-147's premise). Every game ended
  normally.

The tables: Syzygy 3 to 6 men, WDL and DTZ, and the seven-man KRPP-KRP
pair. A seven-man family without its own table has occurrence and no
verdict; a probe that could answer such a position through a winning
capture is not used (`own_table`), so no family gets verdicts for its
captures alone.

Terms. A *family* is a material signature with the stronger side first
(KRPP-KRP), whatever the colours. A *discard* is a move that lowers the
mover's verdict: a win to a draw (WD), a draw to a loss (DL), a win to a
loss (WL, two half points). The *net* is what a game's result falls
short of the first verdict the game reached, charged to the side that
fell short.

## 2. Board occurrence

63.3%, 65.3% and 65.5% of the games reach seven men or fewer. 903
signatures occur. The commonest, as the share of games that reach the
family (C-106's table is the audit's JSON, one row a signature):

| Family | Self-play | Frontier `3+0.03` | Frontier `10+0.1` | Plies a game | Games with a verdict |
|---|---:|---:|---:|---:|---:|
| KRPP-KRP | 10.73% | 10.73% | 7.80% | 12.6 | 1,606 |
| KRP-KR | 6.39% | 6.27% | 5.33% | 13.2 | 973 |
| KRPP-KR | 6.20% | 3.57% | 4.10% | 19.7 | 837 |
| KQ-K | 4.70% | 4.13% | 4.67% | 13.1 | 724 |
| KP-K | 4.30% | 5.27% | 5.33% | 8.4 | 739 |
| KRP-KRP | 4.29% | 5.97% | 4.53% | 8.8 | 735 |
| KQP-K | 4.06% | 3.37% | 3.70% | 7.2 | 609 |
| KR-K | 3.67% | 5.67% | 4.83% | 16.1 | 674 |
| KRPPP-KR, KRBP-KRP, KPPP-KPP, KBPP-KBP, KNPP-KNP, KQPP-KQP | 1.4% to 2.7% each | | | 5 to 21 | none: no table |

- **Concentration.** No common family rests on a few games: the largest
  single game holds at most 2.2% of the plies of any of the eight
  commonest. Rare families do: KRB-KBN is two games with 99% of its
  plies in one, KRB-KNN one game.
- **Rook endings with pawns** (KRPP-KRP, KRP-KR, KRPP-KR, KRP-KRP) are
  the first, second, third and sixth commonest families.
- **The reference families at the bottom:** KNN-KP is reached in 2 games
  of 15,788, KNN-K in 3, KBB-K in 10, KBN-K in 49.

By ending class, at any number of men (the pieces besides kings and
pawns; self-play, share of games and plies a game that reaches it):

| Class | Games | Plies | | Class | Games | Plies |
|---|---:|---:|---|---|---:|---:|
| Rook against rook | 23.1% | 39.5 | | Queen against queen | 5.1% | 38.9 |
| One rook | 16.2% | 9.8 | | Rook against bishop | 4.9% | 21.1 |
| One queen | 14.3% | 11.9 | | Rook against knight | 4.2% | 22.6 |
| Pawns only | 11.7% | 12.5 | | Knight against knight | 4.1% | 33.7 |
| One bishop | 9.6% | 12.0 | | Bishops, opposite colours | 3.5% | 32.0 |
| Bishop against knight | 6.8% | 29.6 | | Bishops, one colour | 2.1% | 27.7 |

Against the frontier the drawish classes last longer: opposite bishops
50 and 57 plies a game, rook against rook 43 and 46.

## 3. The game audit: where half points go

### 3.1 The counter

The first read used the plain WDL verdict and gave Basilisk 363
discarded half points and Stockfish 80. A WDL verdict does not read the
game's fifty-move counter, and that made two artefacts:

- a move on the counter's last ply ends the game drawn whatever it
  leaves on the board, so a rook left hanging there costs nothing (8 of
  Basilisk's half points, 14 of Stockfish's);
- a "win" late in a long shuffle can no longer be forced before the
  counter runs out, so giving it up, or walking into it, changes nothing
  (57 and 14).

The audit now reads the counter through the DTZ tables: a win holds only
while a capture or a pawn move can be forced before the hundredth ply.
The move that lets a win run out becomes its discard, charged to the
side that had the win. Under the plain verdict such a game showed as a
draw with the win "still on the board" and no move to blame (21 and 5).
Every figure below is the corrected one. KRB-KR fell from 25 half points
to 5, KRB-KNN from 10 to 2 and KBP-KP from 5 to 0. KQ-KR rose from 0 to
5 for Basilisk and from 0 to 9 for Stockfish (§9).

A DTZ value can be a ply off, so a verdict within a ply of the counter's
edge is uncertain. Entry verdicts and the exported positions stay plain
WDL: a position's value, whatever its game's counter.

### 3.2 Totals

| | Engine-games | Discards, half points | Per 1,000 | WD / DL / WL | Net, half points | Per 1,000 |
|---|---:|---:|---:|---|---:|---:|
| Basilisk, self-play | 19,576 | 265 | 13.5 | 124 / 141 / 0 | 87 | 4.4 |
| Basilisk, frontier `3+0.03` | 3,000 | 40 | 13.3 | 10 / 30 / 0 | 8 | 2.7 |
| Stockfish, frontier `3+0.03` | 3,000 | 50 | 16.7 | 32 / 18 / 0 | 18 | 6.0 |
| Basilisk, frontier `10+0.1` | 3,000 | 13 | 4.3 | 6 / 7 / 0 | 6 | 2.0 |
| Stockfish, frontier `10+0.1` | 3,000 | 12 | 4.0 | 2 / 10 / 0 | 5 | 1.7 |
| Basilisk, all | 25,576 | 318 | 12.4 | 140 / 178 / 0 | | |
| Stockfish, all | 6,000 | 62 | 10.3 | 34 / 28 / 0 | | |

- **Against the frontier the head is level or ahead** in what the
  tables can verify, at both clocks, in discards and in the net.
- **Self-play and the frontier agree** on Basilisk's rate at `3+0.03`:
  13.5 and 13.3 half points in 1,000 engine-games.
- **The discards answer to the clock.** With 3.2 times the nodes a move
  in the endings (376,795 against 116,799, BAS-M34's census) both
  engines discard about a third as much.
- **Most discards are handed back.** The net is a third of the gross in
  self-play and a fifth to a half against the frontier: a thrown win is
  often returned by the defender a few moves on.

The ceiling, on the game layer alone. Near an even score one half point
in 1,000 games is 0.35 Elo. Had the head made none of its discards while
Stockfish kept all of its own, it would have gained at most 40 half
points in 3,000 games at `3+0.03` and 13 at `10+0.1`: 4.6 and 1.5 Elo.
That is every family at once, and it is what a tablebase does, not what
a term does. The results actually fell short of the first verdict by 8
and 6 half points: 0.9 and 0.7 Elo.

### 3.3 By family

Half points discarded. Basilisk's are split self-play, frontier
`3+0.03`, frontier `10+0.1`; Stockfish's are the two frontier runs
together. "Entries" are games whose first position in the family is a
win or a draw for the stronger side, with how those games ended for it.

| Family | Games | Basilisk | (self / fr / fr10) | WD / DL | Stockfish | Won entries W/D/L | Drawn entries W/D/L |
|---|---:|---:|---|---|---:|---|---|
| KRPP-KRP | 1,606 | 123 | 104 / 13 / 6 | 55 / 68 | 19 | 655 / 31 / 0 | 44 / 806 / 2 |
| KQP-KQ | 130 | 57 | 44 / 12 / 1 | 22 / 35 | 15 | 57 / 3 / 0 | 7 / 50 / 0 |
| KRPP-KR | 837 | 28 | 26 / 1 / 1 | 14 / 14 | 4 | 642 / 6 / 0 | 7 / 174 / 0 |
| KRP-KR | 973 | 11 | 11 / 0 / 0 | 6 / 5 | 0 | 420 / 4 / 0 | 2 / 524 / 0 |
| KRP-KRP | 735 | 10 | 10 / 0 / 0 | 4 / 6 | 0 | 115 / 0 / 0 | 5 / 529 / 2 |
| KQPP-KQ | 87 | 9 | 9 / 0 / 0 | 3 / 6 | 0 | 68 / 1 / 0 | 4 / 11 / 0 |
| KRB-KBN | 2 | 9 | 9 / 0 / 0 | 5 / 4 | 0 | one game | |
| KQ-KRP | 71 | 7 | 4 / 3 / 0 | 1 / 6 | 2 | 45 / 0 / 0 | 3 / 6 / 0 |
| KQP-KQP | 105 | 7 | 6 / 0 / 1 | 3 / 4 | 0 | 20 / 0 / 0 | 2 / 68 / 1 |
| KQ-KRPP | 38 | 7 | 7 / 0 / 0 | 3 / 4 | 1 | 17 / 0 / 0 | 1 / 8 / 0 |
| KRP-KBP | 129 | 6 | 4 / 2 / 0 | 4 / 2 | 3 | 68 / 2 / 0 | 2 / 37 / 0 |
| KRB-KR | 214 | 5 | 5 / 0 / 0 | 1 / 4 | 1 | 67 / 0 / 0 | 4 / 143 / 0 |
| KQ-KR | 154 | 5 | 0 / 5 / 0 | 0 / 5 | 9 | 92 / 4 / 0 | 0 / 56 / 0 |
| KBPP-KN | 95 | 4 | 4 / 0 / 0 | 2 / 2 | 0 | 73 / 0 / 0 | 0 / 22 / 0 |
| KRP-KB | 123 | 3 | 3 / 0 / 0 | 2 / 1 | 1 | 90 / 2 / 0 | 0 / 31 / 0 |
| KR-KB | 146 | 2 | 1 / 1 / 0 | 1 / 1 | 1 | 50 / 0 / 0 | 1 / 95 / 0 |
| KR-KN | 108 | 1 | 1 / 0 / 0 | 0 / 1 | 0 | 22 / 0 / 0 | 1 / 85 / 0 |
| 16 more families | | 1 to 3 each, 24 in all | | | 6 | | |

Without a single discard by either engine:

| Family | Games | Won entries W/D | Drawn entries D |
|---|---:|---|---:|
| KQ-K, KR-K, KQP-K, KRP-K | 724, 674, 609, 464 | 664/0, 432/0, 599/0, 426/0 | 60, 242, 10, 38 |
| KP-K | 739 | 286 / 0 | 453 |
| KPP-K, KPP-KP, KP-KP, KPP-KPP | 331, 373, 326, 212 | 304/0, 222/1, 65/0, 63/0 | 27, 130, 232, 92 |
| KR-KP, KQ-KP | 344, 244 | 101 / 0, 182 / 0 | 198, 50 |
| KBP-K | 277 | 224 / 0 | 53 |
| KBP-KP, KBP-KB, KBPP-KB, KBP-KN | 233, 153, 120, 116 | 149/0, 27/0, 71/0, 35/0 | 83, 126, 49, 81 |
| KRN-KR | 203 | 85 / 0 | 117 (one lost) |
| KBN-K, KBB-K, KNN-K, KNN-KP | 49, 10, 3, 2 | 42/0, 9/0, none, 1/0 | 7, 1, 3, 1 |

Where an entry of these families ended otherwise (one won KPP-KP entry
drawn, one drawn KRN-KR entry lost), the half point went in a family the
game reached later.

- **Rook endings with pawns hold 172 of Basilisk's 318 half points
  (54%)**, queen endings with pawns 73 (23%).
- **Against the frontier the same groups are level:** rook endings 14
  and 7 for Basilisk at the two clocks against Stockfish's 17 and 6;
  queen endings 12 and 2 against 13 and 2.
- **KQ-KR.** Basilisk won every KQ-KR it had. Stockfish let four of its
  own run into the fifty-move rule (9 discards), and Basilisk, defending,
  walked back into the win five times in two of those games before the
  counter ran out again. No result changed.
- **KRB-KBN's 9** are one self-play game in which a won position was
  thrown and returned nine times.

## 4. What kind of node a discard is

For each of Basilisk's 318 discards, the moves that would have kept the
verdict (`narrow.py`, verdicts read as the audit reads them):

| | Moves | One keeping move | Two | Three or more | A keeping capture | Every keeping move quiet |
|---|---:|---:|---:|---:|---:|---:|
| Wins thrown (WD) | 140 | 68 (49%) | 40 | 32 | 3 | 113 |
| Draws lost (DL) | 178 | 98 (55%) | 44 | 36 | 2 | 159 |
| Rook endings with pawns, WD | 79 | 43 (54%) | 26 | 10 | 3 | 56 |
| Rook endings with pawns, DL | 93 | 54 (58%) | 21 | 18 | 1 | 77 |
| KRP-KR, both | 11 | 10 | 1 | 0 | 0 | 10 |

- **166 of 318 (52%) were played from a node with one keeping move, 250
  (79%) with one or two**, at a median of 16 to 19 legal moves.
- **The keeping move was almost never a capture** (5 of 318), and in 272
  (86%) no keeping move was a capture or a pawn move. So the failure is
  not a transition priced wrongly; it is a quiet king or rook move not
  found.
- 114 of the moves played were king moves, 33 pawn moves, 10 captures.

The mover's own search score at the move, from the PGN:

| Family | Wins thrown: median score | Draws lost: median score | Median nodes | Median depth |
|---|---:|---:|---:|---:|
| KRPP-KRP | +318 (52 of 55 above +150) | −268 (55 of 68 below −150) | 92k to 115k | 15 to 16 |
| KQP-KQ | +669 | −616 | 73k to 79k | 16 |
| KRPP-KR | +434 | −401 | 74k to 105k | 15 |
| KRP-KR | +436 (5 of 6 above +400) | −299 | 45k to 79k | 14 |
| Stockfish, KRPP-KRP | +89 | −85 | 81k to 238k | 17 to 18 |

- **The head throws wins it scores as won and loses draws it scores as
  lost.** A scale that called the won position drawn would show as a
  low score at the root. In KRPP-KRP that is 3 of 55 thrown wins, in
  KRP-KR none of 6. V3 and V4 are not what these roots show. Whether a
  discount misleads the search below the root is not measured here
  (§13).
- **The defender's scores are the attacker's overclaim seen from the
  other side.** A drawn rook ending played at −270 is one the evaluation
  calls two pawns worse. §5 measures that on the same positions.
- **Stockfish plays the same endings at a third of the score** and
  discards as much. A smaller number alone does not buy the moves.
- **They are not time-trouble moves.** The median search behind a
  discard is 45,000 to 115,000 nodes at depth 14 to 16; BAS-D23 read a
  median of 63,876 nodes a search with three to six men on the board.

BAS-E53 named this kind in won rook endings: 161 narrow nodes, 91.3%
solved against Stockfish's 99.4% at 60,000 nodes, on the evaluation
before the rebuild. The games add three things: the defending side fails
the same way and more often; queen endings do too; and Stockfish, which
led that cohort by eight points, does not lead in play as Stockfish 16
HCE.

## 5. Static evaluation against the tables

Every position with a verdict from the three game sets, scored once by
the head's static evaluation (`--dump-eval`): 302,303 positions, 232,037
quiet (not in check, the move played neither captures nor promotes).
Scores are from the stronger side; the label is the plain WDL verdict.
AUC is how well the score separates won from drawn positions.

| Family | Quiet rows | Drawn: mean | Drawn: at +150 or more | Won: median | Won: under +150 | AUC |
|---|---:|---:|---:|---:|---:|---:|
| KP-K | 6,838 | 0 | 0.0% | bitbase | 0.0% | 1.000 |
| KBP-K | 2,976 | +47 | 12.6% | +568 | 0.0% | 0.994 |
| KR-KP | 1,057 | +128 | 37.1% | +390 | 2.2% | 0.954 |
| KRP-KR | 9,086 | +108 | 28.2% | +338 | 6.7% | 0.918 |
| KP-KP | 1,276 | −4 | 7.7% | +248 | 34.6% | 0.917 |
| KRPP-KRP | 16,467 | +83 | 17.4% | +237 | 23.4% | 0.882 |
| KPP-KP | 1,651 | +89 | 19.7% | +238 | 21.8% | 0.881 |
| KQ-KP | 1,097 | +733 | 100% | +856 | 0.0% | 0.869 |
| KRPP-KR | 12,343 | +278 | 87.8% | +457 | 0.9% | 0.835 |
| KPP-KPP | 896 | +15 | 8.1% | +119 | 54.4% | 0.820 |
| KQ-KRP | 525 | +223 | 84.5% | +300 | 5.1% | 0.756 |
| KR-KB | 3,386 | +22 | 0.0% | +41 | 100% | 0.735 |
| KQP-KQ | 2,001 | +247 | 71.3% | +360 | 7.5% | 0.715 |
| KRP-KBP | 1,340 | +186 | 75.9% | +238 | 11.1% | 0.696 |
| KR-KN | 2,821 | +22 | 0.0% | +36 | 100% | 0.691 |
| KRP-KB | 1,594 | +413 | 100% | +444 | 0.0% | 0.627 |
| KBP-KP | 1,896 | +330 | 99.9% | +343 | 1.1% | 0.578 |
| KRB-KR | 9,884 | +97 | 2.1% | +98 | 93.6% | 0.531 |

- **The largest static errors cost nothing in play.** KRP-KB, KBP-KP and
  KQ-KP score a drawn position +330 to +733 and cannot tell it from a
  won one, and they lost 3, 0 and 0 half points in 600 games. The search
  resolves them at this budget.
- **The static error and the game cost do not rank alike.** KRPP-KRP has
  the fourth-best separation of the families with real traffic and the
  most discards; KRP-KR separates better still and lost 11 in 973 games.
- **V6 is visible and free.** KR-KB and KR-KN score every won position
  under +150 (the flat 4/64), and all 72 won entries were converted.
- **The drawn overclaim is real where §4 saw it:** drawn KRPP-KR +278,
  drawn KQP-KQ +247.
- **KBP-K's recogniser** misses 11.3% of drawn rows by +300 or more
  (draws outside the corner rule), with no discard in 277 games.
- **Pawn endings:** 34.6% of won KP-KP rows and 54.4% of won KPP-KPP
  rows score under +150, and no pawn ending of six men or fewer lost a
  half point in 1,242 games.

These are game positions: they sit where the engine steered, the same
game gives many rows, and a family's rows are not a sample of its
positions. B.9.3's exhaustive reads are the measure of a rule's error
rate; this is the measure of what the engine meets.

## 6. Tree occurrence by root

1,200 roots from every eighth game of the self-play set
(`pgn_cohort.py`), searched to 150,000 nodes each by a tune build with the `Diag` counters: 192.06M
nodes, 88.58M evaluations, 14.9% of them at seven men or fewer. A family
already on the board at a root is in that root's tree by construction,
so the split that matters is the 1,027 roots of eight men or more: 8.58%
of their 81.87M evaluations are at seven men or fewer, in 595 roots.

| Family (the tune build's counters) | Evaluations, all roots | From roots of 8+ men | Such roots that meet it | Largest root's share |
|---|---:|---:|---:|---:|
| KRPP-KRP | 606,124 | 534,662 | 349 | 4.1% |
| KRP-KR | 587,698 | 171,316 | 220 | 6.9% |
| KPs-K | 274,210 | 99,910 | 305 | 8.1% |
| KBPP-KB | 56,359 | 55,991 | 77 | 21.4% |
| KBPs-K | 83,225 | 45,475 | 156 | 6.5% |
| KP-KP | 93,936 | 45,179 | 254 | 4.1% |
| KR-KP | 105,791 | 41,591 | 185 | 23.0% |
| KP-K | 128,604 | 28,722 | 232 | 13.1% |
| KXK | 879,133 | 27,986 | 197 | 17.0% |
| KBP-KB | 31,393 | 26,890 | 74 | 15.0% |
| KBP-KN | 18,470 | 15,464 | 74 | 19.6% |
| KQ-KP | 43,757 | 9,818 | 110 | 33.8% |
| KQ-KRPs | 44,626 | 8,392 | 164 | 17.6% |
| KRP-KB | 12,272 | 8,284 | 105 | 12.8% |
| KR-KN | 134,460 | 7,408 | 72 | 79.7% |
| KR-KB | 83,358 | 2,861 | 78 | 12.1% |
| KBN-K | 34,880 | 2,116 | 22 | 30.8% |
| KQ-KR | 71,986 | 1,663 | 68 | 16.4% |
| KNN-KP | 156 | 140 | 15 | 57.1% |
| KNN-K | 1,347 | 51 | 9 | 29.4% |

- **Tree and board agree on the head of the list.** KRPP-KRP is met in a
  third of the larger roots' trees and no root holds more than 4% of it;
  KRP-KR follows.
- **KR-KN and KR-KB are board families, not tree families.** Of
  KR-KN's 134,460 evaluations 7,408 come from larger roots, and four
  fifths of those from one root. The search does not steer by V6's flat
  scale; it meets it once the ending is on the board.
- **KXK's count is the roots already in a bare-king mate.**
- KNN-KP and KNN-K are absent from the trees as they are from the board.

## 7. Class scale, and the decision for C.5.3

Finding 1's read on Basilisk's own evaluation: the K that fits an
ending class best, over the K the head's fit gives its phase (K_eg
3.1886, K_mg 1.115073). Rows are corpus C's validation split scored by
the head, 197,304 rows of 48,898 games, labels the game results. The
multiplier is fitted on half the games and its effect read on the other
half, with a bootstrap over games. The leaf names corpus A's held-out
half. Corpus C is used instead: it is the rebuilt engine's own games and
what the head's fit used. Its `test.csv` split was not opened.

| Class | Rows | Own K over the fit's | Fitted on half A / half B | Held-out change inside the class | 95% interval |
|---|---:|---:|---|---:|---|
| Pawns only | 8,870 | 1.11 | 1.10 / 1.12 | −2.2e-4 | [−4.4e-4, +0.07e-4] |
| Rook against rook | 7,759 | 0.94 | 0.94 / 0.93 | −1.1e-4 | [−2.6e-4, +0.3e-4] |
| Bishops, opposite colours | 3,344 | 0.89 | 0.91 / 0.87 | −3.6e-4 | [−6.9e-4, −0.3e-4] |
| Bishops, one colour | 1,816 | 0.88 | 0.83 / 0.93 | +1.8e-4 | [−9.3e-4, +12e-4] |
| Minor against minor, other | 7,312 | 0.82 | 0.80 / 0.84 | −7.4e-4 | [−14e-4, −1.4e-4] |
| One minor | 8,603 | 0.96 | 0.96 / 0.96 | −0.2e-4 | [−0.9e-4, +0.4e-4] |
| One rook | 4,340 | 0.72 | 0.73 / 0.71 | −17e-4 | [−26e-4, −7.7e-4] |
| One queen | 1,800 | 0.65 | 0.69 / 0.62 | −3.7e-4 | [−7.1e-4, −0.9e-4] |
| Queen against queen | 1,772 | 0.95 | 0.90 / 1.00 | +2.3e-4 | [−3.5e-4, +8.0e-4] |
| Phase 20 to 24 | 41,889 | 0.91 | 0.93 / 0.90 | −1.2e-4 | [−2.2e-4, −0.3e-4] |

On all held-out rows (loss 0.08953582):

- candidate A's three classes together: **−2.0e-5 [−3.3e-5, −0.8e-5],
  −0.022%**;
- pawns only, alone: −0.9e-5 [−2.0e-5, +0.06e-5];
- all fifteen classes the script fits (the table's and the other phase
  bands): −1.18e-4, −0.132%, most of it from "one rook", "minor against
  minor, other" and phase 20 to 24.

What it says:

- **The multipliers are real.** Each half finds the same number, and
  Amendment 2's early read reproduces (1.10, 0.95, 0.88, 0.82, 0.72,
  0.93). Rarog's Finding 1 agrees in sign for pawn endings and rooks and
  not for opposite bishops, as Amendment 2 said.
- **Candidate A is small**: the same −0.02% Rarog read on `sf_16`, with
  the pawn class alone not clear of zero.
- **The classes that would move the loss are not A's.** "One rook" and
  "one queen" are winning material whose result is nearly always
  decisive (11% and 2% draws): the score is too large for the result it
  predicts, and shrinking a score that already decides the move changes
  no move. "Minor against minor, other" and the full board at phase 20
  to 24 are slopes the next whole-surface refit sees as ordinary
  residuals (C.6).
- **C-127** holds in part: of the classes a scale factor acts on, only
  opposite bishops clears zero.

**Decision.** C.5.3 does not fit the donor's scale-factor and complexity
numbers by class on quiet rows. They stay on C.7's surface, as its text
already has them. Three reasons:

1. The direct statistic exists and is small: 0.022% of loss for the
   classes the numbers act on.
2. The tuner cannot fit them today (no winnable instrument), so a
   static fit costs tooling first.
3. §3 to §5 say the endings' lost half points are not a scale problem,
   so a better-calibrated scale has no measured defect to repair.

Loss is not Elo, in either direction: this decision rests on the defect
being absent in play, not on the size of the loss change.

## 8. Dispatcher closure

How the endgame layer's scores and scales join at a capture or a
promotion (`src/eval_endgame.h`, `src/eval_rb.h`, `src/eval.h`).

**Score bands, low to high.** Each shed of winning material steps down
or stays, each promotion steps up, and the static asserts hold the
order:

1. the ordinary evaluation, clamped to ±9,999 (`KNOWN_WIN − 1`);
2. a won KP-K from the bitbase, `KNOWN_WIN` plus the pawn's value and
   rank;
3. the minor mates: KBN-K's drive and KBB-K, under the rook tier;
4. a bare king against a rook, 26,100 and up; against a queen, 28,700
   and up.

**Draw verdicts.** KNN-K, a drawn KP-K, the wrong-bishop corner, and the
pawnless scale's 0 when neither side has a pawn. Each is entered by the
capture of the last winning man or by the defending king reaching its
square. The families behind them have no discard in 1,019 games (KP-K,
KBP-K, KNN-K), so no verdict is being walked into or out of wrongly at
this budget. E7's question, correction history standing over these
scores, is C.8's; this is its game-level baseline, and it is zero.

**Scales, and the steps they make:**

- **`pawnless_scale` 0, 4 or 14 of 64** when the side ahead has no pawn
  and at most a minor more. The capture of the stronger side's last
  pawn steps the score down twentyfold: a drawn KRP-KB at +413 becomes
  KR-KB at +22. The sign is right and the search sees it a ply early;
  KRP-KB lost 3 half points and KR-KB 2.
- **`krpkr_scale`.** Rules 1 to 5 return 0 and are floored to 24/64; the
  low-pawn cases return 10 or 24 − 2d, floored the same. The Lucena side
  returns up to 128/64.
- **`krppkrp_scale`** acts only with no passed pawn on the stronger side
  and the defending king in front: {9, 10, 14, 21, 44}/64 by the leading
  pawn's rank, so {24, 24, 24, 24, 44} after the floor. Everywhere else
  KRPP-KRP has the general factor.
- **`general_scale_factor`:** pure opposite bishops 18 + 4 a passed
  pawn; opposite bishops with other pieces 22 + 3 a man; a rook ending
  with a pawn lead of at most one on one flank 36; a lone queen against
  minors 37 + 3 a minor; otherwise
  36 + 7 a pawn of the stronger side, 64 at most. KRPP-KR is here at
  50 (the one-flank rule needs a pawn each side and a lead of one), and
  its drawn positions average +278.
- **The complexity step:** the donor's 51 for "no pieces left" raises
  the endgame score when the last piece is exchanged. §7's pawn class
  still wants 1.11 on top of it.
- **`mate_drive_eg`** adds up to about 80 cp for a defending king near
  the edge and the kings close, when phase is 6 or less, the score is
  beyond ±200, the losing side has no pawn and the winner has mating
  material. Bare kings never reach it (the overrides take them), so what
  is left is a pawnless defender with a piece: KQ-KR, and also **KRP-KR
  and KRPP-KR**. There it switches on as the defender's last pawn falls
  or the score crosses 200, and it rewards chasing the king in endings
  that are won by the pawn.

**Two joins that are not monotone or not meant:**

1. **The Lucena scale against KQ-KR.** 28.7% of won quiet KRP-KR rows
   score above KQ-KR's median (448; KRP-KR's 90th and 99th centiles are
   626 and 1,455, KQ-KR's 90th is 516). A line that queens at the price
   of the rook then scores lower than waiting. KRP-KR threw 6 wins in
   420 won entries, 5 of them at a score above 400. Six is not evidence
   of a cause.
2. **The mate drive in rook endings with pawns**, above. Its own comment
   says the classes it still reaches "need their own drives". 29 of the
   79 wins thrown in rook endings with pawns were king moves.

Neither is measured as a cause. Both are one-condition changes, and §11.2
gives them to C.5.4.

**The paired accounting C-140 asks for** is the audit itself: a change
to one family's score is read as discards per game in that family and in
every family a capture or promotion joins to it, on the same games'
conditions, both signs.

## 9. Classification

Kinds are the leaf's four: exact recogniser, scale, move quality,
conversion. "Cost" is Basilisk's discarded half points in 1,000
engine-games, all three game sets.

| Family | Kind | What decides it | Cost | Deciding instrument | Disposition |
|---|---|---|---:|---|---|
| KRPP-KRP | Move quality, both sides, at narrow nodes; V4's table is a scale | 123 half points at ±270 to ±320; level with Stockfish | 4.8 | The game audit by family; `narrow_node_probe.py` on the seven-man cohort | C.5.4's question |
| KQP-KQ, KQPP-KQ, KQP-KQP | Move quality; drawn overclaim +247 | 73 half points at ±530 to ±670; level with Stockfish | 2.9 | The game audit | No mechanism known; no leaf |
| KRPP-KR | Move quality; drawn overclaim +278; the mate drive acts here | 28, half at one-move nodes | 1.1 | The game audit; the narrow-node probe | C.5.4's question |
| KRP-KR | Move quality at narrow nodes; V3's rules are a floored scale | 11 in 973 games, 10 at one-move nodes, none against the frontier | 0.4 | The same | V3 kept; C.5.4's question |
| KRP-KRP | Move quality | 10 in 735, none against the frontier | 0.4 | The game audit | None |
| KQ-KRP, KQ-KRPP | Scale (fortress overclaim +223) and move quality | 14 in 109 games | 0.5 | The game audit | Below the bar |
| KRP-KBP, KRP-KB | Scale: unscaled, drawn rows +186 and +413 (C-129) | 9 in 252 | 0.4 | The game audit | No work |
| KR-KB, KR-KN | Scale: the flat 4/64, wrong in 6.0% and 18.9% of positions (V6) | 3 in 254; 72 of 72 won entries converted; absent from trees | 0.1 | The game audit; B.9.3's enumeration for a rule | V6 kept; no evaluator |
| KRB-KR, KRN-KR | Scale 14/64; the defender's move quality | 5 in 417 | 0.2 | The game audit | None |
| KQ-KR | Conversion | Every one of Basilisk's won; 5 harmless as defender | 0.2 | The game audit | Closed |
| KR-KP, KQ-KP | Move quality, resolved by the search; KQ-KP's fortress overclaim +733 | 0 in 588 | 0 | The game audit | No rule |
| KP-K | Exact recogniser | 0 in 739; AUC 1.000 | 0 | B.9.3's exhaustive read | Closed |
| KBP-K | Exact recogniser, 11.3% of drawn rows outside it | 0 in 277 | 0 | B.9.3's enumeration | No work |
| Pawn endings of 6 men | Move quality, resolved by the search | 0 in 1,242 | 0 | The game audit | No measured defect for candidate B |
| KBN-K, KBB-K | Conversion | 51 of 51 won; V5's trigger has not fired | 0 | The conversion grid | Closed; trigger stays |
| Bare-king mates | Conversion | the four commonest: 2,121 of 2,121 | 0 | The conversion grid | Closed |
| Minor endings with pawns | Move quality | 0 to 4 each | under 0.2 each | The game audit | None |
| KNN-KP, KNN-K | Recogniser and drive | 5 games of 15,788; 191 evaluations from larger roots | 0 | Occurrence | Below any bar |

- **C-135's rule** (a recogniser needs a local defect and 1 Elo) is met
  by no family. The largest, KRPP-KRP, is 1.7 Elo if every discard cost
  its half point, and it is not a recogniser's kind.
- **C-132's missing value functions** (KQ-KP's fortress, KBP-KN, KR-KP,
  KQ-KR, KNN-KP) lost 0, 0, 0, 0 as the winning side and 0 half points.
  None is missing from play.
- **C-129:** the flat 4/64 does under-claim wins on the board (§5) and
  the search converts them all; KRP-KB unscaled costs 3 half points.

## 10. The re-rank

Local defect × occurrence × deployment budget is what the audit counts:
half points lost in real games at the deployed clock. In Elo, if every
discard cost its half point (it does not: §3.2's net is a fifth to a
half of this):

| Rank | Work | Half points in 1,000 engine-games | Upper bound, Elo |
|---:|---|---:|---:|
| 1 | Only-move precision in rook endings with pawns, both sides | 6.7 | 2.4 |
| 2 | Queen endings with a pawn or two | 2.9 | 1.0 |
| 3 | Queen against rook and pawns | 0.5 | 0.2 |
| 4 | Rook and pawn against a minor, with or without its pawn (C-129) | 0.4 | 0.1 |
| 5 | KRB-KR and KRN-KR, the defence | 0.2 | 0.07 |
| 6 | V6: KR-KB and KR-KN | 0.1 | 0.04 |
| | V3 alone (KRP-KR, every discard) | 0.4 | 0.15 |
| | Pawn endings of six men, KP-K, KBP-K, the mates, KNN-KP | 0 | 0 |

Against the frontier the first row is 14 half points in 3,000 games at
`3+0.03`, 1.6 Elo as a bound, with Stockfish at 17; at `10+0.1` 7 and 6.

The order of the old list changes in three places:

- **V6 falls from a routed defect to the bottom.** Its table error is
  the largest in the cluster and its cost in play is the smallest.
- **Queen endings with pawns enter at rank 2.** No leaf names them, and
  no mechanism is known for them here or in the donor.
- **The lower-yield remainder (C.5.6) is empty by measurement:** its
  families lost nothing.

## 11. Proposals, for the maintainer's decision

Accepted whole by the maintainer on 2026-12-04. PLAN's C.5.3 to C.5.7,
C.7, C.8 and H.1 carry it, and BAS-D25 records the three no-change
closes. PLAN renumbered the leaves the same day: this packet's C.5.4 is
now C.5.6, its C.5.5 is C.5.4 and its C.5.6 is C.5.5.

### 11.1 C.5.3 — close as no-change

No static class fit (§7); the scale-factor and complexity numbers stay
on C.7's surface. Candidate A is dropped on its own read: 0.022% of
loss, and no defect in play for a scale to repair. The donor scalers the
rebuild did not port, and E3's order question, have no measured cost
either.

- Retry trigger: the audit on a later gate's games shows opposite-bishop
  or pawn endings losing verdict half points (today: none at six men),
  or C.7's screen finds a scale number active.
- The held-out tooling the leaf lists first is not needed without a
  fit.

### 11.2 C.5.4 — one bounded session, three questions, no games

1. Re-read BAS-E53's narrow-node cohort on the head beside Stockfish 16
   HCE. The 91.3% against 99.4% predates the rebuild, and in play the
   gap is not there.
2. On that cohort and the KRPP-KRP one, at the deployed nodes: the mate
   drive shut in rook endings with pawns (§8).
3. The same for the Lucena scale held under KQ-KR's score (§8).

A change that moves the cohort is gated by the audit on the next gate's
games, not by a gate of its own: the family's bound is 2.4 Elo. If
neither moves it, the leaf closes as a justified no-change, which the
leaf's text already allows.

### 11.3 C.5.5 — close as no-change

- **V3 kept as it is.** KRP-KR: 11 half points in 973 games, none
  against the frontier, ten at one-move nodes, five of six thrown wins
  at a score above 400.
- **V4 kept as it is; no fitted table.** The table is silent at the
  roots where KRPP-KRP's wins are thrown (52 of 55 above +150).
- **V6 kept as it is; no fitted evaluator.** 3 half points in 254
  games, every won entry converted, absent from the trees.
- **Candidate B dropped.** No pawn ending of six men or fewer lost a
  half point in 1,242 games, so its kill rule has nothing to beat.
- KR-KP, KQ-KRP, KR-KB and the bishop-pawn fortresses: 0 to 7 half
  points each.
- Retry trigger for each: three or more half points lost by Basilisk in
  the family in one gate's games against a foreign engine, read by the
  audit. For V4: C.5.4's cohort shows the discount, not the search,
  hiding the winning move.

They stay known limitations, as PLAN already lists them for 1.11.0.

### 11.4 C.5.6 — close as no-change

Its families (KPs-K, KP-KP, KQ-KP, KQ-KR, KR-KN, KNN-KP, KNN-K) lost no
half point as the side to convert, and KNN-KP is reached in 2 games of
15,788. V5's trigger stays: no KBN-K game was lost or drawn in 42.

### 11.5 C.5.7 — a closing record, and a standing read

With nothing changed there is nothing to gate. The leaf records the
cluster's rejects, gaps and triggers, and takes two things from here:

- the audit is run on every later evaluation gate's games, both arms,
  and its per-family discards are the endgame veto in play beside the
  truth bracket;
- C-24's stale wording goes: KRPP-KRP has truth, and it is the family
  read most closely here.

### 11.6 Elsewhere

- C.8 (E7): the exact recognisers' families discard nothing in 1,019
  games. E7 has no game-level cost to recover at this budget; its
  switch is judged on the search's own meters.
- Phase H's list gains "queen endings with pawns: only-move precision"
  as an open item with no mechanism.

## 12. Limits, and what would overturn this

- **Six men and one seven-man family.** A half point lost in a rook
  ending of ten men, or by liquidating into a lost six-man ending from
  eight, is not seen. C.4.1's phase read is the only cover. The
  instrument that would see it is an oracle audit: a much stronger
  engine's verdict in place of the table's.
- **Verdict steps only.** A move that keeps a win and makes it far
  harder does not show until a later move loses it.
- **Self-play discards are both sides' at once.** They measure how often
  the evaluation fails, not what it costs against another engine; the
  frontier sets are the cost, and they are small samples: 40 and 13
  half points.
- **Two clocks, one opponent.** Against a tablebase-using or NNUE
  opponent the defender's side of the ledger would be exploited more:
  Stockfish 16 HCE returned many of the head's discards.
- **Game positions are where the engine steered.** §5's shares are not
  rule error rates.
- **DTZ rounding**, §3.1. It can move single discards near the counter's
  edge, not the family order.
- **Exploratory.** One corrected artefact was found by reading the
  output; another may be left. The audit's unit tests cover the verdict
  logic on synthetic games, not the tables.
- **What would overturn the recommendation:** the audit on a later
  gate's games showing the head discarding clearly more than its
  opponent in a family (a ratio the present 40 against 50 does not
  hint at); or an oracle audit finding the half points in endings of
  eight to twelve men.

## 13. What could measure what is inferred here

- *"V3 and V4 do not hide the win below the root."* Not measured. The
  narrow-node probe with the rook scales off, on BAS-E53's cohort and
  `krppkrp_cohort_v1`, measures it at fixed nodes; the audit on a gate
  of that arm measures it in play.
- *"The mate drive and the Lucena scale may mislead king moves."* The
  same two instruments (§11.2).
- *"The search resolves the large static overclaims."* Measured in play
  (§3.3) and by B.9.3's search-resolved residual for V3, V4 and V6
  (`analysis/c75_routed_verdicts_lab_2026-11-17.md`).
- *"More time removes two thirds of the discards."* Two clocks, one
  opponent. BAS-D23's bracket (21,000, 64,000 and 190,000 nodes) on the
  discard positions would give the curve; `narrow.json` lists them.
- *"The endings above seven men are no worse."* C.4.1's phase read only.
  No built or planned instrument gives verdicts there.

## 14. Recipes and provenance

Python from `.venv` (3.15.2, python-chess 1.11.2). Clang 23.1.6, Ninja,
`-DCMAKE_BUILD_TYPE=Release -DPORTABLE_BUILD=ON -DUSE_PEXT=ON`, on
master's `76dd5f9` sources.

- Tune build `build/c52-tune/basilisk.exe` (`-DTUNE=ON`), SHA-256
  389CFFC0F843…, `bench 13` 3,525,148.
- Texel build `build/c52-texel/basilisk-texel.exe` (`-DTEXEL=ON`),
  SHA-256 D2853A397998….
- Games: `tools/results/c44-sprt/games.pgn` (SHA-256 C7FF20C7B2CB…,
  9,788 official games), `tools/results/c44-frontier/games.pgn`,
  `tools/results/c44-frontier10/games.pgn` (3,000 each). Each audit's
  JSON carries its PGN's hash.
- Tables: `D:/chess/tablebases/syzygy3456` and
  `D:/chess/tablebases/syzygy7` (KRPP-KRP only).

```
python tools/diag/endgame_game_audit.py tools/results/c44-sprt/games.pgn \
    --tables D:/chess/tablebases/syzygy3456 --tables D:/chess/tablebases/syzygy7 \
    --workers 24 --top 400 --out tools/results/c52/audit-sprt.json
```

- The same for `c44-frontier` and `c44-frontier10`; with `--positions
  tools/results/c52/positions-<run>.tsv` for §5's rows. The plain-WDL
  first read is kept beside it as `audit-<run>-wdl.json`.
- `summary.py`, `byrun.py`, `events.py`, `extra.py`, `narrow.py` and
  `clock.py` in `tools/results/c52/` make §3 and §4's tables from the
  JSON; their outputs are the `.txt` files of the same names.
- §5: `static_rows.py` joins the three position files into
  `static_rows.csv`; `basilisk-texel --dump-eval
  tools/results/c52/static_rows.csv > static_rows.eval`; `static_read.py`
  makes the table.
- §6: `python tools/diag/pgn_cohort.py tools/results/c44-sprt/games.pgn
  tools/results/c52/roots_c44sprt.epd --game-step 8 --limit 1200` gives
  the roots (SHA-256 41B68931FBCD…); then, from `tools/diag`,

```
python endgame_search_occurrence.py --engine ../../build/c52-tune/basilisk.exe \
    --suite ../results/c52/roots_c44sprt.epd --nodes 150000 --hash 64 \
    --workers 24 --out ../results/c52/tree-150k.json
```

- §7: `basilisk-texel --dump-row-lines
  tools/texel/data/corpusC/rows/validation.csv headC.validation.lines`,
  then `python class_scale.py <rows> headC.validation.lines 3.1886
  1.115073` (bootstrap seed 52, halves by the first bit of SHA-256 of
  the game id).
