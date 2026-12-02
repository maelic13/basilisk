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

#### RESULT

Agent-run, 2026-12-01, on the idle host after BAS-P66;
`tools/results/p67-pass-cohort1/`. Cycle 1 is disturbed in both arms (foreign
load 1.05 CPUs, each arm's level more than 1% under its median); cycles 2 to 6
ran at 0.11 to 0.13 CPUs. One disturbed cycle is absorbed by the rule.

| Arm | Mean of build medians | Cycle levels |
|---|---:|---|
| `c43-base` | 2.4126M | 2.2948M, 2.4044M, 2.4099M, 2.4161M, 2.4153M, 2.4138M |
| `c43-e2` | 2.4796M | 2.4324M, 2.4740M, 2.4813M, 2.4846M, 2.4846M, 2.4788M |

- **The pass at one engine: +2.78%, 95% interval [+2.60%, +2.95%], REPORTED.**
  No resolved loss; the falsifier did not fire.
- Calibration: inside the frozen band [+1.3%, +3.9%], 0.18 above the point.
  It kept 0.75 of BAS-P65's figure, as the loaded read did (BAS-P66, +2.79%):
  on the game cohort the table's wait does not dilute the pass, which works
  in the evaluation, not the make.
