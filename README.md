# Basilisk

<p align="center">
  <img src="logo/basilisk.png" alt="Basilisk logo" width="256" height="256">
</p>

Basilisk is a strong UCI chess engine written in C++23. It is meant to be used
from a chess GUI or an engine-testing tool.

---

## Highlights

- **Strong modern search** — built to modern Stockfish's design: principal
  variation search with aspiration windows around each root move's average,
  null-move pruning, razoring, ProbCut, singular extensions, late move
  reductions, history tables that order the moves and correct the evaluation,
  and a quiescence search that prunes losing captures.
- **Multi-threaded** — parallel search across cores with a shared transposition
  table, enabled with the standard `Threads` option, with coordinated clock
  handling and efficient shared node accounting.
- **Tuned evaluation** — a tapered evaluation fitted to millions of positions,
  covering king safety, mobility, threats, pawn structure and passed pawns,
  material imbalance, and endgame knowledge including an exact KPK bitbase and
  KBNK mating technique.
- **Syzygy tablebases** — optional endgame tablebase probing, both in-search and
  at the root, with tablebase moves ranked and the PV continued to mate.
- **Careful time management** — handles increments, `movestogo` and GUI latency,
  and spends longer on unstable positions than on obvious moves.
- **Pondering** — thinks on the opponent's clock when the GUI enables it.
- **Optimized binaries** — published for Windows, Linux and macOS, on both
  x86-64 and ARM64, and profile-guided-optimized. The one Intel/AMD download
  starts the fastest build the processor runs, and the engine uses large
  memory pages where the system offers them.
- **Built-in benchmark** — a `bench` command for reproducible speed and search
  comparisons.

---

## Download

- [Latest release](https://github.com/maelic13/basilisk/releases/latest)
- [All releases](https://github.com/maelic13/basilisk/releases)

Every release provides ready-to-run archives — no installation needed. Pick
the one for your computer; each archive holds the program, its licences, this README and the changelog:

| Your computer | Download |
| --- | --- |
| Windows, Intel or AMD processor | `basilisk-{version}-windows-x64.zip` |
| Linux, Intel or AMD processor | `basilisk-{version}-linux-x64.tar.gz` |
| Windows on ARM | `basilisk-{version}-windows-arm64.zip` |
| Linux on ARM, and Android | `basilisk-{version}-linux-arm64.tar.gz` |
| Mac with Apple silicon | `basilisk-{version}-macos-arm64.tar.gz` |

**One download for every Intel or AMD processor.** It contains builds for
several processor generations and, when it starts, runs the fastest one your
processor supports, so there is nothing to choose. Every build plays exactly
the same moves; only the speed differs.

**On Android,** add the program from the Linux on ARM download to a chess app
that accepts your own engine files. The device must run 64-bit Android. Releases
before 1.13.1 do not start there.

Upgrading from 1.10 or earlier? Those releases had separate `-avx2` and `-pext`
downloads beside the plain `x86_64` one; from 1.11 the single `x64` download
replaces all three, and `aarch64` is called `arm64`.

Basilisk is 64-bit only — there is no 32-bit build.

---

## Use With A GUI

1. Download the executable for your system, or build one from source.
2. Add it as a UCI engine in your chess GUI.
3. Set `Hash` to a comfortable amount of memory and `Threads` to the number of
   cores you want to use.
4. Start a game or an analysis session.

Basilisk speaks standard UCI, so any UCI-compatible GUI should work — Arena,
Cutechess, ChessBase/Fritz, Banksia and others.

---

## UCI Options

| Option | Default | Description |
| --- | --- | --- |
| `Hash` | `64` | Transposition table size in MB. More memory helps longer searches, and helps more the more threads you use. The table uses the largest power of two that fits (100 gives 64), and says so. The maximum is this computer's physical memory; a larger value is refused with a message, and the current table is kept. |
| `Clear Hash` | — | Empties the transposition table. |
| `LargePages` | `true` | Uses large memory pages for the hash table and the search tables where the system allows it: Linux, and Windows with the "Lock pages in memory" right. About 1% faster. `bench` says whether they were used. |
| `Threads` | `1` | Search threads. Set to the number of cores you want to use. Applied immediately. |
| `Ponder` | `false` | Think while the opponent moves. Enabled by the GUI. |
| `Move Overhead` | `10` | Milliseconds reserved for GUI and network delay. Raise it if you lose on time. |
| `MultiPV` | `1` | Number of best lines shown per depth, best first, for analysis. `bestmove` is always the first line. |
| `UCI_ShowWDL` | `false` | Adds the chances of a win, a draw and a loss to every `info` line as `wdl W D L`, in thousandths. Many GUIs can show them. |
| `SyzygyPath` | empty | Folders holding Syzygy tablebases. Empty disables probing. |
| `SyzygyProbeDepth` | `1` | Minimum depth at which tablebases are probed. |
| `SyzygyProbeLimit` | `7` | Largest tablebase to probe. `0` disables probing. |
| `Syzygy50MoveRule` | `true` | Whether tablebase results respect the fifty-move rule. |

A score of `cp 100` (+1.00 in most GUIs) means an even chance of winning the
game, at any stage of it. The scale was fitted on fast games between two
nearly equal versions of Basilisk, so it describes a game against an opponent
of equal strength. The search does not use it.

`SyzygyPath` accepts several folders separated by `;` on Windows or `:`
elsewhere. With tablebases enabled, Basilisk ranks the root moves from the
tablebase, probes the tables during the search, and counts resolved positions
in `tbhits`. A tablebase win is reported as `cp 20000` less the plies needed to
reach it, so a quicker win scores higher; a win the fifty-move rule will spoil
shows a small score. When the score is a tablebase win or loss, the `info … pv` line is
continued to mate the way Stockfish does it. The searched line is kept for as
long as it holds the tablebase result, then extended with minimal-DTZ moves,
and the ponder move comes from it. In analysis (no clock) every line is
extended. In games only the final line is, within half of `Move Overhead`,
and only when at least ten times `Move Overhead` is left on the clock. If the
time runs out, an `info string` suggests raising `Move Overhead`.
Playing strength with an empty path is unchanged.

### Supported commands

`uci`, `debug`, `isready`, `setoption`, `ucinewgame`, `position`, `go`, `stop`,
`ponderhit`, `bench`, `help` and `quit`.

Any command can also be given on the command line: `basilisk bench 13` runs the
bench and exits. An unknown command there exits with status 2.

`go` supports `depth`, `nodes`, `movetime`, `wtime`, `btime`, `winc`, `binc`,
`movestogo`, `mate`, `searchmoves`, `ponder`, `perft` and `infinite`. A bare
`go` searches to depth 7.

A `position` command that Basilisk cannot accept is fatal. That covers a
malformed command or FEN, an illegal position, and an illegal move in the move
list. Basilisk prints the reason and an `info string CRITICAL ERROR` line, then
exits with status 1, rather than play on from a position the GUI did not
mean.

---

## Build From Source

You do not need to build Basilisk to play: the downloads are already optimized.
Build it to develop or test the engine, or for a system without a download.

| You need | |
| --- | --- |
| Build tools | CMake 3.24 or newer, and Ninja |
| Compiler | Clang 19+ with libstdc++, Clang 16+ with libc++, or GCC 14+. Clang builds the fastest engine (GCC about 3.5% slower); MSVC is not supported. |

### The fastest engine for your computer

```bash
cmake --preset release
cmake --build --preset release
```

This checks the processor of the computer that builds it, builds the one of
the download's four builds that runs fastest there (`pext` on Intel Haswell
and newer and AMD Zen 3 and newer), and optimizes it with a profile of the
`bench` suite (PGO). It is the same code the download runs on your processor,
in a single smaller file, and it may not start on an older processor.

### Other builds

One file for any Intel or AMD computer, as released (see below):

```bash
cmake --preset universal
cmake --build --preset universal
```

A debug build, slow, with AddressSanitizer and UBSan:

```bash
cmake --preset debug
cmake --build --preset debug
```

Without the profile step, `--target nopgo` builds the engine alone, quickly,
and `--target all` builds it with the tests:

```bash
cmake --build --preset release --target nopgo
```

### Where the binaries go

Every build is copied to `build/dist`, named
`basilisk-<version>-<system>-<processor>[-<build>][-<kind>]`. The version is
the one the engine reports: `1.13.1` for a release, `dev-<date>-<commit>` for
anything else. An Intel/AMD build names the build it holds (`base`,
`sse41-popcnt`, `avx2`, `pext`, or `native`); the universal binary, which holds
them all, and ARM, which has one, name none. A profile-guided release build
names no kind; anything else says what it is. For example, on a Ryzen 9 5950X:

| Build | In `build/dist` |
| --- | --- |
| `release` | `basilisk-dev-20261029-3260134a-windows-x64-pext.exe` |
| `release`, `--target nopgo` | `basilisk-dev-20261029-3260134a-windows-x64-pext-nopgo.exe` |
| `universal` | `basilisk-dev-20261029-3260134a-windows-x64.exe` |
| `debug` | `basilisk-dev-20261029-3260134a-windows-x64-pext-debug.exe` |
| The 1.13.1 download | `basilisk-1.13.1-windows-x64.exe` |

Each build's own folder, `build/<preset>`, holds its binary as `basilisk`, and
the tests.

### Options

Add them to the first command, for example `cmake --preset release -DCOMP=gcc`.

| Option | Effect |
| --- | --- |
| `-DCOMP=clang`, `gcc` or `llvm` | Chooses the compiler. The default is Clang on Linux and Windows, AppleClang on macOS. Remove the build directory before switching. |
| `-DNATIVE=ON` | Builds with `-march=native` instead. It measured 1% slower on a Ryzen 9 5950X, all of it from tuning for that processor; it may be faster on another, so compare with `bench`. |

### Windows

Install [MSYS2](https://www.msys2.org), then its Clang toolchain from the
MSYS2 shell:

```bash
pacman -S mingw-w64-clang-x86_64-clang mingw-w64-clang-x86_64-cmake mingw-w64-clang-x86_64-ninja
```

Build in the MSYS2 CLANG64 shell. The engine links its runtime statically, so
`basilisk.exe` runs anywhere without MSYS2.

### macOS

```bash
brew install cmake ninja
```

Add `brew install llvm` to try `-DCOMP=llvm`. Apple silicon only.

### The universal binary

The `universal` build is the release's Intel/AMD download: four
profile-guided builds of the engine in one file, and a small start-up check
that runs the fastest one the processor supports.

| Build | Chosen on | Speed |
| --- | --- | --- |
| `pext` | Intel Haswell (2013) and newer, AMD Zen 3 (2020) and newer | Fastest |
| `avx2` | AMD Zen 1 and Zen 2, and other AVX2 processors | About 3% slower |
| `sse41-popcnt` | Intel Nehalem to Ivy Bridge (2008–2012), AMD Bulldozer to Steamroller | About 3% slower |
| `base` | Any other 64-bit Intel or AMD processor | About 10% slower |

The first line Basilisk prints names the build it chose. To run one build on
purpose, for testing, set the environment variable `BASILISK_ISA` to `base`,
`sse41-popcnt`, `avx2` or `pext`; a build the processor cannot run is refused.
How the binary is built and checked:
[`docs/release_tiers.md`](docs/release_tiers.md).

### Tests

```bash
cmake --preset check
cmake --build --preset check
ctest --preset check
```

This builds the tests with every internal check switched on, in under a
minute. Use the `release` preset for an engine to play with.

---

## Bench

`bench` searches a fixed 40-position suite and reports a node count and speed.
The node count is identical on every platform, which makes it a quick way to
confirm a build is correct; the speed tells you how fast the machine is.

```text
bench
bench 13
```

`bench` is **single-threaded by default and ignores the `Threads` option**, so
the node count stays reproducible no matter how your GUI left the engine
configured. For a multi-threaded speed reading, pass the thread count as the
third argument — `bench [depth] [repeats] [threads]`:

```text
bench 13 1 8
```

Above one thread the node count is no longer identical between runs (the extra
threads do genuinely different work), so use that form for speed only, not to
check that a build is correct.

---

## License

GPL-3.0-or-later. See [LICENSE](LICENSE). Syzygy probing uses the vendored
MIT-licensed Fathom library under [external/fathom/LICENSE](external/fathom/LICENSE).

---

## How Basilisk Is Developed

Basilisk is developed with substantial help from AI coding assistants. The
author directs the work and decides what is kept, and every strength claim is
tested in games.

---

## Acknowledgements

Basilisk's code was written for Basilisk, but much of its design comes from
other people's published work:

- **Stockfish** (GPL-3, the Stockfish developers). Basilisk's search is a
  reimplementation of Stockfish's design: its search, transposition table,
  histories and move ordering follow Stockfish 19, its time management follows
  Stockfish's development version of December 2026, and the
  move generator lists moves in Stockfish's order. Many
  search constants started from Stockfish's values; most have since been
  refitted for Basilisk, and some are still Stockfish's. The time manager's
  formulas are Stockfish's, with its main constants refitted and the rest
  unchanged; a few small tables in the search's histories are Stockfish's too. Several endgame scaling rules follow classical
  Stockfish's, as does the technique for mating a lone king with a queen or
  a rook, with its tables. The scale of printed scores is Stockfish's
  win-rate model, with constants fitted on Basilisk's own games. A few small
  utility routines stay close to Stockfish's code. The evaluation is a
  reimplementation of classical Stockfish's (`9587eeeb`): it follows that
  evaluation's terms closely. Its weights started from Stockfish's and were
  refitted on Basilisk's own games (`src/eval_rb_params.h`), which left a few of
  them unchanged. The fixed
  numbers of that form, such as the piece values that count material, were
  partly retuned in games, and the rest are Stockfish's;
  [tools/diag/rb_structure_constants.tsv](tools/diag/rb_structure_constants.tsv)
  lists them all.
- **PeSTO** (Ronald Friederich, published on the Chess Programming Wiki under
  CC BY-SA 3.0). Releases up to 1.11.0 used piece-square tables derived
  from PeSTO's; later versions no longer do.
- **Fathom** (MIT). Syzygy tablebase probing; see *License* above.
- **The Chess Programming Wiki and the open chess-engine community**, for
  published ideas, testing practice and protocol conventions.

Thanks to all of them.
