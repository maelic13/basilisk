# BAS-P61

**BAS-P61 — chess-library's board beside Basilisk's on contract v3 (maintainer's question, 2026-11-30)**

- **Registration.** 2026-11-30, before any timed read. Agent; the read is
  maintainer-run on an idle host. A screen, not acceptance: no Basilisk code
  changes on it (CONTRACT.md, *Reading it*).
- **Question.** Is Disservin's chess-library
  (`https://github.com/Disservin/chess-library`, `e6ef6b7a`, v0.9.12) faster
  than Basilisk's board, and does any technique in it promise engine NPS
  toward the speed gap of `analysis/c42_speed_research_2026-11-28.md`?
- **Arms.** Each copied and run by `tools/diag/board_micro_run.py`, five
  alternating rounds of 15 samples of 200 ms, CPU 2:
  - `basilisk`: `build/release/board_micro_bench.exe` built at the head of
    `c43-speed-pass` on 2026-11-30 (`f549ebe`'s engine source, which the
    branch has not changed), no PGO; the runner records its SHA-256;
  - `chess-library`: `tools/results/board-compare/bin/chess-library-board-v3.exe`,
    a v3 adapter written here (kept with the other adapters under
    `tools/results/foreign-patches/board_compare/chess-library/`, its
    SHA-256 and the build line in the binary's manifest), Clang 23.1.5 with
    Basilisk's PEXT-tier flags and `CHESS_USE_PEXT`, no PGO;
  - `sf-classical`: BAS-P32's `stockfish-classical-board-v3.exe`, unchanged,
    as the bridge to BAS-P32's table.
- **Preflight (untimed, 2026-11-30).** Both new binaries pass and agree on
  every engine-independent count: positions 512, legal 14,085, tactical
  927, checking 657, perft 969,767, quiet positions 477, quiet 13,029.
  chess-library's `capture_gen` (871 of 927) and `quiet_gen` (13,085 of
  13,029) are noncomparable, because its quiet promotions are in the quiet
  generator; it has no SEE, so `see_captures` is left out.
- **What the columns can and cannot say.** chess-library's make keeps the
  board, the mailbox and one Zobrist key. Basilisk's also keeps the pawn,
  minor and two non-pawn keys the correction histories read, and the
  checkers. A `make_unmake` lead there is less work done, not a better
  technique, unless the source shows otherwise.
- **Predictions, frozen.**
  1. `legal_gen`: within ±15% of Basilisk's (same family: a check mask and
     pins, then legal generation), more likely slower: 45 to 60 ns against
     Basilisk's 48.8 (BAS-P32). chess-library builds the enemy's whole
     attack map for the king on every call.
  2. `make_unmake`: chess-library faster, 9 to 14 ns against about 16.
  3. `gives_check`: chess-library slower, 8 to 14 ns against 6.6. It
     searches the discovery blockers again on every call.
  4. `board_perft`: within ±20% of Basilisk's 3.3 ns a leaf.
  5. No chess-library form that Basilisk lacks reduces the engine's work a
     node at an identical tree (probability 0.75). Falsified by a column
     where chess-library leads by 10% or more while doing the same work,
     with the technique visible in its source.

#### RESULT

Pending the maintainer's read.
