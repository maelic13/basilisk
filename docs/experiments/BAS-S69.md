# BAS-S69

**BAS-S69 — C.8.5 and C.8.6: the joint search tune on the new evaluation, 177 coordinates, its reads and its run**

- Date / owner / category: registered 2026-12-09. The reads were frozen
  before they ran (`d3bb959`, `e2a915e`); the tune is registered before its
  first game. Agent-run reads, maintainer-run tune; search, parameter fit.
- The frozen rules, the reads and the arguments are
  `analysis/c85_joint_fit_2026-12-09.md`.
- Subject: the head after C.8.3, `bench 13` 3,781,256. Its 170 search
  coordinates of B.6.7 still hold that fit's values (BAS-S61), on an
  evaluation replaced since (BAS-E64 to BAS-E70).
- Research question: how far did the search's optimum move with the
  evaluation, and what does one long joint tune recover?
- Hypothesis: it moved, and a joint tune from today's values recovers part
  of it.
- Interacting mechanisms: every margin the search compares a static
  evaluation with; the histories and the count rule that order and cut the
  quiets; the singular family; the correction histories.
- Competing hypotheses: the values carried over and the tune returns its
  walk; or one common factor, the evaluation's scale, is off (read in
  games, not supported).

#### THE READS — 2026-12-09, before the surface was chosen

- **Surface size does not blur a coordinate.** Its standard error over
  2,000 iterations is 0.86 Elo at 8 coordinates and 0.92 at 170 (seven
  stored tunes).
- **The evaluation's scale** against the one the search was fitted on: 1.14
  by the ratio of medians and 0.97 by the slope through zero, the two
  frozen figures, and 1.07 by an RMS ratio added after the read. The search
  residual is 1.06.
- **Scale and margins as one quantity:** not coupled, by the frozen rule.
- **The relevance read** does not choose the surface: its correlation with
  B.6.7's own gradients is +0.09, against a line of +0.15.
- **The sweep:** 698 points, none crashed; it decides nothing.
- **Did B.6.7's fit carry over?** 3,000 games: +6.0 Elo [−1.0, +13.0], where
  the old evaluation read +28.2 at a first crossing. The seeds are today's.
- **`EvalScale` −9% in games:** 3,000 games, −5.6 Elo [−12.8, +1.6]. It
  stays off the surface.

#### CONDITIONS

- **Surface:** 177 coordinates, `tools/spsa_configs/c85_surface.txt` and
  `tools/spsa_configs/colosseum/c85.rule7c.tune.toml` (SHA-256
  29B1E2CCAF37562355BF92F92A72DC7B3B7399B6887E19683150DFC58F59A49B): 168 of
  B.6.7's 170 (two leave as exactly redundant), `B3SingDoubleDeep`, `B3SingTripleQuiet`, six of the header's fixed
  lines that are magnitudes, and `EvalTempo`. All have two steps of room.
- **A departure from PROCESS:** one evaluation coordinate shares the search's
  tune (the packet's section 8).
- **Binary:** `tools/test_engines/basilisk-c86-tune-pext-tune-pgo.exe`, a
  Tune build with `LITERAL_SCREEN`, final PGO PEXT at `3ae9b86`, manifest
  clean, SHA-256
  18216278EDF272C6FFD8013BEEE9D3E4F6A0D1ABA24D054440345BEA2082FC90,
  `bench 13` 3,781,256.
- **The tune:** `tools/spsa_colosseum.ps1 -Shape joint`, `3+0.03`, 1T,
  Hash 64, UHO paired, no adjudication, tablebases off, 30 games an
  iteration on 15 slots, `r_end` 0.00155, two steps, a ceiling of 6,000
  iterations, seed 860069, `tools/results/c86-spsa`. Idle host.
- **The horizon, a departure from rule 7c that PLAN C.8 allows:** 4,000
  iterations, 120,000 games, with a third night to 6,000 only if the window
  2,000 to 4,000 reads live. It is read at 2,000, 4,000 and 6,000 over the
  last 2,000 iterations each.
  - **This is a fixed horizon in all but name, not a test.** In simulation
    it stops at 4,000 in 93% to 97% of tunes with 0 to 20 Elo to win, and
    agrees with a fixed 4,000 within 0.2 Elo. A quiet window rules out
    about 40 Elo and no less.
  - With nothing to win it costs 12 hours and 0.3 to 0.5 Elo more than a
    stop at 2,000. At 10 and 20 to win it buys 0.8 and 2.1 Elo.
  - A rail or a fault stops it at any checkpoint.
- **Theta:** the rounded centres at the stop, whole.
- **A rail stop** has no theta. Its centres, rounded, seed the next
  registration with the rail's range widened, and are not gated. If the rail
  is `LitBoundCont`, whose entry holds no more than 32,767, the next
  registration holds it at its centre, off the surface.
- **The gate is BAS-S70**, and the rule that picks its instrument is fixed
  **before the checkpoint at 2,000 is read** (the director's decision on the
  review's G1).
  - PROCESS's SPSA item 6 picks it from the tune's own gain read: +10 or
    more, a fixed 6,000 games, theta against the seeds on the tune binary;
    otherwise SPRT `[0,3]`. PLAN C.8 and C.8.6 name PGO and an SPRT. The
    maintainer chooses between item 6 and the options of the packet's
    section 13 before that read.
  - **If no choice is recorded by then: SPRT `[0,3]` nElo, cap 12,070 pairs,
    release against release after the bake and PGO, whatever the gain read
    says.** A departure from item 6, because this fit's PLAN text names the
    SPRT, and because one rule fixed before a read correlated with the gate
    is the cleaner one.
  - Nothing about the gate changes after that read.
- **The bake's identity:** the release `bench 13` equals the replay of theta
  on the tune binary through `go depth 13`. The `bench` command ignores the
  search options.
- No coordinate, range, step, checkpoint, window or ceiling changes after
  the first game.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-09

The packet's sections 6 and 14: theta is worth +9 Elo at its gate, 80% band
+1 to +18 (P7), and passes it (P8, 0.6); no rail stop by 4,000 (0.93); the
window to 2,000 live (0.5); the window from 2,000 to 4,000 quiet and the
tune stopped there (0.8); the tune's own gain read at 4,000 is +5 or more
(0.7); `B3SingMargin` ends below 160 (0.6); `EvalTempo` reads |z| of 2 or
more in a window (0.25).

- Falsification: a gate under +2. The tune's own reads cannot separate the
  predicted +9 from nothing left, so none of them is a falsifier.
- Most likely failure mode: the surface is near its optimum, and theta is
  the tune's walk, worth −2 to −4 Elo.

#### THE REVIEW — 2026-12-09, before any game

An independent review accepted the registration with changes (the packet's
Amendment 2); Amendment 3 answers each point. It changed the surface (two
exactly redundant coordinates off), the gate's rule, the falsifier, the
horizon's wording, the rail clause and the bake's check, and reworded what
was shown about search and evaluation sharing a tune: the rule against it is
unsupported, and untested directly. No prediction moved.

#### HAND-OVER — for a run of two nights

- **The run is the directing session's to start and to watch,** on the
  maintainer's leave for long runs of 2026-12-08. If it dies without a
  verdict, the same command resumes it from `tools/results/c86-spsa`.
- **Windows Update is the maintainer's setting.** A restart after 01:00
  killed B.5.4's tune on 2026-11-11. Pausing updates before the second night
  prevents it; nothing restarts the run by itself.
- **To stop it cleanly,** create a file named `STOP` in
  `tools/results/c86-spsa`. The run ends at the next checkpoint with that
  checkpoint's centres as theta. Stopped between checkpoints it is not theta,
  and it resumes.
- **The tune file must not change on disk while the run lives.** No branch
  switch in this checkout.
- **Verdicts** are in the run's `spsa-read.txt` and `spsa-read.jsonl`, and in
  `tools/results/colosseum_spsa_c86-spsa_<time>.manifest.txt`.

#### RESULT — appended 2026-12-10, after exposure

- **The tune** (`tools/results/c86-spsa/`, seed 860069, four stretches across
  2026-12-09 01:53 UTC to 2026-12-10 08:08 UTC, no pause made on a result;
  final manifest
  `tools/results/colosseum_spsa_c86-spsa_20261209_230833.manifest.txt`):
  **4,000 iterations, 120,000 games**, ~24.8 h elapsed, **0 engine faults,
  0 time losses, 0 infrastructure faults**.
  - **Checkpoint 2,000 (window 0–2,000):** `CONTINUE` (**LIVE**), largest
    `|z|` 3.29 (line 3.62), `Σz² − n = +49.6` (+2.6 SD, line 37.6),
    internal gain read +11.8 Elo (null SD 7.8), forecast for 2,000–4,000
    at most +4.3 ± 1.6 Elo. No rail, no clamping > 1%.
  - **Checkpoint 4,000 (window 2,000–4,000):** **`STOP_QUIET`**, largest
    `|z|` 3.27 (line 3.62), `Σz² − n = +5.4` (+0.3 SD, line 37.6),
    forecast for 4,000–6,000 at most +0.5 ± 1.7 Elo. No rail; one rail
    candidate (`CoreCaptFutDepthCap`, `6 → 3`, `z` −2.52, arms clamped on
    32.15% of iterations).
  - **Internal gain read (0–4,000):** **+23.4 Elo** (null SD 9.3; second-half
    gain read +11.7 ± 6.6 Elo, within 2 combined SD of the 2,000 forecast).
- **Theta** (`theta-4000.txt`, SHA-256 `F033D068…165C`; `theta-4000.toml`,
  `28CB380A…FC3C`; `result.json`, `BC32550A…9C01`): 167 of 177 rounded
  centres moved (10 by a full generator step, 60 by ≥ 0.5 steps; 73 of 77
  search-parameter lines, 94 of 99 literals, 0 of 1 eval coordinate —
  `EvalTempo` ended unchanged at 36).
- **Fitted-constant analysis:** `analysis/c86_constants_2026-12-10.md`
  (`tools/results/c86-bake/table.txt`, `E039F160…82DF`). Zero-game reads on
  the tune binary: `bench 13` replay **3,450,032** (−8.76% vs. 3,781,256
  control), WAC at 100,000 nodes **260 of 300** (control 264, floor 246).
- **Gate instrument (BAS-S70):** no departure was recorded before the 2,000
  checkpoint was read, so the registered default stands: **SPRT `[0,3]`
  nElo, cap 12,070 pairs**, release against release after bake and final
  PGO, with the standing endgame audit.
- Disposition: `accepted` (tune finished `STOP_QUIET`, theta baked and
  accepted by BAS-S70).

#### PREDICTION CALIBRATION — full record (updated after BAS-S70)

- **T1** (no rail stop by 4,000, 0.93): **hit** (no rail stop; one rail
  candidate `CoreCaptFutDepthCap` under the familywise line).
- **T2** (0–2,000 live, 0.50): **hit** (`+49.6`, +2.6 SD).
- **T3** (2,000–4,000 quiet and stop at 4,000, 0.80): **hit** (`+5.4`,
  +0.3 SD, `STOP_QUIET`).
- **T4** (internal gain read at 4,000 ≥ +5, 0.70): **hit** (`+23.4`, null
  SD 9.3).
- **T5** (`B3SingMargin` < 160, fourth fall running, 0.60): **hit**
  (`160 → 125`, −1.53 steps, `z` −2.67 then −2.10).
- **T6** (`EvalTempo` |z| ≥ 2 in a window, 0.25): **miss** (`z` −0.87 then
  +0.89; centre 35.69, rounded unchanged at 36).
- **P7 / P8** (+9 Elo at gate, 80% band +1 to +18; passes 0.60): **both
  hit** in BAS-S70 (H1 accepted at 5,510 games, first-crossing +13.1 ± 5.2
  Elo, +23.1 ± 9.2 nElo; falsifier under +2 not triggered).
