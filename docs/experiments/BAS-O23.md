# BAS-O23

**BAS-O23 — C.5.1.1: the single families of the pawn cluster on the node clock**

- Date / owner / category: registered 2026-11-28, before any game;
  maintainer-run, agent-read; measurement.
- Binary, arms, seed and clock: BAS-O21's `e0n` and BAS-O22's reads
  exactly, with one `EvalAblationMask` on both arms:
  - `m32n`, mask 32: the passers off in both evaluations;
  - `m16n`, mask 16: pawn structure off in both.
- Research question: BAS-O22 named the pawn cluster, M(48) = +38.5 ±
  12.0. Is that the passers, pawn structure, or only the two together?
- The meter: M(mask) = E_n(0) − E_n(mask), with BAS-O21's `e0n` as
  E_n(0), every figure with clamped draws rescored.
- Registration and rules: `analysis/c511_residual_2026-11-27.md`,
  Amendment 2 (§16), under Amendment 1's rule 2.
- Registered design and stop rule: no gate; one fixed run per read at
  3,000 games, never extended or replaced.
- Full conditions: `python tools/run_c511_reads.py --read singles`,
  `m32n` then `m16n`; Colosseum CLI, two-engine gauntlet, 1,500 cycles,
  UHO `UHO_Lichess_4852_v1.epd` in random order, seed `511001`,
  `nodestime=1000` at `8+0.08`, margin 20 ms, 1T, Hash 64, concurrency
  14, no adjudication, no tablebases, zero permitted faults.
- Wire checks: BAS-O22's. At mask 32 the bench is 348,884 nodes with the
  donor's evaluation and 333,866 with the head's (322,185 and 292,784
  at mask 0); at mask 16, 362,281 and 282,965. Dry runs accepted
  2026-11-28.

#### PRE-REGISTERED PREDICTION — frozen 2026-11-28

Rescored meters in Elo, with an 80% band:

- M(32), the passers: +40, +18 to +62.
- M(16), pawn structure: −5, −25 to +15.
- The passers are named (interval above zero): 0.85. Pawn structure is
  named: 0.1. M(32) is above M(16): 0.85.
- Basis: C.2.10 read +125.4 and −33.2 on the old evaluation, and every
  cluster of BAS-O22 kept C.2.10's sign at about half its size.
- Rule: the candidate from the pawn cluster is the single that is
  named. If neither is, the candidate stays the two together.
- Flags: as BAS-O22's.

#### RESULT — appended 2026-11-28

- Run by the maintainer on 2026-11-28. Both reads complete at 3,000
  games (`tools/results/c511-m32n/`, `tools/results/c511-m16n/`): no
  fault, no time loss, no flag, and the recount agrees. The arms' nodes
  a move are 0.1% and 0.9% apart.
- **`m32n`, the passers off:** E_n −37.0 [−46.0, −28.0] as played,
  −46.2 [−55.4, −37.2] rescored; 763-1156-1081.
  **M(32) = +66.8 ± 12.3.**
- **`m16n`, pawn structure off:** E_n +50.3 [+42.0, +58.6] as played,
  +44.4 [+36.0, +52.8] rescored; 1091-1249-660.
  **M(16) = −23.8 ± 11.8.**
- The two sum to +43.0 against the cluster's +38.5.
- With the passers off on both sides the head's evaluation leads the
  donor's by 46.
- Disposition: COMPLETE, a measurement. By the rule the candidate from
  the pawn cluster is the passers.

#### PREDICTION CALIBRATION — the original prediction is above

- M(32) +40 (band +18 to +62): missed, 4.8 above the band. M(16) −5
  (−25 to +15): held.
- The passers named (0.85), pawn structure not named (0.9), M(32) above
  M(16) (0.85): all held.
- What the model had wrong: it halved C.2.10's meters, as the clusters
  had. The passers kept 0.53 of theirs and pawn structure 0.72.
- Objective retry trigger: the same read after a change to the passers'
  values.
