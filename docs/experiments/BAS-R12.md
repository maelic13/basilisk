# BAS-R12

**BAS-R12 — C.10.7: the even share's profile and time losses at `40/1` and `40/10`**

- **Registration.** 2026-12-02, C.10.7, before the build exists and before
  any game. The maintainer's run, on an idle host with updates paused.
- **Arm.** One build, self-play: `tools/test_engines/basilisk-c107-fix-pext-pgo.exe`,
  a clean final-PGO PEXT release build by `build_test.ps1` of
  `c107-cyclic-budget` (the speed pass and the even share), `bench 13`
  3,525,148, SHA-256
  041FB0359227ACE7D79B0BD5D03D205F35A0893EE0024F5E031D80CB7B0962B9,
  pinned with its revision in `tools/run_c106_cyclic.py`; the launcher
  refuses an unpinned build. Both legs dry-ran on 2026-12-02.
- **Read.** `tools/run_c106_cyclic.py --run fix-40-1` (400 games at `40/1`,
  seed 106001, BAS-R11's openings) and `--run fix-40-10` (200 games at
  `40/10`, seed 106002, the first 200 of BAS-R11's). Fastchess, 1 thread,
  Hash 64, Move Overhead 10 ms, `timemargin` 20 ms, concurrency 14 with
  affinity, no adjudication. The reader (`tools/diag/cyclic_clock_read.py`)
  gives time losses, the clock at each period's end, and the spending
  profile: the mean of time spent over the even share (the clock over the
  moves to go) in bands of moves to go, 31–40 down to 1.
- **The pass's figures** (BAS-R11's games, the same reader):
  - `40/10`: spent over the even share 1.38, 1.45, 1.44, 1.34, 1.04 and
    0.47 in the bands 31–40, 21–30, 11–20, 4–10, 2–3 and 1; the period's
    end a median 26 ms, least 19.
  - `40/1`: 1.08, 1.06, 1.00, 0.84, 0.63 and 0.39; the end a median 24 ms.
    At `40/1` the planning clock keeps back ten milliseconds a move to go,
    0.42 of a period, so the old share did not drain there.
- **Prediction (frozen).** From the pass's games, the time spent over the
  optimum (mean 1.0 at `40/10`) times the planning clock over the clock:
  - `40/10`: spent over the even share 0.85 to 1.10 in each band from
    31–40 to 4–10 (the point about 0.95 early, 0.85 in 4–10); the period's
    end a median 60 to 200 ms, least 20 or more.
  - `40/1`: each band from 31–40 to 4–10 at or under the pass's; the end
    a median 25 to 80 ms.
  - No time loss and no fault in either leg.
- **Falsifiers.**
  - At `40/10`, any band from 31–40 to 11–20 above 1.15: the share was not
    the drain, and the leaf returns to research before any SPRT.
  - At `40/10`, the period's end a median under 40 ms.
  - A time loss on a host shown idle: a defect, and BAS-R13 does not run
    until it is found.
- **What it decides.** Whether BAS-R13 runs: it runs only when no falsifier
  fires. It accepts no strength.
