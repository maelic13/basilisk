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
