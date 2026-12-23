# Basilisk development guide

A one-page overview for the maintainer. Every step is written once, in
`docs/PLAN.md`: its title, capability class, status and detail. The step list below
is generated from PLAN. How agents work is in `AGENTS.md`; how recurring work
runs, including the reusable research, implementation and review prompts, is
in `docs/PROCESS.md`; where the engine stands is PLAN §1.

## Now

| Item | Value |
|---|---|
| Released baseline | **1.13.0** on `master`, tagged `v1.13.0` (2026-12-22), `bench 13` 3,175,461 |
| Bench fingerprint | **3,175,461** (`bench 13`, since C.10.9's board and its move order, kept by BAS-S71; HISTORY's Phase C record lists the earlier counts) |
| Active experiment | BAS-M48 (E2.6): the tests 1.13.0 was released without, registered 2026-12-23 |
| Long job | BAS-M48's five matches, in one night's queue with Rarog's RAR-M103 |
| Next release | **2.0.0**, the first NNUE release (F.9) |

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

**Next step:** **E2.1** `[I1]` CI: run only what a change can break — Claude Sonnet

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

D.0–D.5 closed between 2026-12-17 and 2026-12-22; their text is in
[`docs/archive/PLAN-closed-2026-12-22.md`](docs/archive/PLAN-closed-2026-12-22.md).

### Phase E — Classical checkpoint and release

E.1–E.3 closed on 2026-12-22; their text, and what was left unread, are in
[`docs/archive/PLAN-closed-2026-12-22.md`](docs/archive/PLAN-closed-2026-12-22.md).

### Phase E2 — Threads, board, speed and Basilisk's own constants

- [ ] **E2.1** `[I1]` CI: run only what a change can break
- [ ] **E2.2** `[R2]` Four threads: the answer's choice and its depth
- [ ] **E2.3** `[R2]` The board against what the search asks of it
- [ ] **E2.4** `[I2]` Speed: the same tree in less time
- [ ] **E2.5** `[R2]` The donors' constants: which stay, and why
- [ ] **E2.6** `[V]` The tests 1.13.0 was released without
- [ ] **E2.7** `[R2]` The clock at long controls
- [ ] **E2.8** `[R2]` Games lost a piece up
- [ ] **E2.9** `[V]` What tablebases are worth in games
- [ ] **E2.10** `[R2]` Correction tables shared between threads
- [ ] **E2.11** `[R2]` The hash table when it is full
- [ ] **E2.12** `[R3]` How much of Basilisk is its own
- [ ] **E2.13** `[R3]` D.4's evaluation ideas (optional)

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
- [ ] **H.5** `[I2]` The Linux host: what is left of the harness
- [ ] **H.6** `[R2]` Donor-form re-reads, both arms refitted
- [ ] **H.7** `[R2]` Four threads again, on the network's search

<!-- END GENERATED -->
