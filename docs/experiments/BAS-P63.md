# BAS-P63

**BAS-P63 — C.4.3 E1 at one engine on the game cohort: the guard**

- **Registration.** 2026-11-30, C.4.3, with BAS-P62 and before either read.
  Maintainer-run on an idle host.
- **Arms.** BAS-P62's two pools, `c43-base` and `c43-e1`.
- **Why a guard** (packet §6.4). E1 adds work to the make, which also runs where
  no evaluation follows, and `bench` alone cannot price that.
- **Read.** `tools/cohort_read.py run --engines 1` (admitted by BAS-P54): the
  game cohort at 150,000 nodes a position, Hash 64, one `guard` contrast
  `c43-base` against `c43-e1`.
- **Prediction (packet §7, frozen).** About three quarters of BAS-P62's figure:
  +1.5%, 80% band [+0.4%, +2.6%].
- **Rule.** No resolved loss: an estimate above −0.5% and an upper bound at 0 or
  above. Falsifier: a gain on `bench` (BAS-P62) with a resolved loss here means
  §2.4's model of the work as instructions is wrong for this item.

#### RESULT

Maintainer-run, 2026-11-30 (`tools/results/p63-e1-cohort1/`). The maintainer
reports the host was not fully idle; the reader's quiet waits passed, and one
cycle of each arm was disturbed by the 1% rule, which six cycles absorb.

- `c43-base` 2.2443M, `c43-e1` 2.2609M a second (means of build medians).
- **E1: +0.74%, 95% interval [−0.39%, +1.87%]: GUARD_HELD.** No resolved loss
  on the game workload.
- Calibration: inside the frozen band [+0.4%, +2.6%], under its point +1.5%.
