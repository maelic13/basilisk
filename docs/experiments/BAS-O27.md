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
