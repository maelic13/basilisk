# BAS-O21

**BAS-O21 — C.5.1.1: the same-search meter on the head, at equal time and at equal nodes**

- Date / owner / category: registered 2026-11-27, before any game;
  maintainer-run, agent-read; measurement.
- Binary: `tools/test_engines/oracle-c511-b5b8817-rebuild.exe`, SHA-256
  CD44AAC920A8C7DF214157BD5A83749D36E1C67F885C4BF8F0BEEAFF3E25A67F.
  Stockfish `9587eeeb`'s search around `b5b8817`'s `src/`,
  byte-identical, built by `tools/oracle/build_oracle.ps1` with
  BAS-O16's four patches in its order. Conformance 471,519 positions, 0
  mismatches; oracle bench 967,578.
- Arms: `Use Basilisk HCE=false`, the donor's own evaluation, against
  `Use Basilisk HCE=true`, the head's (`bench 13` 3,525,148), fixed at
  1500. `EvalAblationMask=0` on both. The first arm's rating less 1500
  is E.
- Research question: how much of the same-search deficit is left on the
  head, and how much of that is the head's evaluation being slower and
  not worse?
- Registration, hypotheses, rules and limits:
  `analysis/c511_residual_2026-11-27.md` §3 to §6 and §9.
- Two reads, 3,000 games each, one seed (`511001`) and so the same
  openings in the same order:
  - `e0`, equal time: `3+0.03`. BAS-O08's, BAS-O14's and BAS-O16's
    conditions.
  - `e0n`, equal nodes: both arms carry `nodestime=1000` and the clock
    is `8+0.08` (`tools/colosseum/gauntlet-node-clock.toml`), so each
    arm has 8,000,000 nodes and 80,000 a move, whatever its speed.
- Registered design and stop rule: no gate; one fixed run per read,
  never extended or replaced.
- Full conditions: `python tools/run_c511_reads.py --read e0` and
  `--read e0n`; Colosseum CLI, two-engine gauntlet, 1,500 cycles, UHO
  `UHO_Lichess_4852_v1.epd` in random order, margin 20 ms, 1T, Hash 64,
  concurrency 14, no adjudication, no tablebases, zero permitted faults.
- Known differences between the arms, as in BAS-O16: the head's
  evaluation has no contempt and no grain, serves Basilisk's endgame
  layer and rule-50 curve, and reaches the search about a quarter larger
  than the donor's. The bridge is 2.07% of the oracle's time (BAS-O07).
- Wire checks, before any game of a read: the binary's hash and
  manifest; the evaluation switch moves `bench 16 1 8 default depth`
  (322,185 nodes and 292,784); for `e0n`, two clock searches of the
  start position count the same nodes and doubling `nodestime` raises
  the count (415,883 twice and 1,291,759; 340,478 twice and 1,324,843).
  Dry runs accepted 2026-11-27; an eight-game smoke of `e0n` had no
  fault and no time loss, 201,107 and 197,263 nodes a move.

#### PRE-REGISTERED PREDICTION — frozen 2026-11-27

Elo, the donor's evaluation over the head's, with an 80% band:

- `e0`: +40, +25 to +55.
- `e0n`: +24, +8 to +40.
- `e0` less `e0n`: +16, +6 to +28.
- `e0n`'s arms agree in nodes a move within 3%: 0.9.
- `e0n`'s 95% lower bound, with drawn bare-king wins rescored, is above
  +10, which opens a matched ablation by cluster: 0.6.
- Basis: BAS-O16 read +42.4 at the seed values, with the donor's arm
  1.129 times as fast. That is 0.175 of a doubling: 10 Elo by the
  textbook rule and 25 by PROCESS's.
- Falsifier: `e0` less `e0n` below zero by more than its interval. A
  slower evaluation cannot gain from equal nodes, so the node clock or
  the pairing is then wrong and neither read is used.
- Flags: `e0n` with the arms' nodes a move more than 3% apart, or with
  time losses above the wrapper's ceiling, decides nothing alone.

#### RESULT — appended 2026-11-27

- Run by the maintainer on 2026-11-27. Both reads complete at 3,000
  games (`tools/results/c511-e0/`, `tools/results/c511-e0n/`): no fault,
  no time loss, and the recount agrees. Table:
  `python tools/diag/c511_table.py` (`tools/results/c511-table.md`).
- **`e0`, equal time: +51.0 Elo [+43.0, +59.0]**, 1099-1239-662,
  pentanomial [32, 232, 619, 501, 116].
  - The donor's arm 2.76M nodes a second and 179,658 nodes a move; the
    head's 2.43M and 162,065: 1.136 and 1.109 times.
  - Clamped bare-king draws: 30, all by the head's arm. Rescored as
    wins: +47.4 [+39.4, +55.5].
- **`e0n`, equal nodes: +28.0 Elo [+19.9, +36.1]**, 970-1301-729,
  pentanomial [49, 285, 639, 430, 97].
  - Nodes a move 176,992 and 178,277, 0.7% apart: not flagged.
  - Clamped draws: 67 by the head's arm and 3 by the donor's. Rescored:
    **+20.5 [+12.3, +28.8]**.
- **`e0` less `e0n`: +23.0 ± 11.4.** The arms' nodes a move went from
  1.109 to 0.993, 0.16 of a doubling: about 145 Elo a doubling,
  PROCESS's figure.
- No falsifier fired and no flag is set.
- By phase, from the games (exploratory; the packet's §11.3):
  - At equal nodes the donor's lead is all at phase 18–24: +0.040
    [+0.032, +0.048] of a point a game. The head's evaluation leads at
    phase 10–17, −0.009 [−0.014, −0.004], and with the clamped draws
    rescored at phase 0–9, −0.010 [−0.017, −0.003].
  - The head's arm runs 0.871 of the donor's nodes a second at phase
    18–24, 0.878 at 10–17 and 0.907 at 0–9.
- Disposition: COMPLETE, a measurement. The packet's rule 2 opens the
  second stage: the rescored lower bound is +12.3 against +10.

#### PREDICTION CALIBRATION — the original prediction is above

- `e0` +40 (band +25 to +55): held, 11 above the point. `e0n` +24 (+8
  to +40): held. The difference +16 (+6 to +28): held, 7 above.
- Nodes a move within 3% (0.9): held. Rule 2 opens the second stage
  (0.6): held, by 2.3 Elo.
- What the model had wrong:
  - It took the two fits since the seed as about +5 carried into the
    donor's search. E(0) reads 8.6 above BAS-O16's, on another seed and
    inside the two reads' error. By phase the full board's credit rose
    from 0.035 to 0.059 a game and the endings' fell from 0.016 to
    0.007: in this search the fits moved the deficit, they did not
    shrink it.
  - It put the speed conversion between the textbook rule and
    PROCESS's. The read sits on PROCESS's.
- Not explained: the head's arm draws 67 bare-king wins on the node
  clock against 30 at equal time. Rule 5's rescoring covers it.
- Objective retry trigger: the next same-search read, at the phase's
  close (C.8), on both clocks.
