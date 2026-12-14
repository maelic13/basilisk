# Basilisk plan — closed Phase C: C.0–C.10

Moved verbatim out of `docs/PLAN.md` on 2026-12-14, when C.10.12 released
1.12.0 and closed Phase C, as B.11.4's close moved Phase B (PLAN keeps open
work). PLAN citations of these steps resolve here. This is a record: never
take a next step from it.

## Phase C — Evaluation programme (search frozen) (closed)

**Goal (maintainer, 2026-11-18): a frontier-class hand-crafted
evaluation.** The target before NNUE is Stockfish 16 with `Use NNUE=false`
(§1). The head is 193 behind it head to head (BAS-M18), and inside one
search the head's evaluation is 215.7 behind that engine's evaluation
(BAS-O08, BAS-O09). So the gap to the target is about the size of the
evaluation deficit, and this phase is where it closes or does not. The
search stays frozen at the B.11.1 head.
Since C.2.8's refit the head is 120.0 behind head to head (BAS-M24), and
its evaluation is 146.2 behind `9587eeeb`'s in one search (BAS-O14).

How the phase is built for it:
- **Whole, since 2026-11-25** (maintainer, after C.2.10). The evaluation
  is rebuilt as one unit in the donor's form (C.3). That replaces the
  family order below, and the union becomes its second step: a Basilisk
  term returns beside the donor's only on its own read. C.3.1's
  transplant read first asked whether two families are enough. It
  could not answer: its control failed (BAS-O15).
- **By where the deficit is.** Two thirds of it is realised on the full
  board (C.0), so the full-board families go first, and the order is
  decided again from games before the first family opens (C.2.10).
  The games moved it (2026-11-25): the passers and the king hold the
  deficit, so pawns and passers go first and mobility and space last.
- **The union, not a replacement.** A donor form is built where it carries
  information Basilisk's whole score lacks, and a Basilisk term stays
  where it carries information the donor's whole score lacks. Statically
  the two together beat the donor alone by more than the donor beats
  Basilisk (BAS-E58): the case that the donor can be passed, not only
  reached.
- **Faithful forms, own values.** Each donor form is checked against a
  donor fixture before any fit, and every value is then fitted on
  Basilisk's own games.
- **The whole surface is refit after every family cluster**, and endgame
  handling gets its own bounded cluster that absorbs the archived Phase 6
  remainder.
- **The phase ends on its meters, not on its list.** The frontier pair is
  read after every accepted cluster, and the residual is investigated
  before the closing fits (C.4.1).

The expectation is lower than the goal and is stated in §1's budget: 80
to 140 from the listed clusters, against about 195 needed, and about 120
since C.2.8's refit (BAS-M24). C.2.10 and the first family's gate say
early whether the phase is on course.

**Why classical Stockfish `9587eeeb`.** It is the last classical Stockfish
master, the evaluator Basilisk's oracle measured (BAS-O02), and the reference
its maturity audit already compared against (BAS-E07). Modern Stockfish has no
hand-crafted evaluation. Its families and their conditioning are the donor;
its constants are seeds on a different scale and ride the next refit.

**Correction, 2026-11-17: `9587eeeb` is not Stockfish's last classical
evaluation.** It is the last master before NNUE (tag `SF_classical`), so its
search and evaluation are the last pair tuned together as a classical engine.
That is why it stays the oracle's search. The classical evaluation itself
was kept and retuned for five more releases:
- `af110e02` removed it on 2023-07-11, after Stockfish 16. Its message
  calls that evaluation "probably the best of its class".
- Between `SF_classical` and `sf_16`, the pawn, material and PSQT values
  moved, and terms were added (`DoubledEarly`, `KingOnFile`, a two-phase
  imbalance).
- From `sf_16` to the removal's parent `6a8767a0`, the evaluation files
  differ only in the network's name, so no development build is needed.
- Stockfish 16 with `Use NNUE=false` evaluates with that evaluation alone.
- SF11's evaluation is older than `9587eeeb`'s, so SF11 is no donor
  candidate.

Caveat: from SF12 on, the classical evaluation was only one part of
Stockfish. Some of its later tuning was done with NNUE on, for the
lopsided positions it was still used in, and may not help a classical
engine. So the donor is chosen by measurement in C.0 (the donor choice
below): Stockfish 16's classical evaluation unless that comparison says
otherwise. The other evaluation is the second seed column.

**Decided at C.0 (2026-11-18): the donor is `sf_16`'s classical
evaluation.** Each evaluation was played in both searches, 3,000 games a
host: `sf_16`'s read −3.7 [−10.9, +3.5] in its own search and −1.6
[−9.4, +6.1] in `9587eeeb`'s, so the comparison does not say otherwise
(BAS-O09). The oracle's own evaluation, `9587eeeb`'s, stays a valid
stand-in for the donor's in the meter.

**Reference for the rebuild, 2026-11-25 (maintainer): `9587eeeb`'s
evaluation.** For a whole port the choice reopened. `sf_16`'s classical
evaluation reads the search's root score in its lazy cut and has no
tempo; `9587eeeb`'s is a function of the position and the one the
meters measured; the two play level (BAS-O09). `sf_16`'s added terms
are candidates for the residual work (`analysis/c31_rebuild_2026-11-25.md` §4).

**The question C.0 must answer first.** BAS-E07 concluded that the 232.8-Elo
gap is the *values* of features Basilisk already has, that the six terms it
lacks cannot carry it, and that static fitting is exhausted: cycle 6 washed
at +1.37 (BAS-E04). That contradicts the family-cluster premise this phase is
built on. Evidence has arrived since: Rarog's complete refit (+22.04), matched
tablebase relabel (+6.73) and phase-yield corpus (+11.81) paid on an HCE
weaker than Basilisk's (BAS-X23). Also, cycle 6 refit an unchanged surface on
an unchanged search. C.0 measures residuals by cohort on the B.11.1 head before
choosing. If it finds values, not structure, the family clusters shrink to
refits and C.2's corpus and label work carries the programme.

**Answered at C.0 (2026-11-18): both, by family.** The values are off
their optimum on this head: a bounded refit closes 56% of the static gap
to the donor. The donor's space, mobility, king-safety, winnable and
pawn-structure terms also carry outcome information Basilisk's whole
score lacks; its passer, threat, rook and queen terms carry none
(BAS-E58). The family clusters stand, each screened before it is built.

**Cluster shape for C.** Each family cluster goes through eight stages
(reworked 2026-11-18, after C.0):
1. The family's current terms are traced, and their activation and residual
   measured on the fitting corpus by cohort. The family screen is read both
   ways on that day's head: what the donor's terms add to Basilisk's score,
   and what Basilisk's terms add to the donor's.
2. The donor's form is read for conditioning and populations, in both donor
   evaluations where they differ.
3. A design states which terms are built, which are replaced, which stay
   (the union rule above), and which neighbouring families share inputs, so
   those inputs are computed once. A term whose gain alone includes zero is
   not built; a unit expected under 5 Elo waits for Phase H.
4. Implementation, with `EvalTrace` coverage for every new slot and the
   reconstruction test. **The donor fixture comes before any fit:** with
   the donor's values, the family's middlegame and endgame rows reproduce
   the unpatched donor's on a fixture of game positions, to the trace's
   resolution. Every deliberate departure is listed with its reason and
   has its own test.
5. A whole-surface Texel refit, with the frozen test split reported once.
6. A PGO bake and SPRT, `[0,3]` (`[3,10]` when the family's residual is
   large).
7. The frontier pair after an accepted gate: the new head against
   Stockfish 16 HCE, 3,000 games at `3+0.03`, the phase's progress meter.
8. The ledger row.

Fit loss is a screen and a falsifier, never acceptance: better holdout loss
has lost games in both engines (BAS-X02).

- [x] **C.0** `[R3]` Evaluation programme investigation
  Investigation: the family map refreshed on the B.11.1 head, residuals and
  activation by cohort, the donor comparison, BAS-E07's
  values-versus-structure question, the shared-input plan, the cluster order
  by expected value, the corpus and refit protocol and the label policy;
  frozen handoffs for C.1 and the first family. No engine implementation.
  Inputs from A.2.3 (`analysis/parameter_inventory_v1.md`): the 23 all-zero
  groups by kind, and space, which no C cluster names yet.
  Added 2026-11-17 (maintainer), the donor choice: whether `9587eeeb`'s
  classical evaluation or `sf_16`'s is the donor (*Correction* above).
  - B.11.5's ranking cannot decide it: there, search and evaluation move
    together, and a stronger search can carry a weaker evaluation.
  - Swapping the evaluation inside one search is not neutral either. A
    search's margins are tuned to its own evaluation, so a host favours
    the evaluation it was tuned with.
  - So each evaluation is played in both hosts:
    - SF16's search with `9587eeeb`'s evaluation ported in, against stock
      SF16 at `Use NNUE=false`;
    - `9587eeeb`'s search with SF16's evaluation ported back, against
      stock `9587eeeb`.
  - The two hosts bracket the answer. The same sign in both decides it.
    Opposite signs say the values are bound to their host, and then the
    family's refit on Basilisk's own search decides: in C the donor gives
    terms and seeds, and every value is refit.
  - The two evaluations' scale ratio is read first (B.0's method), so a
    margin mismatch is measured, not inferred.
  - Cost: the two ports, mostly mechanical (the namespace, the score-typed
    imbalance, the new terms dropped or added), then about 3,000 paired
    games per host at `3+0.03`, roughly 35 minutes each at 14 concurrent
    games.
  - If the donor moves, BAS-O02's evaluation-deficit meter (232.8, read
    against `9587eeeb`) is re-read against the new donor, and C's budget
    row moves with it.
  Input from B.10 (`analysis/pst_orientation_2026-10-23.md`): an L2 anchor
  at `1e-6` held seven mirrored tables in place for ten releases, so the
  refit protocol states how a fit can still correct a seed error. The
  directional screen that found the defect is the model: project an
  unanchored fit's movement onto each group and read any group that moves
  as a whole.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Instruments to build or port: the donor-direction residual screen on one
    `9587eeeb` build, with wire controls, comparators and the six-men split
    (C-79 to C-88); played and full scores both dumped (C-89); the static
    score against the engine's own re-search (C-91); calibration by phase
    (C-92); a term inventory by firing share, the untraced `rest` terms
    included (C-93); a fixed-depth tree read on game positions (C-96); a
    magnitude contract (C-97); the same-search meter re-read on the current
    head (C-102); a two-arm fixed-K PST screen (C-23).
  - Rules for every unit: an equal-node companion read when an equal-time gate
    fails (C-95; Rarog's lazy lesson read -104.5); a margin block and gate 2
    after each unit, since `LAZY_MARGIN` was never refit, not even after
    B.10's 31.7 cp shift (C-98); NPS and `10+0.1` reads per unit (C-99);
    repairs classed as correctness or definitional (C-107); comparison with
    the incumbent (C-108); new terms seeded at 0 behind the lazy gate with a
    post-refit falsifier (C-109); a structural stop rule (C-110); a refit
    grows the tree (C-72); static and game results disagree both ways (C-101);
    the frozen-search prior was refuted (C-100).
  - Priors: material, imbalance and piece rows carried no signal in Rarog, so
    screen before the material cluster builds its list (C-118); space has
    no owner (C-119);
    zero-weight groups (C-120); transient material in quiet rows (C-77);
    remaining game length (C-78); Rarog's Phase C budget, about +105 from
    units and +42 from speed with the remainder in search-visited positions
    (C-124, F.2.6).
  Code audit inputs (2026-10-27 second pass,
  `analysis/code_audit_2026-10-27.md` §6.3: the evaluator read against
  `sf9587-ks`; IDs are its items):
  - E6: fitted signs opposite the donor's, read in the unanchored-fit
    directional screen before any cluster — `space_blocked_mg` −2,
    `rook_king_ring` −2/−4 (donor +16), `king_protector_n_mg` +1 (donor
    −8), `restricted_eg` −4 (donor +7), `threat_by_rook_mg[PAWN]` −4;
    the likely cause is collinear neighbours (knight PST and outposts
    against the protector, attack units against ring bonuses, isolated
    −13 against `pawn_islands_eg` +6 on the same pawns). Candidate
    removals: islands, the duplicated ring bonuses, the four bishop-pair
    carriers (`imbalance` slot 0, `bp`, `bishop_pair_pawns`; C-20).
  - E2: the phase gives middlegame terms far more weight in simplified
    endings than the donor's npm phase — the mg share is 33% in a
    double-rook ending, 25% in R+B against R+N and 33% in Q against Q,
    against the donor's 10%, 3% and 13% — so every mg-only term (king
    danger, shelter, storm, space, tempo, the king's mg PST) stays live
    in rook endings and partly stands in for the missing eg king danger
    (E1). Calibration by phase (C-92) reads it; phase and eg king danger
    change together (both in C.3 since 2026-11-05, C.4 since
    2026-11-18), never one at a time.
  - E8: space (C-119) is computed at every phase with no npm gate and
    lacks the donor's bonus for squares behind own pawns; its handoff
    carries E6's sign.
  - The term inventory, donor against Basilisk with status and lines, is
    §6.3's table; C.0's family map starts from it.
  Triumviratus review inputs (2026-11-03,
  `analysis/triumviratus_review_2026-11-03.md`; IDs are its items):
  - A concept residual screen (TE-1), cheap and donor-free: on game
    positions, the score of a depth-1 search with quiescence against a deep
    search; about thirty chess concepts (passer rank, unstoppable and
    connected passers, space, open files by the king, king-zone attackers,
    locked pawns, drawing factors) regressed on that residual by least
    squares, holding the starting score, material and piece count fixed,
    |t| > 3 as a signal. On Triumviratus's network it named passers, space
    and king danger as underestimated; there every fix outside the network
    lost, but on an HCE a signed residual points at a term's value, the
    question BAS-E07 asks. It complements C-91 (the static score against
    the engine's own re-search) by naming concepts rather than terms.
  - A regime check for C.4's phase key (TE-2): Triumviratus's network
    divided positions by material × queens (normalised mutual information
    0.43) better than by material bands (0.34); a cheap read of whether
    Basilisk's fitted terms split the same way.
  - A measurement holds only in the regime it was taken (TM-5).
  **Closed 2026-11-18** (`analysis/c0_evaluation_programme_2026-11-18.md`;
  BAS-E58, BAS-O08, BAS-O09).
  - **Donor: `sf_16`'s classical evaluation.** In play it and
    `9587eeeb`'s are equal within about 8 Elo in either search (−3.7 in
    `sf_16`'s, −1.6 in `9587eeeb`'s, 3,000 games each); the frozen rule
    keeps the default. `9587eeeb`'s is the second seed column.
  - **Size: E(0) = +217.3 [+207.1, +228.0]** in `9587eeeb`'s search, and
    +215.7 against the donor.
  - **Values or structure: both, by family.** A bounded refit of the
    existing terms closes 56% of the static gap, so BAS-E07's "fitting is
    exhausted" does not hold on this head. The donor's space, mobility,
    king-safety, winnable and pawn-structure terms add outcome
    information; its passer, threat, rook and queen terms add none.
  - **Where: the full board.** 68 to 69% of the meter's excess score is
    realised at phase 18–24, where the donor's space and mobility lead
    the family screen.
  - Handoffs: C.1 is `READY_FOR_IMPLEMENTATION` (§8.1); the first
    family's contract is §8.2; the corpus, refit and label rules are
    §7.5.
  - Applied 2026-11-18 on the maintainer's sign-off (the packet's
    Amendment 1): the mobility and space cluster is C.3 and king safety
    C.4, C.2.9 holds the family instruments, C.2.10 decides the order
    from games, and C.8.1 investigates the residual.
- [x] **C.1** `[I1]` Evaluation restructure, behaviour-neutral
  `src/eval.cpp` split into family modules, one attack-map and mobility-area
  producer, `EvalTrace` unchanged in meaning, lazy-path semantics preserved;
  exact fingerprint; pooled NPS within noise, amended on 2026-11-20 to a
  measured and accepted cost (below).
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Split the untraced `rest` bucket by source (C-90); a corpus-wide score
    hash and the three running-sum reads (`eval.cpp:1206`, `:1897`, `:1975`)
    as the behaviour-neutral proof (C-104); a cache-purity test (C-105); the
    order of terms around the lazy return documented (C-6).
  C.0 handoff (2026-11-18), `READY_FOR_IMPLEMENTATION`:
  `analysis/c0_evaluation_programme_2026-11-18.md` §8.1 freezes the
  modules, the producer's contents, the invariants, the proof and the
  files that list the evaluator's sources. Its §9.4 amends it
  (2026-11-18): `src/eval.cpp` stays the one translation unit and the
  modules are headers, because the oracle's build names that file; and
  the oracle rebuilt from the restructured commit must read the same
  nodes.
  Implemented 2026-11-19, `LOCAL_QUALIFIED` (the packet's §10): bench
  4,777,412, and the served, verdict, trace and lazy-audit digests over
  254,486 positions unchanged; the suites, the sanitizer build and the
  rebuilt oracle (266,667 nodes) pass; the cache-purity and
  lazy-checkpoint tests fail on deliberate breaks. The untraced remainder
  is reported by source and nothing is unattributed. The pooled NPS
  read fails (2026-11-19, the packet's §10.8): −0.71%, 95% interval
  [−0.94%, −0.48%] over six undisturbed cycles. Two bit-exact repairs read
  worse, −2.73% and −1.61%, and are reverted (the packet's §10.9).
  Closed 2026-11-20 (maintainer) with the cost accepted, the packet's
  §10.10:
  - C.1 is the ground for what follows: C.2.9's matched ablation switches
    its modules, each cluster edits one module and adds its inputs to the
    producer, and its digest and tests prove each later change.
  - Under 1% NPS is under about 1 Elo. The clusters rewrite this code, and
    its code generation swung by up to 2.7% under the two repairs.
  - The later clusters gate against the post-C.1 head, so the cost is paid
    once and hides no later read.
  - C.12 recovers it against the pre-C.1 base.
- [x] **C.2** Fit pipeline, corpus, labels and gate instruments
  Fit pipeline, corpus and label contract (archived 8.1–8.8), and since
  2026-11-11 the endgame instruments (C.2.7, which was C.7.1): PLAN §3
  gives every evaluation gate its endgame truth vetoes, so the
  instruments are audited before the first evaluation gate (C.2.8, which
  was C.2.6), not after four family gates.
    - [x] **C.2.1** Fit-tooling contract and Texel handbook
      Fit-tooling contract (archived 8.1.a–h). The leaf adds the Texel data
      contract it writes to *Standing contracts* (A.12). Split on 2026-11-22
      (maintainer) into six sub-steps in the order they run. The archived
      contract merged eight leaves, two of them `R2`, and the audits added
      about twenty defects, each with its test. Every input below sits under
      the sub-step that owns it. The IDs are the Rarog audit's
      (`analysis/rarog_audit_2026-10-24.md`, C-*), the code audit's
      (`analysis/code_audit_2026-10-27.md` §6, a read of `tools/texel/` at
      `fe20f09`, T1–T5) and C.0's (its packet §7.5).
      - Parity of the linear part is sound (the code audit): PST mirroring,
        phase buckets, tempo, rule-50 damping, imbalance and perspective
        match `evaluate` term for term, and runs are deterministic
        (sequential double accumulation).
      - T5 is resolved by A.16, which removed the winnable term, its seven
        slots and its tuner group; C.7.3's complexity term needs an
        instrument of its own.
        - [x] **C.2.1.1** `[I1]` Rows, labels and splits
          The data contract, versioned (archived 8.1.c, 8.1.f, 8.1.g).
          - Every row carries its game id, its start's id and its ply,
            for clustered errors (C-30).
          - Labels are exactly 0, ½ or 1, with the accepted count and every
            rejection reason published. The run fails on a suspiciously
            large rejection fraction.
          - Games are rejected by termination (C-29).
          - Train, validation and test splits are by start, not start plus
            moves (C-28), three of them (C-50). The test split is claimed
            atomically, once, after model selection.
          - Materially different corpus semantics get a named, versioned
            contract. Rarog's snapshot tools (`tools/texel/`: the book
            builder, the yield and relabelling tools, the manifest
            writers) are ported where useful. No gate is widened until
            unknown data fails it.
          Done 2026-11-22 (`d8017a7`). The contract is
          `basilisk-texel-rows-v1`, defined in `tools/texel/extract.py`:
          - **Rows.** Each file opens with a schema line, then
            `fen,result,game_id,start_id,ply,phase`. The result is White's
            `1`, `0.5` or `0`, and the ids are 16 hex digits of SHA-256 over
            the game and over its start.
          - **Labels.** A game is labelled only if it ended by the rules:
            - a game result, with any `Termination` header `normal`;
            - a final position that is a mate the result agrees with, or a
              stalemate, insufficient material, the fifty-move rule or a
              position seen three times, with a draw recorded.

            Every rejection is counted by reason in the manifest, and the
            run fails past `--max-reject-pct`, 1% by default.
          - **Splits.** Train, validation and test by the start's hash, so
            every game from one start shares a split, published together
            with `manifest.json` (inputs and outputs hashed) and never over
            an existing file.
          - **The test split.** `tools/texel/claim_test.py` claims it once,
            by exclusive create, after checking it against the manifest.
          - **Both extractors** decide each game with one function, and
            their outputs are byte-identical.
          - **The tuner** reads v1 through one row reader, a malformed v1
            row being fatal; legacy `FEN;target` files still load.
            `phase911.ps1 -Stage extract` now refuses, pending C.2.1.4.

          Checks:
          - `tools/texel/test_extract.py`, 20 tests, catches three
            deliberate breaks: a split keyed on the moves, the ply off by
            one, and a mate labelled against its result.
          - The tuner's `--verify` reconstructs a v1 corpus exactly (60 of
            60). It exits 2 on a five-column v1 row and on a 0.7 target.

          Not ported:
          - Rarog's book builder and yield read, which are C.2.2's (C-75).
          - Its tablebase relabeller, which waits for the label policy.
          - The de-duplication key, which still ignores the clocks; that is
            C-8, C.2.2's.
        - [x] **C.2.1.2** `[I2]` Tuner correctness
          The tuner computes what the engine serves, and its checks can
          fail.
          - The delta scale (`tools/texel/tuner.cpp:423-438`) omits the
            rook-ending and pawnless-minor scalers and the override rows,
            and applies OCB unconditionally (C-1). Mirror every scaler or
            exclude the rows, with a per-row engine-against-tuner scale
            check. The KmK rule picks the strong side by the score's sign,
            so that scale depends on the sign too.
          - Rows carrying a known-win override or a draw verdict take no
            part in K or in any loss (C.0: left in, they moved K from
            0.00606 to 0.00428).
          - `--verify` is circular (C-2): compare against an independently
            accumulated raw score.
          - Fit the played function, lazy path included (C-5).
          - T3: hidden clamps apply to every coordinate whatever group is
            fitted (`tuner.cpp:458-545`, called at `:1157`): sign priors,
            `passed[0/7] = 0`, `ThreatQueen ≥ ThreatRook ≥ ThreatMinor`,
            and a sequential max that biases mobility upward. None is in a
            manifest, and they would mask a sign bug. All defaults are
            inside them today. Test: the clamps leave the defaults
            unchanged, and inactive slots equal the base after a fit.
          - T4: `--tune all` moves `SafetyTable` linearly with no monotone
            projection (`tuner.cpp:1372`), and `--tune-kingsafety` then
            clamps each entry between its neighbours (`:1395-1398`). On a
            non-monotone table `lo > hi`, which is undefined behaviour for
            `std::clamp`. `T[0]` and `T[1]` are never descent knobs. Test:
            the table is asserted non-decreasing when the stage starts.
          - The L2 penalty is left out of the reported loss, `--l2 0` is
            rejected, and `fit_K` stops silently at its [0.5, 2.5] bounds.
          Done 2026-11-22. The tuner now fits the score the engine serves,
          read from the evaluator's own record of it, not re-derived from
          its rules:
          - **The record** (`1248530`, traced builds only; release bench
            4,777,412 and every C.1 digest unchanged).
            - `apply_endgame` records at each exit whether it left the
              score, scaled it by num / den, or overrode it, and its draw
              verdict.
            - At the lazy checkpoint a traced build records whether a
              release build would stop there, apply_endgame on that value,
              and the trace written up to that point.
          - **The model** (`99ea86f`) plays each row as the engine does: the
            cheap block's value where a release build stops lazily, the
            engine's own endgame step, and the damping.
            - Every stage is recomputed in the engine's integer arithmetic
              and checked against the evaluator: the running sum, the
              taper, the endgame step, the damping, and the lazy taper and
              step. A mismatch is fatal at load (C-1, C-5).
            - Overrides and draw verdicts take no part in K or any loss, in
              both fits.
            - The gradient is the trace times the seed's scale and the
              damping's slope.
          - **`--verify`** checks that model on every row against the sum
            the evaluator accumulated itself, so it can fail (C-2).
          - **`--played-hash`** hashes the played scores as
            `tests/eval_hash.cpp` hashes a release build's, so equal hashes
            prove the lazy path and the endgame steps row for row.
          - **The other items:**
            - the clamps must leave the seed unchanged, or the fit stops;
            - slots outside the fitted group are held at the seed and
              asserted after the fit (T3);
            - the king-safety stage asserts a non-decreasing table (T4);
            - `--l2 0` is accepted, and the objective is reported beside
              the data loss;
            - K at a bound of its search is fatal.

          Read on 111,112 rows extracted from `armA_basilisk8k.pgn`:
          - In train, 92,758 rows are used, 8,468 of them at the lazy
            checkpoint; 7,168 overrides and 74 verdicts are left out. The
            three splits pass `--verify`.
          - The played hash equals the release `served_hash` on all three
            splits. The traced full value, which the tuner used to fit,
            hashes differently on each.

          Deliberate breaks, each caught:
          - dropping the frozen additions fails `--verify` on 2,792 rows;
          - ignoring the endgame scale fails it on 143;
          - playing the full value on lazy rows changes the played hash;
          - a clamp narrowed below the seed stops `--tune`;
          - a dented safety table stops the king-safety stage;
          - inverted labels drive K to its bound, which is fatal.

          Known limits, recorded rather than repaired:
          - A row's lazy membership and its pawnless scaler's strong side
            are the seed's, as in any linearisation; a row the fit moves
            across the margin keeps its seed path.
          - `--dump-eval` still prints the full traced evaluation, which
            `tools/diag/scale_ratio.py` reads as such.
        - [x] **C.2.1.3** `[R2]` Coordinate manifest and initial vectors
          Archived 8.1.b and 8.1.d, with Manta's catalogue (BAS-X14).
          - Every coordinate is classed free, fixed or excluded, with gauge
            anchors and reconstruction. Every production scalar has one
            instrument, or a written invariant or unidentifiable
            disposition.
          - Gauge freedoms (C-19): `phase911.ps1` runs `--tune all`, which
            frees material and every PST.
          - Per-coordinate king-safety steps (C-18); shelter and storm
            fitted by some stage (C-21); dead and collinear imbalance
            slots in the manifest (C-20); support-based freezing (C-52).
          - Initial vectors are complete and explicit (C-53), every surface
            coordinate recorded, and a partial or missing-by-accident
            vector rejected. B.10's PST orientation test passes on them
            before any fit reads them, limited to seeds (C-22).
          Done 2026-11-22 (`a2df86d`). `tools/texel/surface_v1.tsv`
          (basilisk-texel-surface-v1) classes all 1,159 slots, one row each
          with its reason. It is generated by `tools/texel/surface.py` from
          the tuner's own registry, and `check` fails when it drifts from
          the rules.
          - **The counts:** 1,025 free linear, 38 free king-safety knobs,
            96 fixed, none excluded.
          - **Ten mean anchors** hold a set's mean at the seed where the
            data cannot see its level: both king PSTs, and the eight
            mobility tables, where every piece reads one entry.
          - **Held as gauge anchors:** material, while the PSTs are free
            (C-19); `KsNoqueenDen`; and `SafetyTable[0]`. Each king reads the
            table once with opposite signs, so `SafetyTable[1]` is now a knob
            (C-18).
          - **King-safety knobs** carry their own bounds and first step, a
            tenth of their range, and each step halves on its own (C-18).
          - **The shelter and storm terms are free linear** (C-21).
          - **Dead slots are held:** pawns on ranks 1 and 8, relative ranks
            0 and 7, the never-read piece indices, and the `ImbTheir`
            diagonal.
          - **Duplicates are held** (C-20), including three the rank
            analysis found and the audits had not:
            - `ImbLinear` is material and the bishop pair again;
              `ImbOur[0]` is the pair, and `ImbOur[1]` is
              `BishopPairPawns*`.
            - `Rook7thMg/Eg` is the rook PST's seventh-rank squares, since
              it has no other condition.
            - `PassedMg/Eg[6]` is the pawn PST's seventh rank, since such a
              pawn is always passed.
            - The taper's phase is a weighted piece count, so a piece's mg
              PST level (and `BpMg`) is exactly a phase-weighted sum of the
              imbalance's cross terms. The queen's cross term is held, one
              per identity: `ImbTheir[15..19]` and `ImbOur[20]`.
            - `ImbOur[6]` and `ImbOur[9]` restate the pair while no side has
              three bishops.
          - **`rank`** reads `basilisk-texel --dump-coeffs` (float64). On
            30,000 rows of `armA_basilisk8k.pgn` the free columns under the
            anchors have full rank: 1,013 of 1,013, the smallest relative
            singular value 0.0024. With support freezing at 200 rows (C-52),
            269 slots freeze and 746 of 746 remain. `--out` writes the
            corpus's manifest.
          - **The tuner:**
            - `--init FILE` takes a complete vector and refuses a partial,
              duplicated or unknown entry (C-53).
            - `--surface FILE` with `--tune surface` fits the free linear
              slots under the mean anchors, and with `--tune-kingsafety` its
              knobs.
            - On real data, a 30-epoch fit moved 738 slots, no other slot
              moved, and each anchored mean stayed within rounding (0.2).
          - **`check-vector --seed`** runs the PST orientation test on a seed
            vector (C-22), and catches a rank-mirrored eg knight table.

          Checks:
          - `tools/texel/test_surface.py`, 11 tests.
          - Removing the king-PST anchor fails the rules test and the
            registry check, and `rank` names the two king-PST levels.

          Left as they are:
          - The named tuner groups (`texel` and the rest) are unchanged:
            they still skip shelter and storm and free the collinear slots.
            The contract's path is the surface, and C.2.1.4's driver uses
            only that.
          - The linear clamps stay in the tuner's code, guarded at the seed
            (T3).
          - `test_eval`'s orientation test still reads the engine's
            defaults, which are seeds until the first bake; C.2.8's bake
            moves it onto the seed vector.
        - [x] **C.2.1.4** `[I1]` Fit driver and provenance
          Archived 8.1.a and 8.1.e.
          - K is fitted once on validation and frozen across stages and
            arms (C-49), and K and held-out loss are reported by phase band
            (C.0).
          - T1: the Adam schedule, not the data, bounds how far a
            coordinate can travel. Full-batch Adam moves a one-signed
            coordinate about `lr` per epoch (`tuner.cpp:67-68`, `:1154`;
            `phase911.ps1:41` runs 100 epochs at 0.3, so about 30 cp), and
            there is no convergence criterion; C-66's 11–57 cp PST
            movements would be clipped, and C.0's screening fit hit the
            bound at epoch 16. Test: a one-feature synthetic CSV whose
            optimum is 60 cp from the seed must be reached; fail a run
            whose best epoch is the last or whose travel reaches
            0.9 × lr × epochs.
          - Rarog's stage schedule (C-54); residuals on unused train rows
            (C-51); never hand-revert a block (C-55).
          - Every input and output is hashed (corpora, row order, splits,
            configs, binaries, source revisions, tablebases, vectors,
            reports), and source and the production binary are restored
            byte for byte on success or failure.
          - T2: `bake.py` writes every slot that differs with no provenance
            or completeness check (`bake.py:173-174`; the dump carries no
            header hash). A stale dump reverted 42 members and both PST
            blocks in a dry run and skipped 92 absent members silently.
            Slot placement and CRLF are correct. Test: `test_bake` cases
            that fail on a missing member, an unknown name and a hash
            mismatch.
          - Scores re-dumped after a refit (C-69); fixtures that depend on
            fitted weights fixed in their own commit (C-70); the fit
            driver's invariants (C-71); the dense matrix at full scale
            (C-73).
          - Basilisk's `tools/texel/phase911.ps1` driver is adopted into the
            contract or retired. A new driver is Python (`agents/implementation.md`
            *Tools*); `phase911.ps1` reads `$LASTEXITCODE` through
            `Tee-Object` and is Windows-only.
          - An option to register, not a default (2026-11-11; Rarog's
            EVAL-13): a second-difference penalty on the mobility tables
            and the pawn table, so a fit cannot leave a sawtooth in a term
            that should be smooth.
          Done 2026-11-22.
          - **The tuner** (`d21de4f`, `3169663`):
            - **Sparse rows.** Only nonzero coefficients are stored (C-73);
              a fit's vector is byte-identical to the dense form's.
            - **K.** `--K` freezes it (C-49), and `--loss` reports the loss
              by phase band at any vector, optionally after `--skip` rows,
              the residuals on unused train rows (C-51).
            - **Convergence (T1).** `--patience` stops a converged run. A
              run whose holdout still improves at its last epoch, or whose
              largest move reaches 0.9 × lr × epochs, exits 3 without
              writing a vector.
            - **`--smooth`**, registered and off by default: a
              second-difference penalty on the mobility tables and the
              passer and connected-pawn rank tables.
            - **Provenance.** Every written vector carries the hash of its
              seed and of its chain's root.
            - **The clamps never move a held slot** and run after the mean
              anchors: an ordering chain bounds a free entry by its held
              neighbours.
          - **`bake.py` (T2)** refuses a vector that has no schema line,
            misses a member, names an unknown one, or has a root that is not
            this header's defaults.
          - **`tools/texel/fit.py`** (`40e7a1e`, `10c08da`) replaces
            `phase911.ps1`, which is retired (`987732e`).
            - It needs a clean tree, rehashes the corpus files against their
              manifest, gates parse errors at 0, and checks the surface.
            - It builds its own traced tuner and release engine and checks
              the seed's bench.
            - It verifies the model, fits K once on validation, and runs the
              stages king safety, linear, king safety and polish (C-54),
              each from the vector the last one wrote.
            - It bakes the final vector and rebuilds. The rebuilt tuner must
              hold that vector exactly and pass `--verify`; the new bench,
              the played hash of validation (C-69) and `test_eval` are
              recorded. A failing test is reported, not edited (C-70).
            - It hashes every input and output in `run.json` and restores
              `src/eval_params.h` byte for byte on success or failure
              (C-71), leaving the baked header and its diff in the run
              directory.
            - It bakes the whole final vector, never a block of it (C-55;
              the handbook says why).

          Checks:
          - **`tools/texel/test_fit.py`.** One unclamped slot,
            `PawnIslandsMg`, is labelled so its optimum is 60 cp above the
            seed. A run with room lands within 4 cp; lr 0.3 × 100 epochs
            exits 3. With the checks disabled, the second test fails.
          - **`test_bake.py`**, 7 tests, covers each refusal.
          - **The driver end to end** on the 100,000-row `armA` corpus:
            - the seed's bench was 4,777,412;
            - K was 1.714, by band from 1.44 in the opening to 1.94 in the
              endgame;
            - the four stages chained, and the validation loss went from
              0.08973 to 0.08885;
            - the baked build verified, with bench 3,219,101 and `test_eval`
              126 of 126;
            - the header was restored. That is a toolchain check, not a fit
              to keep.
          - **The driver's refusals.** A forced failure after the bake
            restored the header byte for byte. A dirty tree and a used run
            directory are refused.

          Found on the way, and fixed: the first end-to-end run stopped at
          the polish stage's seed check. The mean anchors had shifted free
          mobility entries past frozen neighbours, and `ThreatMinorMg` had
          risen past a held `ThreatRookMg`, because the ordering clamps
          could only raise the later entry. The clamps now bound a free
          entry by its held neighbours instead.
        - [x] **C.2.1.5** `[I1]` Texel tooling hygiene and CI
          - No workflow runs `tools/texel/test_*.py`; two of three need
            python-chess, absent here.
          - `test_edge.csv` is referenced nowhere, and `import_beast.py` is
            obsolete.
          - The usage text omits four modes, and comments cite 1,183 or
            1,190 parameters against `EVAL_PARAM_FLAT_SIZE` 1,178.
          - The README and `sample_fens.py` hard-code `A:/` paths.
          Done 2026-11-22 (`58baa0e`):
          - **CI.** A new `texel` job builds the traced tuner and runs
            `test_extract`, `test_surface`, `test_bake`, `test_sample_fens`
            and `test_fit` with `BASILISK_TEXEL` set. It puts python-chess
            1.11.2 and numpy in a venv, and `CI complete` needs it. The
            YAML parses and every step's Python passes here; the Linux job
            itself first runs on push.
          - **Removed:** `test_edge.csv` and `import_beast.py`. The one
            record that linked the importer now names its last commit,
            `23f5557`.
          - **The usage text** names all eleven modes, as checked against
            the dispatch. The stale counts (1,116, 1,190; the registry is
            now 1,159) are gone from the usage text and comments;
            `--audit-coverage` prints the live count.
          - **No `A:/` path** remains: the README and `sample_fens.py`
            point to the handbook for where the Beast pool lives.
        - [x] **C.2.1.6** `[R2]` Texel handbook and the standing contract
          Archived 8.1.h. A Basilisk Texel handbook: canonical paths,
          immutable resources, supported commands, the surface partition,
          the pipeline, traps, reference timings and the recovery
          procedure. Rarog's, the snapshot's
          `analysis/texel_fitting_handbook.md`, is a template, not a source
          of constants. The data contract C.2.1.1 to C.2.1.4 settle is
          written into *Standing contracts*.
          Done 2026-11-22.
          - **`tools/texel/HANDBOOK.md`:** what a fit is; the resources and
            where they live; the four named contracts (rows, surface,
            vector, fit); every tool and tuner mode; the played-score model;
            the surface partition and its identities; a fit end to end; ten
            traps, among them C-55's "never bake or revert one block of a
            joint fit"; measured reference numbers; and the recovery
            procedure. Rarog's handbook gave the shape only.
          - **PROCESS *Texel procedure*** points to the handbook, and its
            policy now matches the contracts. The old "sequential joint
            bake" rule is gone: stages chain through `--init` and the whole
            vector is baked once.
          - ***Standing contracts*** gains the Texel row.
          - **The Texel toolchain's leaves, C.2.1.1 to C.2.1.6, are done**,
            so C.2.1 closes.
    - [x] **C.2.2** `[R2]` Corpus design
      Corpus design (archived 8.2.a–e).
      - The source store is located and hashed.
      - Buckets use evaluator phase, not ply; only opening starts feed the
        opening bucket.
      - One extractor contract serves every arm, changing one causal axis at
        a time.
      - Size comes from effective independent rows and a learning curve.
      - The composition and budget are registered before launch.
      - Datagen uses the diverse book: the default book once collapsed 200k
        games into 31,880 unique positions.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - The datagen default book is SuperGM (C-26); the sampler fills equal
        phase reservoirs and keeps its own phase definition (C-27); the de-dup
        key's false clock premise (C-8); book yield per start phase and an
        exact quota (C-75); transient material (C-77); extractor priors
        (C-74).
      C.0 inputs (2026-11-18, its packet §5.4 and §7.5): the first read
      is H-distribution, the evaluators on positions one move off the
      game line beside the game positions; the gate games (25,970 games,
      254,486 rows) can serve as validation; 48% of quiet game rows are
      at phase 9 or below, where 16% of the same-search deficit is.
      Done 2026-11-22 (`analysis/c22_corpus_design_2026-11-22.md`):
      - **Repaired** (`040dbea`): C-8 (the de-duplication key holds the
        rule-50 clock), C-26 (datagen needs an explicit book) and C-27 (the
        sampler shares the extractor's phase rule and states its mix).
      - **Measured:** the Beast pool hashed, read-only; the yield per start
        phase (C-75); and the rows' dependence within a game, ICC 0.69. So
        corpus A is sized in games: about 1.4 effective independent rows a
        game is the ceiling.
      - **Registered:** the design, and BAS-O10, the H-distribution read
        (`7e3bfe3`).
      - **Decided (maintainer):** equal output phase weights and about
        1,000,000 games.
      - **BAS-O10: valid, NOT SUPPORTED.** The game-line deficit is there
        (+0.015 and +0.019 skill), and one move off the line it is no
        wider (deltas −0.013 and +0.003). So corpus A's starts are pool
        positions only.
      - **The design:** a 1,000,000-start book of distinct pool positions
        at 70/10/10/5/5 by start phase, disjoint from every earlier
        corpus's starts; 8,000 nodes, natural terminations; two rows per
        phase per game, equal output weights, 5% validation and 5% test by
        start; nested learning-curve fits in C.2.8.
    - [x] **C.2.3** `[V]` Generate and publish corpus A
      Generate and publish corpus A with the B.11.1 head at a fixed node budget,
      natural termination, maintainer-run; audit the returned composition and
      publish it immutably (archived 8.3).
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - The datagen wrapper checks faults, refuses book wrap and unregistered
        binaries (C-32); the realised opening sequence pinned, a move-for-move
        pilot for a harness port (C-76); the label audit re-run on the B.11.1
        head (C-62); natural termination multiplied mates 57x in Rarog and
        inflated the king table, so register a tree read (C-56); Colosseum
        datagen only after A.9.1 (C-31).
      Done 2026-11-23, by the agent on the maintainer's overnight leave.
      Evidence: `tools/results/c22/`. Corpus A is `tools/texel/data/corpusA/`
      (ignored), with rows in `rows/` (read-only).
      - **C-32** (`0575687`): `tools/datagen.ps1` now refuses three things
        before any game. These are book wrap and a Basilisk binary whose
        manifest is missing, hashes another binary, or records a dirty tree
        or no bench. After fastchess it audits the game count and every
        `[Termination]`, so any ending but `normal` fails the run. Each guard
        was tested both ways, among them an illegal-move engine (4 of 4
        faults caught). The same edit fixed a latent bug: PowerShell names
        are case-insensitive, so `$enginePath` overwrote `$EnginePath` and
        the manifest check had never run.
      - **The engine:** `basilisk-c2-corpusA-40ae560`, PGO pext from clean
        `40ae560`, bench 4,777,412, `8D4925EC…`. It plays as the C.1 head
        does (BAS-M23).
      - **The book:** `corpusA_book_1m.epd`, `fcb02130…`. It holds 1,000,000
        distinct pool starts at exactly 700k/100k/100k/50k/50k by start
        phase, with 734,834 earlier corpus starts excluded, seed `20261122`.
        It was sampled in one more read-only pass over the pool (§2 of the
        packet), under the design the maintainer accepted. BAS-O10 read NOT
        SUPPORTED, so there are no off-line starts.
      - **The games:** 1,000,000, in ten slices of 100,000 with disjoint
        book slices, seeds `20261122+k`, 8,000 nodes, Hash 16, 31
        concurrent, no adjudication. They took 5 h 34 min, about 2,990 games
        a minute. Every slice is `normal=100000`, 0 faults, and its
        manifest holds the slice's `opening_sequence_sha256` (C-76).
        Results: 37.81% 1-0, 30.72% 0-1, 31.47% drawn. Every decisive game
        ends in checkmate (68.53% of games). The draws are 21.72%
        threefold, 8.43% insufficient material, 0.94% fifty-move and 0.38%
        stalemate.
      - **C-76:** a 4,000-game pilot from the book's first 4,000 starts
        replays move for move in slice 0, whose order and seed differ: all
        4,000 games are identical (`replay_check.py`, which catches a
        one-move change).
      - **C-62:** on 20,000 slice-0 games, 2.54% of the 8,137 clean
        tablebase wins reached were not won. BAS-E46 measured 19.77% at the
        same 8,000 nodes on 1.9.3, and 13.65% at 25,000. The worst families
        are KRP-KRP at 10.7% and KRPP-KR at 8.7%. So C.2.4's relabel prize
        is about an eighth of what BAS-E46 sized.
      - **C-56:** the tree read is registered in C.2.8 (`2193afb`).
      - **Rows** (`basilisk-texel-rows-v1`, extractor at `2193afb`): cap 2
        a phase a game, quiet filter, `--skip-end 6`, equal weights, 5%
        validation and 5% test by start. Train is 3,770,000 rows,
        754,000 a phase (`32CD3D63…`), from 896,341 games. Validation is
        209,444 rows (`851B6FF8…`) from 49,737 games, and test 209,444
        (`F2A07F4D…`) from 49,899. No game was rejected, and 4,023 gave no
        candidate.
        The deep endgame binds: validation's 41,943 eligible deep rows set
        the size. The tuner's model reproduces the engine on validation
        (`--verify` PASS). The test split is unclaimed.
    - [x] **C.2.4** `[R2]` Matched label arms
      Matched label arms (archived 8.4–8.5): corpus B row-identical to A
      except eligible tablebase rows relabelled by Syzygy WDL, with cursed
      results as draws and missing tables as unknown.
      Whole-game tablebase adjudication is analysed separately as its own
      registered arm or a no-arm verdict. Tablebase adjudication never enters
      a strength gate. BAS-E46 sizes the opportunity: at 8,000 nodes, 19.77%
      of clean tablebase wins were not won.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - The Syzygy relabel prior is +6.73 on an adjudicated corpus and may
        differ on natural termination (C-60); failures to mate in KR-K labels
        (C-61); relabelling cannot repair the larger rows of failed games
        (C-63); whole-game tablebase adjudication is a different change
        (C-64); blended targets lost (C-67).
      Done 2026-11-23 (`analysis/c24_label_arms_2026-11-23.md`, BAS-O11):
      - **The label contract** `basilisk-texel-labels-syzygy-v1` and
        `tools/texel/relabel.py` (`fbeceaf`), with `test_relabel.py` in
        CI. A row of six men or fewer with no castling right takes
        Syzygy's verdict under its own rule-50 clock, in Stockfish's
        root_probe form: a win when `dtz + clock <= 100`, a loss when
        `-dtz + clock <= 100`, otherwise a draw. So cursed results are
        draws. Missing tables are unknown, and nothing propagates into
        larger rows.
      - **Corpus B** (`tools/texel/data/corpusB/rows`, train
        `B456BCE4…`) is corpus A row for row except 10,584 train labels
        (0.28%), and `check` proves it. The changes are symmetric: 5,525
        draws become decisive and 5,008 decisive labels become draws. The
        clock draws 380 rows Syzygy alone would call decided. Basilisk's
        own probe agrees on all 1,204 changed validation and test rows.
        Labels stay WDL; no blended targets (C-67).
      - **Whole-game adjudication: no arm now** (BAS-O11). It would change
        2.58% of rows, 62,259 of them above six men (C-63), with errors in
        both directions. A post-hoc relabel would isolate it, so the
        verdict is about power, not confound. Retry triggers are recorded.
      - **For C.2.8, the maintainer's decision:** the packet recommends
        fitting A and B, and running the label-contract SPRT only if the
        fits differ beyond noise.
    - [x] **C.2.5** `[R2]` Initialization control
      Initialization control (archived 8.6): fit from the accepted and from
      neutral starts under identical K, data and schedule; register the
      production rule before the test split opens.
      **The piece-square tables start from classical Stockfish 16's**
      (maintainer decision 2026-11-18, replacing 2026-10-23's start from
      B.10's PeSTO-derived values).
      - The seed is `sf_16`'s `psqt.cpp` (GPL-3, like Basilisk), converted
        to Basilisk's evaluation scale by B.0's measured ratio. Its
        mirrored half-board piece tables are expanded to 64 squares; its
        pawn tables are already full width.
      - Why: the refit then carries no PeSTO derivation, so PeSTO's CC
        BY-SA attribution and its share-alike question both end when the
        tables land. The values follow the evaluation donor Phase C ports.
      - If C.0's donor comparison picks another evaluation, the seed
        follows that donor.
      - A neutral start stays not required. The fit's other terms keep
        their own starts.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - Rarog's control: a neutral start fitted 2.38% worse (-13.2 clustered
        SE; C-65), consistent with the 2026-10-23 decision.
      C.0 inputs (2026-11-18): the donor stays `sf_16` (BAS-O09), so the
      seed stands. By outcome a donor value converts at 0.613 Basilisk
      centipawns a Stockfish unit, against B.0's 0.557 by magnitude; the
      fixed-K screen (C-23) decides between them.
      Done 2026-11-23 (`analysis/c25_initialization_2026-11-23.md`,
      BAS-O12 with its Correction 1). The maintainer left the decision to
      the agent, asking for the reasoning to be checked.
      - **Built:** the seed builder `tools/texel/seed_sf16.py` (`c423754`),
        which transplants `sf_16`'s table shapes and keeps their levels,
        and the tuner's `--min-delta` (`1f16f4c`).
      - **Measured:** four fits on corpus A at frozen K: the header start,
        Stockfish 16's at 0.557 and 0.613, and 0.613 flipped by rank.
        - Every table converges from every start except the mg king,
          which the data does not identify; the eg queen and eg pawn
          converge slowly.
        - No single slope converts a Stockfish 16 table: the converged
          tables' slopes run from −1.21 to +3.0.
        - The header start's 2.1e-5 lead is on the tuner's model. On the
          fitted vectors' realized losses it is 1e-7, below what one
          linear stage resolves (about 2e-5).
        - Every arm re-levels the tables by up to 179 cp, which is for
          C.2.8's fit report.
      - **Production rule** (registered before the test split opens):
        - C.2.8 starts from `seed_sf16.py --scale 0.35`, BAS-O12's frozen
          rule, from one start.
        - Arms are compared by realized loss.
        - A ported threshold is converted by the leaf that ports it,
          at 0.557 or 0.613.
        - Retry trigger: a header-start arm, if C.2.8's king-table read
          flags the mg king or its gate fails while the loss improves.
      - **Withdrawn:** the first recommendation, 0.557 with both starts
        fitted. It misread the pooled slope, which is mostly the king
        tables', and the flipped start, which is not a negated shape.
    - [x] **C.2.7** Endgame instruments and gate integrity
      It was C.7.1 until 2026-11-11. Instruments and gate integrity
      (archived 6.6.a–e and 6.6.h). Split into four sub-steps on 2026-11-23
      (maintainer, on the audit's §5); the held-out tooling (FEN-hash
      halves, the write-once registration, the spent-cohort rule) moved to
      C.7.3, its first consumer.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - The floors use one cold search at one budget (C-25); bracket 60k, 200k
        and 600k (C-137); the drawn-overclaim instrument from Syzygy draws
        (C-133) and the Syzygy-verified vetoes in the unit suite (C-142)
        are B.9.3's enumeration, read again here on the C head, not built
        twice; measurement layers on reports (C-141); replay tools must not
        read bound scores as evaluations (C-145); KBNK as a multi-budget
        majority (B-3).
      - The colour-mirror test (`test_eval.cpp`'s symmetry sweep) extended
        to `tests/endgames.epd` (14 of 17 positions have White stronger),
        `endgame_draws.epd` and the recogniser positions (Rarog EVAL-2,
        D.5.17; `analysis/rarog_sweep_2026-11-04.md`): Basilisk has had
        one colour asymmetry already, the pawnless tie.
        - [x] **C.2.7.1** `[R2]` Audit against the Rarog snapshot
          Classify every delta between `tools/diag/endgame_*.py` and the
          snapshot's endgame instruments as portable, adapter-specific,
          covered or inapplicable before changing any instrument.
          Done 2026-11-23
          (`analysis/c27_endgame_instruments_audit_2026-11-23.md`):
          - No instrument changed. Of 24 deltas, 16 are portable or
            covered, 6 need Basilisk adapters, and 2 are prioritisers for
            C.7.2.
          - **Found:**
            - the truth report changed its termination rule without a new
              schema, and the veto and compare tools still default to the
              pre-fix baseline;
            - a thin family's zero variance reads −∞ sigma and blocks;
            - the cohort files are not pinned byte-exact.
          - No gate since 6.0.e used these tools, so no recorded result
            changes.
        - [x] **C.2.7.2** `[I2]` Truth contract v2 and guard tests
          The audit's §4 handoff:
          - a versioned truth schema with its layers and per-family
            digests;
          - no default baseline;
          - McNemar with a thin-sample refusal;
          - byte-exact cohort files;
          - a known-bad test for every guard;
          - the colour-mirror sweep over the endgame EPDs.
          Done 2026-11-23 (tools and tests only; bench unchanged):
          - **The contract:** `tools/diag/endgame_contract.py`.
            - `endgame_truth.py` writes `basilisk-endgame-truth-v2`, with
              layers, per-family digests and each game's moves.
            - Every consumer loads through the contract. It accepts v2,
              and v1 only when post-fix: the 6.0.b report is refused,
              while the refixed arms and BAS-D22 are accepted.
            - Digests are recomputed from the records, so a subset of
              families compares by digest.
          - **The guards:**
            - `endgame_compare.py` tests conversion by McNemar, and a
              thin or zero-variance family is INDETERMINATE instead of
              ±∞;
            - neither compare nor vetoes has a default baseline;
            - `material_lost` is no longer an outcome;
            - the cohort files are `-text`.
          - **Tests:**
            - `test_endgame_contract.py`: 22 tests, each guard on a
              known-bad and a good input. A fake UCI engine that keeps
              state across `ucinewgame` is caught sharded against
              serial; one that resets reproduces. It runs in CI's texel
              job beside `test_endgame_vetoes.py`.
            - In `test_endgames`, the colour-mirror check covers 90
              positions: the suite, the 60 drawn games, and the pawnless
              and wrong-bishop recogniser positions. It passes, and with
              the sign flip removed 78 of the 90 fail. `test_eval`
              shares its helper (`tests/colour_mirror.h`).
          - **Checked on the real engine** (`tools/results/c272/`,
            BAS-D22's binary `31BC229A…`, KQ-K and KRP-KR at 60,000
            nodes):
            - serial and four workers are identical move for move;
            - the v2 runner reproduces BAS-D22's 64 records exactly.
          - **For C.2.7.3:** against the 6.0.b-era head, BAS-D22's head
            (458/480 against 361/480) trips 9 single-budget clean-win
            vetoes, 5 of them in KNN-KP. That is the case the frozen
            two-of-three-budgets rule exists for.
        - [x] **C.2.7.3** `[V]` Deployed nodes and the budget bracket
          Port `nodes_per_move.py` and `endgame_budget_bracket.py`. Read
          nodes per search at the gate's time control on an idle host, and
          set three budgets straddling the median. The veto rule is frozen
          in the audit's §4: a position veto needs two of three budgets.
          Done 2026-11-23 (BAS-D23):
          - **Built** (`901e519`, 16 tests in `test_nodes_bracket.py`):
            - `nodes_per_move.py` plays the gate's conditions: UHO starts,
              two engines a game, 15 games at once, the real clock;
            - `endgame_budget_bracket.py` has `run`, which refuses
              differing cohorts or a misnamed budget, and `veto`, the
              two-of-three rule.
            - Both were dry-run (`tools/results/c273/dry/`).
          - **The rule, frozen in BAS-D23:** M is the median over moves
            with at most 6 men (the overall median if there are under 300
            such moves), and the budgets are M/3, M and 3M.
          - **Run 1 discarded:** the host was not fully idle, which cost
            it 12% of its nodes, so BAS-D23's stop rule withdrew it.
          - **Run 2, kept** (the maintainer, on an idle host): the head's
            binary `basilisk-c273-head-pext-pgo.exe` (bench 4,777,412).
            - 150 games at 3+0.03, 15 at once, no forfeits;
            - the median is 121,819 nodes a search, and 63,876 over
              2,129 moves with 3 to 6 men.
          - **The bracket: 21,000, 64,000 and 190,000 nodes.** Every
            earlier truth read ran at 60,000, so C.2.7.4 runs all three on
            the head.
        - [x] **C.2.7.4** `[V]` The C head's endgame baselines
          - The head over the whole cohort at 21,000, 64,000 and 190,000
            nodes under v2 (`endgame_budget_bracket.py run`). BAS-D22's
            60k report is at no bracket budget, so it is not reproduced.
          - Re-read B.9.3's enumeration on the C head (C-133, C-142).
          - Re-run nothing else.
          Prepared 2026-11-23 (`tools/results/c274/`):
          - **Binaries:**
            - truth: the head's `basilisk-c273-head-pext-pgo.exe`
              (`EDDBA36E…`, bench 4,777,412);
            - enumeration: `endgame_verdicts.exe` built at `f69a54a`
              (`1E1F5266…`). It passes its golden fixture test and
              reproduces B.9.3's KPvK and KBNvK counts.
          - **Dry runs:** a sliver of the bracket at the three budgets, and
            the bracket veto of the head against itself (PASS).
          - **The runner:** `run_c274.py` holds B.9.3's class lists,
            checked equal to its records. It runs the bracket at 30 workers,
            then the enumeration (about 40 minutes, the whole CPU), and
            writes each step's exit status to `status.json`.
          - **Run** by the maintainer (`run_c274.py`, about 43 minutes).
          Done 2026-11-23 (`analysis/c27_endgame_instruments_audit_2026-11-23.md`
          §6):
          - **Baselines** (`tools/results/c274/head/`, v2): the head
            converts 443, 448 and 463 of 480 at 21k, 64k and 190k. The
            bracket veto of the head against itself passes.
          - **Single budgets are noisy.** At 60k the head reproduces
            BAS-D22's 770 records exactly, so the evaluator split changed
            nothing here. Yet 60k to 64k flips 22 positions (KNN-KP 10 to
            4).
          - **B.9.3 re-read** (C-133, C-142):
            - the exhaustive classes change only where B.9.5 repaired:
              same-coloured bishops are dead (F6's 765,152 overclaims now
              0), and the pawnless scale of 0 no longer fires with pawns;
            - nothing new is wrong;
            - KBB-KB's scale 4 crosses 0.5% only because its denominator
              shrank (V6, C.7.5);
            - V3 to V6 remain at their recorded rates.
    - [x] **C.2.8** Matched fits and the label-contract gate
      It was C.2.6 until 2026-11-11. Split into four sub-steps on
      2026-11-23 (maintainer), so the fit and the gate are registered by
      research before anything runs.
      Matched whole-surface fits of A and B on the current surface, then the
      registered label-contract gate (archived 8.7–8.8); fit loss explains,
      the SPRT decides.
      The piece-square tables re-fit here, from C.2.5's Stockfish 16 seed
      (below). B.10's flipped values have never been fitted in their correct
      orientation, and the old
      `1e-6` anchor moved them about 0.1 cp. The registration sets their
      anchor loose enough to let them move. The fit reports each table's
      movement (B.10's directional screen), and the gate tests the refitted
      tables (maintainer, 2026-10-24). A refit that moves the tables as
      Rarog's did (C-66) also ends their PeSTO derivation: when the
      refitted tables land, the originality disclosure of the
      PeSTO-derived tables (1.10.2's audit; E.3's D-69 item) is retired
      and the similarity screen is re-run (maintainer, 2026-10-27).
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - A free PST refit moved Rarog's tables 11-57 cp an entry, which sizes
        the anchor (C-66); B.10's PeSTO-distance test will fail on a correct
        refit, so the two-arm fixed-K direction test replaces it (C-22, C-23);
        one causal axis per corpus gate (C-57); the magnitude contract (C-97).
      C.0 inputs (2026-11-18, its packet §5.2 and §7.5): this refit is a
      strength candidate, prior +15 to +40. A bounded screening fit
      improved held-out Brier by 2.58% and moved every endgame passer
      term down together, the compensation the mirrored pawn table left;
      the directional screen reads that group and E6's signs before the
      bake.
      Registered by C.2.3 (2026-11-22, C-56): Rarog's natural-termination
      corpus multiplied its checkmates 57 times, inflated the king table,
      grew the tree 12.3% and broke the KBNK floor. Corpus A also ends its
      games naturally, so before the bake the fit report reads three things
      against the seed:
      - the king-safety and king-PST terms' movement;
      - `bench 13` nodes, where growth over 5% is a finding the gate must
        explain;
      - the deterministic endgame floors (KBNK, KQK, KRK, KBBK), which must
        all still pass.
      Corpus A's checkmate share is in its C.2.3 record.
      Registered by C.2.7 (2026-11-23, its audit's §6): the endgame veto
      is `endgame_budget_bracket.py veto` against
      `tools/results/c274/head` at 21,000, 64,000 and 190,000 nodes. A
      position vetoes at two of the three budgets, and an engine anomaly
      at any one. The candidate is measured with `endgame_budget_bracket.py
      run` at the same budgets.
      Registered by C.2.5 (2026-11-23, its packet §4):
      - The tables start from `tools/texel/seed_sf16.py --scale 0.35`,
        from one start. BAS-O12 bounds the start's effect below 2e-5.
      - Arms are compared by realized loss (`--loss --init`), never by one
        stage's model loss.
      - The fit report explains the tables' re-levelling, up to 179 cp.
      In progress 2026-11-23 (BAS-O12, Correction 2): the re-levelling is
      explained, and it raises a registration question.
      - **Explained:**
        - It is not a mobility trade, and the mg pawn is not negative:
          removing one from a middlegame costs 111 to 120 cp fitted, 145
          at the header.
        - In endgames every piece is worth 12% to 35% more, the
          expected response of one frozen K to endgames whose own K is
          2.33 against 2.01.
      - **The question:** the fitted vectors raise the lazy-checkpoint
        share about 27% (C-97; `LAZY_MARGIN` never refit, C-98).
      - **Also open:** `fit.py` cannot pass `--min-delta`. Its default
        schedule (400 epochs at a rate of 1.0) is unvalidated, and
        BAS-O12 needed about 3,000 epochs at 0.3.
        - [x] **C.2.8.1** `[R2]` Register the fit and the gates
          The registration must settle, before any fit runs:
          - **The magnitude contract** (C-97, C-98): how the fit holds or
            prices the endgame re-valuation and the lazy share's rise.
            The starting position:
            - one frozen K, as the protocol has it;
            - `LAZY_MARGIN` unchanged in the candidate, so one causal
              axis;
            - the lazy share and the per-phase piece values read as the
              contract's reads;
            - retries registered: a per-phase-K fit and a lazy-margin
              refit.
          - **The schedule:** `fit.py`'s stage budgets, validated for
            Basilisk with `--min-delta` (8.7.b).
          - **The anchors** for the tables, loose enough to move them.
          - **The gates:** one causal axis each (C-57).
            - The refit against the head.
            - Corpus A against B, conditional on the fits differing
              beyond noise (C.2.4's packet §6).
          - **Before any bake:** the reads registered above (C-56's king
            tree, `bench 13`, the floors, the endgame bracket veto).
          - **Each gate:** its prediction, bracket, cap and stop rule.
          Done 2026-11-23 (`analysis/c281_fit_registration_2026-11-23.md`;
          BAS-O13, BAS-E59, BAS-E60):
          - **Magnitude:** one frozen K, `LAZY_MARGIN` unchanged. The
            contract is read (lazy share, score change by band, piece
            values by phase) and not enforced. Retries, in order: a
            per-phase-K fit, then a lazy-margin refit.
          - **Schedule:**
            - the linear stages run at BAS-O12's validated rate 0.3,
              patience 50, `--min-delta 1e-6`, 20,000 epochs at most;
            - the polish runs at a quarter of the rate;
            - king safety keeps its defaults.
            - Anchors: L2 0, the surface's own only.
          - **K:** fitted once on A's validation at the seed, and frozen
            for both arms.
          - **Gates:**
            - BAS-E59, the A fit against the head: `[0,3]`, 4,000
              pairs, with the bracket veto;
            - BAS-E60, B against A, runs only if B's fit beats A's on B's
              labels by at least 2e-5, with a game-bootstrap interval
              excluding zero.
        - [x] **C.2.8.2** `[I1]` The fit driver to the registered schedule
          The registration's §5, in `tools/texel/fit.py`:
          - `--init FILE`, a seed vector rooted at the header;
          - `--K` to freeze a K;
          - `--min-delta` for the linear and polish stages;
          - per-stage settings;
          - the lazy-checkpoint count in its loss records.
          Also `tools/texel/piece_values.py`, the marginal-value read, with
          tests. The tuner's travel guard stays.
          Done 2026-11-23 (`9640b24`, `3d66c84`; tools only, bench
          unchanged):
          - `fit.py` gains `--init`, `--K` and `--min-delta`. It records
            each stage's settings and the lazy share in every loss.
          - `piece_values.py` reproduces BAS-O12's piece-value read
            exactly. Its 16 tests (`test_piece_values.py`) also cover
            the driver's seed check, stage commands and loss parsing; it
            runs in CI's texel job.
          - **Dry runs** (`tools/results/c282/`):
            - The first stopped at the tuner's travel guard on a
              five-epoch schedule, as designed.
            - The second found a bug: the seed was written without its
              `# root` line, so the bake refused the fitted vector as
              stale. Fixed, with a test.
            - The third ran seed, K, king safety, bake, rebuild and verify
              end to end, and restored the header.
          - **For C.2.8.3's bake:** on fitted weights `test_eval` fails
            the four PST orientation tests, as HANDBOOK step 6 foresees,
            and the pawnless mate-drive test. Their fixtures move in
            their own commits (C-70).
        - [x] **C.2.8.3** `[V]` Fits of A and B and the fit report
          The maintainer's runs. The report reads every registered item
          before any bake.
          - The fits run one after the other, never together: both build
            in `build/fit` and bake into `src/eval_params.h`.
          - B takes A's K from A's `run.json`.
          - **Run 1 returned, 2026-11-23**
            (`analysis/c283_fit_report_2026-11-23.md`, BAS-O13): not
            baked.
            - A's loss is 0.09648, 2.67% below the header's. The floors
              pass. BAS-E60's condition fails.
            - But `fit.py`'s surface froze 242 slots on support counted
              in a 30,000-row sample. Only 4 are rare at full scale. 204
              are PST entries, stranded at the seed while their tables
              re-levelled by up to 215 cp.
            - The registration's Amendment 1 (`R2`) chooses the support
              rule before a re-run. The report recommends counting it on
              the whole train split, with a guard against frozen entries
              in a free-level table.
          - **Amendment 1 recorded, 2026-11-23** (the registration's §6;
            BAS-O13, BAS-E60; reads in `tools/results/c283/amend1/`).
            The maintainer accepted it in full the same day:
            - Support is counted on every row the linear stages read,
              at 200 rows. By count, two slots stay frozen
              (`MobQMg[0]` and `MobQEg[0]`, 10 rows each), and no PST
              entry has under 1,457 rows.
            - A fit stops when a support-frozen slot sits in an
              unanchored table that still has a free member.
            - The rank sample grows to 300,000 rows. At 30,000 it fails
              under the new freeze.
            - Both fits are re-run. BAS-E60's condition is re-read on
              run 2, with a label-specific part added: on run 1 the
              labels' own share was 1.3e-6 of a 2.0e-5 difference.
            - BAS-O13's predictions stand. `bench 13` and the condition
              are restated after run 1.
            - Findings for the mobility cluster and the material
              cluster are in their entries (the registration's §6.7).
            - Next: the tool change to C.2.8.2's driver (§6.5) with its
              dry run on corpus A, then run 2.
          - **The tool change, 2026-11-23** (`9570c36`; §6.5, tools only,
            bench unchanged):
            - The tuner's `--count-support` streams each slot's support
              on `--dump-coeffs`'s rows; `--dump-coeffs` is byte-identical.
            - `surface.py rank` freezes on that count over the linear
              stages' rows. It reads the rank on a 300,000-row sample. It
              fails on a free slot absent from the sample and on a frozen
              slot in a free-level table.
            - `fit.py` records the freeze in `run.json`.
            - Tests fail on each known-bad input, including the old tuner.
            - **Dry run** (`tools/results/c283/amend1/dry/`):
              - Corpus A: all 1,159 counts equal `support_full.json`'s on
                3,547,892 rows. Only `MobQMg[0]` and `MobQEg[0]` freeze,
                1,023 slots stay free, and the rank is 1,013 of 1,013.
              - Cut to 30,000 support rows, it reproduces run 1's 242
                slots and counts. The guard then fails on 155 of them
                (153 non-king PST entries and both `ConnectedRank`) and
                writes no manifest.
              - Corpus B's manifest is A's, byte for byte (`E37D5983…`).
            - Next: run 2, the maintainer's two fits.
          - **Run 2 returned, 2026-11-23**
            (`analysis/c283_run2_report_2026-11-23.md`): every control
            and every Amendment 1 prediction holds, and A's loss is
            0.09612. But A2's baked build converts KR-K 23 of 24 at
            60,000 nodes, so nothing is baked.
          - **Amendment 2 recorded, 2026-11-23** (the registration's §7):
            - A bare king against a queen or rook scores its tier plus
              the winner's ordinary evaluation. So tables fitted on
              other rows are that ending's only mating gradient.
            - The two top tiers take the donor's bare-king form instead:
              frozen material, an edge push and a king pull, with no
              fitted slot.
            - Qualified on the conversion grid (KQ-K and KR-K, 40,000
              to 120,000 nodes, on the repaired head and with A2 baked),
              with no game gate of its own. A2 is not re-fitted.
            - Then the pre-bake reads again, the bake, and C.2.8.4 with
              the repair in both arms.
          - **Amendment 2 done, 2026-11-23:**
            - The repair is `cd4e453`, with its span nit fixed in
              `6be9af7`. The fingerprint is now 4,392,040.
            - BAS-D24: the grid passes, 24/24 for KQ-K and KR-K at every
              budget on both builds, and the ply lists are identical.
            - Two fixtures moved, as the review decided (C-70):
              - the blockade test is scale-free (`2d3622b`);
              - the PeSTO orientation test is retired (`b912051`), with
                orientation now checked at the import in `seed_sf16.py`
                (`7796153`).
            - Over the repair, A2's pre-bake reads all pass: the four
              floors at 60,000 nodes, `test_eval`, `test_endgames`,
              `test_search` and `--verify`. Bench 3,359,329.
            - The review found the fit sound. Three fitted-constant
              findings go to their owners:
              - `Trapped*` on its 0 clamp: the material and pieces
                cluster (C.5 since 2026-11-25), C-48;
              - the three threat terms collapsed to 57: the mobility
                and threats cluster (C.6 since 2026-11-25);
              - `QueenInfiltrationEg` at 186: the material and pieces
                cluster, and first in line if the refit is retried.
            - Baked as `cbc3676`, then reverted as `7f92ec9` while
              C.2.8.4's veto is ruled on (below), and restored on its
              acceptance (`92a4c1a`).
        - [x] **C.2.8.4** `[V]` The registered gates
          Clean-PGO arms under identical conditions, and the maintainer's
          runs. Fit loss explains; only the SPRT decides.
          - **Run 2026-11-23** (launcher `tools/run_c284_gates.py`;
            BAS-E59):
            - The arms: the refit `cbc3676` against the repaired head
              `b912051`.
            - **BAS-E59 accepts H1** at 1,110 games: **+85.2 ± 14.9 Elo**,
              zero faults.
            - **The bracket veto blocks:** 8 new clean-win discards
              against the repaired head, in KBPP-KB, KNN-KP, KP-KP and
              KRP-KR. Conversion is 434/445/458 of 480 against
              443/448/460.
          - **The review ruled** (the registration's §8) that the veto
            binds. The SPRT is not weighed against it, and the refit is
            not accepted on this evidence.
            - §8's B2 read: B2 has 7 vetoes and repeats 3 of A2's 8. A2
              vetoes B2 3 times, and B2 vetoes A2 6 times: "between",
              with no verdict.
            - So acceptance is the maintainer's ruling: keep a +85 Elo
              refit against the veto, or repair the endgames first.
          - **BAS-E61**, the refit against the head before the top-tier
            repair (`901e519`): H1 at 1,164 games, **+74.6 ± 13.3 Elo**.
            The gain holds against either head.
          - **Accepted 2026-11-24 (maintainer):** the refit is kept over
            the bracket veto. The endgame deficit is repaired in its own
            steps as planned (C.7 holds the three families). Done the
            same day:
            - the bake restored (`92a4c1a`) and the tracked surface
              manifest rebuilt for it (`7c1801c`);
            - the fingerprint moved to 3,359,329 (`38487c5`);
            - the PeSTO disclosure retired after the similarity screen
              (`68dc18a`, `analysis/c28_pst_provenance_2026-11-24.md`):
              no table match against any donor, and 4 of 736 entries
              equal to PeSTO's;
            - two fixtures on fitted weights moved (C-70, `5381de1`): the
              WAC floor to 168, and the verdict golden, where KR-KR's
              scale verdict is now wrong 350 times against 397.
          - **WAC reads lower on the refit** at every fixed depth, in about
            the same time: 181/191/212/217 at depths 6 to 9 against the
            head's 186/206/216/226. WAC decides nothing; reported to the
            maintainer, not routed.
          - **Open, not scheduled:** the review recommends giving the
            bracket veto a calibrated tolerance before C.3's gate, since
            two equal fits veto each other 3 and 6 times. The maintainer
            decides whether and where.
    - [x] **C.2.9** `[I1]` Family screen and matched-ablation tools
      Added 2026-11-18 (maintainer, after C.0). Two instruments the
      family order and every cluster read; neither changes a served
      score.
      - **The family screen**, committed: C.0's prototype
        (`tools/results/c0-screen/c0_reanalysis.py` and its dataset
        builder) as a tool with tests. It reads both ways: a donor
        family's rows added to Basilisk's score, and a Basilisk family's
        added to the donor's, by phase band, for both donor evaluations.
        Override and specialised-endgame rows are separated, K is fitted
        per evaluator, and intervals are a bootstrap over games. A
        known-bad input fails it.
      - **The matched evaluation ablation**: one mask that switches the
        same family off in Basilisk's evaluation and in the oracle's own,
        compiled away in a shipped build (PROCESS, *Matched ablation*).
        The meter with a family off on both sides, taken from the meter
        with nothing off, is the Elo of the deficit that family explains,
        at the layer that decides. Every bit is proved live at fixed
        depth before any game, and the release `bench 13` stays
        4,777,412.
      - Families for the mask: space, mobility, threats, king danger with
        shelter and storm, pawn structure, passers, the piece terms.
        C.1's modules are its switch points on Basilisk's side.
      - **The screen, done 2026-11-23** (`2a284cc`):
        - `tools/diag/family_screen.py` (`collect`, `screen`) with
          `test_family_screen.py`, run in CI with the tuner.
        - The tuner gains `--dump-row-lines` for the join.
        - It refuses a misaligned join, a donor table that does not sum,
          and labels that are not results.
        - A 3,000-row smoke on corpus A reads both ways for both donors.
      - **The matched ablation mask, done 2026-11-24:**
        - Basilisk's side is the Ablate flavour, rebuilt from `4d2742f`'s
          build plumbing (`de68d5a`): `EvalAblationMask`, bits in
          `src/eval.h`'s order: 0 space, 1 mobility, 2 threats, 3 king
          danger with shelter and storm, 4 pawn structure, 5 passers,
          6 the piece terms.
          - A bit removes its family wherever it enters the score, the
            lazy checkpoint included. The pawn cache's key carries the
            mask, so no entry answers for another mask; `test_eval`'s
            ablation section fails without it (checked).
          - Never masked: material, the tables, the imbalance, the
            bishop pair (Stockfish's is in its imbalance), the tempo and
            the endgame knowledge.
          - CI builds the flavour and runs `test_uci_protocol` and
            `test_eval` on it.
        - The oracle's side is `tools/oracle/oracle-eval-ablate.patch`
          (`780198e`), applied by `build_oracle.ps1 -ExtraPatch`.
          - The same option sets both evaluations' masks. Stockfish's bit
            drops its family's score and keeps every computation, so the
            attack maps and hash tables stay stock.
          - Basilisk's evaluator is compiled as its Ablate flavour, and
            the option aborts if Basilisk's side refuses the mask.
        - **Proved:**
          - Mask 0 is stock: bench 3,359,329 on the Ablate flavour. The
            oracle benches 1,017,388 with Basilisk's evaluation and
            1,030,221 with Stockfish's, the same as the unpatched oracle
            on the same `src/`.
          - Every bit is live on all three evaluations
            (`ablation_liveness.py --mask eval`, depth 9, 8 positions):
            it changes nodes on all 8 positions. Basilisk standalone:
            ×0.84 to ×1.56. The oracle with Basilisk's evaluation: ×1.02
            to ×1.33. With Stockfish's: ×0.77 to ×1.25.
          - Evidence: `tools/results/c29-mask/`.
        - **The meter's binary:**
          `tools/test_engines/oracle-c29-e56f1e1-evalablate.exe`
          (`CAA8B70B…`, `src/` of `e56f1e1`). Its arms are `Use Basilisk
          HCE` true and false at one `EvalAblationMask`.
          - A family's meter is E(0) − E(mask): the arms at mask 0, less
            the arms with that family's bit set on both.
        - Not exercised: `build_test.ps1 -Flavor Ablate`, whose PGO build
          C.2.10 does not need; the meter runs in the oracle.
    - [x] **C.2.10** `[R3]` Family order from games and screens
      Added 2026-11-18 (maintainer, after C.0): the decision point before
      the first family. On the refitted head it registers, prepares and
      reads:
      - the matched evaluation ablation by family, about 3,000 games a
        family at `3+0.03`, maintainer-run;
      - the family screen both ways;
      - the frontier pair's baseline: the head against Stockfish 16 HCE,
        3,000 games.
      Then it orders the families by the Elo each explains, with the
      screen as the tiebreak for what games cannot measure (under about
      10 Elo), and renumbers C.3 to C.6 if the order changes. A family
      that explains nothing in games and adds nothing in the screen
      closes `NO_CHANGE` without a port (C-110).
      C.0's prior, scored here: mobility and space first, king safety
      second (its packet §7.3). The constraints stay: the phase, the
      endgame king danger and tempo change together, and the endgame
      cluster follows pawns and pieces.
      A second prior, from outside (2026-11-21, Rarog's RAR-O10,
      `analysis/rarog_import_2026-11-21.md` §2.4; a reference loss, not
      Elo):
      - Scored alone against Stockfish 19's expected score on 10,000
        game positions, Basilisk's evaluation on 2026-11-14 read skill
        0.1646, against Stockfish 11's classical evaluation 0.2054 and
        Rarog's head 0.1769.
      - Its moves at 100 ms lose clearly more than Rarog's only with 45
        or more points of non-pawn material.
      - That agrees with C.0's phase 18 to 24.
      **Registered 2026-11-24**
      (`analysis/c210_family_order_2026-11-24.md`; BAS-O14, BAS-M24,
      BAS-E62). No game is played and no screen is read.
      - The meter: E(mask) on the C.2.9 oracle, M(mask) = E(0) − E(mask).
        Eleven reads of 3,000 games on one seed: masks 0, 7, 8, 48, 64,
        127, 2, 1, 4, 16 and 32.
      - Three reads are added to the seven families: the cluster masks 7
        (C.3) and 48 (C.5), and 127 for the families' joint share.
        Clusters are compared by their own reads, never by a sum.
      - The rule, frozen: the present order stands unless a later
        cluster's E is lower than an earlier one's by more than the
        difference's 95% interval, about 15 Elo. The screen breaks a
        tie only when its intervals separate.
      - If the seven families together explain under 40 Elo, the order
        returns to the maintainer before C.3 opens.
      - Known confounds: mobility's meter carries piece-value level, and
        Basilisk's arm gains speed under a mask. Both raise a meter.
      - Predicted: E(0) +160, the frontier pair −140, C.3's meter +55
        and the largest (0.7), mobility's above space's (0.75).
      - Owed: the launcher `tools/run_c210_reads.py` and the head's
        build (implementation), then the games (maintainer), about nine
        hours, and the screen.
      **The screen, read 2026-11-24** (BAS-E62; the packet's §8.1):
      - On the refitted head the donor's space adds 3.4 and its
        mobility 2.1 at phase 18–24, both including zero. BAS-E58
        read 47.0 and 29.6 on the 1.11.0 head.
      - King safety is the largest donor gain: 16.2 at phase 18–24,
        29.4 at 10–17, 12.1 over all rows, clear of space and mobility.
      - So the tiebreak points at C.4, and C-110's static half holds
        for space, mobility and pawn structure. The games decide.
      - Three of four screen predictions missed. A control with the
        header before the refit is owed.
      - Prepared 2026-11-24: `tools/run_c210_reads.py`,
        `tools/diag/c210_table.py` and the head's build. The games
        are the maintainer's.
      **The screen's control, 2026-11-24** (BAS-E62's CONTROL; the
      packet's §8.2 and §9):
      - The read above is of corpus A only. On C.0's gate-game rows the
        donor's space adds 40.4 [32.7, 49.1] to the head's score at
        phase 18–24 (50.8 before the refit), and mobility 13.4 (29.6).
      - On corpus A's rows space read 5.7 before the refit too. The
        refit did not remove it; the sample never held it.
      - Amendment 1, before any game: the screen breaks a tie only when
        both samples agree, and C-110's static half needs both. On C.3
        against C.4 they disagree, so a tie in games keeps C.3 first.
      **Closed 2026-11-25** (BAS-O14, BAS-M24; the packet's §10 to §12).
      Twelve reads of 3,000 games, no fault and no time loss.
      - In one search the donor's evaluation leads Basilisk's by +146.2
        [+137.5, +155.1]. The head trails Stockfish 16 HCE by 120.0
        [111.0, 129.2]; 1.11.0 trailed by 193 (BAS-M18).
      - Cluster meters: pawns and passers +94.9, king +43.1, piece
        terms −37.7, mobility, space and threats −52.0, each ± 13.
      - Single meters: passers +125.4, king +43.1, space −2.1, threats
        −9.9, pawn structure −33.2, piece terms −37.7, mobility −46.0.
      - All seven together: +162.8 ± 13.9. The unmasked remainder holds
        no deficit (E(127) −16.6, flagged for speed). The singles sum
        to +40, so a meter ranks and does not size a port.
      - The rule, applied: pawns and passers move ahead of king safety
        by 51.8 ± 14.2 and both ahead of the rest. The piece terms move
        ahead of mobility, space and threats by 14.2 against an
        interval of 14.1.
      - **The order: pawns and passers, king safety, material and
        pieces, mobility and space.** C.3, C.5 and C.6 are renumbered
        (HISTORY); C.4 keeps its number.
      - C-110 closes the donor's queen terms. No whole family meets it.
      - C.0's prior is refuted: mobility and space are last, and the
        screen's leading family reads −2.1 ± 12.5 in games.
      - Scored: 5 of 12 reads inside their 80% bands; all four ranked
        predictions missed.
- [x] **C.3** Evaluation rebuilt whole in the donor's form
  Decided 2026-11-25 (maintainer, after C.2.10): the evaluation is
  rebuilt as one unit in classical Stockfish's form, as Phase B rebuilt
  the search, and not family by family. The king-safety, material and
  mobility clusters (C.4, C.5 and C.6 until then) are built here as
  parts of it. They were retired on 2026-11-25; their entries, with
  their inputs, are in HISTORY (*Retired and renumbered in Phase C*).
  Amended the same day (maintainer): a transplant read comes first
  (C.3.1, BAS-O15). If the donor's passers and king safety on
  Basilisk's own base come within 30 Elo of the donor's whole
  evaluation, only those two are ported and the other families stay
  Basilisk's.
  Read 2026-11-25 (BAS-O15): the instrument's control failed, so the
  reads show nothing about a two-family port, and the rebuild stays
  whole.
  Why:
  - The donor's lead belongs to the whole. All seven families together
    explain +162.8, the single meters sum to +39.6, and five of seven
    read zero or below alone (BAS-O14).
  - The screen did not rank the families as games did: space led it
    on gate games and reads −2.1 in play (BAS-E62, BAS-O14).
    Corrected 2026-11-25: an earlier line here said results cannot
    see the donor's lead. That holds only with one K over all rows.
    With K linear in the phase `9587eeeb`'s score predicts better
    than Basilisk's by 44.3e-4 nats on gate games and 43.7e-4 on
    corpus A (`analysis/c31_transplant_2026-11-25.md` §10).
  - The families are coupled through the tables. Basilisk's endgame
    pawn table pays up to 270 on the seventh rank, so a passer port
    beside it has its credit split again by the fit.
  - A whole port has the strongest check there is: its value equal to
    the reference's on a fixture of game positions, before any value
    moves.
  - A prior, from Rarog (its RAR-O13 and its E.4.0 packet, read at
    `a8c116e` on the maintainer's request): `sf_16`'s evaluation in
    Rarog's own search read +80.3 ± 10.8 at equal nodes and +68.8 ± 10.4
    on the clock, `sf_11`'s +74.4 ± 10.6, and Rarog rebuilds whole.
  Not played: the donor's evaluation in Basilisk's own search. The
  port's first read, at converted seed values, gives that number
  (C.3.4), so no separate instrument is built for it.
  Settled 2026-11-25 (maintainer, on `analysis/c31_rebuild_2026-11-25.md`):
  - the reference is `9587eeeb`'s evaluation (the phase's preamble);
  - the fit is static, on Basilisk's own games, in two arms: one K,
    and K by phase. Each is read against the seed arm (C.3.4);
  - Basilisk keeps its endgame layer and rule-50 curve from the
    start;
  - the README's acknowledgements name the form at the flip, and the
    constants no static fit prices stay disclosed until the SPSA leaf
    fits them.
  The maintainer's directions (2026-11-25):
  - Ideas and forms may come from the donor. Every value and constant
    that ships is fitted as Basilisk's own. The donor's values appear
    only in a diagnostic arm.
  - Basilisk's own forms return where they give strength, each on its
    own read (C.3.6). Mobility, pawn structure and the piece terms
    read above the donor's in BAS-O14.
  **Pawns and passers, the first family by C.2.10's order:**
  Passer king proximity, blocker ownership, path safety, unstoppable and
  rook-behind conditions; structure conditionality (doubled, isolated,
  backward, connected, levers); refit; gate. The dispositions of the archived
  6.3 passer study are its prior.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - A rear doubled passer scores as a full passer (C-11); the opposed and
    backward definitions (C-12); supported and phalanx share one table (C-16);
    passer priors (C-117); if an unstoppable-passer rule is added, avoid
    Rarog's off-by-one (C-45).
  Code audit inputs (2026-10-27 second pass, §6.3):
  - D2, a definitional repair: `passed_path_safe_eg` (9 × rank,
    `eval.cpp:1740-1745`) is not gated on an empty stop square as the
    free and safe terms are (`:1155`), so a blockaded passer with an
    undefended blockader is paid for a "safe path":
    `8/3n4/3P4/8/8/8/k7/4K3 w - - 0 1` reads +45 eg for a pawn that
    cannot move; the donor pays nothing (`:702`).
  - E4: rank is carried five times — the PeSTO pawn eg table (about
    +110 on the seventh), `passed_eg[r]`, and the free, safe and path
    terms, each linear in rank, with free and safe firing together on
    most endgame passers: collinear coordinates for C.2.1's manifest.
    The king-to-block step (19) is the same on rank 2 as on rank 7
    (C-117: the donor weights it by rank); free and safe sit before the
    lazy cut, proximity and path after it (C-6).
  - Absent: the donor's weak lever (eg 56) and passed file; a
    lever-based candidate passer (C-117).
  It was C.5 until 2026-11-25, and C.6 until 2026-11-05.
  C.2.10 inputs (2026-11-25, BAS-O14; the packet's §10 to §12):
  - With the passer terms removed from both evaluations the donor's
    lead falls from +146.2 to +20.9: a meter of +125.4 ± 12.9. Pawn
    structure reads −33.2 ± 13.1, and the two together +94.9 ± 13.4.
  - So the deficit is the passers'. It is not in the structure terms,
    which are worth more to Basilisk than the donor's are to the donor.
  - A meter is the difference of what each family is worth to its own
    evaluation; it does not size a port. Bit 5 leaves the tables in,
    and Basilisk's endgame pawn table pays 152 to 270 on the seventh
    rank and 63 to 186 on the sixth (E4 above), so part of its passer
    value survives the mask.
  - Static, on corpus A's validation rows, after the fact
    (`tools/results/c210-close/own_ablation.py`): removing its own
    passer terms costs the donor 379.9 and Basilisk 103.1 (1e-4 nats),
    while the donor's term adds 5.4 to Basilisk's whole score, and 14.0
    at phase 0–9 (BAS-E62).
  - Three readings stay open: the donor's form is worth more;
    Basilisk's passer value sits in a table that cannot see a blocker
    or a king; or Basilisk's own terms cost it in play. The rebuild
    takes the donor's form and its tables together, so it does not wait
    on them.
    - [x] **C.3.1** `[R3]` Rebuild research and handoff
      It opens with the transplant read (BAS-O15,
      `analysis/c31_transplant_2026-11-25.md`, registered 2026-11-25):
      the donor's passers and king safety on Basilisk's own base, in
      the oracle, against Basilisk's evaluation and against the
      donor's. The instrument and launcher are implementation's; the
      three reads are the maintainer's.
      Then the packet, for the whole rebuild or for the two families:
      - the reference evaluation and its scope: terms, tables,
        imbalance, winnable, scale factors, the lazy cut and tempo;
      - the scale conversion, and the known-win and mate tiers;
      - the parity fixture;
      - what Basilisk keeps;
      - the fit's method and the gate's registration.
      It proposes the PLAN edits that retire C.4 to C.6 and resize C.7,
      for the maintainer's sign-off. It ends in a frozen handoff.
      Handoff frozen 2026-11-25: `analysis/c31_rebuild_2026-11-25.md`.
      The packet's §13 was signed and applied on 2026-11-25: the
      reference, the retirements and the renumbering, the endgame
      scaling leaf and the SPSA leaf's scope.
      **Closed 2026-11-25** (BAS-O15; the transplant packet's result,
      the rebuild packet's Amendments 1 and 2).
      - The transplant, 3,000 games a read, no fault: its gain over
        Basilisk's evaluation −1.6 [−10.7, +7.5]; the donor's over it
        +122.1 [+113.1, +131.3]; the donor's over the control, all
        seven families transplanted, +172.9 [+162.8, +183.4].
      - The control failed and the instrument's falsifier fired, so
        the reads show nothing about a two-family port. All three
        predictions missed.
      - The rebuild stays whole on the maintainer's decision and
        BAS-O14. C.3.2's handoff is frozen.
    - [x] **C.3.2** `[I2]` The port behind the switch, at parity
      Stage 4: the whole evaluation behind one switch, in Basilisk's own
      structure, equal to the reference on the fixture before any value
      changes. The off arm stays at the accepted fingerprint at every
      commit.
      Handoff (2026-11-25): `analysis/c31_rebuild_2026-11-25.md` §5
      to §10. The reference is `9587eeeb`'s evaluation; Basilisk
      keeps its endgame layer and rule-50 curve; parity is exact
      integers against a new oracle reference command; the work
      lands in eight tickets, the tuner's model of the new arm last.
      **Closed 2026-11-25** (the rebuild packet's *Implementation
      record*; Amendments 1 and 3 to 6 rule its three returns):
      - `EVAL_REBUILD` compiles `src/eval_rb*.h`. The off arm stays at
        `bench 13` = 3,359,329 at every commit; the new arm, at the
        seed and S = 620, reads 3,717,775. Both arms pass all 59
        suites, and 58 of 58 under the sanitizers.
      - At the seed, 35 fields equal the reference on the 13,217-row
        fixture, wherever they are compared; 91.7% of its rows are
        layer-silent.
      - The tuner's model is exact on corpus A's validation rows, and
        the played hash equals the served hash. S is set by §7: K
        2.0027 against the accepted 2.0043. The surface has 1,262
        free linear slots and 59 knobs, and `rank` is full.
      - An oracle built from the new arm reads its value exactly.
    - [x] **C.3.3** `[R2]` Independent review
      A separate session rebuilds both arms, reproduces the fingerprints
      and the donor fixture, and checks the code against the handoff
      clause by clause. Its acceptance is recorded before the refit.
      **Closed 2026-11-25** (the rebuild packet's *Review*): accepted,
      with named follow-ups. No defect in either arm's engine code.
      - From a clean clone both arms reproduce: `bench 13` 3,359,329
        and 3,717,775, 59 of 59 suites each, the fixture's hash from
        the pinned producer, parity and its failure on one changed
        seed, `--verify` and the hashes on corpus A's validation
        rows, and the surface check.
      - The new arm is the packet's §6 as amended, clause by clause,
        and its families are the reference's. The off arm's changes
        are behaviour-neutral.
      - The record's played hash was the one at S = 628. At S = 620
        it is e87063a94a5a10bc, equal to the served hash.
      - Follow-ups, none before the seed read:
        - the structure constants and S are outside the surface
          manifest, so C.3.5's audit and C.6 take them from the
          record;
        - the fixture reaches the clamp on no row;
        - the Diag counters of the pawn cache, the lazy exits and the
          clamp report nothing on the new arm, and the knobs' bounds
          are implementation's: both are C.3.4's to settle.
    - [x] **C.3.4** `[I2]` Seed-value read and fit
      The port at converted seed values against the head, with its speed
      and tree reads: the donor's evaluation in Basilisk's own search.
      Then the fit by C.3.1's method, the fitted-constant analysis, the
      bake and the PGO builds; the lazy margin block (C-98); the gate
      prepared and dry-run.
      Registered 2026-11-25 (the packet's §11): the seed read is
      BAS-M25, +85 predicted, and below +30 the leaf returns to
      research before any fit. The fit has two arms, one K and K by
      phase, each read against the seed arm; they are registered
      here before any fitted game.
      Added 2026-11-25 (maintainer, after C.3.3's review; the rebuild
      packet's Amendment 7). The class rose from `V` to `I2`: the
      leaf now holds an engine ticket and a tuner mode.
      - Preparation, before any read: the new arm's diagnostics
        (the pawn cache's counters, the audit of both lazy exits,
        the endgame census, the board trace's scope, the clamp
        count printed and reset) and a constructed-position test of
        the clamp. Behaviour-neutral: both arms' `bench 13` exact.
      - Beside the seed read, the oracle check (BAS-O16): the
        donor's evaluation against the rebuilt one in `9587eeeb`'s
        search, 3,000 games; +15 predicted, and above +50 the port
        is suspect in play.
      - The pooled NPS read needs an idle machine: the builds are
        prepared and the maintainer is asked first.
      - At the fit's registration research reviews the knobs'
        bounds. A knob that ends on a bound is widened and the fit
        repeated.
      - At the bake each table's mean moves into its material
        slot. The function does not change, and the material values
        that ship are the fit's own.
      Done 2026-11-26 (`5128e6e`, `0374cfd`, `4a9c07d`; `analysis/c31_rebuild_2026-11-25.md`):
      - **Seed reads:** `BAS-M25` **+99.8 [+91.5, +108.3]** (3,000 games,
        pooled NPS −4.47%, tree −2.07% nodes, 0 faults); `BAS-O16`
        +42.4 [+35.1, +49.7] in `9587eeeb`'s search (< +50 return line).
      - **Static fits (`BAS-O17` Run 2, widened knob bounds):** zero
        artificial bound hits on both arms (`one-k` −3.58%, `k-phase`
        −2.03%, `k-phase` lower in every phase band); `24/24`
        conversion floors on both.
      - **Paired fit reads (2,000 games, seed `210006`):** `BAS-E63`
        (`one-k`) **−25.8 [−35.7, −15.9]** rejected; `BAS-E64`
        (`k-phase`) **−9.6 [−19.6, +0.4]** accepted (clears `>= −10`).
      - **Bake & verification:** `k-phase` Run 2 baked into
        `src/eval_rb_params.h` (`5128e6e`; 59/59 CTest on both
        `EVAL_REBUILD=OFF` `3,359,329` and `ON` `3,880,333`; `24/24`
        conversion floors); C-98 lazy audit on `validation.csv` exact
        (37,725 fires, 4 sign flips, 764 crossings, margins held); PGO
        gate binaries (`0374cfd`) and `tools/run_c35_gate.py` (`4a9c07d`;
        `BAS-E65`, `BAS-M26`, `BAS-M27`) dry-run cleanly.
    - [x] **C.3.5** `[V]` Gate, frontier pair and close
      Stages 6 to 8: the maintainer-run SPRT with its `10+0.1` and NPS
      reads (C-99), an equal-node companion if an equal-time gate fails
      (C-95), then the frontier pair, the flip and the ledger rows. The
      bracket and the falsifier are C.3.1's registration.
      At the flip the README's acknowledgements name the evaluation's
      form, and the close lists every slot shipped at its seed value
      (the packet's §8 and §13).
      Added 2026-11-25 (after C.3.3's review): that list covers the
      structure constants too, which are bare numbers in the source.
      They are taken from a committed inventory that a check holds
      to the source.
      Done 2026-11-26 (`e60aa45`, `7eb0047`; `analysis/c31_rebuild_2026-11-25.md`):
      - **Gate (`BAS-E65`, `0374cfd`):** SPRT `[0,3]` (`3+0.03`, seed
        `350001`) accepted H1 at `1,034` games (`517` pairs; `18`
        post-terminal pairs kept outside sample), `LLR = +2.953`,
        **+85.3 [+71.9, +99.0]** (`nElo +138.9 +/- 21.2`, `434-415-185`,
        `0` faults). C.2.7 endgame bracket veto (`21k/64k/190k` of 480):
        candidate **`441 / 448 / 457`** vs base **`434 / 445 / 458`**
        (`7` discards vs base, `5` vs `c274/head`, 0 rule-50/anomaly/malformed);
        the veto binds, and the maintainer ruled on 2026-11-26 to accept
        the candidate over it, as at BAS-E59; the vetoed endings go to
        C.4 (BAS-E65).
      - **LTC & frontier (`BAS-M26`, `BAS-M27`):** `10+0.1` (`1,000` games)
        **+95.1 [+82.3, +108.1]** (`425-417-158`, `0` faults); frontier vs
        Stockfish 16 HCE (`3+0.03`, `3,000` games) **−39.8 [−48.0, −31.6]**
        (`737-1184-1079`, `44.3%`, `0` faults), closing `80.2 Elo` of
        BAS-M24's gap.
      - **Flip, CI & audit:** `EVAL_REBUILD` flipped to default `ON` in
        `CMakeLists.txt` (`e60aa45`; `59/59` CTest on both `ON` `3,880,333`
        and `OFF` `3,359,329`). Five CI Python tests updated so all 12 pass
        on both arms; `tools/diag/rb_structure_constants.tsv` (`44` constants)
        and `tools/diag/check_rb_constants.py` wired into CI (`7eb0047`);
        `README.md`, `AGENTS.md`, `GUIDE.md`, `docs/DESIGN.md`, and the
        complete own-values audit (`156/1,450` equal to seed: `119` fixed,
        `16` support-frozen, `18` free linear, `3` free knobs) recorded.
      - **The retired evaluation removed** (maintainer, 2026-11-26;
        `e58d51f`, `ab0c141`): the `EVAL_REBUILD` switch, the old
        evaluation's seven family headers, its suite and its verdict golden
        file. Behaviour-neutral: `bench 13` 3,880,333 on the release, tune,
        diagnostic and ablation builds, 59/59 CTest, the played hash
        fa8739a3fc205e63 and the tuner's `--verify` unchanged. The fit tools
        now default to `src/eval_rb_params.h` and `surface_rebuild_v1.tsv`.
        C.3.6 takes the displaced forms from `99e6353`, the last commit that
        compiles them.
      - **NPS (BAS-E65, C-99):** pooled, four PGO builds an arm, the
        shipped evaluation at `ab0c141` against the head at `99e6353`:
        **−3.88% [−4.65%, −3.10%]**, inside the predicted band (BAS-M25's
        seed read was −4.47%).
    - [x] **C.3.6** Basilisk's own forms read back in
      Added 2026-11-25 (maintainer). After the gate, each Basilisk
      form the port displaced is read against the donor's on the
      accepted port, behind its switch: one registered read each,
      both arms fitted, since a read on one fit favours the form the
      fit was made with. A form that gains returns. One that does not
      stays out with a retry trigger. C.3.1's handoff lists the forms.
      The list is the packet's §14. The retired clusters' audit inputs
      (HISTORY) are re-read only for a form that returns.
      Split 2026-11-26 (maintainer, on C.3.6.1's recommendation): a
      static screen of every form first, then a `[0,3]` SPRT for each
      form that passes. The packet is `analysis/c36_own_forms_2026-11-26.md`.
        - [x] **C.3.6.1** `[R2]` Inventory, screen design and registration
          **Closed 2026-11-26.** The forms compared at `99e6353`
          against the shipped evaluation (the packet's §2 and §4):
          - §14's order came from BAS-O14's meters, which measure what a
            family is worth to its own evaluation, not what Basilisk's
            form would add to the donor's. No item has a prior from them.
          - Mobility has almost nothing left: the same tables, own values
            since C.3.4, and the same area apart from the pinned set.
          - Twenty forms are read, one bit each: thirteen replace a donor
            form, seven are added beside it. The rest are the same form or
            contained in the donor's, each listed with its reason.
          - The screen, BAS-O18: each form fitted by C.3.4's method
            against a null refit of the shipped vector, at C.3.4's frozen
            K, two positive controls first. A form passes at a validation
            gain of 2.0e-5 or more with its bootstrap over games above 0.
          - Passing forms take SPRTs one at a time, largest gain first,
            each against the evaluation then shipped and re-screened
            after any acceptance.
        - [x] **C.3.6.2** `[I2]` The forms behind one switch, and the screen's tools
          The packet's §8: `EVAL_OWN_FORMS`, a bit mask in §4's order,
          default 0. Mask 0 keeps `bench 13` 3,880,333 and the played
          hash at every commit. Each bit is modelled exactly by the
          tuner and is colour symmetric, and an added bit at seed 0 is
          the shipped evaluation. Then the screen tool and the frozen
          launcher for BAS-O18's 24 arms, in Python, dry-run.
          **Closed 2026-11-26** (`17d6d66`, `ea2834c`, `05568ce`,
          `a270c05`, `b2009cc`, `7566d9e`):
          - Nineteen forms behind `EVAL_OWN_FORMS`, each with its own
            slots, appended after `Tempo`. Bit 15 is reserved
            (R5: `ROOK_SEVENTH` is the 64-square rook table's seventh
            rank), and a mask that sets it fails to compile.
          - Mask 0: `bench 13` 3,880,333, played hash fa8739a3fc205e63,
            59/59 CTest, `--verify` exact on 197,277 rows, CI's Python
            tests green.
          - Every bit alone (`run_c36_screen.py check`): `--verify`
            exact; the six added forms serve mask 0's bench and hash at
            seed 0 and move it at a nonzero value; `test_eval` passes
            at every mask but the opposite-bishop arm's ruled failure
            (the classical arm's parity coverage).
          - The tuner models the piece-count phase and the middlegame
            tempo; the surface classes slots by mask; `fit.py` gained
            `--own-forms`, `--no-bake` and `--fix-groups`;
            `form_screen.py` reproduces the tuner's loss to 2e-10.
        - [x] **C.3.6.3** `[R2]` Independent review
          A separate session reproduces mask 0, every bit's seed
          identity and `--verify`, and checks each form against the
          packet's §4 and `99e6353`'s code. Its acceptance is recorded
          before the screen runs.
          **Accepted 2026-11-26** by research in a separate session, at
          `f011260`. Reproduced from its own clone:
          - mask 0 at `bench 13` 3,880,333 and played hash
            fa8739a3fc205e63; every bit's bench, `--verify` on 197,277
            rows and played hash, equal to the implementer's on all 20
            masks;
          - the six added forms identical to mask 0 at seed 0, and live
            at a nonzero value;
          - `test_eval` at every mask, with the opposite-bishop arm's
            single ruled failure;
          - the release build's served hash equal to the tuner's played
            hash at every mask;
          - colour symmetry at nonzero values: 0 of 197,277 rows
            asymmetric at every mask.
          Each form was read against `99e6353` and R1 to R5. Rulings:
          R5 (`ROOK_SEVENTH` withdrawn); the opposite-bishop arm's
          parity-coverage failure expected; the lazy census's
          precondition fixed in `b2009cc`; R6 (`PAWN_THREAT` and
          `TRAPPED_BISHOP` barely active on quiet rows).
        - [x] **C.3.6.4** `[V]` The screens and the first refit
          Amended 2026-11-26 (the packet's Amendment 1; maintainer):
          C.5.2's first cycle is pulled forward. Corpus C, corpus A's
          recipe with the shipped engine; BAS-O18 on corpus A; the refit
          R on corpus C (BAS-O19); BAS-O18's arms again on C from R
          (BAS-O20). All fits end before any game.
          Reviewed 2026-11-27 (research; the packet's Amendment 2): the
          three readings stand. For the close:
          - R8 froze 59 knobs, 36 of them the material imbalance;
          - the null N2 passed the registered fallback at 9.68e-6;
          - the index lines of BAS-O18, BAS-O19 and BAS-O20 still read
            "registered".
          **Closed 2026-11-27** (`704b957`, `879863a`, `1f07c8e`; BAS-O18,
          BAS-O19, BAS-O20):
          - **Corpus C** (BAS-O19): corpus A's recipe with the shipped
            PGO PEXT build, ten slices of 100,000 games, 0 faults. Its
            audit has A's kind, its validation starts equal A's, and
            `--verify` is exact on all 197,304 validation rows.
          - **The screen on A** (BAS-O18, label `A3`: R8's
            `linear,polish` from the shipped vector). Gate 1 3.59e-6
            against 1.0e-5; both controls above δ. One marginal pass,
            b00 `OWN_PHASE` +5.78e-5 [+1.4e-7, +1.19e-4]. Before R8 the
            null N2 had passed the registered fallback at 9.68e-6.
          - **The refit R** (BAS-O19): 1,176 linear slots and the nine
            material values moved; loss on C's validation −1.19e-4
            (−0.134%); piece values within ±3% in every band; no fitted
            knob on a bound; played hash fb1ed67763bb0dac through the
            bake; `bench 13` 3,525,148 (`1f07c8e`). R8 froze 59 knobs:
            22 of king danger, 36 of the material imbalance and
            `SpaceWeight`.
          - **The screen on C** (BAS-O20, from R). Gate 1 0; both
            controls above δ_C 1.915e-5. One marginal pass, b12
            `PAWN_CLASS` +4.10e-5 [+3.4e-6, +8.1e-5], which reads
            −3.07e-5 on A. Neither pass repeats on the other corpus
            (pooled z 0.1 for b12, 1.1 for b00).
          - **Calibration:** one pass on each corpus against three of
            nineteen predicted, inside the 80% band; the largest Δ came
            from a replacing form, a miss of the 0.6.
        - [x] **C.3.6.5** `[V]` The refit's read, the cluster read and close
          Amended 2026-11-26 (maintainer: "One cluster SPRT is ok"): the
          refit's SPRT (BAS-E66, cap 10,000 pairs), then one SPRT for the
          forms (BAS-E67, cap 20,000 pairs) on the base it fixes: arm P,
          or the best single form. For this run H1 alone keeps a
          candidate, bar a hard failure, which returns to research; the bracket is
          recorded and its positions go to C.4. Every form ends returned, unresolved or out with its
          retry trigger.
          Reviewed 2026-11-27 (research; the packet's Amendment 2):
          - BAS-E66 was killed from outside at 2,772 games and resumed
            from its checkpoint. Its entry's run note explains the one
            `EngineCrash` record.
          - The branch head carries R's values (`bench 13` 3,525,148)
            while GUIDE declares 3,880,333. H1 moves the declaration;
            anything else reverts `1f07c8e`.
          - R loses at phases 0 and 1 and gains everywhere else, so
            the bracket is expected to fire.
          - BAS-E67 was withdrawn by the maintainer on 2026-11-27, before
            any game (its entry). No form returns.
          - BAS-E66 read H1 at 2,581 pairs. Its bracket, its record and
            the declaration of the fingerprint are what this leaf still
            owes.
          - With every form out, the `EVAL_OWN_FORMS` switch, its forms
            and their 44 slots leave at the close, behaviour-neutral
            (the maintainer's rule of 2026-11-26 for an arm no step
            removes). A later read takes a form from the last commit
            that compiles it, named in the close.
          - Two added forms repeat on both corpora below δ,
            `ROOK_CLOSED_FILE` and `ISLANDS`. The close records them
            with the forms' routing.
          **Closed 2026-11-27** (BAS-E66, BAS-E67; the packet's
          Amendments 1 and 2):
          - **The refit is kept.** BAS-E66: H1 at 5,162 games (2,581
            pairs), LLR +2.97, **+14.3 Elo [+8.8, +19.8]**, a
            first-crossing estimate, 0 faults. The bracket at 21k, 64k
            and 190k nodes: candidate 443 / 448 / 457 of 480, base
            441 / 448 / 457. No hard failure. The two-of-three rule fires
            once, a clean-win discard at KR-KN/EG0350, which goes to C.4
            with the fifteen single-budget discards the entry lists.
            Under the run's ruling the veto does not hold R. The bench
            fingerprint is now 3,525,148 (`1f07c8e`), and corpus C is the
            base.
          - **No form returns.** BAS-E67 was withdrawn before any game,
            so no form was read in games. Every form is out:
            - *Worse than the shipped form on both corpora:* `OCB`,
              `TEMPO`, `OUTPOST`, `BAD_BISHOP` and `MINOR_BEHIND_PAWN`.
              The donor's form carries more.
            - *Failed both screens without a clear sign:* `SPACE`,
              `MOBILITY`, `KING_ZONE` (with the king-safety knobs frozen
              by R8, the form it touches most), `ROOK_QUEEN_FILE`,
              `QUEEN_INFILTRATION`, `MAJORITY`, `CONNECTED_ROOKS` and
              `ROOK_BEHIND_PASSER` (+1.90e-5 on A, partly the stop rule's
              doing, and +2.05e-6 on C). Retry: a fit by games (C.6) that
              takes in the slot, the packet's §9.
            - *A marginal pass that did not repeat:* `PHASE` passed on A
              and read −1.03e-5 on C, the base's screen; `PAWN_CLASS`
              passed on C and read −3.07e-5 on A (pooled z 0.1), and its
              SPRT was withdrawn, so it was not read in games. Two such
              passes in 38 reads come by chance about one time in four.
            - *Small and positive on both corpora, below δ each time:*
              `ROOK_CLOSED_FILE` (−30/−3 on A, −29/−8 on C, mg/eg units)
              and `ISLANDS` (+2/+21 and −3/+19); their gain is the
              form's own, not the stop rule's. If a forms read is wanted
              later, these two together are the better-supported
              candidate, under their own registration.
            - *Not readable by this screen* (R6): `PAWN_THREAT` (active
              on 3.6% of rows) and `TRAPPED_BISHOP` (0.06%). Their
              retry is a read at the search's leaves, which C.5.1.1
              plans for threats.
            - `ROOK_SEVENTH` was withdrawn before any read (R5): it is
              contained in the 64-square rook table. Its conditioned
              form is C.5.1.1's Candidate C.
            - Every form that waits goes to Phase H, whose triage reads
              against the network head, so in practice this closes them.
          - **The switch removed** (`8ee292d` engine, `bf7b636` tools;
            the maintainer's rule of 2026-11-26). `EVAL_OWN_FORMS`, the 19
            forms and their 44 slots are gone, and the registry is 1,450
            slots again; `run_c36_screen.py` went with them, and
            `form_screen.py`, `--no-bake` and `--fix-groups` stay.
            Behaviour-neutral: `bench 13` 3,525,148 on the release, tune,
            diagnostic and ablation builds; 59/59 CTest; `--verify` exact
            and the played hash fb1ed67763bb0dac on corpus C's
            validation, as at the head before; CI's Python tests,
            `check_rb_constants.py` and the roadmap, citation and rules
            checks pass. No NPS read was taken. **`1bb866f` is the last
            commit that compiles the forms**; a later read takes a form
            from it.
          - The tracked surface manifest's seeds were still C.3.4's after
            R's bake, which failed `test_surface`; `f0ccd19` rebuilt them
            (the seed column alone, 1,185 slots).
- [x] **C.4** Residual investigation and the speed pass
  Formed 2026-11-28 (maintainer, at C.4.1's close) from the residual
  investigation and the speed pass, which were C.5.1.1 and C.5.3 to
  C.5.5 and now run before the endgame cluster. The number was the
  endgame cluster's until then; HISTORY has the map.
  The residual is investigated before the closing fits because the phase
  ends on its meters (maintainer, 2026-11-18, after C.0). The
  investigation found the frontier deficit to be throughput, so the speed
  pass follows it at once.
  C.4.5 was added on 2026-11-30 (maintainer, on the Rarog import of that
  day): the two thirds of the node gap the pass does not reach are split
  beside Stockfish 16's before the endgame cluster.
    - [x] **C.4.1** `[R3]` Residual investigation
      After the family clusters, and since 2026-11-27 (maintainer)
      before the endgame cluster. It was C.5.1.1 until 2026-11-28 and
      C.5.1 until 2026-11-26. Its records below are dated and keep the
      numbering of their day: there C.5.1.1 is this leaf, C.5.3 the
      speed research (now C.4.2), C.4 the endgame cluster (now C.5), C.6
      the SPSA step (now C.7) and C.7 the joint refit (now C.8).
      It re-reads the same-search meter on a fresh
      oracle build, the matched ablation by family, the family screen both
      ways and the frontier pair, and reads C.2.2's H-distribution
      result beside them. Its questions:
      - how much of 217.3 is left, and in which family and phase;
      - whether what is left is evaluation at all: speed (C.5.3),
        the search's margins on the new evaluation (C.7), or
        positions a search visits and a game does not (the corpus);
      - which donor forms were screened out and are worth a
        game-level read now, threats first: they have no static case
        and were never measured in play;
      - what information of Basilisk's own a concept residual screen
        (TE-1) can still name.
      It ends by opening further clusters as leaves of C.5.1, from
      C.5.1.2 on and ahead of the refit cycles, each with its
      handoff, or by closing the family work. Stop rule: two
      consecutive units under +5 at their gates, or a frontier pair
      whose interval includes zero. A unit expected under 5 Elo goes
      to Phase H.
      Rarog priors, 2026-11-26 (`analysis/rarog_import_2026-11-26.md`
      §5 to §7), ideas this investigation researches and then opens
      as clusters, routes or drops:
      - Candidate D: a bonus to the attacker for each of a side's
        pieces attacked by a lesser piece beyond the first, since one
        move saves one piece. Unmeasured; 0.3% of quiet rows cannot
        judge it. Its read is the search's own leaves: how often two
        or more occur where the static evaluation decides a node, and
        that evaluation's error against a deeper search there, with
        and without the term. Dropped on negligible activation or an
        error that does not fall.
      - Candidate C: an endgame-only bonus for a rook on its seventh
        while an enemy pawn is on that rank or the enemy king on its
        back rank. On `sf_16` −0.015% held-out cross-entropy, the
        condition unresolved against a plain rook on the seventh.
        Small: the note reads it inside a sweep.
      - Screened without gain on Rarog's instrument, and not
        re-proposed without a new reason: rook mobility counted
        through pieces, an offset per uneven piece configuration, a
        multiplier for each of 52 piece configurations.
      **First stage prepared 2026-11-27**
      (`analysis/c511_residual_2026-11-27.md`; BAS-O21, BAS-M31;
      `tools/run_c511_reads.py`). The leaf stays open for the
      maintainer's runs.
      - The second question is read first, because it prices the
        others. By PROCESS's conversion the frontier pair's 1.388
        times the nodes a second is 28 to 69 Elo of a 39.8 deficit,
        and the oracle's 1.129 is 10 to 25 of BAS-O16's +42.4. A
        reason to measure, not a result.
      - Four reads of 3,000 games on a fresh oracle and head build of
        `b5b8817`: the same-search meter at equal time and on a node
        clock (`nodestime`), and the frontier pair at equal time and
        with Stockfish's clock divided by 1.388.
      - Frozen rules: speed leads when the odds recover two thirds of
        the frontier deficit, and the recommendation is then C.5.3
        ahead of any new evaluation cluster. A matched ablation by
        cluster, on the node clock, is registered only if the
        equal-node meter's lower bound clears +10.
      - Owed beside the games' return, without games: the phase read
        on the new runs, depth and nodes by phase, the family screen
        both ways on the head, and BAS-O10 restated.
      **First stage read 2026-11-27** (BAS-O21, BAS-M31; the packet's
      §11 and §12; `python tools/diag/c511_table.py`). Four reads of
      3,000 games: no fault, no time loss, no flag, no falsifier.
      - **The frontier deficit is throughput.** The head is −28.4
        [−36.5, −20.4] behind Stockfish 16 HCE at equal time and
        **+33.2 [+25.3, +41.2] ahead when both search the same nodes
        a move**: +61.7 ± 11.3 for 1.39 times the nodes, about 129
        Elo a doubling. Rule 1 reads "speed leads".
      - **In one search** the donor's evaluation leads the head's by
        +51.0 [+43.0, +59.0] at equal time and +28.0 [+19.9, +36.1]
        at equal nodes, +20.5 [+12.3, +28.8] with the oracle's
        clamped draws rescored. The head's evaluation costs 23.0 ±
        11.4 by being 12% slower than the donor's for the same forms.
      - **What is left of evaluation quality is on the full board.**
        At equal nodes the donor gains 0.040 of a point a game at
        phase 18–24, and the head's evaluation is level or ahead
        from phase 17 down.
      - **Stockfish also spends its clock there**: 48% of its
        thinking time at phase 18–24 against the head's 43%. With
        1.45 times the nodes a second it searches 1.66 times the
        nodes a move there, and 2.1 plies deeper.
      - Rule 2 opens the second stage, by 2.3 Elo: a matched ablation
        by cluster on the node clock, registered before its games.
        The family screen is read with it.
      - Recommendation, for the close: the speed research (C.5.3)
        before C.4 and before any new evaluation cluster, and the
        time allocation by phase to Phase D with its own read.
      **Second stage registered 2026-11-27** (the packet's Amendment
      1, §14; BAS-O22). The leaf stays open for the maintainer's
      run.
      - Five reads of 3,000 games on the node clock, BAS-O21's
        equal-node meter with one mask on both arms: all seven
        families (127), then space, mobility and threats (7), the
        king (8), pawns and passers (48), the piece terms (64).
      - Since C.3 both evaluations have one form, so a meter
        compares values, not forms. A named cluster is a candidate
        and a values question first; none is opened by the meters
        alone.
      - If no cluster is named and the seven together explain
        nothing, the lead sits in what no mask removes, and no
        family cluster opens.
      - **The family screen is withdrawn** (§14.7): its family map
        is the retired evaluation's (57 of 120 slot groups
        unmapped), and with one form its question is the fit's own.
        Retry: a cluster named by the meters, read in the fit tools.
      **Second stage read 2026-11-28** (BAS-O22; the packet's §15
      and Amendment 2). Five reads of 3,000 games: no fault, no time
      loss, no flag. Two of nine predictions held.
      - **The lead at equal nodes is inside the seven families.**
        With all of them off the evaluations are level, −6.0
        [−16.3, +4.3].
      - **Named: the king, +30.1 ± 12.1, and pawns and passers,
        +38.5 ± 12.0.** Below zero: space, mobility and threats,
        −26.6 ± 11.9, and the piece terms, −34.7 ± 11.9.
      - **The signs are C.2.10's**, at about half the size, though
        the forms are now the donor's on both sides. What the two
        reads share is the fit. The leading reading: a static fit
        prices king safety and passers below what they are worth in
        a search, and the other two clusters above the donor's.
      - Not excluded: the oracle serves the head's evaluation a
        quarter larger than the donor's scale, which could punish
        the two families with the largest swings.
      - Registered: the pawn cluster's singles (BAS-O23), the
        maintainer's to play.
      - Proposed for sign-off (§16.2): the head with the king's, and
        with the pawn family's, slots at their seed values against
        the head in Basilisk's own search. It separates the two
        readings and says whether any of this is Elo for the engine.
      **Singles read and the own-search read registered 2026-11-28**
      (BAS-O23, BAS-E68; the packet's §17 and Amendment 3).
      - **The pawn cluster's lead is the passers:** +66.8 ± 12.3,
        with pawn structure at −23.8 ± 11.8. With the passers off on
        both sides the head's evaluation leads the donor's by 46.
      - **What the fit did** (the head's values against the seed's,
        `7d68e25`): the passers' middlegame path bonus at 0.49, the
        minor and rook attackers' weights at about half, the safe
        checks at 0.64, the blockers' term at nothing. The donor's
        lead is all at phase 18–24.
      - Corrected: the king-danger knobs are not the donor's values.
        C.3.4's knob stage moved them and the first refit cycle
        froze them there.
      - **Registered (BAS-E68):** the head with the king's and the
        passers' slots at the seed's values, together and each
        alone, against the head at `3+0.03`, 3,000 games each. Test
        arms, never shipped. An arm above zero confirms its family
        in Basilisk's own search, and the close then proposes that
        family's values tuned in games.
      **Own-search read and the proposed close, 2026-11-28**
      (BAS-E68; the packet's §19 and §20). The leaf stays open for
      the maintainer's decision on the order.
      - **The seed's values gain nothing in Basilisk's own search:**
        the king and the passers together −5.2 [−12.8, +2.4], the
        passers −5.1 [−12.2, +2.0], the king −4.9 [−12.5, +2.8]. The
        registered falsifier fired, and both candidates close.
      - **So the meters are true of the donor's search only.** The
        20 Elo of evaluation quality at equal nodes is how well each
        evaluation suits its own search, not better values the
        engine could take. Retry: C.6's knob tune in games; C.7
        inherits the hypothesis.
      - **Proposed: no cluster opens and the family work closes.**
        The speed research (C.5.3) is taken next, before C.4; C.4
        keeps its truth repairs; time allocation by phase goes to
        Phase D. The Rarog note's candidates C and D and the concept
        residual screen go to Phase H.
      - The order needs a renumber or an `(ANY TIME)` tick (§20.3).
      **Closed 2026-11-28** (maintainer; the packet's §20 and §21;
      BAS-O21 to BAS-O23, BAS-M31, BAS-E68).
      - **No cluster opens, and the family work closes.** No measured
        defect in Basilisk's own search supports one.
      - **The speed pass is next** (C.4.2 to C.4.4), ahead of the
        endgame cluster (C.5), on the maintainer's decision. The open
        steps were renumbered for it the same day; HISTORY has the map.
      - Routed: the time allocation by phase to D.1; the hypothesis that
        search and evaluation must be fitted to each other to C.8.5;
        the Rarog note's candidates C and D and the concept residual
        screen to H.1's triage; the retry for king-danger values to
        C.7's knob tune.
    - [x] **C.4.2** `[R3]` Speed research: the gap to the donors, split
      It was C.5.3 until 2026-11-28, C.9 until 2026-11-26 and C.12
      until 2026-11-25 (evaluation throughput, bit-exact; archived
      8.12).
      Widened and moved 2026-11-26 (maintainer): a speed pass over the
      whole engine, not the evaluation's hot paths alone, because
      Basilisk is much slower than its donors. It runs as research,
      implementation and a gate (C.4.2 to C.4.4), as B.8's pass did
      (B.8.8, B.8.9).
      - **Why here.** Since 2026-11-28 (maintainer, on C.4.1's read)
        the pass runs before the endgame cluster and the refit cycles:
        the frontier deficit is throughput, and each percent of nodes is
        worth about 1.5 Elo against the target. The pass keeps every
        score, so the endgame cluster's later form changes do not undo
        it. The fits that read the evaluation's cost still follow it:
        C.7 fits the two lazy thresholds, which trade accuracy for the
        time a skipped evaluation saves, and C.8 refits the search on
        the result. C.9's reads at a clock (the frontier field, D.1's
        gauntlet, C.10.1's scores) are taken at the release's speed.
      - **The measured gap.** In the frontier pair Stockfish 16 HCE
        searches 2.79M nodes a second and 192,355 nodes a move against
        the head's 2.01M and 137,013 (BAS-M27): 39% more. Before the
        rebuild it was 2.76M against 2.00M (BAS-M24), so the gap is
        older than the donor's forms and is not theirs alone. The
        rebuild cost −3.88% [−4.65%, −3.10%] pooled on `bench 13`
        (BAS-E65), beside C.1's −0.71%.
      - **What the gap is worth** (C.4.1, 2026-11-27;
        `analysis/c511_residual_2026-11-27.md` §11 and §12):
        - With Stockfish's clock divided by 1.388 the head leads it by
          +33.2, which is 61.7 ± 11.3 above the equal-time read: about
          129 Elo a doubling of nodes (BAS-M31).
        - In one search the head's evaluation costs 23.0 ± 11.4 against
          the donor's by speed alone: 2.43M nodes a second against 2.76M
          for the same forms (BAS-O21).
        - Both gaps are widest at phase 18–24, where the games are
          decided: 0.87 of the donor's nodes a second in one search, and
          Stockfish at 1.45 times the head's.
      - **Identity.** Every change in the pass keeps every score and
        the `bench 13` fingerprint of the head it starts from.
      - A lever that changes a score is not built in the pass. This
        leaf reports it: one on the lazy exits is C.7's input, and any
        other goes to H.1's triage.
      This leaf is a packet in `analysis/` and a ranked handoff, with no
      engine change. Its questions:
      - whether the two node counts are the same count (B.8.7 counts as
        modern Stockfish does; `sf_16` is read for its own), and the
        gap in time per node if they are not;
      - how the gap splits: the evaluation's cost per call on one
        fixture of game positions, Basilisk's against the reference's
        (`9587eeeb`) built with the same compiler, flags and PGO; and
        the rest of a node (make, generation, picker, table, search
        bookkeeping) from profiles of both engines on one workload,
        with the oracle's hybrids where they separate the two;
      - what the donors do that Basilisk does not, read in the local
        latest Stockfish first and in the reference for the classical
        evaluation: tables and caches, what is kept incrementally,
        attack maps built once, data layout, build flags;
      - duplicate calculations across a seam: search and evaluator,
        picker and search, make and search;
      - ideas no donor uses, where the profile supports them.
      Inputs carried from the earlier leaf and from B.8:
      - Profile terms, phases and cache paths first.
      - B.8.8's packet (`analysis/b88_speed_packet_2026-11-15.md`): its
        negatives (TB-16) are not re-read without a new reason, and its
        Return 1 stands: a memory item is judged on the game cohort
        (`tools/cohort_read.py`, BAS-P37), not on `bench` alone.
      - C.1's accepted cost is recovered here (2026-11-20). The C.1
        restructure read −0.71% [−0.94%, −0.48%] against the pre-C.1
        base `496248d`, so the pools
        `tools/test_engines/c1-base.pool.json` and `c1-head` stay as
        its reference
        (`analysis/c0_evaluation_programme_2026-11-18.md` §10.10). The
        cost's mechanism is not known. It tracked the PGO build's
        `Evaluator::evaluate_full` instruction count: +95 over the base
        at −0.71%, +272 at −1.61%, +533 at −2.73%. Watch that count.
      Rarog audit inputs (2026-10-24,
      `analysis/rarog_audit_2026-10-24.md`; IDs are its items):
      - Played and full scores dumped (C-89); cache purity (C-105); a
        runtime lazy margin clears the caches (C-42); the profile comes
        from A.9.5.
      - Code audit 2026-10-27 (§6.3 E9) found no material or imbalance
        cache in the retired evaluation. Corrected 2026-11-26 for the
        rebuilt one (C.3):
        - The imbalance is cached. `imbalance()`
          (`src/eval_rb_material.h`) keys a 1,024-entry table
          (`IMBALANCE_TABLE_BITS`, `src/eval.h`) on the ten piece
          counts. It still counts them on every call to form the key.
        - Material and the piece-square tables are summed over every
          piece on every call (`material()`, same file), and the phase
          and the non-pawn material count the pieces again. The board
          keeps none of them incrementally; the donor keeps material and
          the tables in its position.
        - The pawn cache is pure.
        So the open item is an incremental material, table and count
        state, kept by make and unmake. It is behaviour-neutral when
        every score stays identical. The audit's E8, the lazy cut, is
        C.7's (C.8's note).
      It ends with a ranked list. Each item carries its mechanism, its
      share of the profile, its predicted gain, its proof of identity
      and the read that keeps or reverts it. An item under 0.5% of
      samples is not built (H.4's rule). The guard for each kind of
      item is registered here, before C.4.3 builds one.
      **Closed 2026-11-28** (`analysis/c42_speed_research_2026-11-28.md`),
      `READY_FOR_IMPLEMENTATION` for C.4.3. No engine change and no timed
      read: kept runs, kept profiles and the source.
      - **The two counts are the same count**: both engines count a move
        made.
      - **The gap splits one third to two thirds.** At `3+0.03` a node
        costs the head 510 ns and Stockfish 16 HCE 368. In the oracle's
        search the head's evaluation costs 43 ns a node more than the
        donor's for the same forms; with one evaluation Basilisk's node
        costs 98 ns more than the oracle's.
      - **The two thirds are not this pass's.** The board is level with
        classical Stockfish's (BAS-P32), and ordering and the table are
        waits on memory that B.8.8 to B.8.10 already read. A lighter
        search is a behaviour change (C.8, Phase H).
      - **The third is the evaluation's own overhead.** On every call it
        walks every piece for material and the tables and counts the
        pieces about fifty times; the donor reads sums its make keeps
        and one cached material entry.
      - **The items:** E1, material and the tables kept by the board; E2,
        one cached entry for what depends on material alone; E3, the
        draw verdict without a second evaluation, if exact; D1 (the pins
        built once a node), M1 (a larger pawn table) and any hot line
        only as a profile and the counts allow.
      - **Predicted:** +3.5% nodes a second for the pass, 80% band +1.5%
        to +6.0%, which is 3 to 9 Elo against the frontier. The gap to
        Stockfish 16 stays mostly open, and these items do not carry
        into the network releases, so the pass is kept short.
      - **Owed first, on an idle host:** one profile of the rebuilt
        evaluation (the packet's §6.1). None exists; the Profile build
        of the head is ready.
    - [x] **C.4.3** `[I2]` Speed pass: the implementation
      Added 2026-11-26 (maintainer); C.5.4 until 2026-11-28. C.4.2's
      items in its order, one
      commit each.
      - Optimize only measured hot paths, with exact bench plus direct
        score-corpus identity: the played and the full scores dumped
        and compared (C-89).
      - Each item is kept or reverted on C.4.2's registered read, and a
        reverted item is recorded with its figure.
      - A false premise returns the leaf to C.4.2's packet.
      Handoff, 2026-11-28 (`analysis/c42_speed_research_2026-11-28.md`
      §5 to §9, frozen):
      - **Step 0:** the profile by line inside the evaluation on the game
        cohort and `bench 13`, the deterministic counts from a Diag
        build, and the base's identities. An item under 0.5% of cohort
        samples is not built; a line at 1% or more that no item covers
        goes back to research.
      - **Order:** E1, E2 on E1's head, then E3, D1 and M1 only as the
        packet conditions them. The pass stops at two consecutive failed
        reads.
      - **Identity for every item:** `bench 13` 3,525,148 on four
        flavours, the cohort fingerprint, the tuner's `--verify` and
        played hash, CTest with `assert_ok` over any new board state,
        and for a board item the oracle rebuilt at 0 conformance
        mismatches (its bridge writes the board's fields directly).
      - **Reads:** the pooled `bench` read for a code item; the
        one-engine cohort read beside it as a guard for an item that
        adds work to the make; B.8.8's D-17 rule for an item that only
        removes work; PROCESS's memory rule for M1. Each is a `BAS-P`
        entry registered before it runs.
      **Closed 2026-11-30**, two items kept, the board and the
      evaluation's own overhead (the packet's implementation record):
      - **E1 kept** (`bc77d79`): the board keeps the material and
        piece-square sums. +1.20% [+0.61, +1.80] on `bench` (BAS-P62,
        at its third attempt); the one-engine cohort guard held at
        +0.74% (BAS-P63).
      - **E2 kept** (`8a4f5f6`): the material entry holds what the
        evaluation derives from the piece counts, and the endgame layer
        and the mate drive are skipped where they are proved silent.
        +2.34% [+1.87, +2.82] (BAS-P64).
      - **The rest is not built.** E3 and D1 are under 0.5% of samples.
        M1 closed `NO_CHANGE` on Amendment 1's count gate: eight times
        the pawn table removes 7% of its misses, a ceiling of 0.052%.
        Item X's two lines were closed by research.
      - **Identity held for every kept item:**
        - `bench 13` 3,525,148 on four flavours, the cohort fingerprint,
          and the tuner's `--verify` and played hash fb1ed67763bb0dac;
        - CTest 59/59, with new tests for the kept sums and the material
          entry, each failed by a planted fault;
        - the oracle at 0 mismatches for E1.
      - **Together** about +3.6% on `bench`, near the packet's +3.5%.
        The evaluation's PGO code fell from 7,233 to 6,941 instructions.
      - **Reported, not built:** the pawn entry's king cache misses on
        most evaluations, mostly over a structure already in the table.
        `king_pawns` holds 1.34% of samples; whether a different king
        cache saves 0.5% is research's question.
    - [x] **C.4.4** `[V]` Speed pass: pooled read, gate and close
      Added 2026-11-26 (maintainer); C.5.5 until 2026-11-28.
      - Gate with interleaved pooled NPS and a natural-termination SPRT,
        the pass against the head it started from.
      - The game-cohort read beside it, loaded and at one engine.
      - Then the frontier pair, as after every accepted gate (the
        cluster shape's stage 7): its speed and depth figures are read
        against BAS-M27's.
      - Since 2026-11-30 (maintainer; `analysis/rarog_import_2026-11-30.md`
        §7), two reads beside that pair, each registered before it
        runs:
        - **The pair at `10+0.1`.** The same two binaries, book and
          conditions at the longer clock, one fixed match sized at its
          registration. Every frontier read so far is `3+0.03`, one
          thread, on one host, and the deficit is throughput, which a
          longer clock may price lower. It says whether §1's meter is a
          short-clock figure. It accepts nothing and moves no step.
        - **Time by phase, zero games.** On the pair's games at
          `3+0.03` and at `10+0.1`, from the move comments, by a
          committed tool: each engine's share of its thinking time, its
          time a move, nodes a move and depth at phases 18–24, 10–17
          and 0–9. C.4.1 read it once, exploratory (the residual
          packet's §11.4: 43% of the head's time at phase 18–24 against
          Stockfish's 48%). It sizes D.1's candidate in time, not in
          Elo. Its first reader is the maintainer's decision on D.1's
          place; D.1 takes it again on its own entry head.
      - The close states what share of C.4.2's gap is recovered and
        what is left, with its owner (C.4.5 for the split, H.4 on the
        network head).
      **Closed 2026-12-02**, the pass accepted (BAS-P65 to BAS-P68,
      BAS-M32 to BAS-M34). No move changed: `bench 13` 3,525,148.
      - **The gate.** `bench` +3.71% ACCEPT (BAS-P65); the game cohort
        +2.79% loaded and +2.78% at one engine; the SPRT H1 at 4,894
        pairs, +6.9 ± 3.5 Elo against the head (BAS-P68).
      - **The frontier pair.** −12.9 ± 7.9 Elo at `3+0.03`, from −28.4
        (BAS-M32), and −18.9 ± 7.2 at `10+0.1` (BAS-M33). Stockfish
        searches 1.34 and 1.35 times the pass's nodes a second: the
        deficit is throughput at both clocks, and the longer clock does
        not price it lower.
      - **Time by phase** (BAS-M34). At both clocks the pass spends 43%
        of its thinking time at phase 18–24 against Stockfish's 47–49%,
        and is two plies behind there. D.1 prices it.
      - **The gap recovered.** In the games the pass gained 3.6% in nodes
        a second against Stockfish: of C.4.2's 142 ns a node about 18, an
        eighth of the gap and about 40% of the evaluation's 43 ns.
      - **What is left, and its owner.** About 25 ns of the evaluation's
        overhead: E3, D1 and a different king cache, each under half a
        percent of samples, wait for Phase H, and on the network head (H.4) the
        evaluation is replaced. The search's 98 ns are C.4.5's.
    - [x] **C.4.5** `[R3]` The rest of the node beside Stockfish 16's
      Added 2026-11-30 (maintainer; `analysis/rarog_import_2026-11-30.md`
      §3.1 to §3.3 and §5 A, after Rarog's D.16.3.1). The number was the
      endgame cluster's until 2026-11-28: a record dated before then that
      says C.4.5 means C.5.5 (HISTORY).
      Zero games and no engine change: a packet in `analysis/`, one
      profile session on an idle host, and a list.
      - **Why.** C.4.2 split the gap to Stockfish 16 HCE one third to
        two thirds and closed the two thirds, 98 ns a node, on its H2:
        the search's design, which nothing at an identical tree
        recovers. H2 was inferred from Basilisk's own profiles and never
        measured against `sf_16`, so the 98 ns have no split and no
        owner before Phase H. Speed is the one lever with a measured
        price (BAS-M31, about 1.5 Elo a percent), and the pass reached
        about a fifth of what catching up needs.
      - **The prior** is Rarog's like split of its own node: three
        quarters of its gap on the search side, of it 54 ns in
        mechanisms Stockfish 16 lacks and 22 ns in the tree's shape,
        the table and the board level.
      - **The question.** How the 98 ns split between the tree's shape,
        mechanisms Stockfish 16 lacks, and the remainder, on the head
        C.4.4 gates.
      - **The instrument.**
        - That head as a Profile build and `sf_16` built with debug
          information from the local checkout, both on the game cohort
          at 150,000 nodes a position.
        - Both charged function by function under one written rule into
          search side, evaluation, table and board; the rated binary's
          rate applied to the debug build's shares.
        - Quiescence nodes counted at the same point in both trees,
          since a node is not one unit of work across engines; quiets
          scored a node and the time a quiet in both.
        - The oracle's hybrids stay the check on the evaluation's block.
      - **Counts on Basilisk,** by throwaway counters in a scratch build
        that reproduces `bench 13` and the cohort fingerprint, as B.8.8
        §1.2 took its own: for each quiet stage what ends it (a cutoff,
        the count rule, the list) and at which quiet; the delivered
        quiets pruned before the make, by rule.
      - **It ends with** the split and a list in three kinds:
        - exact items at 0.5% of cohort samples or more (H.4's rule),
          built only if the maintainer reopens the pass;
        - waste that changes play, which is H.2's unless its ceiling is
          3% of the node or more;
        - trades, a mechanism priced against its time, which are
          C.8.5's input.
      - **Registered before the profile:** the attribution rule, the
        prediction and the stop rule. The import's prior: search side
        60 to 80 of the 98 ns, mechanisms Stockfish 16 lacks 25 to 45,
        the tree's shape 10 to 25.
      - **Falsifier of H2:** the search side holds under half of the
        98 ns.
      - **Stop rule:** with mechanisms and waste together under 3% of
        the node, the list goes to H.1 and C.8 gains no leaf.
      - Rarog's figures are priors and none of its source is read; the
        rule and the tools are written here, in Python.
      **Closed 2026-12-03** (BAS-P69;
      `analysis/c45_node_split_2026-12-02.md`). H2 stands and is
      narrowed; the stop rule does not fire. Zero games, no engine
      change: `bench 13` 3,525,148.
      - **The session.** One, on 2026-12-03, on an idle host: Basilisk
        378.7 ns a node, Stockfish 16 289.6, the gap 89.2. No validity
        line was breached.
      - **The rule.** Its own check on the evaluation failed (+3.5 ns
        against a range of belief of 5 to 70): Basilisk's slider
        lookups had been charged outside the node. One function rule
        was added after the session. Both readings are in the packet's
        §11 and §12, the registered one decides, and no conclusion
        differs between them. Corrected figures are in brackets.
      - **The split.** Outside the evaluation 88.2 ns [80.8], the
        search side 80% of it [88%]. The tree's shape 0.4 ns;
        mechanisms Stockfish 16 lacks 19.9 ns [20.0], 5.2% of the node;
        the remainder 68.0 ns [60.5]. Three quarters of the gap is the
        same count of the same work done slower: the interior node's
        own body (26.8 ns) and the quiet score (7.5 ns a quiet against
        3.0). The quiet stage holds 40% of the gap.
      - **Against the prior.** Of the 98 ns: search side 79 to 87
        (60 to 80), mechanisms 22 to 24 (25 to 45), the tree's shape 0
        (10 to 25).
      - **The list** (the packet's §14):
        - Trades, C.8.5's input: correction history 9.7 ns, which must
          earn 3.9 Elo at BAS-M31's rate; pawn history 3.1; the
          continuation table three plies back 3.0; low-ply history
          1.2; the check bonus's exchange test 2.9. Each of the last
          four must earn 0.5 to 1.2 Elo.
        - Waste that changes play, both over the 3% line: quiets
          scored and never delivered, ceiling 13.2% of the node
          [13.8%]; delivered quiets pruned before the make, 3.4%
          [3.9%].
        - Exact candidates, only if the pass is reopened: the check
          test worked out per move (about 7 ns), the exchange test
          (4.9), the picker's copy of the generated list (5.2), the
          table's store (2.3 to 4.3).
      - **Decided 2026-12-03** (maintainer, at the close; the packet's
        §18):
        - C.8 gains no switch leaf and no pricing leaf: only
          correction history must earn more than 1.2 Elo. The prices
          are C.8.5's input;
        - the quiet stage's unread work moves from H.2 into C.8 with
          its own design first, as C.8.3 and C.8.4. The joint fit's
          leaves moved from C.8.1 and C.8.2 to C.8.5 and C.8.6 for it
          (HISTORY);
        - the pass is not reopened: the exact candidates are H.4's.
- [x] **C.5** Endgame handling and winnability
  It was C.4 until 2026-11-28 and C.7 until 2026-11-25. A record
  dated before 2026-11-28 that routes work "to C.4" means this step.
  The goal is measured conversion and correct draw recognition where games
  actually go, not coverage of a function list.
  After the families it builds on (C.5 until 2026-11-05): the scalers and
  recognisers act on the pawn and material evaluation, so the endgame
  cluster follows the rebuild, which builds both (C.3 since
  2026-11-25). C.0 orders the clusters by expected value within this
  constraint, and the order is discussed again when reached.
  Its instruments leaf moved to C.2.7 on 2026-11-11, so the cluster
  starts at C.5.2.
  From C.2.8.4 (2026-11-23, the registration's §8):
  - Both whole-surface refits, A2 and B2, convert 2 to 9 fewer of the
    truth cohort's 480 than the head at 21,000 and 64,000 nodes, closing
    by 190,000. The losses fall in the same three families: KBPP-KB,
    KNN-KP and KRP-KR.
  - The bracket veto's two-of-three rule fires 3 to 6 times between two
    fits of equal quality, so its floor between different evaluations is
    several positions, not the 0 to 1 two heads give.
  Since 2026-11-18 (maintainer, after C.0): the endings hold 16% of the
  same-search deficit and the full board 68 to 69%. When C.3 closes, its
  frontier pair and screen are read against that. If the full board still
  leads the residual, the residual investigation is taken before this
  cluster, on the maintainer's decision. The truth repairs routed here
  (V3, V4, V6) keep their place in the phase either way. They were called
  defects then; read against §2's definition on 2026-12-04 they are gaps
  (§2, *Known defects*).
  Read 2026-11-27 (`analysis/c511_residual_2026-11-27.md` §2.1; C.0's
  phase read repeated on C.3's games, exploratory):
  - **The full board still leads.** In one search (BAS-O16) phase 18–24
    holds 66% of the excess score, 74% with the oracle's drawn bare-king
    wins rescored, and the endings 31% and 22%. In the frontier pair
    (BAS-M27) the whole deficit is realised at phase 18–24, and the
    endings give up 0.000 [−0.006, 0.006] of a point a game.
  - **Maintainer, 2026-11-27: the residual investigation is taken
    first** (C.4.1). It closed on 2026-11-28 without a cluster, and the
    speed pass (C.4.2 to C.4.4) runs before this step as well.
  - **From C.4.1** (`analysis/c511_residual_2026-11-27.md` §11.3, §12):
    the head leads from phase 17 down against Stockfish 16 HCE and in
    one search, so this cluster's expected gain against the frontier is
    near zero. Its place rests on its defects, not on Elo.
  From C.5.2 (2026-12-04, `analysis/c52_endgame_occurrence_2026-12-04.md`;
  BAS-D25; exploratory, on kept games):
  - **The cluster's ceiling in play.** In the tablebase endings of the
    6,000 frontier games the head discards 40 half points to Stockfish
    16 HCE's 50 at `3+0.03` and 13 to 12 at `10+0.1`. Perfect play there
    is worth at most 4.6 and 1.5 Elo, every family together.
  - **The loss is move quality.** 79% of the head's discards are played
    where one or two moves keep the result, and 54% are in rook endings
    with pawns. V3, V4 and V6 cost nothing that games show.
  - **Decided 2026-12-04 (maintainer): the packet's §11 is accepted
    whole.** Three leaves close as no-change with retry triggers
    (BAS-D25): C.5.3, C.5.4 (group B) and C.5.5 (the lower-yield
    remainder). Candidates A and B are dropped, and V3 to V6 stay known
    limitations. C.5.6 is three bounded questions on rook-ending
    only-move precision, with no gate of its own, and C.5.7 closes the
    cluster on a record, with the game audit as the standing read on
    every later evaluation gate's games.
  - **Closed 2026-12-04** with C.5.7, without an engine change. The
    game audit is a standing read on every later evaluation gate (§2,
    *Standing contracts*).
  - **C.5.6 closed 2026-12-04, no change** (BAS-D26): on BAS-E53's
    frozen nodes the rebuilt head keeps 156 of 161 narrow nodes, level
    with Stockfish 16 HCE, and neither the mate drive's nor the Lucena
    lift's arm moves them.
  - **Renumbered the same day** so that the closed leaves come first:
    C.5.4 became C.5.6, C.5.5 became C.5.4 and C.5.6 became C.5.5
    (HISTORY). C.5.2's record and packet, and the commits before the
    renumber, use the earlier numbers.
    - [x] **C.5.2** `[R3]` Occurrence, classification and ranking
      Occurrence, classification and ranking (archived 6.7.a–d).
      - Board and tree occurrence with per-root concentration.
      - Each family classified as exact recognizer, scale, move-quality or
        conversion work, with its deciding instrument.
      - Every dispatcher's promotion and material-shed closure.
      - A re-rank by local defect × occurrence × deployment budget.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - A game-level ending audit from gate PGNs (C-134); per-root
        concentration (C-138); promotion-closure accounting (C-140); the
        recogniser rule and kinds (C-135, C-136, C-127); missing value
        functions (C-132); a material-signature table (C-106); A.11.9's
        boundary research feeds here.
      - Code audit 2026-10-27 (§6.3 E7), measured and switched in C.8
        (2026-11-05), where the search surface is refit; B.14 already took
        the draw verdicts' half. The original finding: correction history
        overrides exact recogniser scores — the drawn KPK, KNNK and
        wrong-bishop 0 and the scaled endings are corrected through pawn-,
        minor- and
        non-pawn-keyed tables (`search_kernel_core.cpp:195`, `:508`;
        `search_history_core.cpp:158-174`) whose keys won and drawn
        positions share, so a dead draw can stand at ±X.
      A Rarog prior, 2026-11-26 (maintainer-supplied, Rarog's RAR-E75;
      `analysis/rarog_import_2026-11-26.md` §2), an idea researched here
      and kept or dropped on Basilisk's own read:
      - Finding 1: on Rarog's corpus `sf_16`'s evaluation is under-scaled
        in light endings (the slope in pawn endings is 1.75 times the
        overall slope, with pure opposite bishops 1.68) and over-scaled
        with heavy material (0.63), mostly one slope by phase. The read is
        the same ratio per ending class on the accepted head and corpus
        A's held-out half: minutes, no games. It ranks the classes for
        C.5.3's candidate A. A phase slope the fit has not absorbed is a
        fit question before it is a term.
      An early read on corpus C, 2026-11-27 (research's review of C.3.6;
      `analysis/c36_own_forms_2026-11-26.md`, Amendment 2). It is an
      input, not this leaf's read:
      - The scale left after K by phase differs by ending class at the
        same phase. As the ratio of a class's own K to the fit's:
        pawns only 1.10, one minor 0.95, opposite bishops 0.88, other
        minor against minor 0.82, a rook or two minors against pawns
        0.72, rook against rook 0.93. Finding 1's pawn endings agree in
        sign, and its opposite bishops do not.
      - The refit R gained in the drawish classes and lost in the
        decisive ones (pawns only, one minor, the uneven phase-2
        class), which share the endgame values. BAS-E66's bracket is
        read against that.
      - The scale-factor and complexity numbers are still the donor's
        (`GENERAL_SF_*`, `WINNABLE_*`). This leaf decides whether C.5.3
        fits them by class on quiet rows, where a class's own K is a
        direct statistic, or leaves them to C.7's games.
      Done 2026-12-04 (`analysis/c52_endgame_occurrence_2026-12-04.md`;
      BAS-D25). Exploratory, on kept games and rows; no game was played.
      - **Instruments.** `tools/diag/endgame_game_audit.py` is the
        game-level audit (C-134, and C-106's table): for any PGN, the
        families reached, their entry verdicts, and the *discards*,
        moves that lower the mover's Syzygy verdict with the fifty-move
        counter read, in half points by engine.
        `endgame_search_occurrence.py` gained a node budget and the
        split by root (C-138).
      - **Occurrence.** 63% to 66% of games reach seven men or fewer.
        KRPP-KRP is reached in 10.7% of self-play games, KRP-KR in 6.4%,
        KRPP-KR in 6.2%, KRP-KRP in 4.3%. In the trees of roots of eight
        men or more, 8.6% of evaluations are at seven men or fewer, led
        by KRPP-KRP (from a third of those roots) and KRP-KR. KR-KN and
        KR-KB are board families: the trees barely hold them.
      - **Cost in play**, half points discarded in tablebase endings:
        the head 40 and Stockfish 16 HCE 50 in BAS-M32's 3,000 games at
        `3+0.03`; 13 and 12 in BAS-M33's at `10+0.1`; the head 265 in
        19,576 self-play engine-games (BAS-P68's). Perfect play from the
        first tablebase position bounds every family together at 4.6
        Elo against the frontier at `3+0.03` and 1.5 at `10+0.1`; the
        results fell short of the first verdict by 0.9 and 0.7.
      - **Where.** Of the head's 318: rook endings with pawns 172
        (KRPP-KRP 123, KRPP-KR 28, KRP-KR 11, KRP-KRP 10), queen endings
        with pawns 73 (KQP-KQ 57). Both groups are level with Stockfish
        in the frontier games. Nothing in KP-K, KBP-K, the pawn endings
        of six men, KR-KP, KQ-KP, KBN-K or the bare-king mates.
      - **Kind: move quality at narrow nodes.** 79% of the discards are
        played where one or two moves keep the verdict, and in 86% every
        keeping move is quiet. The head plays them at its own score of
        ±270 to ±670, so the scale rules are not what the roots show.
        This is BAS-E53's kind, on both sides and in queen endings too.
      - **The routed verdicts in play.** V6: KR-KB and KR-KN lost 3 half
        points in 254 games and converted all 72 won entries. V3: KRP-KR
        lost 11 in 973, ten at one-move nodes. V4: 3 of KRPP-KRP's 55
        thrown wins were played at a score under +150. The largest
        static overclaims (drawn KRP-KB +413, KBP-KP +330, KQ-KP +733)
        lost 3, 0 and 0.
      - **Decided for C.5.3:** no static fit of the scale-factor and
        complexity numbers by class; they stay on C.7's surface. On
        corpus C the class multipliers reproduce across halves (pawns
        only 1.10, rook against rook 0.94, opposite bishops 0.91), and
        candidate A's three take 0.022% off the held-out loss.
      - **Closure** (the packet's §8): the score bands and draw verdicts
        join in order. Two joins are open questions, neither measured as
        a cause: the Lucena scale lifts 28.7% of won KRP-KR rows above
        KQ-KR's median score, and `mate_drive_eg` acts in KRP-KR and
        KRPP-KR beyond ±200.
      - **Proposed** (the packet's §11), and accepted whole by the
        maintainer on 2026-12-04:
        close C.5.3, C.5.5 and C.5.6 as no-change with retry triggers;
        keep V3, V4 and V6 as known limitations; bound C.5.4 to three
        questions on the narrow-node cohorts; let C.5.7 close on a
        record, with the audit run on every later gate's games.
    - [x] **C.5.3** `[I2]` Generic winnability and scaling
      Narrowed 2026-11-25 (`analysis/c31_rebuild_2026-11-25.md` §6.8 and §13): the
      donor's winnable step and general scale heuristics arrive with
      the rebuild (C.3). What stays here is the endgame layer's scales
      against those heuristics, and the donor's scaling functions the
      rebuild did not port.
      Held-out tooling first (moved from C.2.7, 2026-11-23; audit D24):
      - halves assigned by FEN hash;
      - a write-once registration naming the deciding half and a runner-up;
      - McNemar on discordant positions;
      - plateaus reported as plateaus;
      - a cohort that chose a winner is spent for selection and stays
        valid as a veto.
      Generic winnability and scaling in the donor's form: pawn-count scaling,
      opposite-bishop scaling, rule-50 inside the scale and a complexity term;
      floored so a misfire discounts rather than throws a win.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - OCB: neutral from four pawns, no passer term, fires with other
        material (C-4; Rarog's `1 + 2 pawns + 10 passers` read +12.7 nElo);
        OCB below seven men (C-125); every scale floored (C-126); rule-50
        damping against the drive weights (C-128); initiative's unfitted
        `win_*` weights (C-47; A.16 removed the term and its slots, so C.5.3
        builds the donor's from nothing). The tuner has no winnable
        instrument, so the complexity term needs one before its first fit.
      - Code audit 2026-10-27 (§6.3 E3): the OCB (`eval.cpp:869`),
        pawnless (`:841`) and rook-ending (`:860`) scalers multiply the
        whole tapered score where the donor scales eg only, so with
        queens and opposite bishops at three pawns or fewer the
        middlegame half, king danger included, is cut to 32/48–44/48;
        the donor's order is winnable on mg and eg, scale on eg, taper,
        side to move, tempo, rule 50. Absent donor scalers: the
        one-flank rook ending (36/64) and the lone queen against minors
        (37 + 3 per minor). Firing share of the scalers at phase > 0 and
        a Syzygy residual on those cohorts first. A.13.2 repairs the
        pawnless classifier's units before this leaf and leaves its
        truth-table test for this leaf to keep.
      A Rarog prior, 2026-11-26 (`analysis/rarog_import_2026-11-26.md`
      §3), candidate A, researched here on C.5.2's read and implemented
      and tested or dropped:
      - One multiplier on the final score per class, chosen by non-pawn
        material alone: no pieces; one bishop each on opposite colours
        and nothing else; rooks only, if the fit still wants it. Applied
        after the endgame layer and the scale factors, never to mate,
        tablebase or recognised-draw scores.
      - Beside a phase slope, `sf_16`'s residuals were ×1.12, ×1.14 and
        ×0.95 (−0.020% held-out cross-entropy); Basilisk's are read on
        its own evaluation first.
      - The opposite-bishop class waits for C.3.6's read of Basilisk's
        own opposite-bishop scale, which measures the same thing. The
        inputs that pick the class also key the correction-history
        tables (C.5.2's E7).
      - Kill rule: on tablebase positions from Basilisk's own games, the
        scaled evaluation raises drawn-position overclaims by more than
        won positions gain. Then gate.
      **Closed 2026-12-04, no change** (maintainer, accepting C.5.2's
      packet §11.1; BAS-D25). Nothing was built.
      - **No static class fit, and candidate A is dropped.** Its three
        class multipliers take 0.022% off corpus C's held-out loss, and
        the endings' lost half points are not a scale problem, so a
        scale has no measured defect to repair. The donor scalers the
        rebuild did not port, and E3's order question, have no measured
        cost either. The held-out tooling is not built without a fit.
      - The scale-factor and complexity numbers stay on C.7's surface.
      - **Retry trigger:** the game audit on a later gate's games shows
        opposite-bishop or pawn endings losing verdict half points (none
        at six men or fewer in C.5.2's games), or C.7's screen finds a
        scale number active.
    - [x] **C.5.4** `[I2]` Group B families by measured kind
      It was C.5.5 until 2026-12-04.
      Group B families by measured kind (archived 6.8.b–e).
      The families: KR-KP, KQ-KRP and KR-KB; bishop-pawn fortresses and
      promotion races, with the KBP-K deficit treated as bishop-pawn
      technique. Deterministic theory, truth and closure cases come before
      fitting, each shown to fail on its defect. The covariant local cluster
      is fitted on training and validation data only.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - KR-KN and KR-KB at a flat 4/64, and KRP-KB unscaled (C-129).
      B.9.3's verdicts over its 0.5% line, routed here 2026-11-16
      (`analysis/b93_hard_verdicts_2026-11-16.md` §2, §5, §6):
      - V3: KRP-KR's draw rules 1, 4 and 5 and its other scales under the
        floor call 1.9% to 6.9% of wins drawn. V4: the KRPP-KRP table,
        5.5%. Each rule is narrowed within its own terms until the
        instrument's exhaustive KRP-KR read (KRPP-KRP: the seeded 2M
        sample) puts it at or under 0.5%, or it is dropped.
      - V6: the pawnless scales 4 and 14, one number per class, which
        the tables contradict in 0.8% (KRP-KR) to 41% (KQ-KRN) of
        positions. KBB-KB's scale 4 joined them after V1 (B.9.5): its
        same-coloured draws left the site for the dead rule, and the
        exhaustive read gives 0.507%. KR-KN is worst for the search: it resolves only 80%
        of the sampled misses. A position-dependent rule per class (KR-KN,
        KR-KB, KQ-KR with minors) is read with the same instrument.
      The 2026-11-17 read of V3, V4 and V6
      (`analysis/c75_routed_verdicts_lab_2026-11-17.md`, the instrument's
      `--dump`; nothing shipped):
      - V3 and V4 are discounts floored at 24/64, not verdicts, and a
        depth-8 search resolves 98% to 100% of their errors. V3 is exact
        with the defender to move. With the attacker to move its errors are
        mostly rook skewers: excluding the skewer gives rule 1 0.55%, rule
        5 0.70%, the floor region 0.88%, and every further cut tried gives
        up ten to forty correct draws per error removed.
      - V4 stays at 3.8% without skewers: the table is indexed by the
        leading pawn's rank alone and its errors are positional, so it
        wants a fitted table.
      - V6, exhaustive: KR-KN's scale 4 is wrong in 18.9%, KR-KB's in 6.0%.
        The wins follow the minor's distance from its king, the defending
        king on the edge and the side to move (classical Stockfish's KRKN
        features). The repair is a fitted, position-graded evaluator per
        class; narrowing the one number cannot be exact.
      - Acceptance for a floored site is its search-resolved residual or a
        gate, not B.9.3's 0.5% share of positions the scale touches.
      A Rarog prior, 2026-11-26 (`analysis/rarog_import_2026-11-26.md`
      §4), candidate B, researched with the promotion races and
      implemented and tested or dropped there:
      - A pawn-race term in pawn endings only: the difference, in ranks,
        between each side's nearest unstoppable passer's plies to queen
        (a clear path, and the enemy king outside the square counting
        the move, or its own king guarding the rest of the path), times
        one weight. Neither donor has it.
      - On `sf_16`: −0.087% held-out cross-entropy alone, −0.034% beside
        the pawn-ending scale (about +83 cp a rank), active on 1.1% of
        rows. Fitted beside C.5.3's A, never before. It reads both kings
        and the side to move, so it cannot live in the pawn entry as
        keyed now.
      - Kill rule: on pawn endings of seven men or fewer from Basilisk's
        games, its sign does not agree with Syzygy clearly more often
        than the evaluation without it.
      **Closed 2026-12-04, no change** (maintainer, accepting C.5.2's
      packet §11.3; BAS-D25). Nothing was built; the routed verdicts stay
      known limitations. Under §2, *Known defects*, they are gaps (read
      2026-12-04, `analysis/b93_hard_verdicts_2026-11-16.md` §10): floored
      or class-wide discounts that claim no verdict, so the decision is
      this leaf's to make.
      - **V3 kept.** KRP-KR lost 11 half points in 973 games, none
        against the frontier, ten at one-move nodes; five of its six
        thrown wins were played at a score above 400.
      - **V4 kept, with no fitted table.** The table is silent at the
        roots where KRPP-KRP's wins are thrown: 52 of 55 were played
        above +150.
      - **V6 kept, with no fitted evaluator.** KR-KB and KR-KN lost 3 half
        points in 254 games, converted all 72 won entries, and are
        absent from the trees.
      - **Candidate B dropped.** No pawn ending of six men or fewer lost
        a half point in 1,242 games, so its kill rule has nothing to beat.
      - KR-KP, KQ-KRP, KR-KB and the bishop-pawn fortresses lost 0 to 7
        half points each.
      - **Retry triggers:** for each family, three or more half points
        lost by Basilisk in it in one gate's games against a foreign
        engine, read by the game audit; for V4 also, C.5.6's cohort
        showing the discount, not the search, hiding the winning move.
    - [x] **C.5.5** `[R2]` Lower-yield remainder
      It was C.5.6 until 2026-12-04.
      Lower-yield remainder (archived 6.10.a–d): KPs-K and KP-KP first; KQ-KP
      and KQ-KR reconciled across budgets; KR-KN, KNN-KP and KNN-K theory and
      rule 50; implement only what has a measured defect, occurrence and a
      valid closure.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - KNN-KP: an additive drive plus a blockade term, never a replacement
        score (C-130); the KXK corner-to-king ratio (C-39); the KBN-K drive's
        speed and a distance-to-mate table option (C-144).
      - B.9.3's V5, kept 2026-11-16: KBN-K's known win is wrong in 0.69%
        of positions, where the bare king forks a minor. Depth 8 resolves
        79% of them. Retry trigger: a KBN-K game lost to a fork or trap in
        any gate's conversion read.
      - A prior for KQ-KP (2026-11-11, `analysis/rarog_import_2026-11-11.md`;
        Rarog's D.6.24): Rarog's fortress rule zeroed 172,256 positions with
        the pawn on the seventh, and 26.7% of the quiet ones are wins for
        the queen, most with her king three or four squares from the
        queening square. A rule here discounts, never zeroes, and is read
        by B.9.3's enumeration before it lands.
      **Closed 2026-12-04, no change** (maintainer, accepting C.5.2's
      packet §11.4; BAS-D25). Nothing was built.
      - Its families (KPs-K, KP-KP, KQ-KP, KQ-KR, KR-KN, KNN-KP, KNN-K)
        lost no half point as the side to convert, and KNN-KP is reached
        in 2 games of 15,788: none has the measured defect the leaf asks
        for.
      - **V5 stays a known limitation**, and its retry trigger stands: a
        KBN-K game lost to a fork or trap in any gate's conversion read.
        None of 42 KBN-K games was lost or drawn. V5 is a defect, a known
        win the tables contradict, and the one exception §2, *Known
        defects*, keeps (maintainer, 2026-12-04).
      - Retry trigger for the families: BAS-D25's, three or more half
        points lost in one of them in a gate's games against a foreign
        engine.
    - [x] **C.5.6** `[R2]` Rook-ending only-move precision: three questions
      It was C.5.4 until 2026-12-04.
      Archived 6.8.a; BAS-E53. Rescoped 2026-12-04 (maintainer, accepting
      C.5.2's packet §11.2) and retagged from `[R3]`: until then the leaf
      studied all 68 one-winning-move nodes with a held-out split and
      compared search, evaluation and knowledge explanations. More depth
      is already refuted (BAS-E53).
      - **The measured kind** (BAS-D25): 79% of the head's discards in
        tablebase endings are played where one or two moves keep the
        result, the keeping moves are quiet, and rook endings with pawns
        hold 54% of them. In games Stockfish 16 HCE discards as much. The
        family's bound is 2.4 Elo, so the leaf plays no games and has no
        gate of its own.
      - Three questions, each registered with a frozen prediction and
        falsifier before its first number:
        1. BAS-E53's narrow-node cohort re-read on the head beside
           Stockfish 16 HCE (`tools/diag/narrow_node_probe.py`). Its
           91.3% against 99.4% predates the evaluation rebuild, and in
           play the gap is not there.
        2. On that cohort and `tools/diag/krppkrp_cohort_v1`, at deployed
           nodes: `mate_drive_eg` shut in rook endings with pawns
           (`src/eval_endgame.h`; it still fires in KRP-KR and KRPP-KR
           beyond ±200).
        3. The same for the Lucena scale in `krpkr_scale` held under
           KQ-KR's score.
      - A change that moves the cohort is read by
        `tools/diag/endgame_game_audit.py` on the next evaluation gate's
        games, not gated alone. If neither arm moves it, the leaf closes
        as a justified no-change.
      **Closed 2026-12-04, no change** (BAS-D26, registered before any
      number; zero games). Neither arm moves the cohort.
      - **Q1, level.** At 64,000 nodes on BAS-E53's 841 frozen nodes the
        head keeps 156 of the 161 narrow nodes and Stockfish 16 HCE 156,
        three discordant each way (z 0.00). The head of 2026-09-07 kept
        147 at 60,000. Every miss is a KRPP-KRP node; both keep all 82 of
        KRP-KR's.
      - **Q2, null.** With the mate drive shut in rook endings with pawns
        the head keeps 155 (3 gained, 4 lost, z −0.38) and loses 2 mid
        nodes. The arm changes 141 of the 841 moves and `bench 13` by
        −7.9%.
      - **Q3, null.** With the Lucena lift held to 300 cp it keeps the
        same 156 and loses 1 mid node. It changes 95 moves and `bench 13`
        by +6.7%. A constructed Lucena position scores 2,170 on the head
        and 321 on the arm, so the join is real; on this cohort the head
        no longer misses where it acts.
      - V4's retry trigger (C.5.4) is not tested: no arm switched the
        KRPP-KRP table off.
      - **Retry trigger:** BAS-D25's family trigger in KRP-KR or KRPP-KR
        on a later gate's games, or a narrow-node set extracted by the
        head of the day that misses nodes where the drive or the lift
        changes the move.
    - [x] **C.5.7** `[V]` Endgame closure record and the standing audit
      Archived 6.9, 6.10.e and 6.11, as the endgame gate and closure.
      Rewritten 2026-12-04 (maintainer, accepting C.5.2's packet §11.5):
      with C.5.3, C.5.4 and C.5.5 closed without a change, the cluster has
      nothing to gate of its own.
      - **A closing record.** Every reject, gap and retry trigger of the
        cluster in one place: candidate A and C.5.3's donor scalers,
        candidate B, V3 to V6, and C.5.6's outcome.
      - **The standing read.** `tools/diag/endgame_game_audit.py` is run
        on every later evaluation gate's games, both arms. Its per-family
        discards are the endgame veto in play beside the truth bracket,
        and no correctness veto may be traded for aggregate gain.
      - If C.5.6 changes the engine, that change is read by the audit on
        the next evaluation gate's games (C.5.6), not by a gate here.
      Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
      IDs are its items):
      - C-24: KRPP-KRP has seven-man truth, and it is the family C.5.2
        read most closely (BAS-D25). Gates without tablebases expose
        static small-endgame scores (C-147).
      **Closed 2026-12-04, no change.** The cluster ends on this record
      and changes nothing in the engine.
      - **Rejected or not built**, each with its retry trigger in its
        leaf:
        - candidate A, a static class fit, the donor scalers the rebuild
          did not port and E3's order question (C.5.3; BAS-D25);
        - candidate B, a fitted V4 table and a fitted V6 evaluator
          (C.5.4);
        - the lower-yield remainder's rules and drives (C.5.5);
        - the mate drive shut in rook endings with pawns, and the Lucena
          lift held under KQ-KR's score (C.5.6; BAS-D26). Their bench
          movements are C.7's information.
      - **Kept as known limitations:** V5 (C.5.5), a defect and the one
        exception §2, *Known defects*, keeps; V3, V4 and V6 (C.5.4), gaps
        under §2's definition, not built.
      - **Gaps:**
        - endings of eight men or more, and seven-man families other
          than KRPP-KRP, have no truth, so the audit cannot see them;
          C.4.1's phase read is their only cover (BAS-D25);
        - the defender's side of only-move precision: BAS-E53's frozen
          nodes are the winning side's alone;
        - V4's trigger is untested: no arm switched the KRPP-KRP table
          off;
        - queen endings with pawns, only-move precision: no mechanism
          known, on H.1's list.
      - **Retry triggers**, every one read by the standing audit:
        BAS-D25's family trigger (three or more half points lost by
        Basilisk in a family in one gate's games against a foreign
        engine, or clearly more than its opponent); C.5.3's
        (opposite-bishop or pawn endings losing verdict half points, or
        C.7's screen finding a scale number active); V4's and V5's; and
        C.5.6's.
      - **The standing read**, a standing contract from today (§2):
        `python tools/diag/endgame_game_audit.py <games.pgn> --tables D:/chess/tablebases/syzygy3456 --tables D:/chess/tablebases/syzygy7 --out <run>/endgame-audit.json`
        on every later evaluation gate's games, both arms, and on every
        frontier or field read's. It is read by family against the base
        arm and the triggers above. A family where the candidate
        discards three or more half points more than the base arm, or a
        trigger that fires, goes to research before the gate's verdict
        is recorded. It takes about a minute.
      - **The family line, changed 2026-12-06** (maintainer, on
        BAS-E70's research read). A fixed three half points flagged
        some family in 89% of gates of that size with the arms' labels
        swapped at random, and counted three discards in one ending as
        three.
        - The line is now the tool's flag: with
          `--candidate <the candidate's name>` added to the command
          above, a family is flagged when the candidate discards more
          half points in it than the base and a margin that large
          comes with probability under 0.05 when each game's two
          engines trade places at random. A game is the unit.
        - On BAS-E70's games that flags some family in 16% of such
          draws, and none as played (KRPP-KR reads 0.32).
        - What it gives up: a family needs five games one way to reach
          the line (four read 0.06), and on BAS-E70's games only 6 of
          the 49 families with a discard could reach it. The retry
          triggers, which are counts and not margins, stay the cover
          for rare families.
        - The tool also prints each arm's won and drawn positions to
          move in a family, so discards read as rates.
      - **No evaluation form changed**, so C.6's second cycle has no
        endgame form change to follow (C.6, *What is left for a plain
        cycle*).
- [x] **C.6** Nonlinear HCE SPSA or a written skip
  Nonlinear HCE SPSA (archived 8.10): only live, frequent terms Texel cannot
  price, such as the king-danger map, from a zero-game activation and
  curvature screen; a written skip if the surface is flat.
  It was C.7 until 2026-12-04, C.6 until 2026-11-28 and C.9 until
  2026-11-25.
  Ahead of the second refit cycle since 2026-12-04 (maintainer): the
  first cycle is done (BAS-E66), so this leaf's screen reads its
  constants around Basilisk's own fitted linear values, and the
  second cycle (C.7) then refits that surface to whatever this leaf
  moves.
  Scope since 2026-11-25 (maintainer; the rebuild packet's §8 and §13):
  the rebuilt evaluation's structure constants, which no static fit
  prices: the phase limits, the lazy thresholds, king danger's
  threshold and divisors, the complexity and scale-factor numbers.
  They ship at the donor's values until this leaf fits them, so a
  written skip is not open while one of them is unfitted.
  C.3.5's inventory of them is this leaf's surface list, and the
  constants become tune-build options here.
  From C.3.6, 2026-11-27 (the packet's R8 and Amendment 2):
  - The first refit cycle froze the 22 king-danger knobs
    (`KingAttackWeight`, `SafeCheck`, `Kd*`) and `SpaceWeight`, and
    routed them here. They join this leaf's candidate surface, read by
    its activation and curvature screen like any other coordinate.
  - The null refits' stage vectors (`tools/results/c36-screen-A/N/fit`,
    `c36-screen-A2/N/fit`) show how far a static stage walks them.
  - The 36 imbalance knobs are not on this surface: games cannot price
    them, and C.7 holds their pin.
  - The scale-factor and complexity numbers stay on this surface: C.5.2
    sent them to no static fit (its packet's §7), and C.5.3 closed
    without one (maintainer, 2026-12-04). C.5.3's retry trigger includes
    this leaf's screen finding a scale number active.
  From C.5.6 (2026-12-04, BAS-D26; information for this leaf's screen,
  not a decision). Two endgame-layer terms that are not on the surface
  list move the search far more than they move its answers:
  - `mate_drive_eg` (`src/eval_endgame.h`; its 5 and 4 frozen and
    untraced, C-36) shut in rook endings with pawns: `bench 13` −7.9%
    (3,247,714), 141 of BAS-E53's 841 frozen moves changed, and the same
    share of only-moves found (155 against 156 of 161). Fewer nodes for
    the same answers there; whether the saved nodes buy depth that wins
    games is not measured. A switch or coordinate for it alters moves, so
    its gate is a strength gate.
  - The Lucena lift in `krpkr_scale` (up to 128/64) held to 300 cp:
    `bench 13` +6.7%, 95 moves changed, the same 156. A constructed
    Lucena position scores 2,170 on the head against KQ-KR's median of
    448: the join is not monotone, and no cost of it is measured.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - The nonlinear sweep (C-122); initiative and mop-up are untraced (C-47,
    C-36); the king-danger clamp (C-113).
  - The lazy thresholds' refit (C-98, moved from C.7 on 2026-11-26): the
    two exits' thresholds and their npm divisor are on this surface. A
    runtime threshold clears the caches (C-42) once they are tune-build
    options.
  Split 2026-12-04 (maintainer, at the leaf's opening): it held a
  design step and an engine change besides its measurements.
  **Closed 2026-12-06** with C.6.4 (BAS-E69, BAS-E70): one rule-7c
  tune over the 53 coordinates, its theta baked whole and kept at H1
  (+4.9 ± 3.0 Elo, a first-crossing estimate). `bench 13` is
  3,781,256 and the 53 are labelled fitted; no written skip.
    - [x] **C.6.1** `[R2]` Surface, activation rule and registration
      Zero games; written from Basilisk's code and its existing reads.
      - **The candidate list:** every numeric constant of C.3.5's
        inventory and the 23 knobs, each with its site, what it gates
        and what it interacts with. The categorical ones (the outpost
        and mobility-area ranks) and the gauges are held fixed, each
        with its reason.
      - **The activation measure and the selection rule**, frozen
        before any read: which coordinates rule 8's sweep takes and
        which the tune may take, in rule 7c's shape.
      - **The own-value rule** for a constant the sweep reads flat or
        the tune leaves quiet. It settles the lead text's "a written
        skip is not open while one of them is unfitted".
      - **The sweep's classification and the prediction**, frozen, and
        the registration.
      **Closed 2026-12-04** (BAS-E69;
      `analysis/c61_hce_surface_2026-12-04.md`):
      - **The surface:** 58 coordinates, 35 structure constants and
        the 23 knobs (§2). The gauges, the material-class definitions,
        the categorical masks, the imbalance knobs, the Lucena lift and
        every search coordinate stay fixed (§3). Three knob divisors
        are re-gauged exactly, so a step resolves (§4).
      - **No selection by screen.** The activation read proves each
        coordinate live and drops only an inert one (§7). The sweep
        decides the skip and the rails; a flat WAC column drops nothing
        (§8; BAS-S61's Amendment 2).
      - **The tune** is registered in rule 7c's shape, seed 69001, held
        at 2,000 (§9); C.6.4 registers the gate.
      - **The own-value rule** (§10) is a recommendation: a constant is
        Basilisk's own when a Basilisk measurement set or confirmed it.
        The maintainer rules on it before C.6.4's bake.
      - **Amended the same day, before any read** (the packet's
        Amendment 1, an independent review): the surface is 53. The
        passer king-proximity cap left (it is the passer tables'
        width), and four staircases left as form. The small weights
        are re-gauged exactly and seven knob ranges narrowed, so every
        coordinate but `KdBlockers` has two steps of room. Two false
        invariants were restated. The sweep sets no rails and its loss
        column decides nothing. The own-value rule became three labels
        (fitted, tune-held, unmeasured). The gate is release against
        release after the bake, a departure C.6.4 registers.
      - **Ruled 2026-12-05** (maintainer, on research's
        recommendation, before C.6.3's reads): the own-value labels
        stand (fitted, tune-held, unmeasured; theta baked whole), and
        C.6.3's sweep reports and skips nothing, B.6's form. So C.6
        closes on the tune's labels, not on a written skip.
    - [x] **C.6.2** `[I2]` The constants as tune-build options
      The coordinates C.6.1 names become `BASILISK_TUNE` options, with
      the activation instrument C.6.1 specifies. The release build's
      `bench 13` stays 3,525,148 exactly. A runtime lazy threshold
      clears the caches (C-42).
      **Closed 2026-12-04** (`73ae43b`, `7f851df`; BAS-E69):
      - **The options.** The 30 structure coordinates and the 23 knobs
        are Tune-build UCI options `Eval*` from `src/eval_structure.h`;
        a release build reads each as a constant at its seed.
      - **The re-gauges are exact** (the packet's A1 prediction hit):
        release `bench 13` 3,525,148, and the served and verdict hashes
        over corpus C's 209,444 validation rows (fb1ed67763bb0dac and
        270adb10f69078c5) are equal in the base, the release and the
        Tune build at its defaults.
      - **The vector schema is v2.** The engine's loader, the tuner's
        `--init` and `bake.py` refuse a v1 vector, where two knobs were
        eighths; `seed_transplant.py` converts an older header's (from
        `060e0ee`: 0 slots moved).
      - **Tests** in CTest and CI's Tune step: `test_eval_tune` (the
        wire, the caches, colour symmetry at moved values, A1.4 at every
        range end and three corners) and `eval_tune_reuse` and
        `eval_tune_box` (a reused process searches as a fresh one; the
        box's corners and two first-iteration arms exit 0). The wire
        test failed first on two coordinates the tracked suites never
        reach, so it can fail; three corpus positions now reach them.
      - **The screen driver**, `tools/diag/c6_screen.py`, reproduces
        L_C(R) = 0.08880492 on the tuner's 197,304 rows before any read
        and refuses otherwise (proven on a truncated row list). It was
        dry-run on two coordinates' activation and one's sweep, as
        instrument checks; C.6.3 reads every point itself.
      - `generate_spsa_surface.py --rule7c c6` writes the 53-coordinate
        surface; `KdBlockers` alone is under one step.
    - [x] **C.6.3** `[V]` Activation read and curvature sweep
      C.6.1's activation read, then rule 8's sweep (`bench 13` and WAC
      at 100k nodes, 0.5× to 2×) under its frozen classification. Both
      count fixed nodes, so a busy host changes only the wall time.
      It reports and skips nothing (maintainer, 2026-12-05): WAC is a
      tactical suite that cannot see most of these positional
      coordinates, and the loss column decides nothing.
      **Closed 2026-12-05** (BAS-E69; `tools/results/c63/`, agent-run,
      zero games, on the Tune build of `73ae43b` archived with its
      hashes: `bench 13` 3,525,148 and both validation hashes):
      - **Activation: all 53 live, none inert.** Every range end moves
        `bench 13` (105 of 105); the fewest rows moved is
        `EvalPawnlessLow` at 4, 271 rows.
      - **WAC is chaotic here.** Solved runs 254 to 272 over the 208
        points (the seed 269); a coordinate's five points spread 0 to
        15. The frozen rule reads 7 flat, 34 curved and 12 monotone,
        but the seed is at or above every point on 43 of 53: curved
        mostly says the seed solves most. It decides nothing.
      - **The loss column** (beside, deciding nothing): 17 intervals
        above 0 of 208, against about 5 by chance. Smaller complexity
        weights for passers, outflanking and infiltration; a larger
        middlegame offset; a larger pawnless low step and a smaller
        high one; smaller mate-drive weights; a higher first lazy
        threshold (accuracy side only). No scale factor improves it.
      - **No skip** (ruled 2026-12-05); no rail (Amendment 1). The
        tune runs on all 53.
    - [x] **C.6.4** `[V]` The tune and its gate
      One rule-7c SPSA over the coordinates C.6.3 passes, then theta's
      gate: both on an idle host, both the maintainer's runs, and the
      gate's games read by §2's standing endgame audit. The lazy
      thresholds' trade of accuracy for speed is priced only here.
      **Prepared 2026-12-05** (`174da1a`; BAS-E69's pre-run record):
      the final-PGO Tune binary (`bench 13` 3,525,148, manifest clean),
      the 53-coordinate rule 7c tune file, the reuse and box checks on
      that binary, and the wrapper's dry run. The maintainer starts
      the tune; it pauses at 2,000 for the read.
      **The tune, 2026-12-06** (BAS-E69): STOP_QUIET at 2,000, no fault;
      theta held, 46 of 53 moved and none by a whole step
      (`analysis/c64_constants_2026-12-06.md`), baked whole in `bb522d9`
      (`bench 13` 3,781,256, equal to the tune binary's at theta).
      **The gate** is registered (BAS-E70) and prepared: SPRT `[0,3]`,
      release against release, cap 20,000 pairs; its pre-game checks
      pass, the bracket with no hard failure.
      **The gate, 2026-12-06:** H1 at 8,162 pairs, +4.9 ± 3.0 Elo, one
      time loss to a host stall. The verdict is held: the standing audit
      puts KRPP-KR at the line (the candidate 17 half points, the base
      14) and C.5.3's retry trigger fires for both arms (pawn and
      opposite-bishop endings), so both go to research first (BAS-E70).
      **The research read, 2026-12-06** (BAS-E70's ruling; zero games):
      no hold, theta is kept.
      - Theta rescales KRPP-KR nearly uniformly: the general factor is
        50 and 52 of 64 at every position of the gate's games, the
        pawn-up side's value about 5% higher, and no flag or sign
        differs. Won and drawn positions are told apart as before.
      - The count is what exchangeable arms give. The candidate had
        more winning plies to move (4,335 against 3,196); with that
        exposure its conversions read 0.22 to 0.56, both arms let
        defences go at the same rate, and by result the family's games
        cost the candidate 9 half points and the base 13.
      - The line of three half points flags some family in about nine
        gates of ten at this sample. The maintainer changed the line
        the same day (C.5.7, *The family line*; §2).
      - C.5.3's trigger is the head's, not theta's: both arms fire it,
        on moves played at a winning score. It is met, and the five
        positions do not make C.5.3's case. C.7.1's gate is read by
        the same audit; no leaf is added.
      **Closed 2026-12-06: theta is kept** (BAS-E70, ACCEPTED).
      `bench 13` is 3,781,256, and the 53 coordinates are labelled
      fitted, as the vector the gate accepts (the C.6.1 packet's
      A1.6).
- [x] **C.7** Refit cycles and relational forms
  It was C.6 until 2026-12-04, C.5.2 until 2026-11-28 and C.8 until
  2026-11-18. Split on 2026-12-05 (below, before C.7.1).
  Refit cycles (archived 8.9): regenerate data with the accepted
  head, refit the whole surface with a new untouched test split, and
  gate each cycle; repeat while a cycle accepts; stop at the first
  that does not.
  The first cycle was pulled forward into C.3.6 on 2026-11-26
  (maintainer): corpus C, BAS-O19 and BAS-E66. This leaf starts
  from its result: it begins with the second cycle if BAS-E66 kept
  the refit, and it stops at once if BAS-E66 read H0.
  BAS-E66 kept the refit on 2026-11-27: H1, +14.3 Elo [+8.8, +19.8]
  (a first-crossing estimate). So this leaf begins with the second
  cycle, from R (`bench 13` 3,525,148) on corpus C.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`;
  IDs are its items):
  - Refit cycles diminish (+11.0, then +6.7 in Rarog), so size from
    earlier cycles' games (C-123); priors (C-68); scores re-dumped
    after each refit (C-69).
  From the first cycle, 2026-11-27 (research's review;
  `analysis/c36_own_forms_2026-11-26.md`, Amendment 2):
  - **What is left for a plain cycle.** A second pass on corpus C
    from R moved 0 of 1,244 slots (BAS-O20's null). Corpus A to C
    was a change of evaluation form, and K moved +5% and +15%; the
    next corpus differs by a few units a slot. So the second cycle
    follows the endgame cluster's form changes (C.5), as this order
    already has it, and is not run on unchanged forms. The residual
    investigation (C.4.1) opened no form change.
  - **The knob stage, before the second cycle's method is
    registered.** The first cycle froze its 59 knobs (the packet's
    R8).
    - The 22 king-danger knobs and `SpaceWeight` are C.6's.
    - The 36 imbalance knobs are pinned at C.3.4's values. Their
      retry trigger is the stage on the whole training set
      (`--ks-positions 0`), from small first steps, with a bootstrap
      interval on its validation gain and a null pass that does not
      move. The maintainer rules on the pin here.
  - **A pre-game check.** The refit's loss against the base by
    phase and by ending class, paired, with a bootstrap over games,
    before any game. R read −2.60e-4 [−4.13e-4, −1.08e-4] at phases
    0 and 1. A class that loses with its interval below 0 is
    reported to research before the SPRT. The review's scripts
    (`tools/results/c36/review/`) are the recipe; this leaf makes
    them a tool.
  - A loss delta does not size a cycle's Elo: R moved the loss by
    0.13% and `bench 13` by 9%.
  **Decided 2026-12-04** (maintainer, on the leaf's opening review;
  it supersedes "is not run on unchanged forms" above):
  - **The second cycle runs, after C.6 and from its head.** A plain
    cycle has something to refit with no form changed. BAS-O20's null
    is a second pass on the corpus R was fitted on, so it moves
    nothing by construction and says nothing of a new corpus; corpus
    C was played by the shipped vector, never by R. C.6's constants
    move the linear optimum, so one cycle after C.6 covers both.
  - **The imbalance pin stands** as a decision: the 36 knobs stay at
    C.3.4's values, with the retry trigger above.
  - **The pre-game check is built here, with the cycle that consumes
    it**, and proven live by reproducing Amendment 2's tables exactly
    (phases 0 and 1: −2.60e-4 [−4.13e-4, −1.08e-4]).
  - **The conversion to centipawns stays a gauge** (`CONVERSION_S`).
    Folding it into the values would cost precision and a gate for no
    strength case, and the network's output takes a scale of its own
    in Phase F.
  - The cycle's gate is read by §2's standing endgame audit, both
    arms.
  **Split 2026-12-05** (maintainer): the leaf held one measurement and
  gains a form cluster.
  - The plain second cycle is C.7.1, exactly as decided on 2026-12-04.
  - C.7.2 to C.7.6 ask whether the evaluation lacks relational forms:
    terms that price two things together (a pawn and a pawn, a king
    and a pawn, a piece and its own king) where the surface prices
    each alone. No measured defect names them, so the first of the
    five is research and may refuse.
  - C.7.7 keeps the rule above: a cycle follows whatever was accepted,
    and cycles repeat while one accepts.
  - The target does not move: the best hand-crafted evaluation, and
    Stockfish 16 with `Use NNUE=false` beaten (§1).
  **Renumbered 2026-12-07** (maintainer, at C.7.2's opening): every
  family can be read in the tools alone, so the static screen moves
  ahead of the build. C.7.3 builds the screen's instruments and C.7.4
  runs the network read and the screen. The build, the fit and gate,
  and the further cycles, which were C.7.3 to C.7.5, are C.7.5 to
  C.7.7. This section's references carry the new numbers; BAS-O24 and
  BAS-E71 carry the old ones (HISTORY's map).
    - [x] **C.7.1** `[V]` The second cycle, on unchanged forms
      The plain cycle of the parent's 2026-12-04 decisions: a new
      corpus played by C.6's head, the whole surface refitted with a
      new untouched test split, the pre-game check built and proven
      here, then the gate, read by §2's standing endgame audit. No form
      changes. Its corpus is also C.7.6's second corpus, so the form
      cluster is fitted on twice the rows and against this leaf's
      vector.
      **Closed 2026-12-07: the refit is not kept** (BAS-O24, BAS-E71). The
      head stays at `bench 13` 3,781,256.
      - **The corpus and the fit.** Corpus D is 1,000,000 games by C.6's
        head. The refit moves 1,021 of 1,450 values, by 2 units at the
        median, and lowers D's validation loss by 0.057%.
      - **The gate** reached its cap of 20,000 pairs unresolved: −0.5 ±
        1.9 Elo, LLR −2.30, no fault. The standing audit flags no family.
        C.5.3's trigger fires, and research's read of it holds nothing
        (BAS-E71).
      - **What it says.** On unchanged forms, a new corpus of the head's
        own games and a whole-surface refit moved `bench 13` by 8% and
        gave no strength the gate could see. A loss delta does not size a
        cycle's Elo: a second datum.
      - **What stays.** Corpus D, for C.7.6, its test split unclaimed. The
        pre-game check (`tools/texel/pregame_check.py`). A repair of the
        tuner's model, which held a constant C.6 had tuned, with rows in
        CI that fail on the old form.
      - **Routed at the close** (2026-12-07): the inputs to the form cluster
        are in C.7.2, the next corpus's book in C.7.7, the gate's size in
        C.7.2 and C.8.5, the drawn queen ending in H.1 and the stopped
        iteration in H.2.
    - [x] **C.7.2** `[R3]` Relational forms: design and registration
      Added 2026-12-05 (maintainer). Zero games; the design is written
      from Basilisk's own code and its measured evidence. Due before
      C.7.3. It was held `(ANY TIME)` until C.7.1 closed on 2026-12-07.
      - **The question.** The fitted surface is 1,244 slots, and most
        price one piece or one pawn: twelve 64-square tables, the
        mobility tables, the single pawn-structure slots. A relation
        is read in few places: `ConnectedMg/Eg`, `ShelterStrength`
        and the storm tables, `KingPawnDistanceEg`, `KingProtector`
        and the passers' king tables. Does a wider relational surface,
        fitted on game results, hold strength the present one cannot
        express?
      - **The candidate families**, cheapest in time first. The leaf
        completes, prunes or replaces the list:
        1. A slope of the tempo by non-pawn material, beside the kept
           flat tempo (`Tempo`; `served` in `src/eval_rb.h`). BAS-O18
           and BAS-O20 read a tempo that fades to nothing with the
           phase as worse on both corpora (pooled z −5.9): that form
           moved the offset and the slope together, so the leaf says
           what those reads leave open. A tempo meets every margin
           the search compares a static evaluation with, so the leaf
           also says whether this is a static form or a coordinate
           for C.8.5.
        2. Pawn-to-pawn tables: an own pair and an own-enemy pair by
           file distance and both ranks. They belong with the pawn
           structure in `PawnEntry.score`, so they cost time only on
           a pawn-table miss. They overlap the connected tables and
           the isolated, backward, doubled and lever slots.
        3. King-to-pawn geometry: a pawn by its file and rank offset
           from its own king and from the enemy's, and pawn pairs on
           the king's wing. They belong where the entry keeps the
           shelter (`PawnEntry.king_safety`, valid for a king square
           and castling rights). They overlap shelter, storm, the
           king-pawn distance and the passers' king tables, and feed
           nothing to king danger unless the design says so.
        4. The mobility tables split by queens on or off the board.
        5. A piece's placement relative to its own king's wing.
        6. Piece-square corrections by a material regime (queens on or
           off, and the piece count). They do what the taper and
           C.6's phase limits do, in another form.
        The last two sit in the piece loop or need further incremental
        sums, so they pay in nodes a second.
      - **The boundary** (maintainer, 2026-12-05; `docs/DESIGN.md` §2).
        The evaluation stays hand-crafted:
        - every table is indexed by a chess relation a person names
          and can read (a file distance, a rank, the king's wing,
          queens on or off);
        - no piece-square table is selected by the king's square or by
          a zone of king squares;
        - no index, zone or grouping is derived from a network;
        - no engine-evaluation label enters a corpus: the values come
          from game results in Basilisk's own corpora.
        A family that needs more than this is refused, whatever it
        would gain.
      - **What it must answer first.** The evidence in hand is against
        an easy gain:
        - C.4.1 opened no form change, and the reference's king and
          passer values gain nothing in Basilisk's search (BAS-E68);
        - BAS-O20's two added forms read below δ on both corpora;
        - a static screen is a weak predictor of games (BAS-O14);
        - result labels are noisy and shared by a whole game, and a
          wide table has sparse cells: C.3.6's refit of 1,244 slots
          moved the loss by 0.13%.
        So the leaf names the cheapest read that can kill each family
        before engine code exists, and says whether that read runs in
        the tools alone, ahead of the build.
      - **It registers**, per family: the four questions with file and
        symbol; where the term is computed, its place relative to the
        two lazy exits and its budget in ns a node, priced at 1.5 Elo
        a percent (BAS-M31); the admission rule on held-out rows, split
        by game, with a bootstrap over games; the falsifier; and the
        gate. For the fit: a prior toward zero on the new slots whose
        strength is chosen on validation (C-68), a least count of
        observations under which a cell stays at zero, and a test
        split no selection has read. Forms and corpus do not change
        together: the candidate is the head with the new slots, and
        every existing value is held (settled 2026-12-07, below; the
        first text had the base "fitted on the same corpora", which
        C.7.1 left no vector to be).
      - **For the maintainer at its opening:** whether a network may
        serve as a measuring instrument here, as C.9's zero-game
        reading against Stockfish 19 does. A static copy of that
        reading, by family, would locate missing forms and label no
        corpus. It accepts nothing either way.
        **Answered 2026-12-07** (maintainer): yes, to locate forms.
        Stockfish 19's residuals may propose families beyond the
        listed six. The values still come from game results, and the
        boundary above stands (BAS-O25).
      - **From C.7.1** (2026-12-07; BAS-O24, BAS-E71). Information for the
        design and not a decision. Where it contradicts the text above,
        which was written before C.7.1 ran, the leaf settles the point:
        - **The base.** C.7.1 leaves no vector of its own. The gate's base
          is the unchanged head (`bench 13` 3,781,256), fitted on corpus C
          alone. So "fitted on the same corpora" above does not hold, and
          forms and corpus change together at C.7.6's gate unless a
          control separates them.
        - **The controls in hand.** BAS-E71 is the game-level measure of
          the corpus alone (−0.5 ± 1.9 Elo). A fit with no new forms on
          the same C and D pool is the one for the static admission rule.
        - **The free surface.** Whether C.7.6 frees the whole surface, or
          holds the head's values where the new forms do not overlap them,
          is this leaf's to design. On unchanged forms the whole-surface
          refit moved 1,021 of 1,450 values, lowered D's validation loss
          by 0.057% and gave no strength the gate could see.
        - **The unit is the start, not the game.** C and D share their
          opening books, so a read or fit that pools them bootstraps over
          `start_id` and counts the pool as about 1.6 corpora.
        - **The splits.** D's test split is unclaimed, and this leaf
          registers its claim over C and D. D's validation split has been
          read by a fit, for K and for the stages' stop.
        - **An extension of the corpus** needs a new disjoint book, as in
          C.7.7.
        - **The gate's size.** The maintainer found BAS-E71's 20,000 pairs
          far too long and wants a shorter gate. It was sized at +5 Elo
          alone, and with no difference between the arms `[0,3]` needs
          about 39,400 pairs to reach H0. The registration sizes the gate
          at zero as well as at the expected gain, and puts the bracket
          and the cap to the maintainer before any game. One option was
          offered and is not approved: `[0,10]` nElo with a cap of 5,000
          pairs, under two hours. A quick simulation, not a registered
          read, accepts a true +8 Elo 97% of the time there, +5 69% and
          +3 29%.
        - **The endgame bracket's log** prints the candidate's failures
          and not the base's, and a position that fails at three budgets
          may be one search event (BAS-E71, *Research read of the hold*).
          If the gate uses the bracket, its registration says how both
          arms are read. The veto's tolerance is still open from C.2.8.4.
      - An independent review is recorded as an amendment before any
        read, as C.6.1's was. The leaf closes with its handoff once
        that review is recorded. `NOT_WORTH_PURSUING` is C.7.4's
        verdict, by BAS-O26's rule, and drops C.7.5 and C.7.6.
      - **Designed 2026-12-07**
        (`analysis/c72_relational_forms_2026-12-07.md`; BAS-O25,
        BAS-O26, BAS-E72). Zero games and nothing read. Open until the
        independent review is recorded as the packet's Amendment 1.
        - **The maintainer's answers at the opening.** A network may
          locate forms (above). The static screen moves ahead of the
          build, as C.7.3 and C.7.4.
        - **Worth building?** Not known yet, and nothing is built on a
          guess. Every family can be read in the tools alone, so the
          screen runs first, under a frozen rule. Research expects it
          to close the cluster: a cluster admitted, 0.25.
        - **The families.** Ten: the tempo's slope; two pawn-pair
          tables; two tables of a pawn's offset from a king; a mobility
          correction without queens; pieces by file distance to their
          own king (the list's item 5); and three added, pieces by file
          distance to the enemy king, the opposition and a passer's
          blocker. Item 6, the regime tables, is pruned to a ceiling
          read, and pawn pairs on the king's wing are pruned.
        - **Forms and corpus.** The candidate is the head with the new
          slots, and every existing value is held: the fit frees the
          new slots only. In the screen a nested control prices what a
          refit of the overlapped terms alone would gain, and a family
          must add over it.
        - **The fit.** The start is the unit. A ridge prior toward
          zero, its strength chosen on validation. A cell seen in under
          2,000 train rows or 1,000 starts stays at zero. C's and D's
          test splits are claimed once, in C.7.6, before any game.
        - **The gate.** Three options go to the maintainer (BAS-E72): a
          fixed 8,000 pairs, 2.7 hours, research's pick; SPRT `[0,5]`
          with a cap of 10,000 pairs, 3.3 hours; a fixed 6,000 pairs,
          2.0 hours. The maintainer chooses before any game.
        - **The tempo's level** goes to C.8.5 as a candidate
          coordinate, whatever the screen says of the slope.
      - **Closed 2026-12-08**, `READY_FOR_IMPLEMENTATION` for the
        instruments. Zero games and nothing read. The packet's
        amendments bind where they differ from the block above.
        - **The review** (Amendments 1 and 4, a separate session):
          accept with named changes. As designed, the rule could have
          admitted a refit of old values as a new form. Research's
          answers are Amendments 3 and 5.
        - **Every line is read on the net:** what a family adds beyond
          freeing the existing slots it overlaps. A family passes at a
          net of 2.0e-5, or 4.0e-5 where it costs time; the cluster at
          a joint net of 8.0e-5. A table that could hold a material
          level or a tempo is fitted with its cells summing to zero.
        - **Five families added** (Amendment 2), so fifteen: pawn pairs
          with their files kept, own and enemy; a piece's square by its
          own and by the enemy king's wing; and the list's item 6, the
          piece-square corrections without queens, now a family that
          can be admitted. 2,919 slots.
        - **Held for the maintainer:** the two king's-wing tables (F13,
          F14). The review reads them as a piece-square table selected
          by a zone of king squares. They are not read until the
          maintainer rules.
        - **The network read gains a label column:** each family's
          table fitted to Stockfish's expected score and scored on the
          game result. It tells a form whose cells results cannot
          estimate from one with nothing in it for results. It is
          computed after the screen is recorded, admits nothing and
          supplies no value. A label other than the game result stays
          the maintainer's question (`DESIGN.md` §2).
        - **The gate:** the maintainer chose a fixed 8,000 pairs on
          2026-12-07, an exception to §2 rule 5 for BAS-E72.
        - **The instruments were built while the review ran,** on
          research's direction with the maintainer's leave of
          2026-12-07. No family was read before Amendment 5.
    - [x] **C.7.3** `[I1]` Relational forms: the screen's instruments
      Added 2026-12-07 (maintainer, at C.7.2's opening). Building began
      on 2026-12-08 while C.7.2's review ran; no read ran before the
      review was recorded. Tools only: no file under `src/` changes and
      `bench 13` stays 3,781,256. Builds the packet's §14 as its
      Amendments 2, 3 and 5 change it:
      - the tuner's two dumps, the tail weights and named coefficient
        columns;
      - the fifteen families' features from a FEN;
      - the offset-model screen, read on the net over each family's
        control, with its four method gates, each proven on a
        known-bad input;
      - the network read's sampling, labelling and regressions, with
        its live control, its label column and its refusals.
      It closes as built, with the one command for the labelling run.
      **Closed 2026-12-08, as built.** Zero games, no family read, and
      `src/` is unchanged.
      - **Built:** `--dump-tail` and `--dump-columns` in the tuner;
        `tools/texel/relational.py`, `tools/texel/relational_screen.py`
        and `tools/diag/net_read.py`, each with its tests in CI.
      - **The four gates pass at `aaa78e4`,** and each fails on its
        known-bad input (BAS-O26, *The method gates*).
      - **Two Returns, both answered before any read.** One group's best
        values alone are not the head's, so `Connected` is read on its
        recovery (the packet's Amendment 6). And the pool's games favour
        White by more than the head says, worth 1.37e-5, 69% of a
        family's line: a table could be credited with it, so every read
        carries a free constant for White (Amendment 7).
      - **The labelling command:**
        `python tools/diag/net_read.py label --out tools/results/c74-netread --engine D:/chess/engines/stockfish/stockfish-19-windows-x86-64-universal.exe`.
        It goes on where it was after a stop.
    - [x] **C.7.4** `[V]` Relational forms: network read and static screen
      Added 2026-12-07 (maintainer, at C.7.2's opening). Zero games.
      - The labelling run: Stockfish 19 on 200,000 train rows at
        200,000 nodes and 800,000 more at 25,000, about 84 minutes of
        the host (BAS-O25). The maintainer cleared the agents to run it
        on 2026-12-07.
      - The network read orders the families and may add up to four,
        by one amendment of the packet. It admits and drops nothing.
      - The static screen then runs once, and BAS-O26's rule is applied
        as registered and amended.
      - The label column is computed only after the screen's result is
        recorded.
      - A cluster admitted: the close goes to research for the build's
        handoff. None admitted: the cluster closes
        `NOT_WORTH_PURSUING`, C.7.5 and C.7.6 are dropped, and the
        passing families go to H.1's list.
      **Closed 2026-12-08: a cluster is admitted** (BAS-O25, BAS-O26).
      Zero games.
      - **The cluster:** F6 `MOBILITY_QUEENLESS`, F11
        `PAWN_PAIR_OWN_FILES`, F12 `PAWN_PAIR_ENEMY_FILES`, F10
        `PASSER_BLOCKER` and F15 `PSQT_QUEENLESS`. Joint net +4.28e-4,
        bound +4.14e-4, against a line of 8.0e-5; +4.45e-4 on
        validation.
      - **F4 and F5 pass and do not fit the 5 ns.** They go to H.1's
        list. F1, F7, F8 and F9 fail.
      - **The network read** named no further family. Its order agrees
        with the screen's at 0.83 over the ten, and its label column
        finds no family that results hide.
      - Nine families pass against a predicted two, and the joint net
        is past the falsifier of the leading hypothesis, that little
        was left. The screen reads static loss; it accepts no strength.
    - [x] **C.7.5** `[I2]` Relational forms: build behind a switch
      It was C.7.3 until 2026-12-07. Added 2026-12-05 with C.7.2. It
      runs only if C.7.4 admits a cluster, on the handoff research then
      writes as an amendment of the packet. The admitted families
      behind one build switch, with their tuner slots on vector schema
      v2 and in the surface file. With the switch off the release
      `bench 13` and the validation hashes are unchanged. The pawn
      entry's validity (pawns, king square, castling rights) is tested
      for every cached term, and the caches' misses are counted in a
      Diag build against the packet's budgets. Reviewed independently
      before any diagnostic.
      **Closed 2026-12-08, as built and reviewed.** The five tables are
      behind `EVAL_RELATIONAL`, off by default: 1,884 slots, 1,750 free.
      With the option off `bench 13` is 3,781,256.
      - **The cost was over its line.** The tables at 0 cost 2.07% in
        pooled nodes a second against a hold at 1.0%. One rewrite with
        the same function read 2.46% and is reverted. The cause is not
        measured.
      - The maintainer waived the line for this cluster on 2026-12-08, so
        that the gate decides (BAS-E72, Amendment 6).
    - [x] **C.7.6** `[V]` Relational forms: fit and gate
      It was C.7.4 until 2026-12-07; its static screen is the new
      C.7.4. Added 2026-12-05 with C.7.2. Runs C.7.2's registration
      (the packet's §9 to §11; BAS-E72):
      - the fit of the admitted families' slots, every existing value
        held;
      - C.7.1's pre-game check, and the one claim of C's and D's test
        splits;
      - the cost in nodes a second, priced before any game;
      - the gate against the head, on the instrument the maintainer
        chose, read by §2's standing endgame audit;
      - the frontier pair at `3+0.03` and `10+0.1` (BAS-M32, BAS-M33)
        at the close.
      It closes `NO_CHANGE` when the gate does not keep the cluster,
      and the switch stays off.
      **Closed 2026-12-08, `NO_CHANGE`: the cluster is not kept**
      (BAS-E72). `EVAL_RELATIONAL` stays off and the head stays at
      `bench 13` 3,781,256.
      - **The fit.** The first one returned under its check, because the
        tuner lacked the screen's level anchors. The second, with them, is
        the screen's model. It gains 2.88e-4 of loss on the pooled
        validation, and the same on the test splits (bound +2.38e-4).
      - **The gate:** 16,000 games, +1.5 ± 3.1 Elo, one-sided 95% bound
        −1.06 against a line of 0, no fault. The candidate searched 2.06%
        fewer nodes a move.
      - **The standing audit** flags no family. C.5.3's trigger fires, and
        research's read of it holds nothing (BAS-E72).
      - **What it says.** A static gain well past its line came out at
        +1.5 Elo net of a 2.07% cost, and the gate cannot tell that from
        zero. A loss delta does not size a change's Elo: a third datum.
      - **No frontier pair:** it follows an accepted gate (the cluster
        shape's stage 7), and the head did not change.
      - C's and D's test splits are claimed and spent.
      - The retry record, with F4, F5 and F14, is in H.1.
    - [x] **C.7.7** `[V]` Further cycles while one accepts
      It was C.7.5 until 2026-12-07. Added 2026-12-05, to hold the
      parent's rule. A cycle from the head, on a corpus that head
      played, when C.7.6 was accepted; then again while a cycle
      accepts, stopping at the first that does not. It closes without
      a run when C.7.6 was not accepted or was dropped.
      From C.7.1 (2026-12-07): its refit was not kept, so this leaf runs
      only if C.7.6 is accepted. Its corpus takes a new opening book,
      disjoint from the one corpora C and D share (BAS-O24). Building it
      reads `A:/`, which needs the maintainer's permission first.
      **Closed 2026-12-08 without a run:** C.7.6 was not accepted, and
      C.7.1's refit was not kept either. What it would have inherited, for
      whichever leaf next refits the surface on game results:
      - **The book and the test split.** A new opening book, as above. C's
        and D's test splits are spent, so it needs a new one.
      - **The pool's White bias.** The games favour White by more than the
        head says: the relational fit's free constant reads +12.2 and
        +4.4 units in the two halves. The tuner fits it beside the slots
        with `--white-constant`.
      - **F15's fixed cell.** The knight on h8 is under the least count and
        reads 0 beside cells that carry the knight's level.
      - **The old values beside the tables.** In all thirteen families the
        screen first read, the net is above the gross, so the old values
        carry part of what the tables say. Refitting them beside the tables
        was this leaf's cycle, and is now one of H.1's two retries.
- [x] **C.8** Joint re-fit on the new evaluation
  It was C.10 until 2026-11-25.
  One joint SPSA over the registered cp-valued search coordinates, including
  B.4's value surface if it exists, then PGO and SPRT `[0,3]`.
  Scope (maintainer 2026-11-12): this is the classical stage's big fit,
  properly investigated and as long as it needs: it finds the joint
  optimum of the engine's parameters on the new evaluation and finishes
  the best HCE engine before C.9's freeze and C.10's release.
  Several nights are acceptable, with large early moves and a slowly
  decaying schedule. Rule 7c's ceiling does not bind it; its own
  registration sets the horizon and the stop.
  Since 2026-12-03 (C.4.5's close) the quiet stage's unread work runs
  first, as C.8.3 and C.8.4, so that the fit is made on the stage the
  engine keeps.
  C.8.3 closed `NO_CHANGE` on 2026-12-08 (BAS-S68), so the stage the
  engine keeps is today's, and the fit is made on it.
    - [x] **C.8.3** `[R3]` The quiet stage's unread work: design
      Added 2026-12-03 (maintainer, at C.4.5's close;
      `analysis/c45_node_split_2026-12-02.md` §9, §13, §14.2 and §18).
      The item was H.2's, and C.4.5's counts put both of its wastes
      over H.2's 3% line. C.8.1 and C.8.2 moved to C.8.5 and C.8.6 for
      it (HISTORY), so that the stage is settled before the fit's
      surface is chosen. Zero games; the design is written from
      Basilisk's own code.
      - **What C.4.5 read** (the corrected rule's figures):
        - the quiet stage, its score with the quiets' part of the sort
          and of generation, is 73.1 ns of Basilisk's node (19.3%)
          against Stockfish 16's 40.8 (14.1%): 40% of the gap outside
          the evaluation;
        - 72% of scored quiets are never delivered, as in Stockfish
          (73%), which scores fewer at 3.0 ns each against 7.5. Their
          ceiling is 13.8% of the node and their floor, the score
          alone, 6.6%;
        - 55% of them are left when the count rule stops the stage and
          45% when a cutoff ends it. The stages a cutoff ends on the
          first quiet delivered, 0.061 a node, cost about 19 ns a node
          to deliver one move;
        - 0.70 delivered quiets a node are pruned before the make,
          four in five by futility, each fetched from the picker and
          tested for check first: 3.9% of the node.
      - **From H.2** (`analysis/rarog_import_2026-11-30.md` §3.3 and
        §5 D, after Rarog's D.21): B.8.8 §7 closed "scoring fewer
        quiets": the best is unknown until all are scored, so no exact
        form exists and the item is a playing change. Only the count
        rule ends the stage here, and a stage entered after it scores
        nothing. Rarog's futility drops every quiet left, so its lead
        is larger than Basilisk's can be. The prior Rarog carries is
        Trinity's record of a like change, 18% faster on game
        positions and +18.6 ± 3.9 Elo. It is unverified here.
      - **The first candidate to price:** a refutation stage ahead of
        the generation, as Stockfish 16's, which costs it 0.6 ns a
        node and answers the first-quiet cutoff without generating.
      - **The ceilings are time, not Elo.** Every form changes move
        order or what is searched, so the design is read with the
        mechanisms it touches: the picker, the count rule, futility
        and the histories that order the quiets.
      - **It registers** the form, its falsifier, the count that
        qualifies it (C.4.5's counting patch counts what a changed
        stage still scores and delivers) and the gate. It closes with
        a handoff, or with `NO_CHANGE`, which drops C.8.4.
      **Closed 2026-12-08, `NO_CHANGE`: the refutation stage is not
      built** (BAS-S68; `analysis/c83_quiet_stage_2026-12-08.md`). The
      head stays at `bench 13` 3,781,256, and no game was played.
      - **The forms, priced.** Only a refutation stage ahead of quiet
        generation (two killers and a countermove, Stockfish 16's
        shape) has a mechanism: it answers the stages a cutoff ends,
        and those the count rule ends within the stored moves. Scoring
        fewer quiets has no exact form. Futility ending the stage is a
        pruning change of about 2% of the node. Futility before the
        fetch has no exact form, since the check test chooses a
        quiet's pruning branch.
      - **The review** (independent, before any read) accepted the
        design with changes: a stored move's encoding is tested, the
        slots are read at the stage, and the stored moves are tried
        whether or not the count rule has fired.
      - **The count.** On the head's own tree, with the stored moves
        kept and never delivered, they would save 10.0 ns a node,
        2.65%, against the line of 11.4 ns (3%). The read is inside
        the band that the unit times' convention decides, and was
        ruled as frozen.
      - **What it says.** A stored move is the cutting move in 47% of
        cutoff stages, as predicted. But half the stages have no
        stored move that passes, and the count rule closes a stage
        inside them in 3.5% of its stages, where 16% was predicted.
        Nine tenths of the saving is the cutoff route.
      - **C.4.5's "32% against 20%"** compares unlike counts. Like for
        like the gap to Stockfish 16 is 0.060 quiet stages a node, of
        which the stored moves answer a little over half.
      - The record and its retry trigger are in H.2.
    - [x] **C.8.4** `[I2]` The quiet stage: build and gate
      Added 2026-12-03 with C.8.3, as the expected shape: C.8.3's
      handoff confirms, splits or replaces it. One gated change, as
      H.2's line said: built to the handoff, qualified by the counts
      C.8.3 registers, then its game gate, which is the maintainer's
      run. It lands before C.8.5 chooses the fit's surface.
      **Closed 2026-12-08 without a build:** C.8.3 closed `NO_CHANGE`,
      which drops this leaf. The handoff it would have built is the
      packet's §9 as its Amendment 2 amends it.
    - [x] **C.8.5** `[R2]` Joint-fit investigation and registration
      It was C.8.1 until 2026-12-03.
      From C.4.1 (2026-11-28; `analysis/c511_residual_2026-11-27.md`
      §19.2), a hypothesis this leaf reads or drops: the donor's king
      and passer values are worth 30 and 67 Elo more than the head's in
      the donor's search and nothing in Basilisk's (BAS-O22, BAS-O23,
      BAS-E68). If a search and its evaluation suit each other that
      strongly, a part of the 20 Elo the donor's evaluation holds at
      equal nodes may be reachable only by fitting the two together.
      Registers the surface, the horizon, the schedule and the stop
      before any game. Decided from this leaf's own analysis, not from
      expectations set earlier (maintainer 2026-11-12). Its questions:
      - which coordinates join: every live search coordinate that passes
        B-102's relevance read on the new evaluation, and evaluation
        coordinates if the analysis says they belong, omitted if it says
        they do not.
      - B-107 (search and evaluation never share a tune) is Rarog's old
        lesson, not a settled rule here: this leaf verifies it, reading
        the Rarog evidence behind it and testing it on Basilisk's own
        engine before the surface is chosen.
      - the per-coordinate steps from curvature, and the starting steps;
      - one long decaying schedule against restarted blocks, and the
        horizon's games against the drift model. B.5.6's packet read a
        restart as a higher gain by another name, with no unlock (its
        §4 and §7): an input here, not a ruling;
      - the gate's bracket and cap for a fit of this size. From C.7.1
        (2026-12-07, maintainer): BAS-E71's 20,000 pairs were far too
        long. The cap is sized at zero gain as well as at the expected
        one, and the maintainer chooses the bracket and the cap.
      From C.7's split (2026-12-05, maintainer), two questions that
      open only if C.7.6 lands a form change or C.7.2 hands a
      coordinate here. C.7.6 landed none (2026-12-08, BAS-E72), so the
      first, on C.6's options, does not open; the tempo level stays a
      candidate coordinate, as C.7.2 ruled:
      - C.6.4 tuned king danger, the phase limits and the lazy
        thresholds on the forms of its day, and C.6.1's packet (§15)
        plans no second tune. Do C.6's 53 options stand, take one more
        rule-7c night alone (no code: C.6.2 built them), or join the
        joint surface?
      - the tempo. C.7.2 ruled on 2026-12-07 (its packet's §5): the
        slope by material is a static form, read by BAS-O26; the level
        is what the search must be fitted with, and is a candidate
        coordinate here whatever the screen says of the slope.
      Rarog import input (2026-11-30,
      `analysis/rarog_import_2026-11-30.md` §3.4 and §5 C, after Rarog's
      E.5): mechanisms priced both ways before the surface is chosen.
      **Decided 2026-12-03** (maintainer, at C.4.5's close): none is
      priced, and C.8 gains no switch leaf and no pricing leaf.
      - Each cluster of Phase B passed its gate whole, and no table,
        term or slot was priced alone. The import would have given
        each candidate a switch that removes it alone and read its
        tree value at equal nodes beside its cost in nodes a second,
        removing those whose cost exceeds their value by 2 Elo.
      - C.4.5 priced the cost alone
        (`analysis/c45_node_split_2026-12-02.md` §14.1), at BAS-M31's
        1.5 Elo a percent: correction history is 9.7 ns a node and
        must earn 3.9 Elo; pawn history, the continuation table three
        plies back, low-ply history and the check bonus's exchange
        test are 1.2 to 3.1 ns each and must earn 0.5 to 1.2.
      - Four of the five cost less than the 2 Elo the rule needs, and
        less than a pricing match resolves. The costs are a floor and
        an input to this leaf's surface, not a ruling on any
        mechanism.
      - These verdicts are the classical line's. Under the network the
        node is dearer and the same tables a smaller share of it, so
        Phase F prices them again.
      **Closed 2026-12-09: the tune is registered** (BAS-S69;
      `analysis/c85_joint_fit_2026-12-09.md`, reviewed and amended). The
      head stays at `bench 13` 3,781,256.
      - **The case for it.** All of B.6.7's 170 values stand unchanged on a
        replaced evaluation. Its fit is worth +6.0 Elo [−1.0, +13.0] here,
        3,000 games, where the old evaluation read +28.2 at a first
        crossing.
      - **The surface:** 177 coordinates. 168 are B.6.7's; two of its 170
        were exactly redundant and leave. The relevance read does not
        choose: its correlation with B.6.7's own gradients is +0.09.
      - **B-107** is unsupported, and untested directly. One evaluation
        coordinate joins, the tempo level, as C.7.2 ruled. The evaluation's
        scale was read in games (−9% is −5.6 Elo [−12.8, +1.6]) and stays
        off. PROCESS still says the two never share a run; changing that
        sentence is the maintainer's decision.
      - **The steps** are the generator's. No zero-game read showed a
        usable curvature.
      - **The horizon** is 4,000 iterations, 120,000 games, in one run of
        rule 7c's shape, and a third night only on a live window. Restarts
        buy nothing in the drift model.
      - **The gate's instrument** is fixed before the tune's read at 2,000.
        Without a choice by the maintainer it is SPRT `[0,3]`, cap 12,070
        pairs.
      - **C.4.1's hypothesis is dropped:** its retry trigger was C.6's tune
        of the king-danger knobs, and none passed the line.
      - **E7's switch** stays out: it is categorical, and C.5.2 found no
        game-level cost to recover.
    - [x] **C.8.6** `[V]` The joint fit, PGO and gate
      It was C.8.2 until 2026-12-03.
      Runs C.8.5's registration, then the fitted-constant analysis, the
      bake, PGO and the SPRT.
      **Closed 2026-12-10 (`ACCEPTED`; BAS-S69, BAS-S70,
      `analysis/c86_constants_2026-12-10.md`):**
      - BAS-S69 finished `STOP_QUIET` at 4,000 iterations (120,000 games,
        0 faults, 0 rail stops; 0–2,000 LIVE +2.6 SD, 2,000–4,000 quiet
        +0.3 SD; internal gain +23.4 Elo, null SD 9.3; 167 of 177 rounded
        centres moved, `EvalTempo` unchanged at 36).
      - Baked in `5d90d0b` (73 search-parameter lines, 94 kernel literals;
        SPSA surfaces synced in `f5e319e`), `bench 13` **3,450,032**
        (−8.76%, identical to the tune binary's replay); 59/59 Release
        CTest, 24/24 endgame conversion, WAC 100k 260/300, C.2.7 bracket
        439/450/462 vs. 440/456/459 (0 hard failures).
      - BAS-S70 (SPRT `[0,3]` nElo, cap 12,070 pairs, final-PGO PEXT
        release vs. release): **H1 accepted** at 5,510 games (LLR +2.95,
        first-crossing **+13.1 ± 5.2 Elo**, **+23.1 ± 9.2 nElo**, W/D/L
        1,540/2,638/1,332, 0 faults). Standing endgame audit clean
        (`flagged: none`; 98 vs. 109 half points discarded). Fingerprint
        updated to **3,450,032**.
  Cluster 1's margins (RFP, futility, razoring) were fitted on the eval
  before B.10's flip, which moves it by 31.7 cp mean; B.6.7's joint fit
  re-reads them on the B head, and this leaf refits them on the new
  evaluation.
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Correction-magnitude terms on the surface (B-69); search and
    evaluation never share a tune (B-107); `scale_ratio.py` after B.10 and
    C (B-108); the qsearch margins as coordinates (B-25).
  - The lazy items (C-98, C-42) were written for the retired evaluation's
    `LAZY_MARGIN`, which no longer exists. On the rebuilt evaluation they
    are C.6's (corrected 2026-11-26), and below. C-42 applies here only if
    C.8.5 puts the thresholds on the joint surface: a runtime threshold
    clears the caches.
  - Code audit 2026-10-27 (§6.3 E7; C.5.2's until 2026-11-05): first the
    correction's size at the scaled endings' recogniser returns (B.14
    already took the four draw verdicts), then the switch, skip the
    correction when the evaluation came from a recogniser, read with the
    search surface.
    From C.5.2 (2026-12-04, maintainer; the packet's §8 and §11.6): the
    exact recognisers' families (KP-K, KBP-K, KNN-K) discarded nothing
    in 1,019 games, so E7 has no game-level cost to recover at this
    budget. Its switch is judged on the search's own meters.
  - The lazy-evaluation thresholds, a behaviour-changing question, moved
    here from the throughput leaf on 2026-11-05 so that C.9 freezes them.
    Corrected 2026-11-26: the code audit's E8 (§6.3) described the
    retired evaluation, a single cut at 700 with no npm term. The
    rebuilt evaluation (C.3) has the donor's form:
    - two exits (`lazy_skip`, `src/eval_rb.h`): the first after
      material, imbalance and pawns at `LAZY_THRESHOLD_1` = 1400, the
      second after pieces, mobility, king safety and passers at
      `LAZY_THRESHOLD_2` = 1300;
    - each compares half the sum of the two halves with its threshold
      plus a 64th of the non-pawn material;
    - an exit skips the families after it. Winnable, the scale factors,
      the endgame layer and the mate drive still run.
    They ship at the donor's values and are on C.6's surface (C.3.5's
    inventory, `tools/diag/rb_structure_constants.tsv`), so C.6 fits
    them and C.9 freezes them. This leaf reads them again only if
    C.8.5 puts evaluation coordinates on the joint surface.
- [x] **C.9** `[V]` Freeze the classical evaluation
  It was C.11 until 2026-11-25.
  Checkpoint and freeze (archived 8.11).
  - Re-measure the same-search deficit against a fresh classical-Stockfish
    hybrid at the C head, plus conversion, the truth cohort, NPS and a 1T
    pool gauntlet.
  - Revalidate the score scale, mate bounds and every endgame floor.
  - Re-read the HCE frontier field (BAS-M18) with the C head: the aim's
    meter, in the field and head to head (2026-11-18).
  - Its 1T pool gauntlet, clock- and node-annotated, is D.1's loss-analysis
    source: nothing after the freeze changes a move or the speed (the
    speed pass is C.4's since 2026-11-28), so those games are the play
    of D.1's entry head (2026-11-05).
  - Ablate low-information mechanisms.
  - Freeze the classical evaluation.
  - Its games are C.10.1's fitting data: the frozen head's own score at
    each move, the material and the result (2026-11-21).
  Rarog audit inputs (2026-10-24, `analysis/rarog_audit_2026-10-24.md`; IDs
  are its items):
  - Conversion compared within one pool only (C-146).
  Rarog import input (2026-11-21, `analysis/rarog_import_2026-11-21.md`
  §2.4):
  - A zero-game reading of the C head's evaluation beside the deficit,
    by RAR-O10's recipe: the evaluation alone scored against Stockfish
    19's expected score at 1,000,000 nodes on 10,000 positions from
    Basilisk's own games, with Stockfish 11's classical evaluation and
    the C.0 head as anchors, by material class. It locates where the
    programme moved the evaluation and accepts nothing. Its prior is
    Rarog's read of the 2026-11-14 head (C.2.10).
  **Closed 2026-12-13 (the classical evaluation is frozen; BAS-M36 to
  BAS-M39, BAS-O27, BAS-O28, BAS-E73, BAS-P70):**
  - **The freeze.** `src/`'s evaluation and its constants stay as they are at
    `85b0aab`, `bench 13` **3,450,032**, until the NNUE stage. C.10.1 changes
    what is printed, not a move. C.10.9's board changes the order of the
    moves and so the count, to 3,175,461, and not the evaluation. A wrong
    result or a legality defect still reopens it; a strength idea goes to
    Phase H.
  - **The aim's meter.**
    - Head to head the head is **−15.6 ± 8.0** against Stockfish 16 HCE
      (BAS-M36, from −12.9 ± 7.9 in BAS-M32). C.6's and C.8's self-play gains
      do not show against this opponent.
    - In BAS-M18's field it rates **3602.5** [3596.6, 3609.2], second, 2.5
      below Stockfish 16 HCE and 199 above its 2026-11-18 rating (BAS-M37).
      So the aim is close and not met.
  - **The four targets:** 3607.0 against BAS-M16's 3416.3 (BAS-M38). Rarog
    2.8.0: +86.0 ± 21.9 (BAS-M39).
  - **The same-search deficit** (BAS-O27): +27.7 ± 8.0 at equal nodes,
    unmoved since BAS-O21's +28.0, from +217.3 at C.0. The equal-time +52.9
    overstates it: the oracle's bridge rebuilds before every evaluation the
    sums the speed pass put into the board.
  - **The evaluation alone** (BAS-O28): closer to Stockfish 19's expected
    score than Stockfish 11's, Stockfish 16's classical and the C.0 head's.
    The gain since C.0 is on the full board and in the rook and light
    endings. No pawn-race defect shows.
  - **Conversion**, within the pool: 6.3 games thrown per 1,000, against 11.3
    for BAS-M16's head and 23.3 for 1.10.0.
  - **The truth cohort** (the C.2.7 bracket, the head's kept run against
    C.2.7's head): 27 positions of 480 failed at two or more budgets against
    28, sign test 0.71. `endgame_budget_bracket.py veto` blocks on three
    clean-win discards (`KBPP-KB/EG0745`, `KNN-KP/EG0457`, `KNN-KP/EG0471`)
    and `endgame_bracket_read.py` holds two positions, `KQ-KRP/EG0691` and
    `EG0699`, out of moves at 21,000 and 64,000 nodes and won at 190,000. KQ-KRP
    and the retry triggers were then read in the games (BAS-M36): no hold.
  - **Floors and mate bounds.** `floors_grid.py` passes: KQ-K, KR-K, KBB-K
    and KBN-K 600 of 600 each, KBN-K's five budgets 120 (floor 112), the
    wrong-bishop and correctness suites. Release CTest 59 of 59. In the
    reads' games every winning mate score the head printed, 48,087 of them,
    was won, and every score of its known-win band.
  - **The score scale.** In the frontier pair an even chance of winning lies
    at about 123 internal units at material 55 to 61 and 303 at 17 and
    below, against 135 and 334 in BAS-C14's fit. `scale_ratio.py` was not
    run: its B.0 inputs are gone, and the search constants were refitted on
    this evaluation.
  - **Low-information terms** (BAS-E73): three of 63 carry nothing
    (`BadOutpost`, `WeakLever`, `KdBlockers`). They stay: from the code,
    not from a read, removing them cannot gain 1% in nodes a second.
  - **NPS** (BAS-P70): −1.09% [−1.44, −0.74] against 1.11.0.
- [x] **C.10** Interim release after the evaluation programme
  It was C.13 until 2026-11-25.
  Maintainer decision 2026-10-24: the evaluation programme's head is released
  as 1.12.0 once C.9 closes, as Rarog cut 2.6.0 from its C head. Since
  2026-11-21 (maintainer) the release first prints its score on a fitted
  scale (C.10.1), so 1.12.0 is the first release whose +1.00 means an even
  chance. Since 2026-11-26 (maintainer) the remote is cleaned before the
  cut (C.10.3, C.10.4).
  **Added 2026-12-13 (maintainer), both before the cut:**
  - **A transparent logo: done 2026-12-13.** `logo/basilisk.png`, 1080 by
    1080 and 344 KiB, is the main logo (maintainer) and the README shows it
    at 256. It is `logo/basilisk_light.png` made as Rarog made its own: the
    flat background cleared, the edge pixels given a partial alpha and the
    mark's own colour, the mark centred on a transparent square. One file
    reads on a light and a dark page. The eight older logos stay.
  - **A new board, written from scratch** (C.10.8 to C.10.11), on what Manta's
    and Rarog's boards do. It comes before the cut's SPRT, which must play the
    faster binary.
    - [x] **C.10.1** `[I1]` Reported score and WDL in Stockfish's form
      Added 2026-11-21 (maintainer; `analysis/rarog_import_2026-11-21.md`
      §2.1, after Rarog's D.7.12). Output only: no search or clock
      decision reads the printed score, and `bench 13` is unchanged. Its
      constants are fitted on the frozen head (C.9), and nothing after
      the freeze changes a move, so they are the release's.
      - **The form is Stockfish's, whole** (`src/uci.cpp`,
        `win_rate_params`, `win_rate_model`, `to_cp` and `wdl` at
        `sf_19`).
        - The material is `m` = pawns + 3 × knights + 3 × bishops +
          5 × rooks + 9 × queens, clamped to [17, 78] and divided by 58.
        - `a(m)` and `b(m)` are cubics in that value.
        - An ordinary score prints as `round(100 · v / a(m))` at the
          root's material, held below the tablebase band.
        - The win rate is `1 / (1 + exp((a − v) / b))` in permille, the
          loss the same at `−v`, the draw the rest.
        - `UCI_ShowWDL`, a check option off by default, adds
          `wdl W D L` after the score and its bound on every `info` line.
        - Mates and tablebase results print as they do today
          (`format_info_line`, `src/search_root.cpp`).
      - **The constants are Basilisk's own,** fitted on its own games as
        Stockfish fits its own on fishtest's games.
        - The data is the frozen head's games from C.9's reads: its own
          score at each move it searched, the material, and the result
          from its side. The leaf records the games, the control and the
          positions kept.
        - **Which of C.9's games matters** (C.9, 2026-12-13). The form
          assumes an even match, and the field's opponents are weaker: at a
          score within 30 of zero the head takes 55.7% there and 48.7%
          against Stockfish 16 HCE. An even chance at material 55 to 61
          reads 101 internal units in the field and 123 in the frontier
          pair. BAS-M36's 3,000 games (188,478 positions) are the even
          ones; the field's and the pool's would make the printed score
          too large.
        - Mate scores and scores in the clamped bands are left out, and
          each material count from 17 to 78 needs a stated minimum of
          positions.
        - `a` and `b` are fitted per material count by maximum likelihood,
          then each by a weighted cubic.
      - **The tool** is new Basilisk Python, `tools/wdl_fit.py`, with
        tests. Its tests recover known constants from synthetic games and
        check the reader's side and filters. It reports the calibration in
        bands of the printed score, observed against predicted W / D / L,
        and its check mode fails unless the source holds the fitted
        constants. Rarog's tool of the same name is the method reference
        (`78d4681`); no Rarog value crosses.
      - **Tests:**
        - +100 prints at an even chance, and the map is monotone at every
          material.
        - The rates are defined at every material a board can hold, sum to
          1,000 and are mirrored.
        - The field appears only when the option is on, and the option
          reaches the engine.
        - A search's nodes, move, internal score and line count are equal
          with the rates shown or not.
      - **Known limit** (Rarog's read): the model has no term for a proven
        draw, so draws next to zero run above its prediction. That is
        recorded in the calibration, not repaired.
      - The changelog says that scores now mean an even chance at +1.00
        and that `UCI_ShowWDL` shows the rates.
      - The constants are checked again at E.3, and refitted per network
        at F.6.
      - **Return 1, 2026-12-13 (BAS-C16): the fitting data.** The tool is
        built and tested. The fit on BAS-M36's games failed its registered
        check: scores from −125 to −25 lose up to 0.077 more often than it
        says. The form assumes an even match, the head lost that one by 15.6
        Elo, and the miss follows the opponent's strength through zero. No
        engine code is written.
        - **A:** the same games, with the opponent's shift fitted and left
          out of the engine.
        - **B (recommended):** BAS-S70's games, both arms, the frozen head
          against the same evaluation. It is even by construction, it is how
          Stockfish fits its own, it fills all 62 material counts, and F.6
          can repeat it for a network that has no even opponent. Its cost:
          it describes a game against an equal that shares the head's
          errors, so it under-states losses against other engines.
        - The two are level on held-out games (log loss 0.5470 and 0.5489).
          The choice moves what +1.00 stands for by about 12%.
      - **Tools that read the printed score** (BAS-C14's reason against a
        new scale). Four sort moves by fixed limits in internal units:
        `replay_read.py` (300), `pgn_time_census.py` (300, 800, 1,500),
        `won_battery.py` (1,500 and its band) and `scale_ratio.py`. The
        commit that changes the output names the new unit in each, and D.1
        reads them in it. `wdl_fit.py --printed-with` turns the games of a
        rescaled engine back into internal units, for E.3 and F.6.
      - **Closed 2026-12-13 (BAS-C16; the maintainer chose B).**
        - The constants are BAS-S70's fit, both players, 528,565 positions:
          +1.00 stands for 138 internal units at material 58, 227 at 17 and
          below and 120 on the full board. The worst miss in a band is 0.037
          against the rule's 0.05.
        - The scale is `ScoreScale` (`src/win_rate.h`), used where the info
          line is formatted and nowhere else. `bench 13` 3,450,032, CTest 60
          of 60.
        - The one line without rates is the depth-0 line of a root with no
          legal move, which is Stockfish's form.
        - **For E.3:** a check on new games compares two fits, so it needs an
          even match, both players read, `--printed-with` and the intervals;
          `--check` alone asks for equality.
    - [x] **C.10.3** `[R2]` Remote inventory and the ruling
      Added 2026-11-26 (maintainer): too much is pushed to the remote,
      some of it things that do not belong there at all, and it leaves
      before the next release. The rule is the maintainer's of
      2026-11-25: the remote holds the project and its source, as lean
      as possible. This leaf removes nothing. It ends in a list the
      maintainer signs, class by class.
      - **The tree.** Every tracked path is classified: the engine and
        what builds, tests and releases it; what the working method
        needs (the rules, the roadmap, the ledger, the procedures); and
        what is neither. Measured 2026-11-26, the tree with BAS-M28
        noted: 940 files, 21.2 MiB. By size: `logo/` 8 files and
        7.8 MiB, six of them images of 0.9 to 2.0 MiB and three of
        those alternatives; `analysis/` 89 files and
        2.6 MiB; `tests/fixtures/` 2.5 MiB, of which
        `eval_reference.tsv` is 2.3 MiB; `tools/diag/` 140 files and
        2.4 MiB; `docs/experiments/` 327 files and 1.2 MiB;
        `docs/archive/` 0.7 MiB; `src/` 87 files and 0.9 MiB.
      - **Not ruled on at 2026-11-25:** `external/fathom/` (compiled
        into the engine), `tools/oracle/*.patch` and
        `tools/weather-factory-overlay/`.
      - **Off the tree.** Branches (2), tags (31), releases (29) and
        their assets, pull-request refs (35), and the Actions artifacts
        and caches. Each is kept with its reason or listed to go.
      - **Off-by-default switches and local branches added or left since
        2026-11-26 (recorded 2026-12-10 for C.10.3's ruling):**
        - `EVAL_RELATIONAL` (`BASILISK_EVAL_RELATIONAL`, default `OFF`):
          C.7's rejected relational tables (`BAS-E72`, retry in H.1) —
          `src/eval_rb_relational.h`, `#ifdef BASILISK_EVAL_RELATIONAL`
          across six `src/eval*.h/.cpp` files, `CMakeLists.txt`,
          `tests/data/endgame_verdicts_golden_relational.txt`,
          `tests/test_eval_rebuild.cpp`, `tools/texel/*relational*`
          (including `surface_relational_v1.tsv`), and the two CI steps
          (`flavors` and `texel`). Preserved under `origin/pr/42` if H.1
          ever triggers a retry.
        - `BASILISK_BOARD_TRACE` (default `OFF`): retired B.7
          board-operation tracing hook (`src/board_trace.{h,cpp}` and five
          `#ifdef` sites in `src/board.{h,cpp}` and `src/eval.cpp`), not
          exercised by CI or upcoming phases.
        - `ABLATION` (`BASILISK_ABLATION`, default `OFF`): matched
          evaluation-ablation instrument (CI `flavors`); rule on keeping
          it for H.6 or retiring it once HCE is frozen at C.9.
        - Frozen historical SPSA inputs under `tools/spsa_configs/`
          (`b67_surface.txt`, `c85_surface.txt`, `c85.rule7c.tune.toml`)
          whose narrowed `LitBoundCont` ranges no longer regenerate after
          baking. The local branches `c71-second-cycle` and
          `own-unit-names` are gone since 2026-12-12 (maintainer): the first
          is preserved under `origin/pr/42`, the second landed with C.9.
      - **For each class that goes:** what reads it (a check, a test,
        CI, a citation, a procedure), where it lives afterwards
        (ignored local storage with a manifest, or nowhere), and what
        changes so that nothing breaks.
      - **The history question, with its price.** Removing a file from
        the tip leaves it in every clone's history. Removing it from
        history rewrites every commit of `master`: the documents'
        commit citations break (762 at this date), the release tags
        move, and GitHub keeps the old commits under its pull-request
        refs, which a push cannot rewrite. The packet prices both and
        the maintainer rules: the tip only, or the history too.
      - **The list, revised 2026-12-13 on the maintainer's answers**
        (`analysis/c103_remote_inventory_2026-12-13.md`; the first list is
        that file at `d77b3e1`). This leaf removed nothing.
        - **Ruled (maintainer):** the history stays as it is. All logos stay.
          What does not belong leaves, and the history and the tools stay
          findable, so the archived roadmaps, the closed packets, the old
          launchers and instruments and the finished SPSA inputs stay.
        - **Signed (maintainer):** four classes, 33 files: the rejected relational
          tables, the evaluation ablation, the Stockfish side of the
          evaluation fixture, and the weather-factory tuner, which is
          retired so that no second MIT notice is kept. The tree goes from
          23.2 to 21.0 MiB.
        - The board trace leaves later, when the board speed-up noted under
          C.10 closes. It left with C.10.10.
        - Actions storage clears itself; C.10.4 only shortens the hand-over
          files' life to 7 days. Release assets never expire.
        - All of it touches code or tools, so C.10.4 is `[I1]` and no new
          leaf is needed.
      - **Closed 2026-12-13:** the list is signed and C.10.4 is
        `READY_FOR_IMPLEMENTATION`.
    - [x] **C.10.4** `[I1]` The remote clean-up
      Added 2026-11-26 (maintainer); `[M]` until the list was signed.
      C.10.3's signed list, and nothing beside it. The contract is
      `analysis/c103_remote_inventory_2026-12-13.md` §2 (the classes), §6
      (what changes with them) and §7 (the files).
      - **Beside the 33 files:** `eval_reference.tsv` keeps the 6 columns
        its tests read, the hand-over files of both workflows get
        `retention-days: 7`, and the user folder named in
        `tools/diag/canary_v1.json` is shortened. Release assets, the two
        bundles' retention and the board trace are not touched.
      - **The engine does not change:** `bench 13` holds, and a `nopgo`
        release built before and after with one `BASILISK_DEV_ID` is
        compared byte for byte. A difference is explained before the leaf
        goes on.
      - `tools/diag/test_node_split.py` fails today, because class A's
        header was never listed in `node_split_rule.json`; it passes once
        the header is gone.
      - The checks, the tests and CI are changed in the same commit as
        the removal they follow.
      - Done when a fresh clone builds, passes CTest and CI, and the
        roadmap, citation and rules checks pass on it.
      - Deleting a tag, a release or a remote branch, and any forced
        push, are the maintainer's commands: prepared, handed over one
        at a time and verified after.
      - C.10.5's scans then run on the lean tree.
      - **Closed 2026-12-13.** The 33 files are gone and the tree holds
        1,036 files and 21.0 MiB; HISTORY, *Files removed from the tree*, says
        where they are read.
        - **The engine is the same.** The `nopgo` build before and after
          differs in its link timestamp and nothing else, as two builds of
          one source do; `bench 13` is 3,450,032.
        - Release, Tune, Diag and Texel trees build without a warning; CTest
          and every tool test pass, `test_node_split.py` with them. A fresh
          clone builds and passes CTest and the document checks. CI reads it
          on the pull request.
        - **The deficit oracle needs no evaluation patch.** Around `85b0aab`
          the bridge patch alone gives C.9's node count, 936,183, which took
          four patches before. A later deficit read builds it so and drops
          `EvalAblationMask` from its launcher, since that oracle has no such
          option.
        - Two more oracle patches left the same day (maintainer):
          `oracle-eval-transplant.patch` and `oracle-eval-rebuild.patch`
          applied only after the ablation patch, and their reads are closed.
          That makes 35 files, all read at `0108b1b`. The build script and
          the two bridge patches stay for E.1's deficit meters.
    - [x] **C.10.8** `[R2]` The board beside Manta's and Rarog's
      Added 2026-12-13 (maintainer). Time Basilisk's board against Manta's
      and Rarog's (`search-rebuild`, the kept `board-performance`, and
      `board-v2-engine`) on contract v3 and on the real-search replay, and
      say for each operation where it is behind and what the faster source
      does. The maintainer asked for this reading of both live repositories;
      every finding cites the commit it read. The packet ends in the new
      board's design.
      - **Closed 2026-12-13:** `analysis/c108_new_board_2026-12-13.md`. On one
        recorded search the old board took 101.4 ns a node, Manta's 96.8, and
        Rarog's 103.2 and 86.7. It was furthest behind on the check test.
        `search-rebuild` does generate in Stockfish's order.
    - [x] **C.10.9** `[I2]` The new board, from scratch
      Nothing of the present board binds it: no layout, interface or data
      structure. It generates moves in Stockfish's order (maintainer), so
      `bench` moves and the change owes a game gate. The present board stays
      on `master` until the new one wins, and the new one is proved against
      the oracles of `tests/` and the present board on its own.
      - **Closed 2026-12-13.** 80.4 ns a node on the same search, the fastest
        of the five in every class. Every answer the old board gave in
        `bench 13` (37,895,116) is the same, and the order is Stockfish's on
        2,400 positions against its own lists.
    - [x] **C.10.10** `[I2]` The new board in the engine
      Search, picker, evaluation and tools read it in the form that suits
      it. With both boards' lists put in one order the two engines search
      the same tree, which separates the board's correctness from the new
      order's effect.
      - **Closed 2026-12-13.** With sorted lists the trees are equal at depths
        8, 11 and 13. At that tree the engine reads 7% to 12% more nodes a
        second on the four x86 tiers, plain and PGO, and with GCC. `bench 13`
        goes from 3,450,032 to 3,175,461 with the order.
      - The oracle's bridge reads the new board
        (`tools/oracle/bridge-board-access.patch`): no mismatch on 472,619
        positions, and its bench is C.9's 936,183 still, so the evaluation did
        not move.
      - C.10.3's board trace left with this leaf.
      - **Reviewed** by a fresh agent, which compared both boards itself on
        about 546,000 positions: accepted with fixes, all made (the packet's
        §7).
    - [x] **C.10.11** `[V]` The new board's speed and its gate
      Pooled NPS against the present board decides, on the PGO build; the
      plain build, the four x86 tiers and GCC are read beside it. A board
      that does not win does not ship. The order change then plays its SPRT.
      - **Read 2026-12-13:** on one tree the new board is worth +9.20% alone
        and +7.16% under match load (BAS-P72); on the trees the two engines
        search, +12.27% (BAS-P71). The tiers and GCC read +7% to +12% at one
        tree (the packet's §6).
      - **Closed 2026-12-13: H1** (BAS-S71). +11.9 ± 4.9 Elo at 6,064 games,
        the estimate at the stop, and the endgame audit clean. The board and
        its order stay; `bench 13` 3,175,461 is the head's.
    - [x] **C.10.12** `[M]` The 1.12.0 cut
      It was C.10.5 until 2026-12-13 and C.10.2 until 2026-11-26.
      Licensed as B.11.4 is: an accepted SPRT over the 1.11.0 release at
      `3+0.03` 1T, `10+0.1` and 4T direction checks whose 95% intervals
      exclude a loss, the 4T check sibling-free. Cut through A.8.6's
      tag-driven flow, after B.11.3's scans are repeated on the candidate
      (PLAN §5).
      - **Scans repeated 2026-12-13**
        (`analysis/c1012_originality_2026-12-13.md`): nothing needs more than
        naming, and README's acknowledgements are brought up to date.
      - **Registered 2026-12-13, maintainer-run:** the SPRT as BAS-S72, the
        two direction checks as BAS-M40, by `tools/run_c1012_gates.py`.
      - **The SPRT is accepted 2026-12-13** (BAS-S72): H1 at 674 games,
        +207.0 ± 20.7 Elo, the estimate at the stop; no fault, and the
        endgame audit clean.
      - **Both direction checks pass 2026-12-13** (BAS-M40), 400 games each:
        `10+0.1` +223.7 Elo [+200.3, +249.0], 4T +208.7 [+184.9, +234.3]; no
        fault, the audits clean. **The release is licensed.**
      - **The release commit is `ef511cd`, qualified here 2026-12-13:**
        `release_check.py check v1.12.0` passes. The universal binary built
        with Clang 23.1.7 and with GCC 16.2.0 passes `verify_isa.py` and
        benches 3,175,461 on all four x86 tiers. Release CTest 61 of 61.
        Linux, macOS, ARM64 and the tier selection under SDE are the PR's
        runs.
      - **Closed 2026-12-14: 1.12.0 is released.** PR #46's CI and its
        release candidate run passed on `f9d910c`; the maintainer merged it
        as `ea1d58e`, the same tree, and tagged that commit `v1.12.0`. The
        tag run rebuilt and published the five archives (HISTORY, *Release
        record — 1.12.0*).
    - [x] **C.10.6** `[V]` The clock under `movestogo`: time-loss read (ANY TIME)
      Added 2026-11-30 (maintainer; `analysis/rarog_import_2026-11-30.md`
      §3.6, §3.7 and §5 B, after Rarog's D.20 and D.22). Out of turn: it
      depends on no step before it, and its deadline is C.10.5's cut.
      C.10.2 is a retired number (HISTORY), so the leaf takes the next
      free one and the mark.
      - **Why.** CCRL's 40/15 is a cyclic control and sends `movestogo`.
        Basilisk has never played one: the ledger holds no such read,
        and the option has one parse test.
      - **The budget, read in source** (`compute_time_limit`,
        `src/search_worker.cpp`): Stockfish's cyclic branch with its
        constants, under Basilisk's reserve of two overheads. On a
        period's last move it may spend 0.88 of the clock, capped at the
        clock less 20 ms.
      - **Inferred, not played:** the clock at a period's end is small,
        and a host stall there forfeits. Rarog's twelve time losses at
        `40/10` were an uninstall running on the host, and its two
        repairs of the budget bought nothing.
      - **The read.** Self-play of one build on fastchess, since
        Colosseum CLI has no moves-per-period control: 400 games at
        `40/1`, then a longer one at `40/10`. A `BAS-R` entry registered
        before any game. Read: time losses, the clock left at each
        period's last move (median and least), and the share of moves
        past three shares. Sides are taken from the board, never from
        ply parity (Rarog's scripts mixed the arms in 593 of 1,363
        games).
      - **The build:** master's head as BAS-M31 rated it,
        `tools/test_engines/basilisk-c511-head-pext-pgo.exe`, unless the
        maintainer names another. Its clock files are the head's.
      - **Host.** Idle, updates paused, nothing installing. The run is
        the maintainer's.
      - **Rule.** A time loss on a host shown idle is a defect, repaired
        before the cut in the cyclic branch only, so that sudden death
        and `bench 13` stay exact. With none, the control is recorded as
        read, and the small clock at a period's end as a known property
        for D.1.
      - **Then** the build's name and SHA-256 go to the maintainer for
        the joint test Rarog registers (its D.22): one field at `3+0.03`
        and at a cyclic control of like length, each engine's rating
        compared between the two. Its result is an input to D.1.
      - New tooling is Python: a launcher and a reader of fastchess's
        move comments.
      **Closed 2026-12-02** (BAS-R11), on the build the maintainer named,
      the speed pass's (`basilisk-c44-pass-pext-pgo.exe`):
      - **No time loss** in 400 games at `40/1` and 1,000 at `40/10` on
        an idle host, and no fault. By the rule the control is read.
      - **What the rule did not price:** at `40/10` the budget spends
        about 1.4 times the even share (the clock over the moves to go)
        from a period's first move to its thirtieth, leaves the last
        move 54 ms of a 10-second period (median), and ends the period
        on the reserve, 26 ms. That is C.10.7's defect.
      - **Both builds go to Rarog's joint test:** this one, and C.10.7's
        once it is built (the maintainer, 2026-12-02).
    - [x] **C.10.7** `[I1]` The even share under `movestogo` (ANY TIME)
      Added 2026-12-02 (maintainer, after C.10.6's read). Out of turn,
      before Rarog's joint test, which takes its build beside C.10.6's;
      its deadline is C.10.5's cut.
      - **The defect** (BAS-R11): at `40/10` the pass spends 1.38 to 1.45
        times the even share from move 1 to move 30 of each period and
        ends the period on the reserve.
      - **The cause:** the cyclic branch's share, `(0.88 + ply/116.4)/mtg`,
        is above `1/mtg` from ply 14, and the excess compounds over the
        period. The search's own overshoot averages out: time spent over
        the optimum is 1.0 on average at `40/10`. Stockfish's cyclic
        branch is the same; its tests play increment controls only.
      - **The change:** under `movestogo` only, the optimum is
        `min(1/mtg, 0.88 × time / time_left)` of the planning clock. The
        maximum's shape, the reserve and every stop rule are unchanged.
        Sudden death and increments are bit-identical
        (`tests/test_time_budget.cpp`), and `bench 13` stays 3,525,148.
      - **Priors:** Rarog's two repairs of its cyclic budget bought
        nothing, and its cap on long thinks read −32 nElo at `40/10` and
        −279 at `40/1` (D.1). This change caps nothing: it lowers the
        share where the old one was above even.
      - **Reads**, each registered before it runs:
        - BAS-R12, the profile and time losses at `40/1` and `40/10` on
          C.10.6's launcher; zero strength.
        - BAS-R13, the gate: SPRT `[0,3]` at `40/3`, a cyclic control of
          about `3+0.03`'s length, on fastchess, the change against the
          pass.
      - **Then** the build's name and SHA-256 go to the maintainer for
        Rarog's joint test beside C.10.6's. Kept or not by BAS-R13, both
        builds are entered; the joint test's reading goes to D.1.
      **Closed 2026-12-02, not kept** (BAS-R12, BAS-R13). The engine
      change is reverted on its branch; the cyclic budget stays the
      pass's.
      - **The profile changed as built** (BAS-R12): no time loss; at
        `40/10` 1.00 to 0.83 of the even share through a period instead
        of about 1.4, and periods end a median 94 ms instead of 26.
      - **It plays weaker:** SPRT `[0,3]` at `40/3` H0 at 2,882 pairs,
        −10.1 ± 4.7 Elo (−19.2 ± 9.0 nElo) against the pass (BAS-R13).
      - **The premise was false.** The spending BAS-R11 read as a drain
        is worth about 10 Elo: it pays the period's early moves, in the
        first period the opening and middle game, where the pass is
        already two plies behind Stockfish (BAS-M34), and starves late
        moves that matter less. Ending a period on the reserve lost no
        game in either read.
      - **Rarog's joint test** takes the pass alone (the maintainer,
        2026-12-02, after H0): the SPRT decided the pair, and a field
        read of it would be weaker.
      - **For D.1:** a third result beside Rarog's two that spending less
        early loses, at a cyclic control; whether spending more in the
        opening gains is D.1's question, on its census (BAS-M34).
