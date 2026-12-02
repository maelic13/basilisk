# BAS-P62

**BAS-P62 — C.4.3 E1, material and the tables kept by the board: the pooled `bench` read**

- **Registration.** 2026-11-30, C.4.3, after the arms' pools and before any timed
  read; BAS-P62 and BAS-P63 are registered together. Maintainer-run on an idle host.
- **Arms.** Two pools of four final-PGO builds (`tools/nps_pool.ps1`, PEXT, clang
  23.1.5):
  - `c43-base` at `18b78cc`, whose engine source is `f549ebe`'s, the C.4.2 head;
  - `c43-e1` at `bc77d79`, E1 alone on it.
- **The item** (`analysis/c42_speed_research_2026-11-28.md` §9). The board keeps
  the two sums `material()` walked every evaluation for. The keyed piece
  helpers update them, unmake restores them from the undo record, and `set_fen`,
  `restore_position` and `rebuild_psq` build them under the tables' generation.
  `material()` reads them only when that generation is current, and otherwise
  walks as before. A `TEXEL_TRACE` build always walks.
- **Exactness before the read** (packet §6.3; `tools/results/c43-e1/`):
  - `bench 13` 3,525,148 on Release, Tune, Diag and Ablate;
  - the cohort fingerprint 22,674,178 01b26df21d9f5031, the base's;
  - the tuner's `--verify` exact on C's 197,304 validation rows, played hash
    fb1ed67763bb0dac unchanged;
  - CTest 59/59 with the allocation guard. Two tests were added and each was
    shown to fail on a planted fault: `test_invariants` seeds the table so
    that `assert_ok` compares real sums, and `test_eval`'s rebake test serves a
    board built before a rebake;
  - `hot_path_calls.py`: 14 hits, 0 unknown, on E1's Profile build and the
    base's. The tool's evaluation root had named `evaluate_full`, which the
    PGO build inlines into `evaluate`, so the check exited 2 on both builds
    until its root was widened (a tooling commit of its own);
  - the oracle rebuilt at `bc77d79` with the updated bridge patch and BAS-O21's
    four patches: conformance 471,519 positions, 0 mismatches; oracle bench
    967,578, unchanged;
  - the evaluation's PGO code (`rb::Evaluation<false, true>::value`, which
    holds `evaluate_full` inlined): 7,233 instructions on the base, 7,210 with
    E1 (34,304 and 34,272 bytes).
- **Read.** `tools/nps_read.ps1 -Base c43-base -Cand c43-e1`, gain form, PROCESS
  *NPS*: accepted at +0.9% or more in two cycles, or at +0.5% or more with the
  lower bound above 0 in six.
- **Prediction (packet §7, frozen).** +2.0%, 80% band [+0.6%, +3.5%];
  P(accepted) 0.75.
- **Keep rule (packet §6.4).** E1 is kept when this read accepts it and BAS-P63's
  guard shows no resolved loss. Falsifier: under +0.5% here means the make's
  added work costs what the walk saved (H3 over H1). E2 is then read once on the
  base, and the pass stops if it fails too.

#### RESULT

**Attempt 1, 2026-11-30, no verdict** (`tools/results/p62-e1-bench/`). The
maintainer reports the host was not fully idle. The recorded load was about 2%,
under the 10% ceiling, but `c43-e1`'s two cycles read 2.280M and 2.320M, 1.75%
apart, against step 1's 1% agreement rule. Both are disturbed, so the rule
repeats step 1. For the record only: +0.86% [−0.65%, +2.38%]. The repeat
reads again from a fresh output directory; attempt 1 is not pooled into it.

**Attempt 2, 2026-11-30, no verdict** (`tools/results/p62-e1-bench-r2/`). Step 1
was clean (host load under 1%, no cycle disturbed) and read +0.79% [+0.43%,
+1.16%], so the read extended (EXTEND). The extension, started about three
minutes later, ran both arms about 2.5% slower than step 1 did. Against
the six-cycle median, `c43-base` cycles 1, 2 and 4 and `c43-e1` cycles 1 and 2
are more than 1% off, and three disturbed cycles in one arm repeat the read
(REPEAT_READ). Host load stayed under 2% throughout. For the record only:
+1.07% [+0.30%, +1.83%]. E1 was ahead in every cycle: +0.95%, +0.63%, +1.38%,
+2.40%, +0.98% and +1.57%. Attempt 3 reads from a fresh directory and runs
`-Extend` straight after step 1, so the two steps are not split by a pause.

**Attempt 3, 2026-11-30, the verdict** (`tools/results/p62-e1-bench-r3/`). Clean:
host load 1.2% and 1.1% with no other process busy, and each arm's two cycles
agree within 0.5%. Every run reproduced 3,525,148.

- `c43-base` 2.4133M, `c43-e1` 2.4423M a second (means of build medians). Every
  E1 build is faster than every base build.
- **E1: +1.20%, 95% interval [+0.61%, +1.80%]: ACCEPT at step 1** (+0.9% or more).
  Step 1 decided, so the read does not extend.
- Calibration: inside the frozen band [+0.6%, +3.5%], under its point +2.0%.
  The two voided attempts' record-only estimates, +0.86% and +1.07%, agree.
- **Keep rule met:** this read accepts and BAS-P63's guard held, so E1 is kept.
  The falsifier did not fire.
