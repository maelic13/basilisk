# BAS-P67

**BAS-P67 — C.4.4: the speed pass at one engine on the game cohort**

- **Registration.** 2026-12-01, C.4.4, with BAS-P65 and before either read.
  Run on the maintainer's word that the host is idle.
- **Arms.** BAS-P65's two pools, `c43-base` and `c43-e2`.
- **Read.** `tools/cohort_read.py run --engines 1` (admitted by BAS-P54): the
  game cohort at 150,000 nodes a position, Hash 64, one `report` contrast
  `c43-base` against `c43-e2`.
- **Prediction (frozen).** E1 kept 0.62 of its `bench` figure here
  (BAS-P63, +0.74% against +1.20%). E2's work is the evaluation, whose share
  of the game cohort's samples is 0.79 of its share on `bench` (BAS-P53's
  profile). So about 0.73 of BAS-P65: +2.6%, 80% band [+1.3%, +3.9%].
- **Falsifier.** A resolved loss: §2.4's model of the work as instructions
  (`analysis/c42_speed_research_2026-11-28.md`) would then be wrong for the
  pass whole.
- **What it decides.** Nothing; the pass's record beside the gate.
