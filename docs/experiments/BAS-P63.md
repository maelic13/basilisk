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

Pending.
