# BAS-P66

**BAS-P66 — C.4.4: the speed pass under load on the game cohort**

- **Registration.** 2026-12-01, C.4.4, with BAS-P65 and before either read.
  Run on the maintainer's word that the host is idle.
- **Arms.** BAS-P65's two pools, `c43-base` and `c43-e2`.
- **Read.** `tools/cohort_read.py run` (BAS-P37's instrument): fourteen
  engines at once, seven from each arm, the game cohort at 150,000 nodes a
  position, Hash 64, one `report` contrast `c43-base` against `c43-e2`.
- **Prediction (frozen).** The loaded read kept 0.77 of the `bench` figure
  for B.8's pass (BAS-P53, +4.66% against +6.05%): +2.8%, 80% band [+1.5%,
  +4.0%].
- **Falsifier.** A resolved loss, the interval wholly below 0: the pass's
  bench gain is then not the game's, and BAS-P68's games say which is
  right.
- **What it decides.** Nothing; it is the pass's record beside the gate
  (PLAN C.4.4) and the speed the frontier pair's figures are read against.

#### RESULT

Agent-run, 2026-12-01, on the idle host; `tools/results/p66-pass-loaded/`.
The first quiet wait passed after the warm-up's load fell; no cycle was
disturbed (foreign load 0.20 to 0.27 CPUs).

| Arm | Mean of build medians | Cycle levels |
|---|---:|---|
| `c43-base` | 2.1342M | 2.1433M, 2.1321M, 2.1373M, 2.1225M, 2.1356M, 2.1235M |
| `c43-e2` | 2.1936M | 2.1946M, 2.1960M, 2.1891M, 2.1927M, 2.1875M, 2.1890M |

- **The pass under load: +2.79%, 95% interval [+2.59%, +2.98%], REPORTED.**
  It would meet the memory items' loaded rule (+1.0% with the lower bound
  above 0); it decides nothing.
- Calibration: the frozen point +2.8%, inside the band [+1.5%, +4.0%]. The
  loaded read kept 0.75 of BAS-P65's figure, against B.8's 0.77.
