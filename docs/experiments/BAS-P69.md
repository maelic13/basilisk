# BAS-P69

**BAS-P69 — C.4.5: the node beside Stockfish 16's, split by one attribution rule**

- **Registration.** 2026-12-02, C.4.5, before the profile session. The
  packet is `analysis/c45_node_split_2026-12-02.md`; its sections 1 to 8
  are this registration in full. Zero games, no engine change.
- **Question.** How the gap to Stockfish 16's classical evaluation outside
  the evaluation (98 ns a node at `3+0.03` by C.4.2, on its H2) splits
  between the tree's shape, mechanisms Stockfish 16 lacks, and the
  remainder.
- **Arms.** On the game cohort, 1,000 positions at 150,000 nodes, one
  thread, Hash 64 (the packet's section 2 has every hash):
  - Basilisk: C.4.4's gated build
    `tools/test_engines/basilisk-c44-pass-pext-pgo.exe` for the rate, a
    Profile build of the same engine source (master's `47aa69e`) for the
    shares, and a counting build (the head plus
    `tools/results/c45/basilisk-counters.patch`, never committed) for the
    counts. All three: `bench 13` 3,525,148, cohort fingerprint
    22,674,178 01b26df21d9f5031.
  - Stockfish 16 (`68e1e9b3`): BAS-M31's rated binary for the rate, and
    two builds from the local clone by `python tools/run_c45_node.py
    build-sf16`: one with line tables for the shares, one with the pinned
    counter patch for the counts. All three: classical bench 3,684,832,
    `Use NNUE=false`.
- **Attribution rule.** `tools/diag/node_split_rule.json`: a sample is
  charged to the innermost frame of its inline chain that is not
  transparent (library code, and the accessors and primitives a header
  defines), into search side, evaluation, table, board or outside; a
  function rule applies only in its own source file. `python
  tools/diag/node_split.py sweep` proves the rule covers a binary's whole
  code without a sample; both profiled builds pass.
- **Split.** With counts from the counting builds, over the units outside
  the evaluation: the tree's shape is every count difference priced at
  Stockfish's time for it; mechanisms are the registered list M1 to M5
  (correction history, pawn history, the continuation table three plies
  back in the quiet score, low-ply history, the exchange test behind the
  check bonus); the remainder is the rest. Waste W1 (quiets scored and
  never delivered) and W2 (delivered quiets pruned before the make) carry
  registered ceilings.
- **Session.** One, on an idle host on the maintainer's word: three rate
  cycles of the four timed arms (`python tools/run_c45_node.py rates`),
  three profiles of each profiled build (`tools/profile.ps1 -SearchOnly`),
  the counts once each. Only `go` to `bestmove` is timed and sampled.
- **The import's prior** (PLAN C.4.5): of the 98 ns, search side 60 to 80,
  mechanisms 25 to 45, the tree's shape 10 to 25.
- **Prediction (frozen).** Search side 78% of the non-evaluation gap, 80%
  band 60 to 95%; mechanisms 22 ns [12, 34], 5.3% of the node; the tree's
  shape 21 ns [8, 36]; the remainder 35 ns [15, 55]; W1's ceiling 9% of
  the node [4, 14]. P(falsifier) 0.08, P(stop rule) 0.07. The packet's
  section 7 holds the twelve quantities.
- **Falsifier of H2.** The search side holds under half of the
  non-evaluation gap.
- **Stop rule.** Mechanisms and the waste ceilings together under 3% of
  Basilisk's node: the list goes to H.1 and C.8 gains no leaf.
- **Counts (2026-12-02, after registration).** Both counting builds over
  the cohort, the packet's section 9. A node, Basilisk against Stockfish
  16: interior entries 0.689 against 0.627, quiescence entries 0.404
  against 0.459, quiet generations 0.243 against 0.124, quiets scored 4.62
  against 3.16. Both leave about 72% of scored quiets undelivered.
  Basilisk's interior quiet stages end at the list in 21%, at the count
  rule in 44% and at a cutoff in 35%, 79% of those on the first quiet
  delivered; 54% of delivered quiets are pruned before the make, 44% by
  futility. Three of the four count predictions held; Stockfish's
  interior share was above its band.
- **Result.** Pending the session.
