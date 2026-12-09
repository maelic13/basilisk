# BAS-S69

**BAS-S69 — C.8.5 and C.8.6: the joint search tune on the new evaluation, 179 coordinates, its reads and its run**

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
- **The evaluation's scale** is 1.14 times by the medians and 1.07 by the
  RMS of the one the search was fitted on; the search residual 1.06.
- **Scale and margins as one quantity:** not coupled, by the frozen rule.
- **The relevance read** does not choose the surface: its correlation with
  B.6.7's own gradients is +0.09, against a line of +0.15.
- **The sweep:** 698 points, none crashed; it decides nothing.
- **Did B.6.7's fit carry over?** 3,000 games: +6.0 Elo [−1.0, +13.0], where
  the old evaluation read +28.2 at a first crossing. The seeds are today's.
- **`EvalScale` −9% in games:** 3,000 games, −5.6 Elo [−12.8, +1.6]. It
  stays off the surface.

#### CONDITIONS

- **Surface:** 179 coordinates, `tools/spsa_configs/c85_surface.txt` and
  `tools/spsa_configs/colosseum/c85.rule7c.tune.toml` (SHA-256
  49AD8A480B3562E268691A5C5CE6B8779A829BD40DB2E6BCEE66B929560BF915): B.6.7's
  170, `B3SingDoubleDeep`, `B3SingTripleQuiet`, six of the header's fixed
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
- **The stop, a departure from rule 7c that PLAN C.8 allows:** read at
  2,000, 4,000 and 6,000 over the last 2,000 iterations each; quiet stops
  it from 4,000 on; a rail or a fault stops it at any checkpoint.
- **Theta:** the rounded centres at the stop, whole.
- **The gate** is BAS-S70, registered when theta exists and before its first
  game, release against release. The instrument that stands is SPRT `[0,3]`,
  cap 12,070 pairs; the options and their figures are the packet's
  section 13, and the maintainer chooses.
- No coordinate, range, step, checkpoint, window or ceiling changes after
  the first game.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-09

The packet's sections 6 and 14: theta is worth +9 Elo at its gate, 80% band
+1 to +18 (P7), and passes it (P8, 0.6); no rail stop by 4,000 (0.93); the
window to 2,000 live (0.5); the window from 2,000 to 4,000 quiet and the
tune stopped there (0.8); the tune's own gain read at 4,000 is +5 or more
(0.7); `B3SingMargin` ends below 160 (0.6); `EvalTempo` reads |z| of 2 or
more in a window (0.25).

- Falsification: both windows quiet with a gain read inside one null SD; or
  a gate under +2.
- Most likely failure mode: the surface is near its optimum, and theta is
  the tune's walk, worth −2 to −4 Elo.

#### RESULT — append after exposure
