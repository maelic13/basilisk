# BAS-P64

**BAS-P64 — C.4.3 E2, the material entry holds what the counts decide: the pooled `bench` read**

- **Registration.** 2026-11-30, C.4.3, after the arms' pools and before any timed
  read. Run by the agent on the maintainer's word that the host is idle, after
  checking that no other process loads it.
- **Arms.** Two pools of four final-PGO builds (`tools/nps_pool.ps1`, PEXT, clang
  23.1.5):
  - `c43-e1` at `bc77d79`, E1, the kept head (BAS-P62; the later commits before
    E2 change only tooling and records);
  - `c43-e2` at `8a4f5f6`, E2 alone on it.
- **The item** (`analysis/c42_speed_research_2026-11-28.md` §9). The imbalance
  cache's entry, keyed as before by the ten piece counts under the tables'
  generation, also holds what the evaluation derived from those counts on
  every call:
  - both sides' non-pawn material, read by the lazy exits, `winnable` and
    space's gate;
  - the taper's phase and the piece-count phase;
  - each side's pawns;
  - the general scale factor's count tests: one bishop each, a bishop each
    alone, a rook each alone, and the one-queen factor.
- **The layer, by proof.** Where both sides have a pawn and a knight, bishop or
  queen is on the board, the endgame layer and the mate drive no longer run.
  The layer is silent on every such position:
  - its known-endgame block needs a lone king or a pawnless side;
  - its rook-ending step needs a board without knights, bishops and queens;
  - its opposite-bishop step is off in the rebuilt evaluation.

  The drive is 0 there too, since it needs a pawnless losing side. Rec and
  traced builds still run both, for their records.
- **Exactness before the read** (packet §6.3; `tools/results/c43-e2/`):
  - `bench 13` 3,525,148 on Release, Tune, Diag and Ablate;
  - the cohort fingerprint 22,674,178 01b26df21d9f5031, the base's;
  - the tuner's `--verify` exact on C's validation rows, played hash
    fb1ed67763bb0dac unchanged;
  - CTest 59/59 with the allocation guard;
  - `test_eval` gains a test of the entry, reading 14,228 positions (the
    purity sample and the fixture's rows) fresh and warm:
    - every field against its direct computation;
    - where the entry calls the layer silent, the layer and the drive run on
      eleven scores and every phase and must leave each untouched;
    - it reaches each branch: 11,173 silent positions, 892 with one queen,
      975 with a rook each, 210 with a bishop each;
    - two planted faults fail it: a one-queen factor off by one, and the
      silence claimed where only one side has a pawn, caught by the layer
      run alone (1,784 and 1,984 reads);
  - `hot_path_calls.py`: 14 hits, 0 unknown;
  - the evaluation's PGO code (`rb::Evaluation<false, true>::value`): 7,210
    instructions with E1, 6,941 with E2 (34,272 and 32,704 bytes);
  - the board is untouched, so the oracle is not rebuilt.
- **Read.** `tools/nps_read.ps1 -Base c43-e1 -Cand c43-e2`, gain form, PROCESS
  *NPS*: accepted at +0.9% or more in two cycles, or at +0.5% or more with the
  lower bound above 0 in six. No cohort guard: E2 adds no work to the make
  (packet §6.4).
- **Prediction (packet §7, frozen).** +1.0%, 80% band [+0.2%, +2.2%];
  P(accepted) 0.55.
- **Keep rule.** E2 is kept when this read accepts it. A failure is the pass's
  first failed item since E1 was kept. Two consecutive failures stop the pass
  (packet §6.5).

#### RESULT

Agent-run, 2026-11-30 (`tools/results/p64-e2-bench-r2/`). A first start in
`p64-e2-bench/` was stopped before any timed cycle. It waited 18 minutes for a
quiet host while another session compiled a Rust benchmark, and holds only
warm-ups. The read ran once that session was done. It was clean: host load
1.9% and 2.2% with no other process busy, each arm's two cycles agree within
0.8%, and every run reproduced 3,525,148.

- `c43-e1` 2.3832M, `c43-e2` 2.4389M a second (means of build medians). Every
  E2 build is faster than every E1 build.
- **E2: +2.34%, 95% interval [+1.87%, +2.82%]: ACCEPT at step 1.** E2 is kept.
- Calibration: above the frozen band [+0.2%, +2.2%] and its point +1.0%. The
  layer and the drive skipped on most positions were not priced in the
  packet's estimate, which counted only the count-derived work (about 0.8% of
  samples). The evaluation's PGO code shrank by 269 instructions.
