# BAS-P65

**BAS-P65 — C.4.4: the speed pass whole against the head it started from, the pooled `bench` read**

- **Registration.** 2026-12-01, C.4.4, before any timed cycle. Run on the
  maintainer's word that the host is idle, after checking that no other
  process loads it.
- **Arms.** C.4.3's own pools, four final-PGO PEXT builds each
  (`tools/nps_pool.ps1`, clang 23.1.5), not rebuilt:
  - `c43-base` at `18b78cc`, the head the pass started from (`src/` is
    master's `b5b8817`; the base of BAS-P62);
  - `c43-e2` at `8a4f5f6`, the pass as kept: E1 (BAS-P62) and E2 (BAS-P64).
    The later commits change only tooling and records.
- **Why a new read.** The pass was read item by item, each against the
  head before it (BAS-P62 +1.20%, BAS-P64 +2.34%). Their product, +3.57%,
  is not a measurement: the two reads ran on different days with one
  shared pool. PLAN C.4.4 gates the pass with one interleaved read.
- **Read.** `tools/nps_read.ps1 -Base c43-base -Cand c43-e2` (the pools by
  their files, `tools/test_engines/<name>.pool.json`), gain form,
  PROCESS *NPS*: accepted at +0.9% or more in two cycles, or at +0.5% or more
  with the lower bound above 0 in six.
- **Prediction (frozen).** +3.6%, 80% band [+2.6%, +4.6%]; accepted at step
  1 with P = 0.9.
- **Falsifier.** Under +2.0%: the item reads do not compose, and one of
  them was a day's offset.
- **What it decides.** With BAS-P68 it is C.4.4's gate: the pass is
  delivered when this read accepts and the SPRT reaches H1. Its estimate is
  the figure the CHANGELOG cites.

#### RESULT

Agent-run, 2026-12-01, on the idle host (load 2%, no engine, harness or build
process before the start); `tools/results/p65-pass-bench/`. A first launch
named the pools without their paths and stopped before any timing.

| Arm | Mean of build medians | Build medians | Cycle levels |
|---|---:|---|---|
| `c43-base` | 2.4118M | 2.404M, 2.417M, 2.409M, 2.418M | 2.411M, 2.413M |
| `c43-e2` | 2.5012M | 2.506M, 2.501M, 2.500M, 2.497M | 2.502M, 2.500M |

- **The pass: +3.71%, 95% interval [+3.29%, +4.13%], ACCEPT at step 1.**
  No cycle disturbed; the host at 0.6% and 1.1% during the two cycles.
- Calibration: inside the frozen band [+2.6%, +4.6%], 0.11 above the point;
  the item reads' product, +3.57%, composes. The falsifier (under +2.0%) did
  not fire.
