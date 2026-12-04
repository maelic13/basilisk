# BAS-D26

**BAS-D26 — C.5.6: rook-ending only-move precision, three questions on BAS-E53's frozen nodes**

- Date / owner / calibration category: 2026-12-04; agent, PLAN C.5.6;
  endgames, diagnostic (zero games).
- **Registered before any number.** This entry is committed before the
  first build of its arms and before any arm answers a node.
- Baseline source: the `c52-endgame-occurrence` branch, whose engine
  source is master's (`76dd5f9`; engine source last changed in
  `d74d917`), `bench 13` 3,525,148.
- Candidate arms: throwaway builds of the same source with
  `tools/results/c56/arm_patch.py` applied, `drive` or `lucena`. They are
  cited by that recipe, never by a hash.
  - `drive`: `mate_drive_eg` (`src/eval_endgame.h`) returns 0 in rook
    endings with pawns: the side the score favours has a pawn, the other
    side has a rook, and no queen or minor is on the board.
  - `lucena`: where the rook-ending scale lifts the score (only
    `krpkr_scale`'s two Lucena branches return more than `SCALE_NORMAL`),
    the scaled score is held to 300 cp either way, under the 5th centile
    (307) of the head's won quiet KQ-KR scores in C.5.2's game rows
    (median 448), so the line that queens into KQ-KR never scores below
    waiting.
- Builds: Clang 23.1.6, Ninja, `-DCMAKE_BUILD_TYPE=Release
  -DPORTABLE_BUILD=ON -DUSE_PEXT=ON`, no PGO, target `basilisk`;
  `build/c56-head` from the branch, `build/c56-drive` and
  `build/c56-lucena` from local clones with the arm applied. Each one's
  SHA-256 and `bench 13` go in the RESULT.
- Stockfish 16 HCE: `D:\chess\engines\stockfish-16-x64-bmi2-classical-pgo.exe`,
  SHA-256 041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442
  (BAS-M32's), `Use NNUE=false`. `narrow_node_probe.py` gained
  `--option` for it; with the option the test position
  `8/5r2/p7/2R5/P2Pk3/8/1K6/8 w` scores +69 at 20,000 nodes against +321
  without, and a misspelt option name is refused.
- Research question (PLAN C.5.6, C.5.2's packet §11.2): at the deployed
  budget, on BAS-E53's narrow nodes,
  1. does the head still trail a classical Stockfish, as it trailed
     Stockfish's network on the evaluation before the rebuild, or is it
     level, as the game audit (BAS-D25) finds in play;
  2. does shutting the mate drive in rook endings with pawns make the
     head find more only-moves;
  3. does holding the Lucena lift under KQ-KR's score?
- Hypotheses, from code reading only (the packet's §8):
  - the drive's king chase (5 a square of the defending king from the
    centre, 4 a square the kings close) rewards king moves that do not
    win in endings won by the pawn, and 29 of the 79 wins thrown in rook
    endings with pawns were king moves;
  - the Lucena lift scores waiting above queening: 28.7% of won quiet
    KRP-KR rows score above KQ-KR's median.
- The four questions, for the arms (`agents/research.md`):
  1. Mechanism: the evaluation's ordering of quiet king and rook moves at
     nodes where one or two keep the win. Neither arm adds knowledge; each
     removes a term suspected of pointing the wrong way.
  2. Interactions: `krpkr_scale`'s floored draw rules (V3) and
     `krppkrp_scale` (V4), which act on the same score after the drive is
     added (`src/eval_rb.h`, `evaluate`); `general_scale_factor`; the
     drive's taper by piece phase; the `layer_silent` proof in
     `src/eval.cpp`, which the drive arm keeps (it only shuts the drive
     where it was open); correction history over layer scores (E7, C.8);
     rule-50 damping; the TT.
  3. Invariants (DESIGN §3): white-perspective score through the layer;
     no static score near the mate band (both arms only lower scores);
     the scale floor untouched; `bench` cost measured, not assumed
     (BAS-E54).
  4. Falsifier: below.
- Competing explanations: the narrow-node failures are the search's
  (late-move reductions and pruning of quiet moves at these nodes), not
  the evaluation's, so no evaluation arm moves them; the frozen nodes lie
  on the September head's trajectory, not today's.

#### CONDITIONS

- Node set: `tools/results/narrow-nodes-6.5.a/nodes.json` (BAS-E53's,
  SHA-256 1E171DA7B11FD55427315478C7ECEE3C1423C47CF160E240A056A2AC38FD87D9),
  841 White-to-move clean-win nodes from 24 KRP-KR wins
  (`tools/diag/endgame_cohort_v1`) and 24 KRPP-KRP wins
  (`tools/diag/krppkrp_cohort_v1`). Buckets, fixed by BAS-E53: narrow
  ≤ 3 winning moves (161: KRP-KR 82, KRPP-KRP 79), mid 4 to 9 (133),
  wide ≥ 10 (547, the control).
- Each arm: `narrow_node_probe.py arm`, 64,000 nodes a move (BAS-D23's
  median search with three to six men, 63,876), Hash 16, Threads 1,
  `SyzygyPath` cleared, a fresh game for every node. The winning moves
  are re-read from `D:/chess/tablebases/syzygy3456` and
  `D:/chess/tablebases/syzygy7`.
- Arms, in this order: `head`, `head2` (the same binary again),
  `sf16hce`, `drive`, `lucena`. Summary with `head` as the reference.
- Wire checks before the arms: each arm's root score at `go depth 1`,
  fresh game, against the head's on its test position. `drive`: the
  KRPP-KR position `4k3/8/8/8/2PP4/8/5r2/2K4R w - - 0 1` scores lower.
  `lucena`: the Lucena position `8/4PK2/8/8/8/k7/1r6/4R3 w - - 0 1`
  scores at most about 300 where the head scores more.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-04, before any number

- Expected diagnostic movement:
  - `head` and `head2` choose the same move at all 841 nodes.
  - `bench 13`: `drive` within 1% of 3,525,148, possibly equal; `lucena`
    equal or within 0.2% (Lucena positions are rare in the bench).
  - `drive` changes the move at 5 to 40 of the 841 nodes, `lucena` at 0
    to 10.
- Q1: the head preserves 88% to 96% of the narrow nodes (point 92%),
  Stockfish 16 HCE 90% to 98% (point 94%); paired, |z| < 2.0 with
  probability 0.65. The wide bucket at 99% or more for both.
- Q2: `drive` against the head on the narrow nodes, |z| < 2.0 with
  probability 0.8; an improvement at z ≥ 2.0 with probability 0.08.
- Q3: `lucena` the same, |z| < 2.0 with probability 0.85; an improvement
  at z ≥ 2.0 with probability 0.07.
- Elo: not defensible; no game is played. The family's whole bound in
  play is 2.4 Elo (BAS-D25).
- Confidence: low to moderate. The basis is the game audit's parity with
  Stockfish 16 HCE, and that the routed scales were silent at the roots
  where wins were thrown.
- Most likely failure mode: both arms null, because the failures are the
  search's quiet-move handling at narrow nodes; and 161 narrow nodes
  cannot see an effect of two or three nodes.

#### VERDICT RULES AND STOPPING

- Instrument: if `head` and `head2` differ at any node, the read is void
  until that is explained. If an arm fails its wire check, it is fixed
  before it answers a node.
- An arm **moves the cohort** if, on the 161 narrow nodes paired against
  `head`, McNemar z ≥ 2.0 in its favour and it loses no more than 2 wide
  nodes net. It **harms** at z ≤ −2.0. Otherwise it is null. Per-family
  rows are reported and decide nothing.
- Q1: the head **trails** Stockfish 16 HCE if Stockfish's z ≥ 2.0 on the
  narrow nodes. Then the parity in play hides a narrow-node deficit, and
  the leaf records it as an open question for Phase H's list; it does
  not by itself open an arm.
- Stopping: one run of each arm at 64,000 nodes on the frozen set;
  nothing else is run on it before the RESULT. An arm that moves the
  cohort is confirmed on a fresh node set, extracted by `build/c56-head`
  at 64,000 nodes from the same two cohorts, by the same rule, before it
  goes to the next evaluation gate's game audit (PLAN C.5.6). If neither
  arm moves the cohort, C.5.6 closes as a justified no-change.
- Not deciding, reported beside: BAS-E53's kept arms (the head of
  2026-09-07 at 60,000 nodes and Stockfish's network at 60,000), which
  differ in build and budget.

#### RESULT — 2026-12-04

- **Builds** (`tools/results/c56/build.sh`, the recipe above):
  - `build/c56-head`, SHA-256
    B0D403402A6A721DC126694A22D5645FFDA345DA7022FE871B8554AA17B86A21,
    `bench 13` 3,525,148: the head's fingerprint.
  - `build/c56-drive`, 5D66EACB805D883E20052E7C8E7962C7E11536CB6BEDCF47D292D749373B2480,
    `bench 13` 3,247,714 (−7.9%).
  - `build/c56-lucena`, 96A057CEC4598A851DB27115300D246D39150795BD9BB8F5F05344B17F888F4F,
    `bench 13` 3,760,093 (+6.7%).
  - The arms, as applied (`tools/results/c56/arm-<arm>.patch`): `drive`
    adds `rook_ending_with_pawns` (the winning side has a pawn, the losing
    side a rook, no queen, bishop or knight on the board) and opens the
    drive only where it is false; `lucena` adds, after the rook-ending
    scale is applied, `if (scale > SCALE_NORMAL) score =
    std::max(-300, std::min(300, score));`.
- **Wire checks, amended before any arm answered a node.** The registered
  depth-1 check passed for `drive` (186 on the head, 160 on the arm) and
  could not test `lucena`: at depth 1 White promotes, so the root score
  (2,320 and 1,040) is the queening line's, not the Lucena position's.
  Both were then read as static scores through Texel builds of the same
  three sources (`basilisk-texel --dump-eval`):
  - the Lucena position: head 2,170, `lucena` 321 (the 300 clamp and the
    tempo), `drive` 2,080;
  - the KRPP-KR position: 168 on all three, under the drive's ±200 gate,
    so the drive acts there only below the root.
  Both arms are live.
- **Instrument:** `head` and `head2` chose the same move at all 841
  nodes. The arms changed 372 (`sf16hce`), 141 (`drive`) and 95
  (`lucena`) of the 841 moves.
- **Deciding result**, 64,000 nodes a move:

| Arm | Narrow (161) | Mid (133) | Wide (547) | Narrow, paired against `head`: arm only / head only, z |
|---|---:|---:|---:|---|
| `head` | 156 (96.9%) | 133 | 547 | |
| `head2` | 156 | 133 | 547 | 0 / 0, 0.00 |
| `sf16hce` | 156 | 133 | 547 | 3 / 3, 0.00 |
| `drive` | 155 | 131 | 547 | 3 / 4, −0.38 |
| `lucena` | 156 | 132 | 547 | 0 / 0, 0.00 |

- By family: KRP-KR's 82 narrow nodes are all kept by `head`, `head2`,
  `sf16hce` and `lucena`, 81 by `drive`. Every miss of the head is a
  KRPP-KRP node (74 of 79 kept), two of them (EG0006 and EG0019 at their
  first ply) missed by every arm.
- **Q1: level.** The head does not trail Stockfish 16 HCE on the narrow
  nodes (z 0.00). Beside it, not deciding: the head of 2026-09-07 kept 147
  of the 161 at 60,000 nodes (BAS-E53), and Stockfish's network 160.
- **Q2: null.** `drive` z −0.38; it loses 2 mid nodes and no wide node.
- **Q3: null.** `lucena` keeps the same 156 narrow nodes; it loses 1 mid
  node. KRP-KR's narrow nodes, where the lift acts at the root, leave it
  no room: the head keeps all 82.
- Disposition: **no-change.** Neither arm moves the cohort, so C.5.6
  closes as a justified no-change and no confirmation set is extracted.

#### PREDICTION CALIBRATION

- `head` = `head2`: as predicted.
- `bench 13`: wrong. Predicted within 1% for `drive` and 0.2% for
  `lucena`; read −7.9% and +6.7%. Both terms reach the bench's trees far
  more than the code reading suggested.
- Moves changed: wrong by an order of magnitude. Predicted 5 to 40 and 0
  to 10; read 141 and 95. The terms are active across rook endings; they
  change which winning move is played, not whether one is found.
- Q1: the head's 96.9% sits just above the predicted 88% to 96%;
  Stockfish 16 HCE's 96.9% is inside 90% to 98%; |z| < 2 as predicted
  (0.65).
- Q2 and Q3: null, as predicted (0.8 and 0.85).
- What the causal model got wrong: it expected the BAS-E53 deficit to be
  partly still there. On the rebuilt evaluation the head keeps 156 of
  161 narrow nodes where it kept 147, and every remaining miss is in
  KRPP-KRP, where neither suspect term acts at the root.
- Conditional lesson: a term that changes many moves at a node set can
  still change none of its outcomes; count changed moves beside
  preserved nodes before reading a null as an inactive arm. And a
  depth-1 wire check on a position with a promotion reads the promotion.
- Retry trigger: BAS-D25's family trigger in KRP-KR or KRPP-KR on a
  later gate's games; or a narrow-node set extracted by the head of the
  day that misses nodes where the drive or the lift changes the move.
  V4's trigger (C.5.4) is not tested here: no arm switched the KRPP-KRP
  table off.
- Artifacts: `tools/results/c56/` — `build.sh`, `arm_patch.py`,
  `arm-<arm>.patch`, `bench-<build>.log`, `wire.py`, `wire.txt`,
  `wire.csv`, `wire-static.txt`, `arms.sh`, `arm-<label>.json` and
  `.log`, `summary.json`, `summary.txt`, `moves.txt`.
