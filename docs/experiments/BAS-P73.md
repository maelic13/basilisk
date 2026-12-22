# BAS-P73

**BAS-P73 — D.5: the loaded speed read of colosseum-cli 0.7.0 against the cohort
reader it replaces**

- Date / owner / category: played 2026-12-21 by the maintainer; an instrument's
  qualification.
- **Recorded after the reads.** The pools, both commands and the pass rule were fixed
  in writing between the project sessions before the first read, but this entry was
  not, and no prediction was frozen. It is a record, not a registration.
- Research question: does `colosseum-cli nps --loaded` give the size of a known memory
  effect that `tools/cohort_read.py` gives? A null cannot show a wrong scale.
- **Arms:** Basilisk at `273acbb` with large pages off by default (A) and on (B),
  `LARGE_PAGES`, four final-PGO PEXT builds each, Clang 23.1.7, `bench 13` 3,175,461 on
  all eight; one search tree. BAS-P37 read the same change at +2.38% [+1.89, +2.87] on
  an earlier head.
- **Conditions,** the same for both readers: fourteen engines at once, seven an arm,
  CPUs 4 to 30 (even), 200 positions of the timed-game cohort at 150,000 nodes, Hash 64,
  six cycles, each engine timed by its CPU time. `cohort_read.py` first, then the
  runner's read, on an idle PC. The runner was a build of its loaded read before the
  release. `bench` reported large pages on for the four builds of B before and after.
- **Pass rule, fixed before the reads:** both intervals wholly above 0; the estimates
  apart by no more than the two half-widths combined; no search differing; and no cycle
  of the runner's read more than 1% off its arm's median, or the check is void.

#### RESULT

`tools/results/cli07-check2/`, B over A, Welch 95%:

| Run | `cohort_read.py` | the runner | Apart | Allowed |
|---|---|---|---:|---:|
| 20261221-193028 | +2.77% [+2.47, +3.07] | +2.72% [+2.22, +3.22] | 0.05 | 0.58 |
| 20261221-193843 | +2.55% [+2.21, +2.89] | +2.69% [+2.04, +3.35] | 0.14 | 0.74 |

- Every condition but the last held in both runs. **By the rule as fixed both runs are
  void:** the runner's read had disturbed cycles, 5 and 6 in A and 6 in B in the first,
  4 in B in the second, up to 2.1% off.
- The CLI's session traced them to Windows' idle maintenance, which started just under
  four minutes into each check and so met only the second read. That cause was not
  checked here.
- **Disposition: ACCEPTED by the maintainer on 2026-12-21, after the results,** as an
  exception to the rule. The rule was stricter than either project's own, which absorbs
  two disturbed cycles an arm; by that one both runs count. It is the rule of every
  speed read since (PROCESS *Speed reads*).
- An earlier directory, 20261221-192906, was stopped in its quiet wait and holds no
  reading.

#### WHAT IT DOES NOT SHOW

- The pools: A's four builds are one program in four files and B's are two, so the
  intervals hold placement and noise rather than differences in code.
- The ordinary read, whose method and figures are the ones Rarog qualified on 0.6.0.
