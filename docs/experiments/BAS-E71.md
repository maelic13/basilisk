# BAS-E71

**BAS-E71 — C.7.1's gate: the second cycle's refit against the head, SPRT `[0,3]`, release against release**

- Date / owner / category: registered 2026-12-06, before corpus D
  exists and before any fit or game; agent-run with the maintainer's
  leave (2026-12-06); evaluation, parameter fit.
- Base: the head, `373d3fa` (built at `a98869d`, the same source),
  `bench 13` 3,781,256:
  `tools/test_engines/basilisk-c71-corpusD-a98869d-pext-pgo.exe`, SHA-256
  024D6751BD79A3E7641FAB258D0AA1E5B8972A1DC11DC0927374AAC95DBFADF2, the
  engine that played corpus D.
- Candidate: BAS-O24's refit baked into `src/eval_rb_params.h` in its
  own engine commit, built by `tools/build_test.ps1 -Flavor Release`;
  its SHA-256 and `bench 13` are recorded in the pre-game record before
  any game.
- Both: clean final-PGO PEXT release builds, the same Clang (23.1.6),
  manifests clean.
- Research question: does the head's evaluation, refitted on its own
  games, play better than the head?
- Interacting mechanisms: every linear slot; C.6's 53 tuned constants,
  which the refit holds (BAS-O24); the lazy thresholds, fitted to the
  head's score scale, which the frozen K and the re-levelled material
  keep; the search's margins.
- Competing hypotheses: a second pass gains little, since R was fitted
  on games of a nearby function; or C.6 moved the linear optimum and
  the refit picks it up (the parent's 2026-12-04 decision).

#### CONDITIONS

- **The instrument:** SPRT `[0,3]` nElo, alpha = beta = 0.05. Colosseum
  CLI `sprt` through `tools/colosseum.ps1` (run file
  `tools/colosseum/sprt-default.toml`), `3+0.03`, margin 20 ms, 1T, Hash
  64, `UHO_Lichess_4852_v1.epd` in random order, paired and
  colour-reversed, no adjudication, no tablebases, seed 710071, the run
  file's fault policy (stop at three engine faults or three time losses,
  or a rate of 5 per 1,000 games). Nothing else runs on the host.
- **Cap 20,000 pairs**, by PLAN §4's drift model: at the prediction's
  +5 Elo (about +9 nElo) the test is expected to stop near 8,000 pairs,
  as BAS-E70 did at +4.9; at +2 Elo the cap binds first.
- **Pre-game checks**, before the first game, each a hold if it fails:
  - BAS-O24's pre-game check (`tools/texel/pregame_check.py --run`): a
    phase band or ending class losing with its whole interval below 0
    goes to research first;
  - release CTest green at the candidate; `test_endgames --conversion`
    24 of 24;
  - the lazy-exit audit at the candidate beside the head's;
  - the C.2.7 endgame bracket at 21,000, 64,000 and 190,000 nodes, base
    and candidate. A hard failure (`new_rule50_failure`,
    `engine_anomaly`, `malformed_record`) holds the gate for research;
    clean-win discards are recorded and go to the standing audit's
    family read.
- **The standing endgame audit** (PLAN §2): both arms' games read by
  `tools/diag/endgame_game_audit.py` before the verdict is recorded. A
  family where the candidate discards three or more half points more
  than the base, or a trigger that fires, goes to research first.
- No bound, cap, book, clock or adjudication changes after a game is
  seen.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-06

Implementation's (Opus), before corpus D or any fit exists.

- The refit gains +5 Elo, 80% band −2 to +12: BAS-E66's first cycle
  read +14.3 (first-crossing), and refit cycles diminish (Rarog +11.0,
  then +6.7).
- H1 inside the cap 0.5; H0 0.2; the cap reached unresolved 0.3.
- The standing audit flags a family: 0.2 (BAS-E70's KRPP-KR line came
  at the threshold between exchangeable arms).

#### Registered rule

- **H1 with no hold:** the refit is kept; its bake stays and its
  `bench 13` becomes the fingerprint; D's test split is claimed once
  for it and reported. C.7.5 then runs a further cycle.
- **H0 or the cap:** the refit is not kept; the bake is reverted and the
  head stays at 3,781,256. D's test split stays unclaimed.
- The estimate at a stop is a first-crossing estimate. Never extended or
  re-run on the same pair.

#### AMENDMENT 1 — 2026-12-06, research (Fable), before any fit or game

Recorded by implementation from research's ruling.

- **The cap: 30,000 pairs, if the maintainer grants it before the first
  game; otherwise 20,000 stands.** PLAN §4's drift model at this clock
  (about 1.77 nElo an Elo): +3 Elo stops near 15,600 pairs, +2 Elo near
  28,800, and at 0 Elo H0 needs about 39,400. At 20,000 about half of
  research's prior ends unresolved, which the cycle rule reads as a
  stop. 30,000 pairs is about 10 h at C.6.4's rate (99.5 games a minute)
  against 6.7 h. At 20,000, a true +2 is likelier unresolved than
  accepted. The cap in force is written in the pre-game record before
  the first game.
- **At the cap:** not baked, recorded unresolved; C.7.4's whole-surface
  fit on C and D is the retry, and C.7.5 does not run on it.
- **The test split:** D's is not claimed at the close, whatever the
  verdict (BAS-O24, Amendment 1). This replaces the claim in the
  registered rule's first item.
- Everything else stands: bounds, clock, book, seed 710071, the
  pre-game checks, and the standing audit at C.5.7's swap line.

**Research's prediction, frozen 2026-12-06** (implementation's above
stands beside it): +3 Elo, 80% band −2 to +9; structure says +1 to +2,
since D replaces C's sampling noise rather than adding rows, and
research's +4 for the first cycle read +14.3, so it shades up. At cap
30,000: H1 0.50, H0 0.15, the cap 0.35. At cap 20,000: H1 0.42, H0
0.08, the cap 0.50. The standing audit flags a family against the
candidate: 0.18.
