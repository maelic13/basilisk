# Basilisk design contract

The engine-specific facts an agent must know **before** proposing a mechanism.

This document is deliberately small and it does not duplicate the others:

| File | Holds |
|---|---|
| `AGENTS.md`, `agents/` | how to work: the shared contract, and the rules each kind of task loads (research, implementation, measurement, records) |
| `PLAN.md` / `GUIDE.md` | what to work on, in order, and its status |
| `PROCESS.md` | how recurring work is done: packets, clusters, harness, fits, tunes |
| `EXPERIMENTS.md` | what has been tried, what it measured, retry triggers |
| `HISTORY.md` | what is finished, and the map from retired step numbers |
| **`DESIGN.md`** | **what is true about this engine and must stay true** |

If a fact here and a fact in the source disagree, **the source wins and this
file is a defect**. Fix it in the same commit that discovers the disagreement.

## 1. The four questions

No mechanism gets implemented until these are answered in writing, in the
report, before the diff. They exist because chess-engine techniques are not
independent parts: two engines can both have LMR, correction history, SEE
pruning and singular extensions and still need different thresholds, because
the whole selectivity stack differs.

1. **What mechanism should produce strength?** Name the chess or search
   property. "Stockfish has it" is not a mechanism.
2. **What existing features interact with it?** Name them from this codebase,
   with file and line. If the answer is "none", that is a claim to defend.
3. **What engine invariants must remain true?** From section 3 below, plus any
   the change touches.
4. **What experiment would falsify the idea?** Registered before the run, with
   its verdict rule. An experiment that cannot fail is not evidence.

A good answer to (1)-(4) is frequently *"this does not fit the current
architecture; do not implement it yet."* That is a successful outcome of the
gate, not a failure to deliver. See `agents/research.md`, "Refutation and refusal".

## 2. Evaluation philosophy

- **Hand-crafted.** Frozen at the 1.10.1 evaluation through the search
  programme (Phase B, closed with 1.11.0), unfrozen for structural work and
  refits in the evaluation programme (Phase C), and frozen again at C.9. NNUE is
  Phase F and does not license HCE shortcuts now.
- **Game-result labels only.** No engine-evaluation labels in any corpus.
- **Categorical knowledge earns its place by measurement, not by taxonomy.**
  A family term is justified by a measured local defect plus occurrence, not by
  the reference engine having a function with that name.
- **A gradient and a recogniser are different instruments.** BAS-E53 measured
  an only-move failure class and refuted the blanket claim that an evaluator
  cannot resolve it: Stockfish resolved the paired nodes at the same nominal
  budget. That result does not identify a transferable HCE mechanism or make a
  recogniser equivalent to a gradient. On the rebuilt evaluation the head
  keeps 156 of the 161 narrow nodes at 64,000 nodes, level with Stockfish 16
  HCE (BAS-D26, C.5.6).
- **Draw scaling never asserts a draw it cannot prove.** Heuristic scaling is
  floored (`SCALE_FLOOR`) so a misfire discounts rather than throwing a win.

## 3. Invariants

Verified against the source at the revision this file was last touched. Each
line names where it lives.

### Score and perspective
- `apply_endgame` receives and returns a **white-perspective** score
  (`src/eval.cpp`). Conversion to side-to-move happens once, at the return.
- The evaluator is called on **two paths**: the full tail and the **lazy** path
  (`src/eval.cpp`, guarded by `LAZY_MARGIN = 700`). Anything added to
  `apply_endgame` runs on both, and the lazy path has **no** `passed[]`
  bitboard — recompute what you need from the board.

### Mate scores
- `MATE_SCORE = 32000`, `MAX_PLY = 128` and everything built from them -- the
  tablebase band, `INF_SCORE`, `VALUE_NONE`, `KBNK_STATIC_MATE_FLOOR` -- are
  defined **once**, in `src/constants.h`, which the search, the TT and the
  evaluation all read. Keep it so: a second copy drifts silently.
- The mate band is `|score| >= MATE_SCORE - MAX_PLY` = **31872**. Any static
  score must stay strictly below it, or the search reads technique as mate.
  `KNOWN_WIN = 10000` is the "won, mate is technique" magnitude.
- TT scores are **ply-adjusted on both store and probe** (`src/tt.h`). A raw
  stored mate score is meaningless without its ply.

### Printed scores
- **Internal units never reach a GUI, and printed ones never reach the
  search.** An evaluation prints as `100 v / a(m)` at the root's material
  (`ScoreScale`, `src/win_rate.h`), so +100 wins half the games against an
  equal. Mates print as moves and tablebase results as `cp 20000` less the
  distance; an evaluation is clamped below that band.
- The constants belong to one evaluation: a change that moves its scale
  refits them (`tools/wdl_fit.py`). A tool that reads a printed score names
  its unit.

### The board
- **The order of the generated moves is part of the search.** The picker
  leaves ties and its unsorted tail in it. It is Stockfish's (`feb944e2`),
  stated at the head of `src/movegen.cpp` and held by
  `tests/test_move_order.cpp`. Changing it changes `bench` and owes a gate.
- **Standard chess only.** The castling squares are fixed.
- A `State` is two cache lines (`src/board.h`). Make writes the first; the
  second, the blockers of both kings and the squares that check the enemy's,
  is filled when first asked, and `known` says what is there. Code that
  writes a position any other way clears `known`.
- The en-passant square is set, and enters the key, only when some capture
  there is legal.
- The generators write a few slots past the moves they count
  (`MoveList::CAPACITY`).
- Outside code reads the board through its accessors. The search oracle's
  bridge is the one exception (`tools/oracle/bridge-board-access.patch`); a
  renamed field breaks its build, and its conformance test finds the rest.

### Endgame scaling
- `SCALE_NORMAL = 64`, `SCALE_DRAW = 0`, `SCALE_MAX = 128` (amplifies),
  `SCALE_FLOOR = 24` (`src/eval.cpp`).
- **Aggressive scale factors are not free.** Unfloored reference rules cost
  +79% and +108% bench nodes by flattening the evaluation across the region
  they cover (BAS-E54). Cost must be measured, not assumed.
- **A family term's blast radius is its dispatcher's promotion closure.** A
  KBNK term reaches KBP-K, KBP-KB, KBP-KN and KBPP-KB through knight
  promotion (BAS-E51). Non-regression sets must cover the closure, not the
  families the safety argument already excluded.

### Transposition table
- 32-byte cluster, 3 entries, 10-byte slots: a plain 16-bit partial key plus an
  8-byte payload (`score16|eval16|move16|depth8|flag_age8`) (`src/tt.h`).
- **The key and the payload are two separate publications, and that incoherence
  is a known defect, not a harmless race** (BAS-C05, decided 2026-09-07; a
  defect to repair since 2026-10-26, owned by PLAN D.2).
  Under SMP a reader can match its key against one store and consume the
  score/depth/bound of another position's store. Nothing downstream catches it:
  `negamax` (`src/search_kernel_core.cpp`) returns `tt_score` as the node
  value on a depth-and-bound match with no verification, and its singular
  multi-cut returns the value of a search whose bound is derived from it.
  Worst case is a foreign
  mate score reaching the root. Do not repeat the pre-2026-09-07 claim that a
  mismatched pair is "harmless" because bounds are validated — they are not.
- **Why it is accepted.** Both repairs cost more than the defect, measured at
  identical bench nodes with `tools/nps_ab.ps1`: the `key16 ^ fold16(payload)`
  tag **-3.91% NPS** (~-7.8 Elo), and packing the whole validated record into
  one atomic word **-1.22%** (~-2.4 Elo, 95% CI [-1.72%, -0.76%]). Coherence
  cannot be free at this density — key+score+eval+depth+flag+move needs 80 bits
  and the word holds 64 — and Stockfish ships this same tolerance in this same
  structure. Reopen only on the BAS-C05 retry trigger.
- `move16` likewise has no publication guarantee, and **every consumer must
  validate it** — both pickers' TT stage and the kernel's own uses check
  piece/colour/`is_legal` (`table_move_usable`, `src/move_picker_core.h`),
  `ponder_from_tt` checks legality (`src/search_worker.cpp`), and
  quiescence outside check only compares it against generated legal
  captures (`src/search_kernel_core.cpp`). All `Move` accessors mask
  (`src/move.h`), so any 16-bit value decodes in-bounds.
- Detection strength against a genuinely different position is the plain 16-bit
  partial-key collision, 1/65536.
- The stored static eval is the evaluation **without the rule-50 damping**
  (`Evaluator::evaluate_undamped`, `src/eval.h`), because the key has no
  halfmove clock. The kernel (`src/search_kernel_core.cpp`) damps it
  after the read, at the reading node's clock; `evaluate()` is the damped
  value for every other caller.
- An empty slot is `(data 0, key16 0)`. The `flag_age` check is what rejects it
  when `want == 0`. Preserve that.
- **Coherence must not be bought with throughput.** Any future scheme is
  measured at 1T with `tools/nps_ab.ps1` — pooled, >=2 PGO builds per arm —
  before it is gated on games. A bench-identical correctness repair can still be
  a pure speed regression; that is how both BAS-C05 candidates died.

### Match and measurement
- **Score-based adjudication is off by default in every tool.** Opt-in runs
  must record the policy and never mix with natural-termination evidence.
- Strength is measured at **3+0.03**, paired UHO openings, normalized Elo,
  **tablebases off** — the harness and the games are blind the same way.
- **Bench signature** of the accepted head: `bench 13` = **3,175,461**
  nodes (since C.10.9's board and its move order, `07ac93c`, kept by
  BAS-S71; 3,450,032 after C.8.6's joint search fit on the rebuilt
  evaluation, `5d90d0b`, kept by BAS-S70; 3,781,256 after C.6's tuned structure
  constants, `bb522d9`, kept by BAS-E70; 3,525,148 after C.3.6's refit on
  corpus C, `1f07c8e`, kept by BAS-E66;
  3,880,333 after C.3.5's flip of `EVAL_REBUILD` to default `ON`,
  `e60aa45`; 3,359,329 after C.2.8's whole-surface refit, `cbc3676`; 4,392,040 after
  the top-tier repair `cd4e453`, and 4,777,412 from B.9.5's gate to then).
  HISTORY's Phase B record lists every earlier count.
  GUIDE's *Now* table declares it; `check_roadmap.py` holds this
  line to it. Exact bench identity is a provenance fingerprint, **not** proof
  of behavioural identity: evaluation activation, terminal logic and time
  handling can change play while bench stays equal.

## 4. Measurement doctrine

The four layers, kept separate (`analysis/endgame_measurement_layers_v1.md`):

| Layer | Question | Unit |
|---|---|---|
| Theory truth | did it throw a won position? | one move |
| Move quality | is it making progress? | one move |
| Conversion | did it finish inside the rules? | one position |
| Game strength | does it win more games? | one game pair |

- **Theory truth is an absolute veto.** Conversion never establishes strength.
- **Node budget is a first-class run condition.** A decision taken at 60k does
  not necessarily hold at 200k or 600k (BAS-E45); state and justify it against
  the deployment control.
- **Occurrence gates the ceiling.** KBN-K occurs zero times in trees from real
  roots; KRPPKRP occurs 352 times (BAS-E43).
- **Accepting H1 is a decision, not an effect size.** Report the point estimate
  and interval beside the verdict.

## 5. Performance assumptions

- **The board is about a fifth of a node.** It was written again from nothing
  in C.10.9 (`analysis/c108_new_board_2026-12-13.md`); B.7's board, which it
  replaced, had been tuned as far as its layout went.
  - **On one recorded search** it takes 80.4 ns a node, against 86.7 and 103.2
    for Rarog's two boards, 96.8 for Manta's and 101.4 for the old one.
  - **In the engine, at an identical tree,** it reads 7% to 12% more nodes a
    second on every x86 tier and both compilers (the packet's §6).
  - **Profile at `bench 13`:** generation about 6%, the exchange test 5.9%,
    make and unmake 4.4%, everything else the board does about 2%.
  - **The gain came from asking each question once a node,** not from faster
    slider lookups: the check squares and the blockers are found once and
    serve the search, the generator, make and the evaluation. Faster sliders
    were tried again and lost.
  - **Counters:** the hardware-counter instrument failed its null twice
    (BAS-P28, BAS-P33). At three cycles identical builds read 0.5% apart,
    so cycles per node are no speed verdict. Pooled NPS decides.
- **A board change is priced in real search order and in the engine, never
  on a microbenchmark column alone.** A column times game positions on cold
  boards and underpriced the board by 22% to 57%. Of nine candidate kernels
  read on the search replay and the engine screen (PLAN B.7.5), two gained:
  the ones that removed a whole code path. Every one that only removed or
  skipped slider lookups gained nothing or lost. The second round's six lost
  for the other half of the same reason: each added more work than the
  branches it removed (BAS-P31).
- **Nodes-to-depth, not raw NPS, is where the peer gap lives.**
- Bench node counts are **chaotic** under small evaluation perturbations: in
  the 6.5.a floor sweep, floor 32 cost +28.5% while 24 and 40 sat near
  baseline. Never select a parameter by minimizing a bench curve.

## 6. Known-rejected register

`EXPERIMENTS.md` is the authority, with retry triggers. Do not re-propose a
closed mechanism without meeting its recorded trigger. Consult it *before*
answering question (1), not after writing the diff.
