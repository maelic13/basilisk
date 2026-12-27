# BAS-P74

**BAS-P74 — The Linux ARM64 download on musl against the published one on glibc: the
speed Android costs**

- **Registered 2026-12-27, before the read.** Date / owner / category: 2026-12-27, run by
  the agent at the maintainer's request (Rarog's issue 40); performance qualification of a
  build change. Zero games.
- **Research question:** does the Linux ARM64 download lose more speed on musl than Android
  is worth? Evidence layer: nodes a second, not Elo.
- **Why musl:** Android ends an app's process at a system call outside its list. The
  published 1.13.0 makes `set_robust_list` and `rseq`, refused by every version checked
  (10, 12, 14, 16 and the current one), and `clone3`, refused up to 14, all from glibc.
  The musl build makes none that any of them refuses.
- **What differs** is all that ships differently: the C library, Alpine's Clang 19.1.4 for
  Ubuntu's 19.1, and a position-independent program. The engine's source is the same, but
  for its version.

#### ARMS

- **Base:** `basilisk-1.13.0-linux-arm64` from the release, SHA-256 `34921B5425A60A97...`.
- **Candidate:** the release preset's PGO build in Alpine 3.21.10, by the commands of
  `.github/workflows/release.yml`, SHA-256 `ABA1CE4C1AC9B309...`; `bench 13` 3,175,461.
- **Host:** WSL2 (Ubuntu 24.04) on the Surface Laptop 7, Snapdragon X X1P64100, on mains
  power and idle.

#### READ AND RULE, fixed before the read

- `tools/nps.py` needs two builds an arm, so the runner (colosseum-cli 0.7.0) is called
  directly with that tool's ordinary settings: `tools/nps_positions_v1.jsonl`, 186,000
  nodes, a fresh process a search, `--state cold --cold-init-depth 1`, Hash 64, one
  thread, seed 1. The base against itself for two cycles, then the pair for four.
- **The instrument** is good when the self-pair is within ±1.0%; otherwise both are
  repeated once, and failing again the read decides nothing.
- **At −3.0% or better the musl build is the one Linux ARM64 download,** the limit the
  maintainer took for the same change in Rarog (RAR-P84). Worse than that, a second
  download is put to the maintainer.

#### PRE-REGISTERED PREDICTION

**−1.3%**, 90% interval −3.0% to +0.5%; P(−3.0% or better) 0.95. Rarog lost 1.35% on this
host by the same change, and its cause was not found.
