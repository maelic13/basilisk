# BAS-P68

**BAS-P68 — C.4.4: the speed pass's gate, the pass against the head it started from, SPRT `[0,3]`**

- **Registration.** 2026-12-01, C.4.4, before any game. The maintainer's run.
- **Question.** Does the pass, E1 and E2 (C.4.3), play stronger than the head
  it started from, as its speed reads say it should? Both items are at an
  identical tree: every arm reads `bench 13` 3,525,148 and the cohort
  fingerprint 22,674,178 01b26df21d9f5031. This reads the pass whole, as
  BAS-S65 read B.8's.
- **Arms.** Clean final-PGO PEXT release builds by `build_test.ps1`, clang
  23.1.5 (MINGW-packages efc96bad), both `bench 13` 3,525,148:
  - A, `Basilisk C.4 pass`: `tools/test_engines/basilisk-c44-pass-pext-pgo.exe`,
    revision `b2584a7` (its `src/` is `8a4f5f6`'s), SHA-256
    40E1E6F6C46768232466E7BED067F51EBDEB3AC35339D4056727E25290F4249C.
  - B, `Basilisk head`: `tools/test_engines/basilisk-c511-head-pext-pgo.exe`,
    master's `b5b8817`, SHA-256
    31E63F9A59A2FA2ED3E9235E4123B7609C6198CBE6CE5E0320EF995E240EE989,
    BAS-M31's binary.
- **Conditions.** `python tools/run_c44_reads.py --run sprt`: Colosseum
  (`sprt-default.toml`), SPRT on the default bracket `[0,3]` nElo,
  α = β = 0.05, `3+0.03`, 1 thread, Hash 64, margin 20 ms, paired reversed
  UHO openings (`UHO_Lichess_4852_v1.epd`) in random order, no adjudication,
  tablebases off, seed 440001, 15 games at once, cap 12,000 pairs. Dry run
  accepted 2026-12-01.
- **Why this bracket and cap.** A strength claim (agents/measurement.md
  *Gating*). PROCESS's 2 Elo per 1% of nodes a second, at BAS-P66's
  predicted +2.8% under load, gives about +6 Elo, +10 nElo (BAS-S65's
  ratio, 1.675 nElo an Elo). The drift model (pentanomial normal
  approximation; it puts BAS-S65's stop at 1,942 pairs, against 1,969
  played) expects about 6,900 pairs at +6 Elo (about 2.7 hours at 87 games
  a minute) and 11,400 at +4 Elo. The cap of 12,000 pairs (about 4.6 hours)
  holds a gain down to about +4 Elo.
- **Prediction (80%, frozen).** +6 Elo [+1, +11]; H1 accepted before the
  cap, P = 0.75.
- **Verdict rule (frozen).** H1 accepted with BAS-P65 accepted: the pass is
  delivered as measured, and the frontier pair follows (BAS-M32, BAS-M33).
  H0 accepted, or the cap without a decision: the pass does not show its
  speed in games, the frontier pair is not run, and the pass is not merged
  until the cause is found. Any engine fault or time loss past the harness's
  fault rule stops the gate and is a finding. The estimate at the stop is a
  first-crossing estimate, not the effect size.

#### RESULT

Maintainer-run, 2026-12-01, 21:04 to 22:42; `tools/results/c44-sprt/`. The
run was stopped once at 6,284 games and resumed from its checkpoint; no
fault, no time loss, so no kill record entered the sample.

- **H1 accepted at 4,894 pairs (9,788 games), LLR +2.96 in [-2.94, 2.94]:
  +6.9 Elo ± 3.5, +13.7 nElo ± 6.9.** W/D/L 2685/4611/2492, pentanomial
  [41, 943, 2765, 1072, 73]; 1 h 38 min of play at 99 games a minute.
- In the games the pass searched 2.00M nodes a second against 1.95M
  (+2.6%) at 69.8 against 69.9 ms a move, and 139,625 nodes a move against
  136,121 (+2.6%): the cohort reads' +2.8% under load, in play.
- Verdict, by the frozen rule: H1 with BAS-P65 accepted, so the pass is
  delivered as measured, and the frontier pair follows (BAS-M32, BAS-M33).
  +6.9 is a first-crossing estimate, not the effect size.
- Calibration: the estimate is inside the frozen band [+1, +11], 0.9 above
  the point; the stop came at 4,894 pairs against the 6,900 the drift model
  expected at +6 Elo, which an estimate above the point at its crossing
  predicts. PROCESS's 2 Elo per 1% of nodes a second holds here at 2.5.
