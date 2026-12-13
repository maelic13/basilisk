# BAS-O28

**BAS-O28 — C.9: the head's evaluation alone against Stockfish 19's expected score, by material class; zero games**

- Date / owner / category: registered 2026-12-12, before any label;
  agent-run overnight with the maintainer's leave, agent-read; observation.
- Instrument: `tools/diag/reference_read.py`, after RAR-O10's recipe
  (`analysis/rarog_import_2026-11-21.md` §2.4).
- Evaluations, each static and alone:
  - the head (`build/c9-texel/basilisk-texel.exe` at `85b0aab`, `806BB4C6…`);
  - the C.0 head, 1.11.0's (`tools/results/c9/basilisk-texel-v1110.exe`,
    `BDBF4593…`);
  - Stockfish 11's, and Stockfish 16's classical one.
- **Read 1, where the evaluation stands.** 10,000 positions from the 5,510
  games of BAS-S70, at most two a game, from the ninth ply on, not in check,
  seed 900002. Both its arms play the head's evaluation, and no fit has seen
  its games. The label is Stockfish 19's expected score at 1,000,000 nodes
  (Hash 64, 1T, a new game each).
- **Read 2, the pawn races** (PLAN §2, *Known defects*, C.9's row). The
  pawn-only rows of BAS-O25's sample S1, with the labels it already holds at
  200,000 nodes; no new search. They are split by the rule of the square: a
  *race* is a position where some passed pawn's promotion square is out of
  the enemy king's reach.
- Reading, fixed in the tool: games with an even number fit each scale, the
  odd ones are read; quiet positions are the verdict's population, all
  positions are reported beside; intervals resample games.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-12

- Skill margin of the head over Stockfish 11 on quiet positions: **+0.005**,
  80% band −0.010 to +0.020. At C.0 the head trailed the donor by 0.019
  (BAS-O10).
- Over the C.0 head: **+0.020**, band +0.010 to +0.035; the interval above
  zero: 0.9.
- Read 2 shows a defect by the rule below: 0.25.

#### Registered rule

- Read 1 locates and accepts nothing.
- Read 2 **shows the defect** when Stockfish 11's own-scale margin on the
  race rows is wholly below zero (the head worse) and the margin on the other
  pawn rows is not below it. Then it goes to PLAN's known defects with an
  owner. Otherwise the question closes as not shown.
- One sample, one labelling run, one read.
- Limits: a loss against a reference is not Elo. The reference is a search
  and the evaluations are static. Read 2's labels are at fewer nodes than
  read 1's.

#### RESULT — append after exposure

Read 2026-12-12; both reads scored every position.

**Read 1** (`tools/results/c9/reference/`): 10,000 labels, 8,099 positions
quiet, 4,060 of them in the read half.

| Evaluation | Skill | Spearman | The head's margin in skill |
|---|---:|---:|---|
| the head | **0.2985** | 0.870 | |
| Stockfish 11 | 0.2902 | 0.860 | +0.0083 [+0.0039, +0.0127] |
| the C.0 head | 0.2850 | 0.839 | +0.0135 [+0.0071, +0.0196] |
| Stockfish 16 classical | 0.2835 | 0.858 | +0.0149 [+0.0106, +0.0191] |

- On all positions the order is the same against the two Stockfish
  evaluations (+0.0066 and +0.0139, both intervals above zero). Against the
  C.0 head it is +0.0023 [−0.0026, +0.0072], not resolved.
- By class, at each class's own scale, quiet positions, the head's margin in
  cross-entropy × 1,000:

  | Class | Rows | C.0 head | Stockfish 11 |
  |---|---:|---|---|
  | rook v rook | 273 | +14.7 [+4.5, +24.8] | +3.1 [−7.0, +12.5] |
  | phase 3–4, other | 260 | +18.5 [+8.3, +31.4] | +1.7 [−5.3, +8.4] |
  | phase 5–8 | 1,075 | +7.3 [+1.7, +13.2] | +4.2 [+0.3, +8.5] |
  | phase 9–14 | 753 | −7.0 [−18.3, +3.6] | +5.5 [−0.7, +11.8] |
  | phase 15–19 | 384 | +1.9 [−16.8, +20.6] | +12.7 [+1.6, +24.4] |
  | phase 20–24 | 925 | +24.3 [+14.3, +33.7] | +3.7 [−2.9, +11.7] |

- The programme moved the evaluation on the full board, where C.0 placed two
  thirds of the deficit, and in the rook and light endings. Between phases 9
  and 19 no movement is resolved. No class reads the head behind Stockfish 11.

**Read 2, the pawn races** (`tools/results/c9/races/`): 8,888 pawn-only rows,
4,436 in the read half, at each group's own scale:

| Rows | Count | Stockfish 11 | Stockfish 16 | C.0 head |
|---|---:|---|---|---|
| race | 1,468 | +9.8 [+4.9, +15.3] | +15.3 [+10.6, +20.5] | +54.4 [+41.5, +68.1] |
| no race | 2,968 | +12.1 [+7.7, +16.8] | +14.3 [+9.2, +19.5] | +13.7 [+7.0, +19.8] |

- **The defect is not shown.** The rule asks for the race rows wholly below
  zero, and they are wholly above. The head reads races better than either
  Stockfish evaluation, and the rebuild gained most exactly there.
- **A limit the registration missed:** these are train rows of corpora C and
  D, on which the head was fitted, and the Stockfish evaluations were not.
  The label is another one (the reference's score, not the game's result) and
  the fit had 3.5 million rows for about 1,000 slots, so the advantage should
  be small, but it was not measured. Read 1's held-out sample has too few
  pawn endings to read them apart.
- Disposition: OBSERVATION. PLAN's row on pawn races closes as not shown.

#### PREDICTION CALIBRATION

- Over Stockfish 11 +0.005 (band −0.010 to +0.020): held. Over the C.0 head
  +0.020 (band +0.010 to +0.035): held, at +0.0135; the interval above zero
  (0.9): it is. A race defect (0.25): not shown.
- Objective retry trigger: a race lost or drawn from a won pawn ending in a
  standing audit's games.
