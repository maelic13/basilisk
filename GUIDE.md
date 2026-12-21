# Basilisk development guide

A one-page overview for the maintainer. Every step is written once, in
`docs/PLAN.md`: its title, capability class, status and detail. The step list below
is generated from PLAN. How agents work is in `AGENTS.md`; how recurring work
runs, including the reusable research, implementation and review prompts, is
in `docs/PROCESS.md`; where the engine stands is PLAN §1.

## Now

| Item | Value |
|---|---|
| Released baseline | **1.12.0** on `master`, tagged `v1.12.0` (2026-12-14), `bench 13` 3,175,461 |
| Bench fingerprint | **3,175,461** (`bench 13`, since C.10.9's board and its move order, kept by BAS-S71; HISTORY's Phase C record lists the earlier counts) |
| Active experiment | None running |
| Long job | None running. Prepared for the maintainer: D.2's reads, BAS-R15 (no games), then BAS-M45 (about five hours) |
| Next release | **1.13.0** after E (E.3); **2.0.0** is the first NNUE release |

## Model by class

PLAN records only stable capability classes. The table names the model
tier only: versions change too often to track here, and the thinking mode
is the maintainer's choice at the time. These are maintainer judgments,
not measured rankings.

| Class | Capability | Model |
|---|---|---|
| `R3` | Frontier causal/architecture research | Claude Fable |
| `R2` | Bounded correctness-sensitive reasoning | Claude Opus |
| `I2` | Difficult implementation | Claude Opus |
| `I1` | Well-specified implementation | Claude Sonnet |
| `M` | Mechanical/docs/provenance | Claude Sonnet |
| `V` | Verification/measurement | Claude Sonnet |

## Steps

<!-- BEGIN GENERATED FROM docs/PLAN.md by `python tools/diag/check_roadmap.py --write-guide`; edit PLAN, not this block -->

**Next step:** **D.2** `[R2]` Lazy SMP quality — Claude Opus

**Held `(ANY TIME)` steps**, done between steps when asked:

- **D.5** `[V]` Speed reads on colosseum-cli (ANY TIME) — after its steps 23–25 — Claude Sonnet

### Phase A — Reset: documents, harness, instruments, baselines (EXTENDED)

A.1–A.7 closed between 2026-09-28 and 2026-10-06; their text is in
[`docs/archive/PLAN-closed-2026-10-07.md`](docs/archive/PLAN-closed-2026-10-07.md).

A.8–A.17 closed between 2026-10-07 and 2026-10-30; their text is in
[`docs/archive/PLAN-closed-2026-10-30.md`](docs/archive/PLAN-closed-2026-10-30.md).

### Phase B — Search programme (evaluation frozen)

B.0–B.2 and B.10 closed between 2026-10-06 and 2026-10-24; their text is
in [`docs/archive/PLAN-closed-2026-10-30.md`](docs/archive/PLAN-closed-2026-10-30.md).

B.3–B.16 closed by 2026-11-18; their text, and the phase's design notes
(why this shape, what "Stockfish-shaped" means, the scale conversion and
the six-stage gating shape), are in
[`docs/archive/PLAN-closed-2026-11-18.md`](docs/archive/PLAN-closed-2026-11-18.md).

### Phase C — Evaluation programme (search frozen)

C.0–C.10 closed between 2026-11-18 and 2026-12-14; their text, and the
phase's design notes (why classical Stockfish, the donor choice and the
eight-stage cluster shape), are in
[`docs/archive/PLAN-closed-2026-12-14.md`](docs/archive/PLAN-closed-2026-12-14.md).

### Phase D — Clock, threads, tablebases, evaluation forms

- [x] **D.0** `[I1]` Colosseum CLI 0.6.0 adopted, fastchess removed
- [x] **D.1** `[R2]` Time management
- [ ] **D.2** `[R2]` Lazy SMP quality
- [ ] **D.3** `[R2]` Tablebase policy
- [ ] **D.4** The hand-crafted field survey's evaluation forms
    - [ ] **D.4.1** `[R3]` The survey's forms: card and registration
    - [ ] **D.4.2** `[I2]` Instruments: the joint fit and features
    - [ ] **D.4.3** `[V]` The kill reads, zero games
    - [ ] **D.4.4** `[I2]` The admitted forms behind one switch
    - [ ] **D.4.5** `[R2]` Independent review
    - [ ] **D.4.6** `[V]` The joint fit, the gate and the aim's meter
- [ ] **D.5** `[V]` Speed reads on colosseum-cli (ANY TIME) — after its steps 23–25

### Phase E — Classical checkpoint and release

- [ ] **E.1** `[V]` Attribution checkpoint
- [ ] **E.2** `[V]` Classical target gate
- [ ] **E.3** `[M]` Classical release 1.13.0 after Phase E

### Phase F — NNUE (own data only)

- [ ] **F.0** `[R3]` NNUE investigation
- [ ] **F.1** `[I2]` Board events and accumulator scaffolding
- [ ] **F.2** Network contract, trainer and corpus
    - [ ] **F.2.3** `[I2]` Scalar integration, integer-exact conformance
    - [ ] **F.2.4** `[I2]` Trainer hardening and the learning curve
    - [ ] **F.2.5** `[V]` Data generation at scale
    - [ ] **F.2.6** `[V]` Classical refit on search-visited data
- [ ] **F.5** `[I2]` Incremental and SIMD inference
- [ ] **F.6** `[V]` First nets, then the search re-fit for the network
- [ ] **F.7** `[R3]` Architecture ladder, one axis at a time
- [ ] **F.8** `[V]` Data frontier
- [ ] **F.9** `[M]` NNUE release
- [ ] **F.10** `[V]` CCRL top-100 gate

### Phase G — Scaling, platforms and the top 50

- [ ] **G.1** `[R2]` High-thread and NUMA
- [ ] **G.2** `[I1]` Platform and product
- [ ] **G.3** `[R3]` Frontier

### Phase H — Refinements after the big gains

- [ ] **H.1** `[R2]` Refinement backlog triage
- [ ] **H.2** `[I2]` Search refinements, one at a time
- [ ] **H.3** `[I2]` Time-management refinements at their own control
- [ ] **H.4** `[R2]` Throughput at an identical tree on the network head
- [ ] **H.5** `[I2]` Harness rewritten in Python for a Linux host
- [ ] **H.6** `[R2]` Donor-form re-reads, both arms refitted

<!-- END GENERATED -->
