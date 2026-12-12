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
