# C.10.3 — what the remote holds, and what leaves it

- State / class: `CLOSED`, `[R2]`. **The maintainer signed the revised list,
  classes A to D, on 2026-12-13**; C.10.4 carries it out.
- Owner / date: agent (Opus), 2026-12-13, at `3f8eaae`. This leaf removed nothing.
- Decided: §2 as listed, §3 retired, §5 the tip only.
- Instruments, untracked: `tools/results/c103/` (`refs.py`, `edges.py`,
  `going.py`, `price.py`, `clone.py`).
- **Revised 2026-12-13 on the maintainer's answers.** The first list, nine
  classes and 247 files, is this file at `d77b3e1`.

## 1. Recommendation

**Remove four classes of dead or foreign files, and keep every document, tool
and logo.** The tree goes from 1,068 files and 23.2 MiB to 1,035 and 21.0.

The maintainer's rule, 2026-12-13: what does not belong leaves; the history
and the tools stay findable. So a file goes when it is **code of a mechanism
that was rejected or has finished its work**, or **derived from another
project and no longer needed**. Age, size or a closed leaf is no reason.

The main argument against it: the list is now small, and the tree stays about
as large as it was. Of the 21.0 MiB, the logos are 7.8.

## 2. The signed list

| | Class | Files | KiB | What reads it today | Why it goes |
|---|---|---:|---:|---|---|
| A | The rejected relational tables | 16 | 579 | `EVAL_RELATIONAL` in seven source files, two CI steps, six CI tests | C.7 refused them (BAS-E72); H.1's retry starts from the commit |
| B | The evaluation-family ablation | 3 | 21 | `ABLATION`, a CI step, PROCESS *Matched ablation* | the evaluation it switches is frozen; the search's mask left the same way at B.11.1 |
| C | The Stockfish side of the evaluation fixture | 6 | 72 | a parity test that has been opt-in since `7d68e25` | another engine's values; `eval_reference.tsv` also shrinks from 43 columns to the 6 its tests read (2,347 to 801 KiB) |
| D | The weather-factory tuner | 8 | 60 | the backup path for SPSA, PROCESS *Harness* | §3 |

**Later, with the board speed-up:** the board trace (6 files, 40 KiB,
`BASILISK_BOARD_TRACE`). It records the search's board operations and replays
them, which is what that work measures with, so it leaves when the work closes.

A and B are compiled out today, so a `nopgo` release built before and after
with one `BASILISK_DEV_ID` should be **the same file, byte for byte**. `bench
13` must hold in any case.

**One leaf takes it.** All four classes touch code or tools, so C.10.4 becomes
`[I1]` and no new leaf is needed. Engine and tooling changes are separate
commits.

## 3. The weather-factory tuner (class D)

- **What it is:** the old SPSA tuner, kept as the backup for when Colosseum
  cannot run. Its `main.py` and `spsa.py` are rewritten copies of the
  project's files: 92 of 106 and 99 of 104 upstream lines are still in them.
  `describe_state.py` and `write_spsa_json.py` are Basilisk's own.
- **The licence:** MIT has one condition, that a copy carries the permission
  notice. The two files carry the copyright line alone, and the repository is
  public. Ignoring it is not recommended. Editing the copies further does not
  make them ours either; only a rewrite from scratch would.
- **Retired (maintainer, 2026-12-13).** No registered tune in the ledger names it, and
  since BAS-S22 the tunes run on Colosseum. A rewrite would be work for a path
  nobody uses. PROCESS keeps the backup until at least the classical release,
  and this is that release. fastchess stays the backup for SPRTs and matches.
- **The price:** if Colosseum could not run, a tune would wait, or the files
  would be taken back from the commit before the removal.
- **The choice not taken:** keep it and add the 20-line notice once.

## 4. What stays, and the housekeeping

**The first list's documents and tools stay** (209 files, 3.5 MiB): the
archived roadmaps, the closed packets, the launchers and instruments of closed
leaves, and the finished SPSA inputs. Removing them would have been a loss:

- The ledger, the closed leaves and the packets name them about 500 times, and
  a search of the tree finds them. `git show` needs the commit known first.
- The board packets and instruments are the direct input of the board speed-up.
- A clone gets no smaller, since the history keeps them in any case.

**Also asked about, and staying:**

- **All eight logos** (maintainer, 2026-12-13).
- **`external/fathom/`:** compiled into every binary, and a source archive must
  build without a network. Its MIT notice is there.
- **`tools/oracle/`**, except the two patches of classes B and C.
- **Release tags and releases** (29 and 29), and `archive/dev-1.10.0`, the only
  ref that holds 36 cited commits. `archive/nnue-local` stays until F.2.3.
- **Pull-request refs** (43): GitHub owns them; no push removes them.

**Actions storage needs no manual step.** Storage is free for a public
repository, and GitHub clears both kinds itself:

| What | Now | What clears it |
|---|---|---|
| Artifacts | 1,408, 588 MiB; 417 MiB of it is the binaries one job hands to the next | each expires on its own date: 90 days for hand-over files, 30 for a candidate bundle. C.10.4 sets the hand-over files to 7 |
| Caches | 50, 7.8 GiB, packages the CI installs, one set per pull request | the oldest go at GitHub's 10 GiB cap, and those unused for 7 days. Some 11 days old are still listed, so the cap is the limit to count on |

**Published executables are not in either.** A release's archives are release
assets: no expiry date applies to them, and neither the retention setting nor
the cache cap touches them.

**Nothing private is published.** No key, token, e-mail address or home path is
in the tree, with one exception: `tools/diag/canary_v1.json` names a user folder
of another of the maintainer's machines. C.10.4 shortens that path.

## 5. The history question

A clone is **17.4 MiB** today. Of that the logo images are 7.7 and the copies of
Rarog's and Triumviratus's files, removed on 2026-11-25, are 2.5.

| | The tip only | The history too |
|---|---|---|
| A full clone | 17.4 MiB | 7.3 MiB |
| A shallow clone, a source archive | small, as the tree | the same |
| Citations that break | none | **37**, in 65 documents, and not the 762 the leaf feared: 628 resolve under pull-request refs and 38 under the archive tag, which a rewrite does not touch |
| Release tags | untouched | all 29 move, so published versions name other commits |
| The old files on GitHub | in `master`'s history | still there, under the pull-request refs |
| A removed file is read at its last commit | yes: the commit is on `master` | not for whatever is rewritten |

**Ruled 2026-12-13 (maintainer): the tip only.** The table prices the first
list, logos included; with the logos and documents staying, a rewrite would buy
even less, at the same price of 29 moved release tags. It would not take the
removed copies off GitHub either. What would reopen it: a file that must not be
public at all. The scan of §4 found none. Two licence misfits stay in the
history alone: the Reckless patch, ruled on in the licence audit, and, once
class D goes, the two weather-factory files.

## 6. What C.10.4 changes so that nothing breaks

- **CI:** the ablation and relational flavours, the relational tuner build and
  class A's tests leave `ci.yml`; `retention-days: 7` on the hand-over files of
  both workflows. The candidate and release bundles keep their 30 and 90.
- **Class A:** `surface.py`, `test_fit.py`, `test_surface.py`, `bake.py` and
  `check_rb_constants.py`; the two profile maps; the texel handbook.
- **Class B:** the `ABLATION` flavour in `CMakeLists.txt` and
  `tools/build_test.ps1`. PROCESS *Matched ablation* names the commit to
  rebuild from, as it does for the search's mask.
- **Class D:** the overlay functions in `harness_common.ps1`, the setup step in
  `setup_tools.ps1`, and the backup wording in PROCESS *Harness*,
  `agents/measurement.md` and the three tool READMEs.
- **Plain mentions** of the 33 files in closed leaves and the ledger stay as
  written. HISTORY gains one line: they are read at the commit before the
  removal.
- **Proof:** a fresh clone builds, passes CTest, CI and the document checks,
  and the `nopgo` binary is compared byte for byte.

## 7. The files

### Class A
`src/eval_rb_relational.h`,
`tests/data/endgame_verdicts_golden_relational.txt`,
`tools/diag/net_read.py`, `tools/diag/test_net_read.py`,
`tools/texel/fit_relational.py`, `tools/texel/read_test_split.py`,
`tools/texel/relational.py`, `tools/texel/relational_build.py`,
`tools/texel/relational_fixed_cells.tsv`, `tools/texel/relational_screen.py`,
`tools/texel/surface_relational_v1.tsv`,
`tools/texel/test_fit_relational.py`, `tools/texel/test_read_test_split.py`,
`tools/texel/test_relational.py`, `tools/texel/test_relational_build.py`,
`tools/texel/test_relational_screen.py`

and every `BASILISK_EVAL_RELATIONAL` site.

### Class B
`tools/diag/ablation_liveness.py`, `tools/diag/test_ablation_liveness.py`,
`tools/oracle/oracle-eval-ablate.patch`

and every `BASILISK_ABLATION` site.

### Class C
`tests/fixtures/eval_reference.json`,
`tests/fixtures/eval_reference_extra.txt`,
`tests/fixtures/eval_reference_generated.txt`,
`tools/diag/c32_coverage_rows.py`, `tools/diag/c32_reference.py`,
`tools/oracle/oracle-eval-reference.patch`

and the parity half of `tests/test_eval_rebuild.cpp`.

### Class D
`tools/weather-factory-overlay/describe_state.py`,
`tools/weather-factory-overlay/main.py`,
`tools/weather-factory-overlay/spsa.py`,
`tools/weather-factory-overlay/write_spsa_json.py`, `tools/spsa.ps1`,
`tools/verify_spsa_schedule.py`, `tools/spsa_configs/cutechess.json`,
`tools/spsa_configs/spsa.json`

### Later: the board trace
`src/board_trace.cpp`, `src/board_trace.h`, `src/board_trace_format.h`,
`tests/board_replay.cpp`, `tests/board_replay_check.cmake`,
`tools/diag/board_replay_run.py`

and every `BASILISK_BOARD_TRACE` site.

## 8. What C.10.4 found

- **The rebuild patch was not free-standing.** §4 keeps every oracle patch but
  two, and `oracle-eval-rebuild.patch` and `oracle-eval-transplant.patch`
  apply only after the ablation patch that leaves. Nothing is lost: the source
  no longer reads the flag the rebuild patch sets, and the oracle built from the bridge
  patch alone around `85b0aab` gives the same 936,183 nodes as C.9's build with
  four patches. Both left the tree the same day (maintainer), read like the 33
  at `0108b1b`.
- **The trimmed fixture is 878 KiB**, not the 801 of §2.
- **`watch.ps1` had one reader, `spsa.ps1`**, though the tool README also
  named `sprt.ps1`. It is not on the signed list and stays, as a filter run by
  hand.
- **The family numbers stay** in the evaluation's record as `EvalFamily`, the
  ablation bits' old values: the symmetry test reads the record by family.
