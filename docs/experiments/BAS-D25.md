# BAS-D25

**BAS-D25 — C.5.2: where the head's games lose half points in tablebase endings, and what kind of move loses them**

- Date / owner / calibration category: 2026-12-04; agent, PLAN C.5.2;
  endgames, diagnostic (no playing verdict).
- **Not registered before exposure.** The reads were run while their
  instruments were being built, and the game audit was corrected after
  its first numbers (see *Correction*). There is no prospective
  prediction and none is written after the fact. Everything here is an
  observation.
- Head: master's `76dd5f9` (engine source last changed in `d74d917`),
  `bench 13` 3,525,148. Tune build `build/c52-tune/basilisk.exe`
  (SHA-256 389CFFC0F843…) and Texel build
  `build/c52-texel/basilisk-texel.exe` (D2853A397998…), Clang 23.1.6,
  Release, PEXT, non-PGO; the reads are node-limited or static.
- Question: in which endgame families do games lose half points, how
  often are the families reached on the board and in the tree, and is
  the loss a recogniser's, a scale's, move quality or conversion?
- Instruments:
  - `tools/diag/endgame_game_audit.py` (new): every game walked once
    against Syzygy, by material signature. It counts the games that
    reach a family, the verdict at entry, and *discards*: moves that
    lower the mover's verdict, in half points, charged to the engine
    that played them.
  - `tools/diag/endgame_search_occurrence.py`, extended with a node
    budget and a split by root.
  - Scripts kept with the results in `tools/results/c52/`.
- Inputs, all kept, no game played:
  - BAS-P68's 9,788 self-play games (both sides the head's evaluation
    and search), BAS-M32's 3,000 against Stockfish 16 HCE at `3+0.03`
    and BAS-M33's 3,000 at `10+0.1`; UHO book, one thread, Hash 64, no
    tablebases, no adjudication;
  - Syzygy 3 to 6 men with DTZ, and the seven-man KRPP-KRP pair;
  - corpus C's validation split, 197,304 quiet rows (the test split was
    not opened);
  - 1,200 roots from the self-play games, 150,000 nodes each.
- The derivation, tables and recipes:
  `analysis/c52_endgame_occurrence_2026-12-04.md`.

#### CORRECTION — 2026-12-04, after the first read

- The first audit used the plain WDL verdict: 363 discarded half points
  for Basilisk, 80 for Stockfish.
- WDL does not read the game's fifty-move counter. 65 and 28 of those
  half points were moves on the counter's last ply, or moves about a
  win that could no longer be forced before the counter ran out.
- The audit now reads the counter through the DTZ tables, and charges
  the move that let a win run out. The first read is kept as
  `audit-<run>-wdl.json`. Every figure below is the corrected read.

#### RESULT — 2026-12-04

- **Occurrence.** 63% to 66% of games reach seven men or fewer.
  KRPP-KRP is reached in 10.7% of self-play games, KRP-KR in 6.4%,
  KRPP-KR in 6.2%; no common family rests on a few games. In the trees
  of 1,027 roots of eight men or more, 8.58% of evaluations are at seven
  men or fewer; KRPP-KRP is met from 349 of those roots.
- **Discards, half points:**

| | Engine-games | Discards | Per 1,000 | Net against the first verdict |
|---|---:|---:|---:|---:|
| Basilisk, self-play | 19,576 | 265 | 13.5 | 87 |
| Basilisk against Stockfish 16 HCE, `3+0.03` | 3,000 | 40 | 13.3 | 8 |
| Stockfish 16 HCE, the same games | 3,000 | 50 | 16.7 | 18 |
| Basilisk against Stockfish 16 HCE, `10+0.1` | 3,000 | 13 | 4.3 | 6 |
| Stockfish 16 HCE, the same games | 3,000 | 12 | 4.0 | 5 |

- **By family, Basilisk's 318:** KRPP-KRP 123, KQP-KQ 57, KRPP-KR 28,
  KRP-KR 11, KRP-KRP 10; rook endings with pawns 172 (54%), queen
  endings with pawns 73 (23%). Against the frontier the two groups are
  level with Stockfish: 21 against 23, and 14 against 15.
- **No discard by either engine** in KP-K (739 games), KBP-K (277), the
  pawn endings of six men (1,242), KR-KP, KQ-KP, KBN-K (42 of 42 won),
  KBB-K, KNN-K, KNN-KP and the bare-king mates.
- **V6's families:** KR-KB and KR-KN lost 3 half points in 254 games
  and converted all 72 won entries.
- **Kind.** 166 of Basilisk's 318 discards (52%) were played where one
  move kept the verdict and 250 (79%) where one or two did. In 272 (86%)
  every keeping move was quiet. The mover's own score at the move:
  KRPP-KRP +318 when throwing a win and −268 when losing a draw; KQP-KQ
  +669 and −616. Stockfish plays KRPP-KRP at ±85 to ±89 and discards
  as much.
- **Static evaluation on 232,037 quiet game positions with a verdict:**
  drawn KRP-KB +413, drawn KBP-KP +330, drawn KQ-KP +733, drawn KRPP-KR
  +278, drawn KQP-KQ +247; KR-KB and KR-KN score every won position
  under +150. The families with the largest static error are not the
  ones that lose half points.
- **Class scale on corpus C:** candidate A's three class multipliers
  (pawns only 1.10, rook against rook 0.94, opposite bishops 0.91) take
  0.022% off the held-out loss, −2.0e-5 [−3.3e-5, −0.8e-5].
- Verification: the audit's 17 unit tests and the occurrence tool's 5;
  the tune build's `bench 13` is 3,525,148; after the correction every
  one of the 380 discards re-reads as real under the counter
  (`clock-after.txt`).

- What it does not say:
  - anything about endings of more than seven men, or of seven men
    other than KRPP-KRP: no table;
  - what a discard costs. Many are handed back; the net column is the
    result's shortfall, and it is a third of the gross in self-play;
  - Elo for any change. Perfect play from the first tablebase position
    bounds the whole surface at 40 half points in 3,000 games at
    `3+0.03` (4.6 Elo) and 13 at `10+0.1` (1.5 Elo);
  - a rule's error rate: game positions sit where the engine steered.
    B.9.3's exhaustive reads measure that.
- Limits: a DTZ value can be a ply off, so a verdict within a ply of
  the counter's edge is uncertain; self-play discards belong to both
  sides at once; two clocks and one foreign opponent.
- Conditional lesson: a WDL-only game audit overstates discards by a
  fifth to a third, and the overstatement is uneven by family (KRB-KR
  25 against 5). Read the counter.
- Disposition: OBSERVATION. It ranks C.5's remaining leaves (the
  packet's §9 to §11) and accepts nothing.
- Retry trigger for a family's work: the audit on a later gate's games
  shows Basilisk losing three or more half points in the family against
  a foreign engine, or clearly more than its opponent.
- Artifacts: `tools/results/c52/` — `audit-<run>.json` and `.txt`,
  `positions-<run>.tsv`, `narrow.json`, `static_rows.*`,
  `tree-150k.json`, `class_scale.txt`, and the scripts that made the
  packet's tables.

#### DECISION — 2026-12-04, maintainer

- The packet's §11 is accepted whole. Three of C.5's leaves close
  without a change on this entry's read: nothing is built and no game
  is played for them. Disposition of each: no-change.
- **C.5.3.** No static fit of the scale-factor and complexity numbers
  by class; they stay on C.7's surface. Candidate A, the class
  multipliers (`analysis/rarog_import_2026-11-26.md` §3), is dropped:
  its three classes take 0.022% off corpus C's held-out loss, and the
  endings' lost half points are not a scale problem. The donor scalers
  the rebuild did not port, and E3's order question, have no measured
  cost.
  - Retry trigger: the audit on a later gate's games shows
    opposite-bishop or pawn endings losing verdict half points (none at
    six men or fewer here), or C.7's screen finds a scale number active.
- **C.5.4** (group B). V3, V4 and V6 stay known limitations, with no fitted table
  or evaluator. Candidate B, the pawn-race term
  (`analysis/rarog_import_2026-11-26.md` §4), is dropped: no pawn
  ending of six men or fewer lost a half point in 1,242 games.
  - Retry trigger, for each family: three or more half points lost by
    Basilisk in it in one gate's games against a foreign engine, read by
    the audit. For V4 also: C.5.6's cohort shows the discount, not the
    search, hiding the winning move.
- **C.5.5** (the lower-yield remainder). Its families lost no half point as the side to convert.
  V5 stays a known limitation.
  - Retry trigger: V5's stands, a KBN-K game lost to a fork or trap in
    any gate's conversion read; for the families, the family trigger
    above.
- C.5.6 keeps three bounded questions with no gate of its own, and
  C.5.7 closes the cluster on a record, with the audit run on every
  later evaluation gate's games, both arms.
- PLAN renumbered C.5's leaves the same day so that the closed ones come
  first: C.5.4 became C.5.6, C.5.5 became C.5.4 and C.5.6 became C.5.5.
  This section uses the new numbers; the RESULT above and the packet use
  the earlier ones.
