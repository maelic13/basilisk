# BAS-M42

**BAS-M42 — D.1: where the frozen head loses, by clock, class and material**

- Date / owner / category: registered 2026-12-14, agent; measurement, zero
  games (PLAN D.1). Maintainer-run. BAS-M14's method, withdrawn there until
  this step, on the games of the engine D.1 changes.
- Instrument: `tools/diag/loss_by_cell.py`, unchanged: Stockfish 19 at 150,000
  nodes, one thread, Hash 16, scores every position; a move's loss is counted
  between 0 and 300 of the judge's cp. Cells and the re-search are as
  BAS-M14 defines them.
- Sources, both at `3+0.03`, 1T, clock- and node-annotated, the head
  `tools/test_engines/basilisk-c9-head-pext-pgo.exe` (`85b0aab`, `C3EB2210…`):
  - `frontier`: BAS-M36, 3,000 games against Stockfish 16 HCE, `AF1831D1…`;
  - `pool`: BAS-M38, 1,600 games against the four targets, `1715FF0C…`.
- Run: `python tools/run_d1_loss.py`, resumable, about two hours on 15 cores.
  It checks every hash and refuses a busy host. Archive
  `tools/results/d1-loss/`. The 200 worst open errors of `frontier` are
  searched again at 1, 4 and 16 times the game's nodes.
- Research question: at which clock does the head lose more than Stockfish 16
  does? The donors disagree on where the time should go (the packet,
  `analysis/d1_clock_research_2026-12-14.md`), and this read chooses the first
  arm.
- Competing explanations: a cell's loss may follow its positions and not its
  clock (short clocks are late moves), which is why the excess over the
  opponent in the same cell is read and not the loss; and Stockfish 16 is
  1.4 times as fast, so some excess is throughput at any clock.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-14

Exposure before freezing: BAS-M41. The predictions below were committed in
`b3748fa`; the complete dry run came after them and changed none. It judged two
games a source at 20,000 nodes, and its re-search summary was seen: three
errors, one mended at 4 times the nodes and three at 16. No cell was read.

- `frontier`: the head's mean counted loss a move is above Stockfish 16's
  (0.75).
- `frontier`: moves made with 30% of the base clock or more hold at least half
  of the head's total excess (0.55). Basis: the opening is where it is two
  plies shallower.
- `frontier`: the excess a move is positive with under 10% of the clock left
  (0.6).
- `pool`: the head's mean loss is below its opponents' in every clock band
  (0.8).
- Re-search: at least 40% of the errors that stand when judged afresh are
  mended at 4 or 16 times the nodes (0.7).
- Most likely failure: the excess spreads evenly over the clock bands and
  chooses nothing.

#### READING RULE

On `frontier`, the excess is summed over the three position classes for each
clock band, and E is the sum of the three bands when it is positive.

- 30% and more holds 50% of E or more: the first arm moves time earlier.
- Under 10% holds 50% of E or more: the first arm keeps more clock for the end
  (the donor's horizon below one second, and its scale by control).
- Neither, or no positive E: the read chooses no order, and the arms are
  built and compared as registered without it.
- It is a pointer. Games accept the clock, not this read.

#### DISPOSITION

WITHDRAWN unrun, 2026-12-14 (maintainer). The read was to choose which of two
clocks is built first, `sf_19`'s or one with Stockfish 16's budget. The
maintainer chose one, the clock of Stockfish's master, so it has nothing left
to decide. Only the dry run above was played through; no cell was read and no
prediction is scored. The launcher is removed from the tree; the instrument,
`tools/diag/loss_by_cell.py`, stays. Retry: a clock that loses its gate, where
the place of the loss would choose the repair.
