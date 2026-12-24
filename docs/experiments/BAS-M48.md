# BAS-M48

**BAS-M48 — 1.13.0's reads left unplayed at its release: with tablebases, and against
Stockfish 16 HCE at `10+0.1`, `40+0.4` and four threads, and `SF_classical`**

- Date / owner / category: registered 2026-12-23, before any game but the wire's;
  maintainer-run overnight; measurement and safety. 1.13.0 is out, so nothing here
  licenses it. A fault it finds is a defect to repair.
- **Asked by the maintainer 2026-12-23:** play what Rarog's release of the same week has
  to pass (its RAR-M103 and RAR-S152) and 1.13.0 skipped.

#### WHAT 1.13.0 HAS AND LACKS

| Read | State |
|---|---|
| Over 1.12.0, `3+0.03` and `10+0.1` | played: +13.8 ± 10.7 (BAS-S75), +12.2 ± 7.9 (BAS-M43) |
| Stockfish 16 HCE, `3+0.03` | played: +28.0 ± 9.3 (BAS-M46) |
| Rarog's head, `3+0.03` | played: −5.0 ± 9.5 (BAS-M47); again as RAR-M103's read 6, up to 20,000 games |
| Won endings with tablebases | **played here, 1.** 1.13.0 changed how the root ranks tablebase wins, and no game has been played with it |
| `SF_classical`, `3+0.03` | **here, 2** |
| Stockfish 16 HCE, `10+0.1` | **here, 3** |
| Stockfish 16 HCE, four threads, `3+0.03` | **here, 4.** Also D.1's clock at four threads where its reserve binds, owed since BAS-M45 and noted at F.9 |
| Stockfish 16 HCE, `40+0.4` | **here, 5** |
| Over 1.12.0 on four threads | not played: PLAN §5 asks for it and the maintainer waived it. It would decide nothing now; Rarog's twin was dropped too |
| The four targets on four threads | not played: taken as met (PLAN E.2) |
| Rarog's head at `10+0.1` and on four threads | not played: a full claim to first place would need both |

#### CONDITIONS

- **Basilisk:** `tools/test_engines/basilisk-1.13.0-pext-pgo.exe`, Release PEXT final PGO,
  Clang 23.1.8, `ee3044b`, `bench 13` 3,175,461, SHA-256
  `50D24DB194A4B141822102071F581C27EBBB71CD78AC1C6186B42FD4780BB741`. Its engine sources
  are the `v1.13.0` tag's, byte for byte.
- **1.12.0:** `tools/test_engines/basilisk-1.12.0-c2318-pext-pgo.exe`, rebuilt this day from
  the `v1.12.0` tag (`ea1d58e`) with 1.13.0's compiler, `bench 13` 3,175,461, SHA-256
  `B0AC059CB6E2B1018D08DBA0ED3D5B7096B696A8AADCA1B1A9299CCF2E05426D`. The release's own
  build is Clang 23.1.7's, and the runner's tool plays two builds of ours only when one
  compiler made both.
- **Stockfish 16 HCE:** BAS-M46's file, `041396A4…`, `Use NNUE=false`.
- **`SF_classical`:** `9587eeeb`, 2020-07-30, the last master before the network:
  `D:/chess/engines/stockfish/stockfish-classical-9587eeeb-x64-bmi2-pgo.exe`,
  `3A3995C5EA5200138026350B212B263CD15E87B8458A5F40A46C83914402EC50`, `bench` 4,746,616 as
  its own commit states. RAR-M103 holds its recipe.

| Read | Opponent | Games | Control | Threads | Hash | Seed | Directory | About |
|---|---|---:|---|---:|---:|---:|---|---:|
| 1 `tables` | 1.12.0 | 1,500 | `3+0.03` | 1 | 64 | 2026122301 | `tools/results/m48-tables` | 4 min |
| 2 `classical` | `SF_classical` | 2,000 | `3+0.03` | 1 | 128 | 2026122304 | `tools/results/m48-sfclassical` | 25 min |
| 3 `ltc` | Stockfish 16 HCE | 1,000 | `10+0.1` | 1 | 128 | 2026121815 | `tools/results/m48-sf16-10` | 35 min |
| 4 `threads` | Stockfish 16 HCE | 2,000 | `3+0.03` | 4 | 128 | 2026122302 | `tools/results/m48-sf16-4t` | 1 h 55 |
| 5 `long` | Stockfish 16 HCE | 1,000 | `40+0.4` | 1 | 128 | 2026122303 | `tools/results/m48-sf16-40` | 2 h 45 |

- Reads 2 to 5 have Rarog's own opponents, controls, Hash, sizes and seeds, so each
  engine's figure can be set beside the other's. One thing is stricter: the margin is
  Basilisk's 20 ms and not 2,000. Neither Stockfish came near its clock's end in Rarog's
  games.
- `Move Overhead` 10 on the Stockfishes, UHO in random order, paired, no adjudication, no
  tablebases, colosseum-cli 0.7.0, automatic placement, idle host.
- Read 1 plays Rarog's cohort of won and drawn endings of three to six men
  (`D:/code/rarog/tools/books/endgame_cohort_v1.epd`), `SyzygyPath` the 3- to 6-man set on
  both arms, and no time loss allowed. Its judge is Rarog's `tools/diag/tb_activation.py`,
  whose reading of Rarog's own clock is left off.
- The launcher is Rarog's `local/analysis/artifacts/e11-gate-2026-12-23/run_night.py`
  (`f7341012…`). It plays what is left of RAR-M103, then these five in this order, then
  RAR-M103's read 6. The same command resumes; Ctrl+C once stops it.

```powershell
D:\code\rarog\.venv\Scripts\python.exe D:\code\rarog\local\analysis\artifacts\e11-gate-2026-12-23\run_night.py
```

The launcher only runs these five, one line each, from this repository:

```powershell
.venv\Scripts\python.exe tools/colosseum.py match tools/test_engines/basilisk-1.13.0-pext-pgo.exe tools/test_engines/basilisk-1.12.0-c2318-pext-pgo.exe --bench-a 3175461 --name-a basilisk1130 --bench-b 3175461 --name-b v1120 --games 1500 --book D:/code/rarog/tools/books/endgame_cohort_v1.epd --option SyzygyPath=D:/chess/tablebases/syzygy3456 --max-time-loss-percent 0 --seed 2026122301 --dir tools/results/m48-tables
.venv\Scripts\python.exe tools/colosseum.py match tools/test_engines/basilisk-1.13.0-pext-pgo.exe D:/chess/engines/stockfish/stockfish-classical-9587eeeb-x64-bmi2-pgo.exe --bench-a 3175461 --name-a basilisk1130 --foreign-b 3A3995C5EA5200138026350B212B263CD15E87B8458A5F40A46C83914402EC50 --name-b sfclassical --option-b "Move Overhead=10" --hash 128 --games 2000 --seed 2026122304 --dir tools/results/m48-sfclassical
.venv\Scripts\python.exe tools/colosseum.py match tools/test_engines/basilisk-1.13.0-pext-pgo.exe D:/chess/engines/stockfish-16-x64-bmi2-classical-pgo.exe --bench-a 3175461 --name-a basilisk1130 --foreign-b 041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442 --name-b sf16hce --option-b "Use NNUE=false" --option-b "Move Overhead=10" --hash 128 --tc 10+0.1 --games 1000 --seed 2026121815 --dir tools/results/m48-sf16-10
.venv\Scripts\python.exe tools/colosseum.py match tools/test_engines/basilisk-1.13.0-pext-pgo.exe D:/chess/engines/stockfish-16-x64-bmi2-classical-pgo.exe --bench-a 3175461 --name-a basilisk1130 --foreign-b 041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442 --name-b sf16hce --option-b "Use NNUE=false" --option-b "Move Overhead=10" --hash 128 --threads 4 --games 2000 --seed 2026122302 --dir tools/results/m48-sf16-4t
.venv\Scripts\python.exe tools/colosseum.py match tools/test_engines/basilisk-1.13.0-pext-pgo.exe D:/chess/engines/stockfish-16-x64-bmi2-classical-pgo.exe --bench-a 3175461 --name-a basilisk1130 --foreign-b 041396A4B14EC25BAE0B57F90E917A17E7FCEB1FBBAB80859EE2EC3774D25442 --name-b sf16hce --option-b "Use NNUE=false" --option-b "Move Overhead=10" --hash 128 --tc 40+0.4 --games 1000 --seed 2026122303 --dir tools/results/m48-sf16-40
```

- Read 1's cohort has SHA-256 `D23A51CD01CC3ADE…` and its judge is Rarog's file at its commit
  `0ba0402`. This repository's own `tools/diag/tb_gate_audit.py conversion` counts the
  conversions a second time.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-23, before any game

| Read | Elo, 80% band | Interval above 0 |
|---|---|---:|
| 2, `SF_classical` | +27 [+10, +44] | 0.95 |
| 3, `10+0.1` | +33 [+16, +50] | 0.97 |
| 4, four threads | +40 [+20, +60] | 0.97 |
| 5, `40+0.4` | +40 [+20, +60] | 0.97 |

- Read 1 passes: 0.95.
- No time loss or fault by Basilisk in any read: 0.92.
- *Basis:* BAS-M46's +28.0; the two engines level at `3+0.03` (BAS-M47); the two
  classical evaluations level (BAS-O09). Rarog's figures against the same opponent:
  +28.6 at `3+0.03`, +37.3 at `10+0.1` (RAR-M99), +55.0 ± 8.6 on four threads (complete,
  2026-12-23) and about +53 ± 13 at `40+0.4`, seen unfinished at 700 games. Basilisk's
  threads read less than Rarog's in doublings, 1.27 against 1.40 (BAS-M45), so its lead
  there is set lower.
- *Most likely failure:* a single time loss on four threads.
- *Exposure before this commit:* the wire's games, all at `3+0.03`, 30 a read and 6 on four
  threads: +95 ± 93 against `SF_classical`; 0 ± 65, +59 ± 64 and, on four threads, 0 ± 174
  against Stockfish 16 HCE; 11 of 11 won endings converted with tablebases. No fault or
  time loss. The predictions were written before them and did not move.

#### Registered rule

- **Read 1 passes** when 1.13.0 converts every clean tablebase win, loses no game on time,
  has no fault, every game ends normally, and over 95% of its moves are from a tablebase
  root. A failure is a defect.
- **Reads 2 to 5:** the runner's 95% Elo interval above 0, the opponent is beaten at that
  control; holding 0, level within the read; below 0, behind. Reads 3 to 5 with BAS-M46 all
  above 0: Basilisk is above Stockfish 16 HCE from `3+0.03` to `40+0.4` and on four threads.
- **One time loss or fault by Basilisk in any read is a defect to explain.** Read 4 without
  one closes what BAS-M45 left owed.
- Each is one run, never extended or replaced; stopped, it resumes. If the PC is needed, a
  read that has not finished is played on later and not read short.
- No first place follows from this entry. RAR-M103's read 6 says where the two engines
  stand at `3+0.03`.

#### RESULT — append after exposure

2026-12-23, 23:31, to 2026-12-24, 04:47, maintainer-run in one piece: 7,500 games, every
one with a normal end, no fault and no loss on time by any engine.

**Read 1 passes.** 1.13.0 converted 456 of 456 clean tablebase wins, all 20,534 of its
moves came from a tablebase root, its longest took 484 ms and its lowest clock was 652 ms.
`tb_gate_audit.py conversion`, by its own definition of a clean win, counts 902 games over
both sides and 902 converted. The way 1.13.0 ranks tablebase wins at the root is sound in
play.

| Read | Opponent, control | W / D / L | Elo | Verdict |
|---|---|---|---:|---|
| 2 | `SF_classical`, `3+0.03` | 746 / 818 / 436 | **+54.3 ± 10.0** | beaten |
| 3 | Stockfish 16 HCE, `10+0.1` | 315 / 423 / 262 | **+18.4 ± 12.5** | beaten |
| 4 | Stockfish 16 HCE, `3+0.03`, four threads | 589 / 896 / 515 | **+12.9 ± 8.9** | beaten |
| 5 | Stockfish 16 HCE, `40+0.4` | 293 / 469 / 238 | **+19.1 ± 12.0** | beaten |

- **By the registered rule, Basilisk is above Stockfish 16 HCE from `3+0.03` to `40+0.4`
  and on four threads.**
- **Read 4 closes what BAS-M45 left owed:** D.1's clock lost no game on time in 2,000 at
  four threads and `3+0.03`.

**Beside Rarog,** which played the same opponents, controls and seeds:

| Opponent, control | Basilisk 1.13.0 | Rarog | Rarog's lead |
|---|---:|---:|---:|
| `SF_classical`, `3+0.03` | +54.3 ± 10.0 | +74.8 ± 9.5 (RAR-M103) | 20 ± 14 |
| Stockfish 16 HCE, `3+0.03` | +28.0 ± 9.3 (BAS-M46) | +28.6 ± 6.4 (RAR-M99) | 1 ± 11 |
| Stockfish 16 HCE, `10+0.1` | +18.4 ± 12.5 | +37.3 ± 11.2 (RAR-M99) | 19 ± 17 |
| Stockfish 16 HCE, `40+0.4` | +19.1 ± 12.0 | +55.0 ± 10.8 (RAR-M103) | **36 ± 16** |
| Stockfish 16 HCE, four threads | +12.9 ± 8.9 | +55.0 ± 8.6 (RAR-M103) | **42 ± 12** |
| Head to head, `3+0.03`, 20,000 games | | | **10.0 ± 3.0** (RAR-M103, read 6) |

RAR-M99's two figures are from before Rarog's last 5% of speed. The leads against a
common opponent are differences of two matches and not a match: the two engines have not
met at the longer controls or on four threads.

- **Four threads do not help Basilisk as they help the others.** Its lead over Stockfish 16
  HCE falls from +28.0 to +12.9, by 15 ± 13. *Not the speed:* on four threads Stockfish
  searches 1.17 times Basilisk's nodes a second, on one thread 1.20 to 1.24. What the threads
  do with each other's work is left, which is E2.2's and E2.10's; untested.
- **More time does not widen the lead,** as it seems to for Rarog. The clock (E2.7) is one
  possible cause, the search's or the evaluation's gain from depth another; untested.

Under `tools/results/`, `games.pgn`'s SHA-256 beginning: `m48-tables` 663f34f89738485e,
`m48-sfclassical` 5f0110a82f34b8b5, `m48-sf16-10` e62f04d5fccbdb82, `m48-sf16-4t`
caa13ae9b442e72c, `m48-sf16-40` 3f3f5a771b7e2c09.

#### PREDICTION CALIBRATION — preserve the original prediction above

| Read | Predicted, 80% band | Read | |
|---|---|---:|---|
| 2 | +27 [+10, +44] | +54.3 | miss, above |
| 3 | +33 [+16, +50] | +18.4 | hit, low in the band |
| 4 | +40 [+20, +60] | +12.9 | miss, below |
| 5 | +40 [+20, +60] | +19.1 | miss, just below |

- Every interval above 0 (0.95, 0.97, 0.97, 0.97), read 1 (0.95) and no fault or time loss
  (0.92): hits.
- *The assumption that failed:* that Basilisk's lead moves with threads and time as Rarog's
  does, the two being level at `3+0.03` on one thread. BAS-M45's lower scaling was the
  warning, and only 15 Elo were taken off for it, where 42 were due.
- Disposition: COMPLETE.
