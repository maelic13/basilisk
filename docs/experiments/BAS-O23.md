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

#### RESULT — append after exposure

#### PREDICTION CALIBRATION — preserve the original prediction above
