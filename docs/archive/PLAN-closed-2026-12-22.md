# Basilisk plan — closed Phases D and E, and the classical stage's meters

Moved out of `docs/PLAN.md` on 2026-12-22, when 1.13.0 closed Phases D and E and with
them the classical stage (PLAN keeps open work). PLAN citations of these steps resolve
here. The text is as it stood, but for the closing note under Phase E. This is a
record: never take a next step from it.

Contents: §1's objective, starting point and Elo budget; the summaries PLAN carried of
Phases A to C; the register's last note; Phase D; Phase E; and the two meters of the
classical programmes.

## PLAN §1 as it stood: objective, starting point and budget

**Objective.** Make Basilisk the strongest engine we can build, in two
stages (maintainer decision 2026-09-28: Rarog's targets):

1. **Classical stage.** With the hand-crafted evaluation, beat the strongest
   HCE-era engines in the maintainer's own pool: **Critter 1.6a, Houdini 3,
   Rybka 4.1 and Fritz 16**.
   - The aim, beyond that gate (maintainer, 2026-11-17, after B.11.1 beat
     all four): Basilisk is to become the **strongest hand-crafted-evaluation
     engine in the world** before the NNUE stage. That may not work out,
     and the E.2 gate stays the requirement.
   - The aim is read in the HCE frontier field (B.11.5). Its likely leader
     is Stockfish 16 with `Use NNUE=false`, the last Stockfish release
     with a classical evaluation, which no rating list carries; so the
     field is measured, not looked up.
   - **The target before NNUE** (maintainer, 2026-11-18; the maintainer may
     change it later): Stockfish 16 with `Use NNUE=false`. BAS-M18
     measured it as the field's leader, at 3604 on the pool's scale.
     - Basilisk is to get as close to it as possible, and to beat it if it
       can.
     - The meter is the gap to it, read head to head and in the field. At
       B.11.1's head that gap is 202, and −193 head to head.
       After C.2.8's refit it is −120.0 head to head (BAS-M24); after
       C.3.5's rebuild flip it is −39.8 head to head (BAS-M27); after
       C.3.6's refit it is −28.4 (BAS-M31), and +33.2 when both engines
       search the same nodes a move. With the evaluation frozen (C.9) it is
       −15.6 head to head (BAS-M36) and 2.5 in the field (BAS-M37).
   - **First place is read against two engines** (maintainer, 2026-12-19):
     Rarog's strongest build of the day and Stockfish 16 HCE, head to head.
     BAS-M44 reads the other nine of the field beaten, each with its
     interval above zero: Sirius, Stockfish 11, Berserk 4.7.0, Weiss,
     Houdini 6.03, Ethereal 14.40, Komodo 14.1, Lynx and Clockwork. One
     returns only with a newer hand-crafted version shown to stand near
     the first three.
     - Where it stands: Rarog leads 1.12.0 by 20.0 ± 9.6 in 2,000 games
       (RAR-M99), and 1.12.0 reads 11.3 [+0.9, +22.4] above Stockfish 16
       HCE in the field (BAS-M44). Neither is settled for the head, which
       has D.1's clock.
     - A claim needs both matches at `3+0.03` and `10+0.1`, and at four
       threads, and one match against the last classical Stockfish master
       (E.1).
     - **The classical stage may end without first place** (maintainer,
       2026-12-22). E.1 reads where the head stands, and no step is added
       to change it.
2. **NNUE stage.** Train networks on Basilisk's own data only, then reach the
   **CCRL top 100**, and later the top 50.

**The classical target gate (E.2).** Colosseum rating tournament, the
maintainer's fixed pool with Houdini 3 added, `3+0.03`, UHO book, no
adjudication, at least 400 games per pair, measured **both at 1 thread and at
4 threads**. The gate is met when Basilisk's head-to-head score against each
of the four named engines is at or above 50% at 1T and at 4T, with the 95%
interval of the pooled four-engine score excluding a loss. Ratings inside
that pool are relative; CCRL numbers do not transfer to this control.

**The NNUE target gate (F.10).** A CCRL 40/15 or Blitz list rating inside the
top 100, established by CCRL's own testing after a public release.

### Where we start (measured)

| Fact | Value | Source |
|---|---|---|
| Release | **1.10.1** (2026-09-27), bench-identical to 1.10.0: `bench 13` **14,978,465**, CTest 12/12 release and sanitizer. 1.10.0 was accepted at **+19.18 ± 6.76 Elo** over 1.9.3 at `3+0.03` 1T | BAS-E55; HISTORY |
| Pool, `3+0.03` 1T | On the Super Rating Tournament's scale (42 engines, 200 games per pair, no adjudication, 2026-09-15), 1.10.0 rates **2994**, which 1.10.1 carries, against Houdini 3 3287, Critter 1.6a 3192, Fritz 16 3173 and Rybka 4.1 3111: rating gaps of **−293, −198, −179 and −117**. Direct 1.10.0 records are **15-26-159, 25-35-140, 25-45-130 and 44-38-118** respectively, 200 games per pair. Rarog's twelve-engine pool of 2026-09-11 (600 games per pair) read the same order: 1.10.0 at 3012 against Houdini 3 3277, Critter 1.6a 3197, Fritz 16 3165 and Rybka 4 3102 | BAS-X34; BAS-M08 |
| Pool, 4T | 1.10.1 performs at **3040** [3026, 3054] at 4T against the same four targets and Rarog 2.4.0, priced at their 1T ratings (400 games each, no adjudication): Houdini 3 **−203**, Critter 1.6a **−129**, Fritz 16 **−177**, Rybka 4.1 **−56**, Rarog 2.4.0 **+14**. Rarog 2.5.0 scores **+312** against it. Played unpinned: a four-thread read now is sibling-free, one logical CPU per physical core (BAS-X41) | BAS-M11; BAS-M12 |
| Sibling | Rarog 2.5.0-dev, after its search clusters 1 and 2, rates **3233** and scores **+200** against Basilisk 1.10.1 | BAS-X34 |
| Search deficit | On 1.10.1, the same search driving Basilisk's 1.10.1 HCE beats native 1.10.1 by **+312.6 ± 17.8** (paired, 3,000 games, equal time, no adjudication; BAS-O05). Earlier, classical Stockfish `9587eeeb`'s search driving Basilisk's own 1.9.3 HCE beat native 1.9.3 by **+322.7 ± 36**, while searching fewer nodes per move at lower NPS (round robin, 400 games per pair, logistic estimate, no adjudication). At equal time the oracle completes 25.2 plies at EBF 1.61 against Basilisk's 15.6 at 2.20; at 300k nodes 32.88 plies against 21.47, **98.4%** of that width attributable to search | BAS-O05, BAS-O01, BAS-O03, BAS-O04 |
| Evaluation deficit | Classical Stockfish's HCE beats Basilisk's by **+232.8 ± 32** under the identical search; full classical Stockfish beat 1.9.3 by +516 | BAS-O02 |
| How the search was attacked before | One mechanism at a time against a tuned optimum: reduction magnitude (BAS-S13–S15, all refuted before games), check-move depth (BAS-S16, −3.48 ± 3.32), check-extension removal (BAS-S08, −10.17 ± 6.52) | EXPERIMENTS §3 |
| Speed | Basilisk's own pooled-PGO baseline for 1.10.1 is **4.127M NPS** at `bench 13` on one pinned 5950X core (four builds; self pair +0.11%). Board microbenchmarks 22–46% ahead of Rarog's (BAS-X16); **3.71 MNPS** against Rarog's 3.19 in Rarog's own pooled-PGO measurement | BAS-P12; BAS-X16; BAS-X34 |
| Conversion | After a persistent piece-up advantage against six HCE-era anchors, 1.10.0 records **16.67 draws and 6.67 losses per 1,000 games** (20 and 8 in 1,200); the imported 1.9.3 result was 17.5 / 5.0 and Rarog 2.4.0 24.2 / 3.3 | BAS-M08; BAS-X34 |
| Endgame truth | **361/480** clean tablebase wins converted at 60k nodes, against the Stockfish reference's 466/480 | BAS-E47 |

The evaluation deficit is older than 1.10.x and comes from a coarser estimator
than a paired run; the search deficit was re-measured on 1.10.1 at A.7.3.

### Where we stand (1.11.0, 2026-11-18)

The table above stays the starting point. Phase B rebuilt the search and
released it as **1.11.0**, `bench 13` **4,777,412**:
- **+406.9 ± 39.2** Elo over 1.10.2 at `3+0.03` 1T (BAS-S67), +371.3 at
  `10+0.1` and +386.6 at 4T (BAS-M19).
- On the four targets' scale the head rates **3416.3** at 1T, past all four:
  Houdini 3 by +161.9, Critter 1.6a by +207.5, Fritz 16 by +238.1 and Rybka
  4.1 by +289.7 (BAS-M16). E.2's 4T read is unplayed.
- In the HCE frontier field it is ninth of fourteen, **202 below Stockfish 16
  HCE**, the target before NNUE (BAS-M18).
- G(0) recovered 383 and ended 70.7 past the classical oracle's search
  (B.11.1).

The search came first: it was the larger measured deficit, and the one where
increments to the co-adapted optimum had measured zero or less
(BAS-S13–S16). The evaluation programme then did the same for the evaluation
with the search frozen (Phase C, below).

### The frozen classical head (C.9, 2026-12-13)

Phase C rebuilt the evaluation; `bench 13` 3,450,032 at the freeze and
**3,175,461** since C.10.9's board, released as **1.12.0**:
- **+207.0 ± 20.7** Elo over 1.11.0 at `3+0.03` 1T (BAS-S72), +223.7 at
  `10+0.1` and +208.7 at 4T (BAS-M40).
- **3602.5** in the HCE frontier field, +199 since 1.11.0's head: second, 2.5
  below Stockfish 16 HCE (BAS-M37), and −15.6 ± 8.0 head to head (BAS-M36).
- **3607.0** on the four targets' scale at 1T, +191 (BAS-M38).
- The same-search evaluation deficit is +27.7 ± 8.0 at equal nodes
  (BAS-O27), from +217.3 at C.0.

### Elo budget, stated so it can be wrong

| Programme | Measured deficit | Planned recovery | Basis |
|---|---:|---:|---|
| B search | 322.7 (1.9.3; re-measured at A.7.3) | 150–250 | Rarog's clusters 1 and 2 recovered about 230 pool Elo against a 248 equal-time deficit; Basilisk's deficit is larger and its estimator coarser |
| C evaluation | 217.3 (232.8 before C.0) | 80–140 | A bounded refit closes 56% of the static gap and five donor families add outcome information (BAS-E58); two thirds of the deficit is realised on the full board (BAS-O08); Rarog's units recovered 32% of its deficit (C-124) |
| D clock, SMP, robustness | unmeasured | 15–40 | Stockfish-shaped time management; 4T quality |
| D.4 evaluation forms (withdrawn 2026-12-22) | 27.7 at equal nodes to Stockfish 16's evaluation (BAS-O27) | none; was 0–10 | The field survey's forms past Stockfish's classical evaluation, each behind a zero-game kill read (`analysis/hce_survey_placement_2026-12-16.md`) |
| Speed inside B and C | — | 10–30 | Per-node cost of the new search and evaluation modules |

If those bands are right, the classical head closes the rating gaps to
Rybka 4.1 (117), Fritz 16 (179) and Critter 1.6a (198) at 1T after B, and
Houdini 3 (293) falls, if at all, only with C. Each
programme's checkpoint re-measures its deficit meter, so a miss is seen as a
miss and this table is corrected rather than defended.

**Corrected at B's checkpoint (B.11.1, 2026-11-18).**

- B's band was low by about a factor of two. Its clusters and fits
  delivered about +387 by their gates, and G(0) recovered 383, ending
  70.7 past the oracle's search.
- All four targets fell at 1T after B, Houdini 3 by +161.9.
- C's band stands until C.0 re-reads it against the donor its
  comparison picks (`analysis/b111_checkpoint_2026-11-18.md`).

**Corrected at C.0 (2026-11-18).**

- The same-search deficit reads **217.3** [207.1, 228.0] on the 1.11.0
  head (BAS-O08, 3,000 games), and 215.7 against the donor C.0 kept,
  `sf_16`'s classical evaluation (BAS-O09).
- C's band moves from 60–120 to **80–140**. BAS-E07's reading, on which
  the old band rested, does not hold on this head (BAS-E58). The first
  two gates test the new one: a C.2.8 gate or a first family under +10
  puts the expectation in its lower half.
- The target, Stockfish 16 HCE, is 193 ahead head to head, which is more
  than the band holds. Phase C was reworked for it on 2026-11-18
  (maintainer): the families are ordered by where the deficit is and
  the order is re-decided from games (C.2.10), each donor form is checked
  against a donor fixture, Basilisk's own terms stay where they add
  information, and the residual is investigated before the closing fits
  (C.4.1).

**Corrected at C's close (C.9, 2026-12-13).**

- C's band was low. The same-search deficit fell from 217.3 to 27.7 at equal
  nodes and to 52.9 at equal time, which overstates it (BAS-O27), so the
  programme recovered at least 164.
- The target is 15.6 ahead head to head (BAS-M36), from 193. What is left is
  nodes a second and time use rather than evaluation (C.4.1, C.4.5), and the
  new board, +9.20% at one tree (BAS-P72), came after that read.

## Phase A (summary) — Reset: documents, harness, instruments, baselines (EXTENDED)

**Goal:** put the documents, harness and instruments of the method in place
on the released 1.10.1 head, and measure the starting point with them. No
engine behaviour changes in A.1–A.7; A.8, added 2026-10-06, carries repairs
that do. A.9–A.12, added 2026-10-24 from the Rarog audit
(`analysis/rarog_audit_2026-10-24.md`), carry the instruments, delivery
fixes, correctness repairs and rules no other phase owns. They were added
after B.2 and B.10 closed, so the phase is marked `(EXTENDED)`. They run in
order, and all of Phase A closes before B.3 opens (maintainer decision
2026-10-24, which also renumbered them; HISTORY's *Number map* resolves the
first numbering). A.13–A.15, added 2026-10-27 from the code audit of the
engine's crucial paths (`analysis/code_audit_2026-10-27.md`), follow them
in the same order and under the same rule, as do A.16 (2026-10-28) and A.17
(2026-10-29, at the maintainer's request after A.15). Each step is reviewed with the maintainer when it is
reached; its resolution may be a fix, an improvement or a skip. Rarog's
Phase A also cut a release; 1.10.1 was cut the day before this plan, so
Phase A has no release step.

**Closed 2026-10-30** with A.17, its last leaf; B.3 is next.

A.1–A.7 closed between 2026-09-28 and 2026-10-06; their text is in
[`docs/archive/PLAN-closed-2026-10-07.md`](PLAN-closed-2026-10-07.md).

They reset the documents (A.1); cleaned the repository, branches and tags and
inventoried features, options and parameters (A.2); made the Colosseum CLI
the main harness with its SPSA path (A.3); refreshed and froze the toolchain
with build flavours for arms (A.4); built the search programme's
instruments: fixed-budget probe, reference-anchored branching profile,
counter summation and decision trace, matched ablation mask, PGN conversion
instrument and canaries (A.5); mapped the codebase consolidation (A.6); and
measured the 1.10.1 baselines (A.7): the 1T pool census (BAS-M08), 4T
performance **3040** [3026, 3054] (BAS-M11), G(0) **+312.6 ± 17.8**
(BAS-O05) and pooled-PGO NPS **4.127M** (BAS-P12).

A.8–A.17 closed between 2026-10-07 and 2026-10-30; their text is in
[`docs/archive/PLAN-closed-2026-10-30.md`](PLAN-closed-2026-10-30.md).

They brought Basilisk to Rarog's parity: the last Rarog import, CI on pull
requests, the tag-driven release, UCI and MultiPV conformance, tablebase
score bands and probes, the won-endgame time sink and the 1.10.2 patch
release (A.8); rebuilt the harness and the instruments, among them the
pooled-build NPS read and the inline-attributing profiler (A.9); repaired
delivery and the repository (A.10); fixed the correctness defects of the
Rarog audit (A.11) and of the code audit (A.13), with the roadmap rules
(A.12) and one simplification (A.14) the audits asked for; shipped one
universal x86-64 binary per OS, four PGO tiers behind a CPU dispatcher,
buildable with Clang or GCC by Stockfish's assembly route, every trap
guarded (A.15); deleted the evaluation's zero-weight terms and their
parameters, **+2.35%** NPS (BAS-P25, A.16); and found no instruction-specific code that
makes the engine faster, the native build's 1% loss being Zen 3's tuning
model (BAS-P26, A.17).

## Phase B (summary) — Search programme (evaluation frozen)

**Goal:** recover the measured search deficit, with the evaluation frozen at
the 1.10.1 HCE, by rebuilding Basilisk's search as a Stockfish-shaped
architecture implemented in Basilisk's own code, seeded, fitted and gated
cluster by cluster.

**Closed 2026-11-18** with B.11.4, the 1.11.0 release; C.0 is next.

B.0–B.2 and B.10 closed between 2026-10-06 and 2026-10-24; their text is
in [`docs/archive/PLAN-closed-2026-10-30.md`](PLAN-closed-2026-10-30.md).

B.0 pinned the donor (`sf_19`, `edb0d9db`), measured the deficit and fixed
the cluster order: razoring's depth reach read +2.4 Elo [−7.5, +12.3]
(B.0.1), and the oracle's move-loop pruning family is about two thirds of
its lead, G(0) − G(32) = 210.3 ± 23.9 of 312.6 (B.0.2). B.1 restructured the
search behaviour-neutrally, +1.21% NPS (BAS-P16). B.2, Cluster 1, rebuilt
the selectivity core in the donor's shape behind `B2_CORE` and fitted it:
+136.2 ± 33.6 Elo unfitted and +58.7 ± 20.9 fitted, about +195 over the
B.1 head (BAS-S23); the legacy kernel and the switch were later deleted
(B.8.1). B.10 repaired seven rank-mirrored piece-square
tables, +18.3 ± 12.9 Elo (BAS-S26).

B.3–B.16 closed by 2026-11-18; their text, and the phase's design notes
(why this shape, what "Stockfish-shaped" means, the scale conversion and
the six-stage gating shape), are in
[`docs/archive/PLAN-closed-2026-11-18.md`](PLAN-closed-2026-11-18.md).

B.16 built the search programme's instruments. Clusters 2 to 4 rebuilt the
proof searches and extensions (B.3, +92.8 ± 14.1 Elo fitted, BAS-S43, and
colour-indexed histories +4.7 ± 3.0, BAS-S46), quiescence (B.4,
+31.7 ± 8.6, BAS-S52) and the root and aspiration (B.5, +15.6 ± 5.9,
BAS-S55). B.6 audited and reconciled the engine and ran the joint search
SPSA, +28.2 ± 7.9 (BAS-S62). B.7 reviewed and rebuilt the board. B.8
deleted the arms and switches and made the speed pass, +19.1 ± 6.5 against
B.7's head (BAS-S65). B.9 repaired robustness, verdicts and protocol before
the release (BAS-S66). B.12 and B.14 repaired a false win in drawn KBP-K
and the correction added to recognised draws (+7.4 ± 6.9), and B.13
re-pinned Colosseum to 0.5.0. B.11 closed the programme:
- B.11.1's checkpoint attributed +441.4 Elo of gates since 1.10.2 against
  +422 measured on the four targets, where the head rated 3416.3
  (`analysis/b111_checkpoint_2026-11-18.md`).
- B.11.3 disclosed the donor data and shipped the licences with every
  release (`analysis/b113_originality_2026-11-18.md`).
- B.11.5 rated the head in the HCE frontier field, 202 below Stockfish 16
  HCE, the target before NNUE (BAS-M18).
- B.11.4 released 1.11.0: +406.9 ± 39.2 over 1.10.2 at `3+0.03`
  (BAS-S67), +371.3 at `10+0.1` and +386.6 at 4T (BAS-M19). `bench 13`
  is 4,777,412.

## Phase C (summary) — Evaluation programme (search frozen)

**Goal (maintainer, 2026-11-18): a frontier-class hand-crafted
evaluation.** The target before NNUE is Stockfish 16 with `Use NNUE=false`
(§1). It led the head by 193 when the phase opened (BAS-M18), and the
same-search evaluation deficit, 217.3 (BAS-O08), was about as large.

**Closed 2026-12-14** with C.10.12, the 1.12.0 release; D.1 is next.

C.0–C.10 closed between 2026-11-18 and 2026-12-14; their text, and the
phase's design notes (why classical Stockfish, the donor choice and the
eight-stage cluster shape), are in
[`docs/archive/PLAN-closed-2026-12-14.md`](PLAN-closed-2026-12-14.md).

C.0 found wrong values and missing forms both behind the deficit (BAS-E58).
C.1 restructured the evaluation without changing a move. The gates that
followed, each an SPRT's estimate at its stop:

| Step | What was accepted | Elo | Gate |
|---|---|---:|---|
| C.2.8 | The old evaluation refitted whole on a new corpus | +85.2 ± 14.9 | BAS-E59 |
| C.3.5 | The evaluation rebuilt whole in classical Stockfish's form | +85.3 [+71.9, +99.0] | BAS-E65 |
| C.3.6 | Its refit on its own games | +14.3 [+8.8, +19.8] | BAS-E66 |
| C.4.4 | The speed pass, +3.71% nodes a second | +6.9 ± 3.5 | BAS-P68 |
| C.6.4 | Fifty-three structure constants tuned in games | +4.9 ± 3.0 | BAS-E70 |
| C.8.6 | The joint search fit on the new evaluation | +13.1 ± 5.2 | BAS-S70 |
| C.10.11 | The new board and Stockfish's move order | +11.9 ± 4.9 | BAS-S71 |

- **Closed without a change to the engine:** the endgame cluster (C.5, which
  left the standing game audit of §2), the second refit cycle (BAS-E71), the
  relational tables (BAS-E72), the refutation stage (BAS-S68) and the even
  share under `movestogo` (BAS-R13). The retry records are in H.1 and H.2.
- **C.9 froze the evaluation** at `85b0aab`, until the NNUE stage. A wrong
  result or a legality defect still reopens it; a strength idea goes to
  Phase H. §1 holds the freeze's meters: the aim is close and not met.
  *Reopened for D.4 only* (maintainer, 2026-12-16): the hand-crafted field
  survey's forms and their fit, to get above Stockfish 16 HCE. Any other
  strength idea for the evaluation still goes to Phase H. D.4 was withdrawn on
  2026-12-22, and the exception with it.
- **C.10 released 1.12.0:** the printed score on a fitted scale with the
  win, draw and loss chances (C.10.1), the remote cleaned (C.10.4), the board
  rewritten (C.10.8 to C.10.11). +207.0 ± 20.7 over 1.11.0 at `3+0.03`
  (BAS-S72), +223.7 at `10+0.1` and +208.7 at 4T (BAS-M40). `bench 13` is
  3,175,461.

## The active register's note, 2026-12-14

The [cross-engine review](../../analysis/cross_engine_review_2026-12-10.md)
was read with the maintainer on 2026-12-14. Adopted, as tooling before
D.1: the 200-position set Rarog and Manta share as a second speed
workload, and a reader of one leaf of this file. Not scheduled: a second
king-shelter cache slot. Nothing to schedule: the shared check
information came with C.10.9's board, and shared correction tables are
H.7's.

## Phase D — Clock, threads, tablebases, evaluation forms

**Closed 2026-12-22** with D.3; E.1 is next. It brought the new clock (D.1) and a
tablebase repair (D.3). The threads (D.2) and the survey's evaluation forms (D.4) closed
without a change.

- [x] **D.0** `[I1]` Colosseum CLI 0.6.0 adopted, fastchess removed
  Added 2026-12-16 (maintainer): D.1's tune waits for 0.6.0's overlapped
  `spsa`. The maintainer's direction: every tool that colosseum-cli can serve
  moves onto it, fastchess and weather-factory leave completely, and a tool
  stays only for what the runner still cannot do. The runner was verified in
  Rarog, so this step checks Basilisk's tooling only; no null pair
  (maintainer).
  - **The pin:** `v0.6.0` (`3ae2fd2d0b43`), archive SHA-256 `5723F8D4…`, as
    GitHub records it, executable `8D24E00E…`, and the full `--version` line,
    which now carries the revision. `setup_tools.ps1` refused 0.5.0 and staged
    it.
  - **Moved onto the runner:** the wrappers' sibling-free placement (the
    runner's own since 0.6.0) and their idle-host reading (`host-load`); the
    SPSA reader's figures (`spsa read --json`: the verdict on all six recorded
    checkpoints of four tunes as recorded, every figure off the null exact);
    datagen's self-play (`tournament run`, one game per opening, fixed nodes,
    unpinned); cyclic controls and pondering in `colosseum.ps1`; the readers
    of game clocks take the PGN's `c=` and the standard `TimeControl` forms;
    `nodes_per_move.py` reads a Colosseum run in place of its own referee.
  - **Removed:** fastchess, its wrappers and staging, `colosseum_parity.py`,
    the C.10.6 cyclic launcher and `nps_ab.ps1` (HISTORY *Files removed from
    the tree*); weather-factory's last traces.
  - **Kept, each for a named gap:** the pooled NPS read (`nps_read.ps1`) times
    the engine's own `bench`, which the runner cannot run; the loaded cohort
    read waits for the runner's step 25, three-engine rates for step 24, the
    host sampler for step 23; `ponder_match.py`, because the runner neither
    faults a bestmove sent while pondering nor counts how often an instant
    reply was offered (requests P1 and P2 to the CLI); profiling and the
    wall-clock trials, outside its scope. D.5 moves the speed and host
    reads once the runner ships those steps.
  - **For D.1:** 0.6.0 sends the book's move counters, and the clock reads
    the game ply from them, so clock and spending figures read on 0.5.0's
    games are not comparable with 0.6.0's; D.1's tune and gate run on 0.6.0.
    `clock_census.py`, on D.1's branch, moves to `replay_games.game_control`
    when that branch takes `master`.
  - **Closed 2026-12-17.** The guard suite passed 62/62 and every touched
    tool's tests passed. Every live smoke on 0.6.0 ran through its wrapper,
    with zero faults and an agreeing independent recount or census:
    - a 50-pair SPRT, which reached its cap;
    - a 40-game null pair;
    - a 1T-against-4T match, in-game thread ratio R = 4.125, which checks
      the placement;
    - a 40/10 match;
    - a ponder match, per-engine cores;
    - two three-engine gauntlets of 40 games each;
    - a 60-iteration overlapped tune, which stopped quiet at its checkpoint
      and was read by `spsa read` and by `spsa_read.py`;
    - a 200-game datagen run, which the extractor's preflight read with no
      rejected game.

    The time census, the cyclic clock read, `nodes_per_move.py` and
    `smp_read.py sides` read those games. The smokes found three faults,
    each fixed:
    - `smp_read.py` did not know 0.6.0's `c=` field; it now refuses comments
      it cannot match;
    - the wrappers ran their census and recount on a bare `python` without
      python-chess; they now resolve the `.venv` themselves;
    - datagen now fails a run in which a side searched past its node budget,
      read from the runner's telemetry (Rarog's suggestion).

    Basilisk kept to the 8,000-node budget, at most 7,999 nodes on any move.
    Evidence: `tools/results/d0/`, local.
- [x] **D.1** `[R2]` Time management
  Contract written 2026-12-14 (`analysis/d1_clock_research_2026-12-14.md`:
  the audit, then §8 to §11 for the implementation, its checks and games).
  - **The direction** (maintainer, 2026-12-14): one candidate, the clock of
    Stockfish's master at `84eda064`, whole, under Basilisk's guards.
    Stockfish 16's budget is not a source.
  - **Built 2026-12-14** behind `TmForm`, off by default; `bench 13` is the
    same at both forms. A replay of 60 stored games set its level at the
    donor's own and changed the fail-high stop under it (packet §12,
    amendment 1).
  - **The unfitted form is cleared** (BAS-S73, 2026-12-14): +5.7 [−2.9,
    +14.4] Elo over the head's clock in 2,000 games, with 6% less time a
    move. The wall-clock re-read is still owed.
  - **The fit is decided** (maintainer 2026-12-15; packet §13, amendment
    2). It replaces the packet's §10 from its step 2 on:
    - four literals opened, ten constants on the surface, the level among
      them;
    - two factors re-seeded first from recordings of Stockfish 19 and of
      Basilisk playing themselves (about 15 minutes, no strength games);
    - one tune in self-play at `3+0.03`, about a night. It is run on the
      next colosseum-cli, whose `spsa` mode is to be faster; its shape and
      launchers are written after that runner is adopted (packet §13.11);
    - the gate asks "not worse": SPRT `[−10, 0]` nElo, cap 6,000 pairs,
      against the head's clock. Beside it: both clocks against Stockfish 16
      HCE, 2,000 games at `10+0.1`, and the two safety runs;
    - then the bake, and the head's clock with `TmForm` and its eight
      parameters is deleted in its own commit.
  - **Prepared in part** (2026-12-17; packet §13.14): the four literals are
    opened at bench 3,175,461 and the recorder `clock_signals.py` is built
    and smoked. Its four recordings and §13.7's replays wait for an idle
    host. Rarog's fit of the same clock (RAR-R51, RAR-R52) was read beside
    it; §13.14 lists what carries over, two items of it for §13.11.
  - **Step 1 stopped, back to research** (2026-12-17; packet §13.15). The
    four recordings ran clean (540 games, no time loss). The stand-in for
    the last move's average agreed with Basilisk's printed factor on 89.8%,
    under the frozen 90%, so no seed moves. Rule F's `c` reads 0.52 to 0.62
    at every pairing; rule S's verdict reverses at one control. §13.15 lists
    four options for the amendment.
  - **Step 1 settled** (2026-12-17; packet §13.16, amendment 3), zero
    games, on the same four recordings. Both rules are read with both
    engines at one control, and Basilisk's drop is taken from the factor
    it printed, not from a stand-in. Frozen before it was computed; no
    stop fired.
    - Seeds: `TmFallAverage` 301, `TmFallScore` 144, `TmFallBase` 2165,
      about two steps each. `TmSettleFrom` and `TmSettleTo` stay: at one
      control the engines do not differ.
    - The gain is firm: `c` 0.59 [0.53, 0.65], and 0.63 at `10+0.1`. The
      base is not: two readings of it are 1.8 steps apart, against a
      line of 2, and the seed is their mean.
    - The 90% line was the wrong check, and it did not fire falsely: the
      stand-in mis-places Basilisk's own onset by two steps of the base.
    - Next: §13.7's two replays on an idle host (the level is owed, since
      a seed moved), then §13.11.
  - **Step 2 prepared** (2026-12-17; packet §13.17): the replays use the
    Tune build of `fc81bba` (9bba3c8b…), and `clock_replay.py` reads L and
    what acts.
  - **Step 2 read: L is 110** (2026-12-17; packet §13.17). The new seeds
    spend 0.901 of the cleared vector's time on own moves 1–20 at
    `TmOptMult` 100, 1.027 at 115 and 1.092 at 130; no stop. Step 3's 23
    runs do not fit the host at once: the dry run's engines ran at 1.03 to
    1.60 Mnps, with both seed runs among the slowest, which would make
    every coordinate act by depth. It ran instead as two waves, each run
    pinned to its own core (maintainer).
  - **Step 3 read** (2026-12-17; packet §13.17). Both checks held. Seven
    coordinates act and stay on the surface: `TmOptMult` (seed 110),
    `TmFallAverage`, `TmFallMost`, `TmSettleTo`, `TmChanges`, `TmBehind`
    and `TmDeepen`. `TmFallScore` 144, `TmFallBase` 2165 and
    `TmSettleFrom` 496 act at neither end and leave it at their seeds.
    `TmSettleTo`, `TmChanges` and `TmBehind` act only across the waves,
    the second of which ran 6% faster, so they are unproven, not dead.
    Next: §13.11.
  - **The tune is specified** (2026-12-18; packet §13.18, amendment 4), zero
    games. Ready for implementation; no engine source changes before the
    bake, and the tune's binary is the replays'.
    - *The runner:* colosseum-cli 0.6.0's overlapped `spsa` is the faster
      one §13.1 waited for: 5,767 games an hour in D.0's smoke against
      4,886 on 0.5.0, 1.18 times.
    - *The shape:* rule 7c's, unchanged. Ceiling 6,000, 30 games an
      iteration on 15 slots, first read at 2,000 (60,000 games, about 10.4
      hours). A live read runs on by the rule (maintainer 2026-12-18).
    - *The surface:* the seven at their seeds and ranges, with `TmBehind`
      ending at 100, where the cut cannot pass the whole optimum. The three
      unproven coordinates stay. `TmOptMult` alone carries the level, and
      every budget constant is named fixed with its reason.
    - *The start is not measured in games* (maintainer 2026-12-18).
    - *Specified:* the surface file and its generator, which
      fails unless every clock option is on the surface or named fixed; the
      `[−10, 0]` run file; `run_d1_fit.py` with three smokes and one queue
      (the tune, the gate, the seeds' gate after an H0), its guards tested
      on synthetic results of both signs.
    - *Found beside it, both in the specification:* `colosseum.ps1` does
      not check an SPRT's resolved bounds, and `test_spsa_surface.py`'s
      test of the clock table has failed since §13.4 added four lines.
  - **The tune's tooling is built** (2026-12-18; packet §13.19), zero games,
    no file under `src/` changed. BAS-S74 (the tune) and BAS-S75 (its gate)
    are registered.
    - `d1_surface.txt` classes all 20 clock options; the tune wrapper takes
      `-RunFile`; `colosseum.ps1` has `-Bracket notworse` and checks every
      SPRT's bounds; `run_d1_fit.py` holds the smokes, the queue and the
      reads beside an adoption.
    - The queue's guards pass 34 synthetic outcomes of both signs and catch
      20 planted faults. Every launcher mode is dry-run.
    - The three smokes passed (2026-12-18, maintainer-run; BAS-S74): no
      fault in 620 games at the ranges' ends and 1,800 of a short tune, and
      both paths proved live.
  - **The tune and the gate are read** (2026-12-19; BAS-S74, BAS-S75): theta
    is adopted by its rule.
    - The tune stopped quiet at 2,000 iterations. Its own gain read is +0.2
      Elo (null SD 1.1), and no coordinate moved a full step: it confirms
      the converted seeds.
    - The gate took H1 at 1,208 games, first-crossing +13.8 ± 10.7 Elo, with
      no fault and 6% less time a move. It shows no harm, not a gain.
    - The runs beside the adoption are cut to one (maintainer 2026-12-19;
      BAS-M43, amendment 1): 2,000 games at `10+0.1`, which can only hold
      the adoption. Those against Stockfish 16, at 4T and at `40/10` are
      dropped, so this leaf's 4T check is D.2's, whose games play this clock.
    - Added the same day (maintainer; amendment 2): 1,000 games at `40/1`,
      read for time losses alone, since the clock had played no
      `movestogo` game.
    - **Both are read** (2026-12-19; BAS-M43) and nothing holds the
      adoption: +12.2 ± 7.9 Elo at `10+0.1`, no fault, 1% less time a move;
      no time loss at `40/1`. At `10+0.1` the second clock takes half its
      clock on 4.4% of moves, the head's on 1.3%; at `3+0.03` it never did.
  - **The clock is the default and the head's is removed** (2026-12-19; packet
    §13.20): `TmForm` and eight settings are gone, `bench 13` is unchanged.
    Compared from stored games with Rarog's port of the same clock, theirs
    fitted spends 4 to 5% more of the base over the first twenty moves.
    Rarog gained by spending earlier at `3+0.03` and not at `10+0.1`, so it
    gives no reason to move this one.
  - **The wall-clock re-read passes** (BAS-R14): the slowest trial costs
    1.76 ms against a reserve of 20, and every median is under 1 ms at one
    thread and at four.
  - **Closed 2026-12-19.** The clock is the donor's whole, so the only test
    inside an iteration stays the maximum and the fail-high stop (A-47). At
    `3+0.03` no move took half its clock; at `10+0.1` 4.4% did, as in
    Rarog's port. The four-thread check is D.2's.
  - **Overridden for this fit** (maintainer 2026-12-15): PROCESS's SPSA
    item 1 (the gain expected, about +2 Elo, is inside any gate's dead zone;
    the purpose is that the values are Basilisk's); BAS-R02's retry
    condition (it read the head's clock, which is not fitted again); and the
    tune against an external engine asked for below (TT-3), which costs at
    least four times the games and has no runner. Stockfish 16 checks the
    result instead.
  - **The donor's fail-high pair is H.3's** (maintainer 2026-12-15), not
    this leaf's.
  - **Score limits settled.** 1.12.0 prints the win-rate scale. The readers
    turn it back to internal units by the position's material
    (`tools/diag/score_unit.py`), so 300, 800 and 1,500 mean what they did
    in B.5 and B.16. `won_battery.py` draws only from its registered PGN,
    which is in internal units.
  - **The census is read** (BAS-M41): 27.8% of the time past the optimum,
    1.8% of moves at three times it, and 0.71 of the base clock spent in
    twenty moves against Stockfish 16's 0.81.
  - **The loss read is withdrawn** unrun (BAS-M42, maintainer 2026-12-14): it
    was to order two candidates, and there is one.
  From C.4.1 (2026-11-28; `analysis/c511_residual_2026-11-27.md` §11.4;
  BAS-M31), a candidate with its own read here: against Stockfish 16
  HCE at `3+0.03` the head spends 43% of its thinking time at phase
  18–24 and Stockfish 48% (102.3 ms a move against 117.6), and the
  whole frontier deficit is realised in that phase. With 1.45 times
  the nodes a second Stockfish searches 1.66 times the nodes a move
  there. Exploratory, from move comments; not a registered read.
  Basilisk's clock (optimum and maximum, `Move Overhead` 10, BAS-R03's
  instability extension, helper handling) audited against Stockfish's shape
  and against Manta's ADR-0065 checklist; SPRT `[0,3]` at STC, a `10+0.1`
  direction check and a 4T zero-forfeit run (archived 9.7).
  The fail-high depth reduction (`B5FailHighReduce`, B.6.6 row 17) was
  this leaf's and is H.3's since 2026-12-15. Its switch left in B.8.2 and
  is rebuilt there from `55e3010` (`search_worker.cpp:608`;
  `analysis/b82_switch_inventory_2026-11-14.md` §3).
  Stockfish's shape: optimum and maximum from clock and increment, with the
  total scaled by falling eval, best-move stability, best-move instability
  across threads and best-move node effort.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Sub-second horizon contraction: assuming fifty moves to go drifts a
    `3+0.03` game to about 155 ms of clock (A-45); hold and reserve (A-46);
    the long-clock stall probe on the PGO build at `180000+2000` (A-47; the
    2026-10-24 probe in `tools/results/stall-probe-20261024/` passed, but
    BAS-R07's tree variants run 2.8–4.1× the optimum there through the
    give-up window, which the fail-high stop cannot reach); a mate
    stop beyond mate in 1 (A-49, B-78); ponder credit (A-42); time changes
    read by the opening's time a move and the clock left (A-54); the
    fail-high stop's threshold if B.5's read calls for it (A-48).
  B.5 inputs (2026-11-09; `analysis/b5_cluster4_research_2026-11-08.md`,
  *Review — B.5.2 accepted with named follow-ups* §1 and §6, and
  research amendment 2):
  - The hole on Cluster 4's arm (A-47). Half of its long root searches
    begin after the optimum: the end-of-iteration test lets an
    iteration start there while the root's best move keeps changing,
    and that iteration does not return. The stop packet's definition
    assumed a window starting before the optimum. On 60 decided endings
    the arm changes its root move 1.7 to 1.8 times as often as the head
    and spends a third more clock, and no stop setting reaches those
    searches. B.5.3's M1 reads the rate by score band on both arms.
  - The effort share divides the last search's best-move nodes by every
    window's nodes of the iteration. With the arm's re-searches the
    share of iterations at or under `TmEffortLo` rises 12 points at
    fixed depth (44.5% to 56.6%); the share at or over `TmEffortHi`
    does not move.
  - The window's width sets these inputs (2026-11-10; BAS-S54 *AUDIT
    READ*, 60 replayed games). From `B5AspBase` 1410 to 19000 the
    fail-high stop ends 27% of searches against 10%, the share at or
    under `TmEffortLo` falls from 36% to 18% (the OFF arm 22%) and the
    share at or over `TmEffortHi` rises from 21% to 32%. B.5.4 fits
    the window under today's measure and the stop BAS-S55 (c) leaves,
    so a change here to the measure or the stop re-reads `B5AspBase`
    and `B5AspGrowth`.
  - The stop is at 2× on the arm (2026-11-10; BAS-S55 *RESULT*): H1,
    +9.3 ± 4.4 Elo over 8,260 games against 1×. The census on that
    PGN reads 1× spending less a move on even positions (78.3 ms
    against 81.7) and more on won and lost ones; 2× leaves more won
    moves at half the clock or more (2.32% against 1.85%), the hole.
    Unexplained and read here: the runner's summary gives 10% more
    nodes a move at 2× for 1.6% more time, from one binary.
  - Cluster 3's arm spends 7 to 8% more time a move in the won band
    than its base at both clocks (the B.4.7 runs, by amendment 2's
    census). A side whose own score reached 1,500 won all 2,260 such
    games there.
  - The clock test inside an iteration stays in this leaf (maintainer
    2026-11-09). It is pulled into Phase B only if B.5.5's long-clock
    condition fails with `B5NegExtMax` 1 unavailable.

  The ADR-0065 checklist:
  - distinct optimum and maximum budgets;
  - the maximum rooted at `go` receipt and never extended;
  - ponder credit used once;
  - the optimum adjusted only by completed iterations;
  - an easy root spends less;
  - a minimum completed depth;
  - helper contributions normalised by helper count.

  Each item is ticked present, absent or different before the donor shape
  is chosen. Read 2026-11-11 (F8 of `analysis/rarog_import_2026-11-11.md`):
  the easy-root item is absent. A root with one legal move, or a one-move
  `searchmoves`, is searched for its whole budget; Rarog's lesson is that
  a forced-move rule must not fire for a one-move `searchmoves` (its
  D.3.8). The forfeit margin is sized on a null pair: BAS-E57's reserve
  sweep lost −64.81. The won-endgame time sink is A.8.16's, not this leaf's.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - Instruments, built in B.16 and read here first: the loss analysis by
    cell (B.16.3, TT-1; `tools/diag/loss_by_cell.py`, BAS-M14's method)
    says which clock situations lose games. Withdrawn unrun, 2026-12-14
    (BAS-M42). It was to be run here, first, on the
    clock- and node-annotated games of C.9's pool gauntlet, the play of
    this leaf's entry head against stronger engines (nothing after the
    freeze changes a move or the speed);
    the wall-clock read (B.16.1, TT-2; `tools/diag/wallclock.py`) is
    re-read on this leaf's head, about seven minutes on an idle host, and
    sizes the overhead the budget must leave, B.16.1's numbers its prior.
  - Method: time levers are measured at the time control they act at and
    tuned against an external engine at release speed, since self-play
    rewards the side that spends more (TT-3); a fitted moves-left horizon
    and a game-time ramp between fitted and tuned values (TT-6).
  - The defects to test for (TT-4) and the first-iteration stop guard
    (A-50) are B.9.1's since 2026-11-05.
  - Negative priors: a lower cap on the longest thinks (−27.1 ± 17.0 at
    40+0.4) and an expected-reply depth floor (TT-5).
  - Its rules on top of a Stockfish-shaped clock (surprise, behind on the
    clock, defence window, early saving, the jump guard; each +5 to +7 at
    40+0.4 and about zero at short controls) wait in H.3.
  Restructure and Rarog sweep inputs (2026-11-05,
  `analysis/rarog_sweep_2026-11-04.md`):
  - The total scaled by best-move instability across threads is D.2's:
    it depends on the helper design D.2 settles, so it is fitted there.
    This leaf fits the clock at one thread and runs the 4T zero-forfeit
    check on the current helpers.
  - A negative prior for that factor: Rarog's pool-view instability lost
    −5.54 (RAR-R05); its retry condition is instability as one input to
    a completed-root confidence, and root instability from a completed
    root snapshot read +6.46 (RAR-X06).
  Node-count and effort inputs (2026-11-15, after B.8.7; maintainer: add
  what the count change showed):
  - The effort term is not the donor's form. Basilisk's is the best
    move's nodes in the iteration's last search over every window's nodes
    of that iteration (`search_worker.cpp:705-707` at `dfa922c`), read as
    a step: at or over `TmEffortHi` 80 the total is ×0.80, at or under
    `TmEffortLo` 25 ×1.20 (`:881-883`). The donor's
    (`search.cpp:571` and `:588-589` at `sf_19`) is the best root move's
    effort over the whole search against every node searched,
    interpolated from 75.8% to 104.5% onto ×0.969 to ×0.714 and clamped
    to [0.693, 0.838]: it only ever shortens a think.
  - So Basilisk's low step is in force most of the time: 55.1% of the
    iterations with a window on `suite_v2` at depth 12 before B.8.7,
    56.7% after it (the high step 10.5% and 11.1%); B.5's input above
    read 56.6%. The ×1.20 is close to a constant, not an easy-or-hard
    signal, and it extends where the donor's term never does.
  - B.8.7 moved the term's input to the donor's unit (once per move
    made) and its firing by about a point. The donor's form is now
    portable exactly: its effort is the root move's own count, summed
    over iterations.
  - The audit ticks each of the donor's factors present, absent or
    different beside Basilisk's: falling eval (Basilisk's score-drop
    extension, `TmScoredropThr`, `TmScoredropDiv`), the best move's
    stability over depths (`TmStability`), the previous move's time
    reduction (absent), instability across threads (D.2's), and node
    effort (above). The donor's shape is built whole as one arm, then
    both arms are fitted, as H.6's rule says for a form a fitted arm
    cannot clear.
  - Then one SPSA of the clock's coordinates on the chosen form (the
    default surface's `Tm*` lines and whatever the donor's shape adds),
    at the control it acts at and against an external engine (TT-3),
    not in self-play. A change to the effort measure re-reads
    `B5AspBase` and `B5AspGrowth` (above).
  Rarog import inputs (2026-11-21, `analysis/rarog_import_2026-11-21.md`
  §2.2; Rarog's D.7.9.1, RAR-R34):
  - **The whole form is the prior.** Rarog's hybrid clock was replaced by
    one donor's time manager whole (Reckless's budget, horizon and five
    factors; its guards kept with their tests). It read **+30.0 ± 8.8 Elo**
    at `3+0.03` and **+18.6 ± 8.2** at `10+0.1`, predicted +4 and +3.
    The hybrid's early under-spend (0.60 of the base in the first twenty
    moves against 0.75) cost far more than a null horizon read suggested.
  - **The pieces a partial port misses** are the ones Rarog's hybrid
    lacked: Stockfish's per-control scale, its cut when behind on the
    clock, and `increaseDepth`. The audit ticks them beside the factors.
    The cut is not in `sf_19`: Stockfish added it later, and it is in
    `84eda064`, this leaf's donor (packet §1).
  - **A zero-game census before the arms:** the share of time spent past
    the optimum and the share of moves at three times the optimum or more,
    on the entry head's games. Rarog's hybrid read 30% and 6.1%, past D.1's
    3% trigger for `increaseDepth`.
  - **Guards against shape:** every piece of the clock is classed as a
    guard, kept with its tests, or shape, replaced by the donor's, before
    the port. The guards are the reserve under `Move Overhead`, the
    proved-mate stop, the first-iteration guard, the tablebase box, the
    single-move rule and the `go` semantics.
  Rarog import inputs (2026-11-30, `analysis/rarog_import_2026-11-30.md`
  §3.6, §3.7 and §7; Rarog's D.20 and D.22):
  - **The cyclic branch** (`movestogo`) is Stockfish's with its
    constants, under Basilisk's reserve. The donor's cut when behind on
    the clock is absent beside it. C.10.6 reads the branch for time
    losses before the 1.12.0 cut; its result, and the joint test's (one
    field at `3+0.03` and at a cyclic control of like length), are read
    here first.
    **Read 2026-12-02, kept** (C.10.6, C.10.7, BAS-X42): no time loss in
    1,400 self-play games at `40/1` and `40/10` (BAS-R11) or in 8,000
    against a field of five (RAR-R40); the even share lost −10.1 ± 4.7 at
    `40/3` (BAS-R13); against the field Basilisk rated Δ +14.7
    [+4.1, +25.2] higher at `40/3` than at `3+0.03`, most of it against
    Berserk. The branch reopens only on a time loss under `movestogo` on
    an idle host, or a longer cyclic read with Δ below about −10 and its
    interval clear of zero.
  - **Negative priors.** Rarog's cap on long thinks under `movestogo`
    read −32 nElo at `40/10` and −279 at `40/1`, a second repair read
    level, and its old budget stayed. A budget that ends a period with
    little clock forfeits on a host stall, not by itself.
  - **Time by phase, sized.** C.4.4 takes the first paragraph's census
    as a registered read on the pass's frontier pair, at `3+0.03` and at
    `10+0.1`. That is the candidate's size in time. The arms here price
    it, on this leaf's entry head, where the census is taken again.
  - **Its place among the levers.** After the speed pass no measured
    lever closes the gap to Stockfish 16 HCE. This candidate is one of
    three unpriced ones, with C.6's fit in games and C.8's.
- [x] **D.2** `[R2]` Lazy SMP quality
  **Closed 2026-12-22 without a change to the engine** (maintainer). The packet is
  `analysis/d2_smp_research_2026-12-21.md`; what is left goes to H.7.
  - **Without games (BAS-R15):** four threads reach a fixed depth 1.48 [1.27, 1.73]
    times as fast as one, and the main thread's tree is 0.70 of its own alone.
  - **In games (BAS-M45):** four threads are worth 1.27 [1.07, 1.47] doublings of
    Basilisk's time, against 1.54 for Stockfish 18 and 1.49 for Reckless. The
    registered rule reads DEFICIENT, by 0.0003. The control was not played, so the
    verdict is not acted on.
  - **Why it closes.** No registered cause fits: R is 4.13, and BAS-R15 excluded the
    other two. Rarog, whose threads are now Stockfish's whole form with its shared
    histories, reads 1.40 [1.26, 1.55] (RAR-M97), which Basilisk's figure cannot be
    told from. Both references play with networks, so the gap may belong to the
    hand-crafted evaluation, and the network changes the search it is read on.
  - **What that risks:** a true gap of 0.25 doublings is about 27 Elo at four threads.
  - **The clock at four threads (D.1's check):** no time loss in 400 games at `10+0.1`;
    `3+0.03` is E.3's.
  - **BAS-C05 is counted:** at most 2 reads mixed two positions where 11,000 met an
    ordinary key collision (the entry's *Counted*). It stays accepted.
- [x] **D.3** `[R2]` Tablebase policy
  **Closed 2026-12-22** with one repair (`7d3f7d3`) and no game (BAS-R16). It was D.4
  until 2026-11-05.
  - **A-59 is repaired.** Where mate is the only way to reset the fifty-move counter
    (no pawns; three men, or four with minor pieces only), clean wins rank by DTZ, as in
    `sf_19`. B.9.4 had kept the old ranking as Stockfish's own form, which it is not.
    Every such win was already converted, only by a longer way: up to 38 plies over
    the shortest mate, now none, or one from DTZ's rounding.
  - **No game gate** (PROCESS, *A repair*, rule 1). Without tables the code is not
    reached and `bench 13` is exact. With them the move is one of the clean wins that
    already ranked best, so no result can change. E.1's read with tables plays it.
  - **A-57 stays a known limitation:** the cold read of the root's tables counts on the
    clock. `sf_19` has the same: its time check guards the printed line, not the root.
  - **Probe depth and limits stay.** The limit is the smaller of the option and the
    loaded size everywhere. `SyzygyProbeDepth` gates the largest loaded size; `sf_19`
    ignores that option while `SyzygyProbeLimit` is above the loaded size, as it is by
    default with six-man tables. Basilisk obeys it. At the default depth of 1 the two
    are the same. A change in the number of reads has not shown in games: 70% fewer
    read +0.3 ± 3.2 (BAS-S39).
  - **The recognizers and the tables do not collide.** Every hard verdict is an
    evaluation, below the tablebase band by a static assertion, and a table's answer
    ends the node before the evaluation is used.
  - **Fathom stays.** Warm reads take 13 to 25% of the time in endings of seven to twelve
    men, none in a middlegame, and the search went deeper with tables than without in
    all five. The cost is reading and unpacking the tables' blocks, which any prober of
    this format does. No thread or integration defect has come up since B.9. The retry
    triggers are the ones set on 2026-11-18: a probe cost that loses depth, or such a
    defect.
- **D.4, the hand-crafted field survey's evaluation forms, was withdrawn on 2026-12-22**
  before it opened (maintainer), with its sub-steps D.4.1 to D.4.6.
  `analysis/hce_survey_placement_2026-12-16.md` keeps its text and placements. Rarog
  tried most of it, priors for Basilisk and not verdicts:
  - values fitted on game results: −1.3 to −21.7 Elo, and the search refitted on
    the largest returned nothing (RAR-E84, RAR-E89);
  - the bounded king-danger curve: +0.015% of held-out loss, not carried (RAR-E81);
  - threats split by a defended victim: failed the static screen (RAR-E85);
  - the relational tables: −5.9 ± 7.0 and −14.9 ± 8.9 Elo (RAR-E88).

  Basilisk's own record agrees (BAS-E68, BAS-E71, BAS-E72). The ideas nobody tried go to
  H.1. C.9's freeze of the evaluation holds again without an exception.
- [x] **D.5** `[V]` Colosseum CLI 0.7.0 and tools shared with Rarog (ANY TIME)
  Added 2026-12-17 (maintainer) as the speed reads' move onto the runner once
  0.7.0 served them, and widened by them on 2026-12-22: adopt 0.7.0, remove
  every script and calculation of our own that it replaces, and use the same
  tools and rules as Rarog.
  - **The runner:** `v0.7.0` (`cab6d1045ca0`), pinned for Windows, Linux and
    macOS. It plays, scores and places games as 0.6.0 did, so the adoption owes
    the digests, the tools' tests and their dry runs, and no game (maintainer).
  - **Shared with Rarog,** the same files in both: PROCESS *Harness* lists them.
    They are Python, for Windows and Linux. What is Basilisk's own is
    `tools/project.json`, `tools/build_test.py` and the surfaces'
    `tools/generate_spsa_surface.py`.
  - **Removed:** the PowerShell harness and its run files, the `bench` and cohort
    speed readers, the host sampler, the ponder referee, the gauntlet census,
    the recount after every run and the generated tune files (HISTORY *Files
    removed from the tree*).
  - **The loaded read** was held against `cohort_read.py` on one pair of pools:
    BAS-P73. The ordinary read's method and rule are the ones both projects
    agreed; no null of our own and no `bench` read beside it were taken
    (maintainer).
  - **Rules made one with Rarog's,** all in PROCESS: speed reads, faults,
    repairs, compiler updates and null pairs.
  - **Open, no leaf's work yet:** the four builds of a pool are usually one
    program (PROCESS *Speed reads*), and on Linux they are likely the same bytes,
    which the runner refuses.

## Phase E — closed 2026-12-22, cut to its shortest form

**How it closed** (maintainer, 2026-12-22): one commit makes the release, and only
what can still change something is read. The search and the evaluation are 1.12.0's, so
what 1.12.0's checkpoint measured still describes the head.

- **E.1.** The match against Stockfish 16 HCE is played (BAS-M46). Not played: Rarog,
  `SF_classical`, the older heads, the read with tables. The aim they served, first
  place, is no longer required. Rarog's own gate plays Basilisk's strongest build. Not
  measured again: the deficit meters, nodes a second and the architecture counts, which
  no change since 1.12.0 touches.
- **E.2.** Not played. At one thread C.9's head beat each of the four targets by 390 Elo
  or more (BAS-M38). At four threads they are unread since BAS-M11, where 1.10.1 stood 56
  to 203 behind; 1.11.0 and 1.12.0 then gained +386.6 and +208.7 at four threads. The
  gate is taken as met on that inference, and no match shows it.
- **E.3.** 1.13.0 is licensed over 1.12.0 by the clock's own reads: +13.8 ± 10.7 at
  `3+0.03` (BAS-S75, "not worse", a first-crossing estimate) and +12.2 ± 7.9 at `10+0.1`
  (BAS-M43). The four-thread check is skipped (maintainer), and with it the new clock's
  read at `3+0.03` on four threads: 400 games at `10+0.1` lost none on time (BAS-M45). The
  next four-thread gate reads it. The originality scan is
  `analysis/e3_originality_2026-12-22.md`; the printed score's constants are checked and
  kept (BAS-C16).

**The text as it stood before:**

### Phase E — Classical checkpoint and release

- [ ] **E.1** `[V]` Attribution checkpoint
  Attribution checkpoint (archived 9.9): the final head against 1.10.1 and the
  B.11.1 and C.9 heads at STC, `10+0.1` and 4T; attributed Elo per programme
  from the accepted SPRTs; every deficit meter; NPS; the maturity checklist.
  - The architecture counts of the 2026-10-27 audit (§3) are measured
    again on the release head with `tools/diag/source_census.py`
    (Rarog's E.1 re-runs its architecture review the same way).
  - With tables (Rarog H30, `analysis/rarog_sweep_2026-11-04.md`): a read of
    the head against the last release with Syzygy loaded at STC, because
    the search probes on its own (A.8.14, A.13.4, D.3's policy) and CCRL's
    testers use tables; conversion and threefold counts beside it (BAS-S39's
    game 4965).
  - The aim's meter (§1, maintainer 2026-12-19): the head against Rarog's
    strongest build and against Stockfish 16 HCE, head to head, at
    `3+0.03`, `10+0.1` and four threads, its sizes set at the registration.
    It replaces the field read of 2026-12-16 (the survey's F8), whose four
    added engines BAS-M44 has rated and read beaten, without a fault or a
    time loss.
  - **Phase E does not wait for Rarog** (maintainer, 2026-12-22). It plays the
    strongest Rarog there is when E.1 registers. Only that pairing serves both
    projects: Rarog's own gate (its E.11) plays Basilisk's strongest build
    later, and E.1's record takes that reading when it comes.
  - One match against the last classical Stockfish master (maintainer
    2026-12-19): tag `SF_classical`, `9587eeeb`, which has played in no
    field as an engine. The head plays it once, 2,000 games at `3+0.03`,
    1T (about ±9.6), registered with the meter above. Its interval above
    zero, the engine is beaten and leaves; otherwise it joins the two of
    §1. It is built locally first, by the recipe of the Stockfish 16 HCE
    file, its evaluation checked to be the classical one.
- [ ] **E.2** `[V]` Classical target gate
  Target gate: the pool measurement of section 1 at 1T and 4T. Met, or not met
  with the measured shortfall per engine recorded. The 4T arm is
  sibling-free (PROCESS *Harness*, BAS-X41); BAS-M11's 4T baseline was
  played unpinned.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Pools on ARM hosts record native or emulated per engine and do not count
    for E.2 (D-35); opponents at 10 ms overhead (D-41); a field that brackets
    the engine, with Rarog's CCRL map (D-42); the hash rationale at 4T (D-45);
    contempt as the registered lever, as in Rarog's E.2 (C-121); 1.9.3's clock
    reached -22 ms in one M4 game under a 2,000 ms margin (audit,
    tournaments).
- [ ] **E.3** `[M]` Classical release 1.13.0 after Phase E
  Release (archived 9.10): **1.13.0**, whatever E.2 reads; E.2's result is
  recorded, not encoded in the version (maintainer decision 2026-10-24,
  replacing "2.0.0 if E.2 is met, else 1.11.0"; 2.0.0 is the first NNUE
  release, F.9):
  changelog, CTest and sanitizers, target-native ISA checks, reproducible PGO
  assets, prior-release STC, LTC and 4T gates, cut through A.8.6's flow on
  maintainer instruction. (E.3.1 moved to A.8.6 on 2026-10-06.)
  From D.2 (2026-12-22; BAS-M45, amendment 2): the 4T run plays `3+0.03`, where
  the clock's reserve binds, and one time loss by the candidate is a defect to
  explain before the release.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Originality and licence disclosure before the cut (D-69; Rarog's E.3.0):
    B.11.3's scans repeated on the candidate and its disclosure brought up
    to date (Stockfish 19's time-manager constants as D.1 leaves them); short
    user-facing text (D-71); E.2's 4T pool read beside the head-to-head
    (D-43).
  The reported score (2026-11-21): `tools/wdl_fit.py`'s check is run on
  the candidate against C.10.1's constants. Phase D moves neither the
  evaluation nor its scale, so a failed check is investigated before any
  refit.

## The classical programmes' meters

PLAN §2's rule 10 and §4's search row, until this day:

10. **Deficit meters are re-measured at every programme checkpoint:**
    - the equal-time G(0) against the classical-Stockfish search oracle (B);
    - the same-search gap against classical Stockfish's HCE (C);
    - the conversion instrument;
    - the endgame truth cohort;
    - pooled-PGO NPS;
    - the pool score against the four target engines.

| Meter | Protocol | Owner |
|---|---|---|
| Search deficit G(0) | Paired, head against the frozen classical-Stockfish search oracle rebuilt with the head's HCE, 3,000 games, no adjudication; at equal time (BAS-O05) and, from B.11.1, also with the bridge's price returned as time odds (RAR-O08) | A.7.3, B.11.1 |
