# BAS-E68

**BAS-E68 — C.5.1.1: the seed's king and passer values on the head, in Basilisk's own search**

- Date / owner / category: registered 2026-11-28, before any game;
  maintainer-run, agent-read; measurement. No gate: no arm is a
  candidate for release.
- Baseline: the head, `tools/test_engines/basilisk-c511-head-pext-pgo.exe`
  (BAS-M31's, `b5b8817`, `bench 13` 3,525,148).
- Arms: the head's source with whole families of
  `src/eval_rb_params.h` at the reference's seed values (the header at
  `7d68e25`), each a clean final PGO PEXT build of a throwaway commit:

  | Read | Arm | Families at seed | Slots moved | `bench 13` | SHA-256 |
  |---|---|---|---:|---:|---|
  | `tkp` | `basilisk-c511-arm-kp-pext-pgo.exe` | king, passers | 226 | 4,034,480 | E34F919913142C41CEDB937172D03B7C3747F1CAF699ED7EACEA287EECD16211 |
  | `tp` | `basilisk-c511-arm-p-pext-pgo.exe` | passers | 135 | 3,491,780 | D7DB222C7E6569F99D9050FBC59BE1845C1D278FC640FE4D6C24EE5E5F7B30F8 |
  | `tk` | `basilisk-c511-arm-k-pext-pgo.exe` | king | 91 | 4,059,858 | 4EE49F0B5E63F1B93F11E4B1BFC987D701DC42337590B6A9F288D04922BB53DF |

- Recipe for an arm:
  `python tools/diag/seed_transplant.py --from-rev 7d68e25 --family <passers|king> [--family ...] --out <vector>`,
  `python tools/texel/bake.py <vector>`, commit, then
  `tools/build_test.ps1 -Suffix c511-arm-<name> -Flavor Release`. The
  three patches are kept in `tools/results/c511-arms/`.
- Research question: BAS-O22 and BAS-O23 read the head's king safety 30
  and its passers 67 below the donor's in the donor's search. Do the
  fitted values of those families cost Elo in Basilisk's own search?
- Hypothesis: a static fit to the results of quiet positions prices king
  danger and middlegame passers below what they are worth in a search.
  The fit cut the attackers' weights to about half and the passers'
  middlegame path bonus to 0.49 of the seed's.
- Competing hypothesis: the meters are the oracle's, which serves the
  head's evaluation a quarter larger than the donor's scale.
- Registration, limits and rules:
  `analysis/c511_residual_2026-11-27.md`, Amendment 3 (§18).
- Registered design and stop rule: one fixed run per read at 3,000
  games, never extended or replaced.
- Full conditions: `python tools/run_c511_reads.py --read arms`, in the
  order `tkp`, `tp`, `tk`; Colosseum CLI, two-engine gauntlet, the head
  fixed at 1500, 1,500 cycles, UHO `UHO_Lichess_4852_v1.epd` in random
  order, seed `511003` for all three, `3+0.03`, margin 20 ms, 1T, Hash
  64, concurrency 14, no adjudication, no tablebases, zero permitted
  faults.
- Checks before a read: each binary's hash, a manifest naming a clean
  tree, the Release flavour and its bench, one compiler for both arms,
  and an arm's bench different from the head's.

#### PRE-REGISTERED PREDICTION — frozen 2026-11-28

Elo, the arm over the head, with an 80% band:

- `tkp`: +45, +15 to +75.
- `tp`: +35, +10 to +60.
- `tk`: +15, −5 to +35.
- The 95% interval lies above zero: `tkp` 0.9, `tp` 0.85, `tk` 0.6.
- Basis: the meters, taken at about half for another search and for
  their non-additivity; BAS-E64's −9.6 for the whole first fit against
  the seed in this search.
- Most likely failure mode: the rest of the evaluation was fitted around
  the fitted families, so a seed family sits badly among them and an arm
  reads under its family's worth.
- Falsifier of the hypothesis: `tkp`'s interval includes zero or lies
  below it.
- Flag: an arm more than 3% from the head in nodes a second decides
  nothing alone.

#### RESULT — appended 2026-11-28

- Run by the maintainer on 2026-11-28. All three reads complete at 3,000
  games (`tools/results/c511-tkp/`, `c511-tp/`, `c511-tk/`): no fault,
  no time loss, and the recount agrees. Table:
  `python tools/diag/c511_table.py`.
- The arm over the head:

  | Read | Families at seed | Elo [95%] | W-D-L | Pentanomial |
  |---|---|---|---|---|
  | `tkp` | king, passers | **−5.2 [−12.8, +2.4]** | 826-1303-871 | [53, 379, 675, 346, 47] |
  | `tp` | passers | **−5.1 [−12.2, +2.0]** | 751-1454-795 | [37, 375, 708, 355, 25] |
  | `tk` | king | **−4.9 [−12.5, +2.8]** | 813-1332-855 | [53, 383, 661, 359, 44] |

- No flag: every arm is within 1.0% of the head in nodes a second
  (1.94M to 1.96M against 1.95M to 1.97M).
- `tkp` less `tp` is −0.1 ± 10.4 and `tkp` less `tk` −0.3 ± 10.8.
- **The falsifier fired:** `tkp`'s interval includes zero.
- Disposition: COMPLETE. No arm confirms its family (the packet's rule
  2). In Basilisk's own search the fitted king and passer values are as
  good as the seed's, and the three point estimates are all slightly
  below zero. Both candidates close.

#### PREDICTION CALIBRATION — the original prediction is above

- `tkp` +45 (band +15 to +75): missed, 20 below the band. `tp` +35 (+10
  to +60): missed, 15 below. `tk` +15 (−5 to +35): held, at its edge.
- "The interval lies above zero" (0.9, 0.85, 0.6): none did.
- The causal model was wrong. It read a meter in the donor's search as a
  fact about the values. It is a fact about the values in that search.
  The same values that are worth 30 and 67 less there are worth nothing
  less here.
- The datum it under-weighted was in this search already: BAS-E64 read
  the whole first fit −9.6 against the seed, and BAS-E66 then added
  +14.3. The head was level with the seed or ahead before these reads,
  and by family it is too.
- Conditional lesson: once two evaluations share a form, a matched
  ablation in a foreign search does not rank what the engine would gain.
  A candidate from it is read in the engine's own search before anything
  is planned on it.
- Objective retry trigger: C.6's tune of the king-danger knobs in games,
  which reads the same question with values of Basilisk's own.
