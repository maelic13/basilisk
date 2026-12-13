# BAS-O27

**BAS-O27 — C.9: the same-search evaluation deficit on the frozen head, at equal time and at equal nodes**

- Date / owner / category: registered 2026-12-12, before any game;
  agent-run overnight with the maintainer's leave (2026-12-12), agent-read;
  measurement.
- Binary: `tools/test_engines/oracle-c9-85b0aab-rebuild.exe`, SHA-256
  1F831DCC638A0448CA150DD2DE87EFD94357ECAF2F1EFB1C0CAAD7E263FF4004:
  Stockfish `9587eeeb`'s search around `85b0aab`'s `src/`, byte-identical,
  BAS-O21's recipe and patches. Conformance 471,519 positions, 0 mismatches;
  oracle bench 936,183.
- Arms: `Use Basilisk HCE=false`, the donor's evaluation, against `=true`,
  the head's, fixed at 1500. The first arm's rating less 1500 is E.
- Research question: BAS-O21's retry trigger. What is left of the evaluation
  deficit, E(0) = +217.3 at C.0 (BAS-O08) and +51.0 in BAS-O21, and how much
  of it is speed?
- Conditions: `python tools/run_c9_reads.py --read e0` and `--read e0n`,
  BAS-O21's two reads on this binary: 3,000 games each, seed 511001, the same
  openings; `3+0.03`, and the node clock `8+0.08` at `nodestime=1000`;
  concurrency 14, Hash 64, zero permitted faults.
- Wire checks passed in the dry runs of 2026-12-12: the switch moves the
  oracle's bench, and the node clock repeats its count (415,883 and 428,760
  nodes) and rises when doubled.
- The count of drawn bare-king wins is reported beside each figure, as
  BAS-O08 asks, and each figure is given with them rescored.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-12

- `e0`: **+38**, 80% band +26 to +50. Basis: BAS-O21's +51.0, less the speed
  pass (3.7% of the whole engine's time, all of it in the evaluation) and
  C.6's constants.
- `e0n`: **+23**, band +11 to +35. C.6's gain only.
- Nodes a move within 3% on `e0n`: 0.9.
- Falsifier: `e0` less `e0n` below zero by more than its interval.

#### RESULT — append after exposure

Run 2026-12-13, 3,000 games each (`tools/results/c9-e0/`,
`tools/results/c9-e0n/`): no fault, no time loss. The recounts agree, run
after the wrapper stopped as in [BAS-M37](BAS-M37.md).

| | E, the donor's evaluation less the head's | Pentanomial | Rescored | BAS-O21 |
|---|---|---|---|---|
| `e0`, equal time | **+52.9** [+44.9, +60.9] | [27, 234, 622, 493, 124] | +49.0 [+41.0, +57.0] | +51.0 |
| `e0n`, equal nodes | **+27.7** [+19.8, +35.7] | [43, 300, 614, 461, 82] | +19.0 [+10.8, +27.2] | +28.0 |

- Drawn bare-king wins, all by the head's arm: 33 at equal time and 75 on the
  node clock.
- `e0` less `e0n`: +25.1 ± 11.3. Nodes a move on `e0n` are 0.8% apart.
- **At equal nodes the deficit has not moved since BAS-O21.** C.6's fit does
  not show in the donor's search.
- **`e0` is not a clean equal-time read of this head, and the registration
  missed it.**
  - The speed pass moved the piece-square sums out of the evaluation and into
    the board's moves (`d74d917`). The oracle has no such moves: its bridge
    rebuilds the sums with a walk of the board before every evaluation
    (`tools/oracle/bridge-board-access.patch`). The head's arm pays here for
    the work the engine no longer does.
  - The donor's arm ran 1.192 times the head's nodes a second, against 1.136
    in BAS-O21. In the engine's own games against Stockfish 16 HCE the pass
    gained 3.6% (BAS-M32) and 1.8% has gone since (BAS-M36), which would give
    1.116. The bridge then costs the head's arm about 7%.
  - At BAS-O21's 145 Elo a doubling that is about 14 Elo, so a clean figure
    would be near +39. That is an estimate from three reads, not a read.
- By BAS-O08's meter the deficit at C.0 was +217.3. What is left is about
  +28 at equal nodes.

#### PREDICTION CALIBRATION

- `e0` +38 (band +26 to +50): **missed**, 2.9 above the band, on a basis the
  instrument could not show.
- `e0n` +23 (band +11 to +35): held. Nodes within 3% (0.9): held. The
  falsifier did not fire.
- Conditional lesson: when the engine moves work from the evaluation into the
  board, an oracle that calls only the evaluation starts paying for it. Read
  its nodes a second against the last read's before its Elo.
- Disposition: COMPLETE, a measurement.
- Objective retry trigger: none for this evaluation, which is frozen. A later
  same-search read keeps the sums across the donor's moves, or reads equal
  nodes only.
