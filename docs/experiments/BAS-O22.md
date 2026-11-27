# BAS-O22

**BAS-O22 — C.5.1.1, second stage: the matched evaluation ablation by cluster on the node clock**

- Date / owner / category: registered 2026-11-27, before any game;
  maintainer-run, agent-read; measurement.
- Binary, arms, seed and clock: BAS-O21's `e0n` read exactly.
  `tools/test_engines/oracle-c511-b5b8817-rebuild.exe`, SHA-256
  CD44AAC920A8C7DF214157BD5A83749D36E1C67F885C4BF8F0BEEAFF3E25A67F;
  `Use Basilisk HCE=false` against `=true`, fixed at 1500; seed
  `511001`; `nodestime=1000` on both arms at `8+0.08`
  (`tools/colosseum/gauntlet-node-clock.toml`).
- What differs: one `EvalAblationMask` on both arms, so one family
  cluster is off in both evaluations.

  | Read | Mask | Off on both sides |
  |---|---:|---|
  | `m127n` | 127 | all seven families |
  | `m7n` | 7 | space, mobility, threats |
  | `m8n` | 8 | the king danger, shelter and storm |
  | `m48n` | 48 | pawn structure and passers |
  | `m64n` | 64 | the piece terms |

- Research question: at equal nodes the donor's evaluation leads the
  head's by +28.0 (+20.5 with clamped draws rescored), all of it at
  phase 18–24. Which cluster holds it, or does it sit in what no mask
  removes?
- The meter: M(mask) = E_n(0) − E_n(mask), with BAS-O21's `e0n` as
  E_n(0). It is not replayed.
- Since C.3 the two evaluations have one form. A cluster's meter
  compares the donor's values with Basilisk's fitted ones for the same
  terms, so a named cluster is a question about values first.
- On the node clock a masked family that makes one arm faster no longer
  changes its nodes: C.2.10's speed confound is gone.
- Registration, confounds and rules:
  `analysis/c511_residual_2026-11-27.md`, Amendment 1 (§14).
- Registered design and stop rule: no gate; one fixed run per read at
  3,000 games, never extended or replaced.
- Full conditions: `python tools/run_c511_reads.py --read stage2`, in
  the order above; Colosseum CLI, two-engine gauntlet, 1,500 cycles, UHO
  `UHO_Lichess_4852_v1.epd` in random order, margin 20 ms, 1T, Hash 64,
  concurrency 14, no adjudication, no tablebases, zero permitted faults.
- Wire checks, before any game of a read: BAS-O21's, and the mask moves
  `bench 16 1 8 default depth` under both evaluations. At mask 0 the
  bench is 322,185 nodes with the donor's evaluation and 292,784 with
  the head's; at 127, 384,959 and 326,232; at 7, 341,032 and 300,456;
  at 8, 364,794 and 320,930; at 48, 371,967 and 303,088; at 64, 330,190
  and 273,446.
- Dry runs accepted 2026-11-27; an eight-game smoke of `m127n` had no
  fault and no time loss, and the node account stayed positive.

#### PRE-REGISTERED PREDICTION — frozen 2026-11-27

Meters in Elo with the clamped draws rescored, with an 80% band:

- M(127), the seven families together: +12, −16 to +40.
- M(7): +6, −12 to +24.
- M(8): +4, −13 to +21.
- M(48): +2, −15 to +19.
- M(64): 0, −16 to +16.
- No cluster's meter has its 95% interval above zero: 0.65.
- M(127)'s interval lies above zero: 0.35.
- The lead is left in what no mask removes (no cluster named, and
  M(127)'s interval includes zero): 0.45.
- Every read's arms agree in nodes a move within 3%: 0.9.
- Basis: one form on both sides; the fit is at its static optimum on
  its own games (BAS-O20's null pass moved no slot); the king-danger
  knobs and the space weight are the donor's values on both sides; in
  C.2.10 the singles summed to a quarter of the joint read.
- Falsifier of the cluster meters as shares: the four of them sum to
  more than 40 away from M(127). Then only M(127) is used.
- Flags: a read whose arms' nodes a move are more than 3% apart, or
  with an arm outside 20% to 80% of the points, names nothing.

#### RESULT — append after exposure

#### PREDICTION CALIBRATION — preserve the original prediction above
