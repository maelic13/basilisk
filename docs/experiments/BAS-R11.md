# BAS-R11

**BAS-R11 — C.10.6: the clock under movestogo (40/1 and 40/10 self-play time-loss read)**

- Date / owner / calibration category: 2026-12-01 / agent (maintainer-run) / SMP/time
- Baseline source revision / candidate source revision / dirty-diff identity: single-build self-play diagnostic (no candidate vs baseline diff). Pinned build is `c43-speed-pass` revision `b2584a7` (b2584a7eacc0e0e6545c267fbcd3dac3373ba8ec), clean tree, whose clock files (`src/search_worker.cpp`, `src/search_worker.h`, `src/search_root.cpp`, `src/parameters.cpp`, `src/engine.cpp`) are byte-identical to `master` `b5b8817` (empty `git diff`).
- Binary / compiler / flags / PGO identity and hashes:
  - `Basilisk C.4 pass`: `tools/test_engines/basilisk-c44-pass-pext-pgo.exe`, SHA-256 `40E1E6F6C46768232466E7BED067F51EBDEB3AC35339D4056727E25290F4249C`, `bench 13` = `3,525,148`, `pext-pgo-release` (`USE_PEXT=ON`, `PORTABLE_BUILD=ON`, `TUNE=OFF`, `DIAGNOSTIC=OFF`, `ABLATION=OFF`, `PROFILE_SYMBOLS=OFF`, `PGO=USE`), `clang version 23.1.5 (MINGW-packages efc96bad)`.
- Research question: Does Basilisk's cyclic (`movestogo`) time-management branch play `40/1` and `40/10` on an idle host without time forfeits, and what clock reserve and 3-share overrun rate does it actually leave at the end of each period (`movestogo == 1`)?
- Hypothesis / proposed mechanism: No engine change is made ahead of the read. Basilisk's cyclic branch (`compute_time_limit` in `src/search_worker.cpp`) uses Stockfish's horizon and scale formulas under Basilisk's `2 * overhead` reserve, which should leave positive margin on an idle host at 1T unless unpolled search/dispatch latency exceeds 20 ms near `movestogo == 1`.
- Interacting mechanisms / consumers:
  - `compute_time_limit` (`src/search_worker.cpp`), `SearchWorker` node poll (every 2,048 nodes), fail-high stop at 2× (`B5FailHighStop`), effort scaling (`TmEffortHi`/`TmEffortLo`), `Move Overhead` (default 10 ms), `timemargin` (20 ms).
  - Source comparison against local Stockfish `1e7e6bde` (`src/timeman.cpp:104-166`) vs Basilisk `src/search_worker.cpp:80-133`:
    - Horizon `min(movestogo, 50)`, planning clock `max(1, time + inc*(mtg-1) - overhead*(2+mtg))`, `optScale = min((0.88 + ply/116.4)/mtg, 0.88*time/timeLeft)`, and `maxScale = 1.3 + 0.11*mtg` are identical.
    - **Outer `max` comparison:** Stockfish `1e7e6bde` (`src/timeman.cpp:160-162`) HAS the exact same outer `std::max(double(optimumTime), std::min(0.8097 * limits.time[us] - moveOverhead, maxScale * optimumTime))`. At `movestogo == 1`, `optimum` reaches `0.88 * time` and the outer `max` lifts `maximum` back up to `0.88 * time` in Stockfish as well.
    - Stockfish's behind-on-clock cut (`timeman.cpp:151-156`) is absent in Basilisk (routed to D.1), and Stockfish itself explicitly skips that cut at `movestogo == 1`.
    - Basilisk additionally enforces its own time-safety reserve (`src/search_worker.cpp:125-129`), capping `maximum` and `optimum` at `max(time - 2*overhead, 1.0)` = `max(time - 20, 1.0)` ms at 1T — which binds tighter than Stockfish's `0.88 * time` whenever `time < 166.7 ms` (e.g. 80 ms vs 88 ms at 100 ms remaining).
    - Nothing in `src/` is altered before the read.
- Credible competing hypotheses:
  1. Zero time losses on an idle host: the 20 ms internal reserve plus fastchess's 20 ms `timemargin` (40 ms total slack against 1T poll latency ≤ 1 ms) prevents forfeits even when `movestogo == 1` leaves a small remaining clock.
  2. Time losses occur at `40/1` near `movestogo == 1` because `opt_scale` exceeds 1.0 from ply 14 onward (`(0.88 + ply/116.4)/mtg`) and low-time effort extensions push the hard ceiling into `time - 20 ms`, leaving tiny clocks (< 25 ms) vulnerable to OS scheduling jitter.
  3. Any observed time loss reflects a host stall (background OS/update activity) rather than an engine clock bug (to be distinguished via fastchess `latency=` telemetry and host state).

#### PRE-REGISTERED PREDICTION — freeze before exposure

- Expected diagnostic movement:
  - Time losses: 0 in `40/1` (400 games) and 0 in `40/10` (1,000 games) on an idle host.
  - Period-end clock left (before refill, `movestogo == 1`):
    - `40/1`: median 15–60 ms, least 5–25 ms.
    - `40/10`: median 100–450 ms, least 15–80 ms.
  - Share of moves past three even shares (`spent > 3 * clock_before / mtg`, over all positive-clock moves): 1%–8% at `40/1`, 2%–10% at `40/10`.
- Expected Elo sign/range, or `not defensible`: `not defensible` (identical-binary self-play diagnostic).
- Probability candidate is positive/useful: 0.75 (for zero time losses on an idle host).
- Confidence and basis: moderate, from reading `src/search_worker.cpp`, Stockfish `1e7e6bde` `src/timeman.cpp`, and Rarog D.20 priors (`analysis/rarog_import_2026-11-30.md` §3.6, where Rarog's 12 time losses at `40/10` were caused by an uninstall running on the host).
- Most likely failure mode: a `40/1` time loss near move 39–40 if an unpolled search or OS tick pushes elapsed past `clock + 20 ms`, or an undetected host stall.
- Falsification criteria:
  - Any time loss (≥ 1) on a host shown idle (preflight idle check clean, no latency spike/host stall, updates/installs paused) refutes the zero-forfeit prediction and identifies a cyclic-branch defect.
- Cheapest prior falsifier: source audit of `compute_time_limit` against Stockfish `1e7e6bde` `timeman.cpp` (done before registration; confirms exact formula parity plus Basilisk's stricter `2 * overhead` floor, leaving live fastchess play as the next discriminating test).
- Registered gate / stop rule:
  - Leg 1 (`40-1`): 400 games at `40/1` (seed `106001`); Leg 2 (`40-10`): 1,000 games at `40/10` (seed `106002`, 2,000 player-games; ~35–45 min at concurrency 14, fitting under the ~1 h host budget and bounding per-player-game loss rate ≤ 0.15% at 95% by Rule of 3 if 0 losses).
  - **Defect rule:** Any time loss on a host shown idle is a defect, repaired ONLY in the cyclic branch (`explicit_mtg`) so sudden death and `bench 13 = 3,525,148` stay exact, then re-read on both legs.
  - **Clean-read rule:** With 0 time losses and 0 engine faults across both legs, the cyclic control is recorded as read, period-end clock and 3-share measurements are recorded as inputs for D.1, and `basilisk-c44-pass-pext-pgo.exe` (`40E1E6F6C46768232466E7BED067F51EBDEB3AC35339D4056727E25290F4249C`) is reported to the maintainer for Rarog's D.22 joint test.
  - **Host-stall rule:** A time loss attributable to a host stall (latency spike / background host load) voids that leg for a clean re-run on an idle host.
- Full conditions / provenance:
  - Harness: `fastchess alpha 1.8.0 compiled for windows-latest 20260128-072859b (CI)`, SHA-256 `8444E73965AE44E716CDE1BB546A7D7C8C9FC7A442A44194A0C71A3BFFA7DD0D` (backup harness because Colosseum CLI has no moves-per-period control).
  - Launcher / reader: `tools/run_c106_cyclic.py` and `tools/diag/cyclic_clock_read.py` (taking sides strictly from `board.turn`, never ply parity).
  - Book: `UHO_Lichess_4852_v1.epd` (SHA-256 `7A7F6470615A69C6CF23D565417701D38732876F480AF90D67B42ABADE35644A`), `format=epd order=random`, `-games 2 -repeat`.
  - Engine settings: 1 thread, `Hash=64`, default `Move Overhead=10 ms`, `timemargin=20 ms`, concurrency 14 with explicit physical-core affinity excluding CPU 0, no draw/resign adjudication, tablebases off, `-pgnout ... notation=san append=false timeleft=true latency=true nodes=true`.
  - Runs: `tools/results/c106-40-1` (200 rounds = 400 games, `40/1`, seed `106001`) and `tools/results/c106-40-10` (500 rounds = 1,000 games, `40/10`, seed `106002`).

#### RESULT — appended 2026-12-02

- Run by the maintainer on 2026-12-01: `40-1` from 22:42, five seconds
  after BAS-P68's SPRT ended, and `40-10` from 22:44 to 23:24;
  `tools/results/c106-40-1/` and `tools/results/c106-40-10/` in the
  C.10.6 worktree. Host busy 1.5% and 0.2% at the start; the binary and
  book matched their pins.
- **Deciding result: no time loss and no fault** in 400 games at `40/1`
  and 1,000 at `40/10` (the PGN terminations, the reader and the log
  agree). By the clean-read rule the control is read.

| Leg | Period ends | End median | End least | Under 20 ms | Past 3× the even share |
|---|---:|---:|---:|---:|---:|
| `40/1` | 822 | 24 ms | 19 ms | 1 | 0.88% |
| `40/10` | 2,138 | 26 ms | 19 ms | 6 | 3.70% |

- **The spending profile at `40/10`** (time spent over the even share,
  the clock over the moves to go, mean by moves to go): 1.38 in 31–40,
  1.45 in 21–30, 1.44 in 11–20, 1.34 in 4–10, 1.04 in 2–3, 0.47 on the
  last move. In medians: the first move of a period took 293 ms of a
  10-second period, the 38th 87 ms, the 40th 28 ms, and the 40th began
  with 54 ms on the clock. The period ends on the reserve, two move
  overheads, with nothing to spare.
- **At `40/1`** the profile is 1.08, 1.06, 1.00, 0.84, 0.63 and 0.39: the
  planning clock keeps back ten milliseconds a move to go, 0.42 of a
  period, which hides the share's excess.
- **The cause is the share, not the search.** Time spent over the
  optimum is 1.0 on average at `40/10` (median 0.86); the optimum itself,
  `(0.88 + ply/116.4)/mtg` of the planning clock, is above the even share
  from ply 14.
- **Latency.** Fastchess's `latency` read 100 ms or more on 2,556 moves at
  `40/10`, up to 2.4 s, with no time loss. It is not a host stall: it
  appears to count the search after the engine's last `info` line, which
  Basilisk does not repeat at the stop (not verified in fastchess's
  source). The host-stall rule above cannot rest on it.

#### PREDICTION CALIBRATION

- Zero time losses (P 0.75): held.
- `40/1`: end median 15–60 ms, held (24); least 5–25, held (19); past
  three shares 1–8%, missed below (0.88%).
- `40/10`: end median 100–450 ms, **missed** (26); least 15–80, held (19);
  past three shares 2–10%, held (3.70%).
- What the model had wrong: it priced the end of the period by the
  formula's last move alone and assumed the period arrived there with
  its share. The share above even on every move drains the period before
  the last move; the three-share count, which looks at single moves,
  could not see it.
- Conditional lesson: a cyclic budget is read by its profile over the
  period, spent over the even share by moves to go, not by single long
  thinks; the reader now prints it.
- Retry trigger: none; the control is read. The defect goes to C.10.7.
- Disposition: CLOSED.
