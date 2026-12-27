# Basilisk experiment ledger

This is the index of the maintainer record of measured experiments and the
lessons that may inform later work. Each entry is its own file,
[`experiments/<ID>.md`](experiments/), headed `# <ID>`; this file keeps the
ledger's structure, prose and retry map, and one line per entry with a link,
a short title and a disposition word taken from the entry. The entry is the
record; an index line is only a pointer, and a `BAS-*` ID resolves in its file.
The split was made on 2026-10-07 (PLAN A.8.5) and rebuilt the former single
file byte for byte before it was written. It is not a roadmap: [`PLAN.md`](PLAN.md) owns what
will be done and in what order. [`CHANGELOG.md`](../CHANGELOG.md) remains the
user-facing release record.

Numbered references in this ledger are historical identifiers. The current
roadmap uses lettered phases (`A.2.1`, `B.3`); [`HISTORY.md`](HISTORY.md)
resolves every retired number to its archived roadmap and maps retired open
leaves to their current identifiers. Rows from BAS-X30 on cite the lettered
roadmap. Rarog identifiers (`RAR-*`) and Rarog paths cited anywhere in this
ledger resolve in Rarog's repository at `015bccae`, or for BAS-X35 at
`dcf15c51` (a path an entry gives under `docs/reference/rarog/` or
`docs/reference/rarog-2026-10-06/` is the same path at that commit), or for
BAS-X36 in Rarog's live repository at `ec6f5b5`, or for BAS-X41 at `019646a`
(with the run artifacts copied to `tools/results/imported-rarog-2026-11-04/`),
or for BAS-X42 at `61079ba` (artifacts in
`tools/results/imported-rarog-d22-2026-12-02/`),
read under A.12's exception;
`docs/reference/README.md` says how. Triumviratus items (`TS-1`, `TB-1`
and the like) and paths cited by BAS-X37–X40 resolve in
`analysis/triumviratus_review_2026-11-03.md` and the local copies of
Triumviratus at its pinned commits (`docs/reference/README.md`; a path given
under `docs/reference/triumviratus/` or `docs/reference/triumviratus-networks/`
is the same path there). Do not rewrite measured records merely because the roadmap was
reordered; the retry map in section 9 is live routing and carries current
destinations.

Three identifier collisions predate this contract and are preserved rather
than silently renumbered: `BAS-E08` names both the frozen Syzygy truth baseline
and the 5.9.4 Texel refit; `BAS-X08` both the Windows include-ownership check
and a Rarog parity-audit prior; `BAS-X11` both the 12,000-game current-standing
observation and a Manta HCE prior. Each file holds both records, in ledger
order; cite them by ID plus short title or source. A new ID must be unused: the
file name is the ID, and `check_roadmap.py` fails when the index and the entry
files disagree (a link without a file, a file without its index line, an extra
index line, a heading that does not name the file's ID, or an entry written
inline in this file).

Every lesson below is conditional. A result describes one engine state, test
protocol, time control, compiler and machine population; it does not establish
a universal chess-programming rule. An experiment from Rarog is only a prior
for Basilisk and never bypasses Basilisk's own gates.

## Contents

- [1. How to use this ledger](#1-how-to-use-this-ledger)
  - [Result and evidence vocabulary](#result-and-evidence-vocabulary)
  - [Recording contract](#recording-contract)
- [2. Measurement, harness and tuning](#2-measurement-harness-and-tuning)
- [3. Search and selectivity](#3-search-and-selectivity)
  - [Search programme investigation (B.0)](#search-programme-investigation-b0)
  - [Accepted or retained](#accepted-or-retained)
  - [Rejected, neutral or deferred](#rejected-neutral-or-deferred)
- [4. Root search, time management and SMP](#4-root-search-time-management-and-smp)
- [5. Evaluation and data experiments](#5-evaluation-and-data-experiments)
- [6. Throughput, build and platforms](#6-throughput-build-and-platforms)
- [7. Correctness and protocol lessons](#7-correctness-and-protocol-lessons)
- [8. Cross-engine evidence imported from Rarog](#8-cross-engine-evidence-imported-from-rarog)
- [8b. Cross-engine evidence imported from Manta](#8b-cross-engine-evidence-imported-from-manta)
- [8c. Cross-engine evidence imported from Triumviratus](#8c-cross-engine-evidence-imported-from-triumviratus)
- [9. Open retry map](#9-open-retry-map)
- [10. Prediction calibration review](#10-prediction-calibration-review)
- [11. Template for a new experiment](#11-template-for-a-new-experiment)

## 1. How to use this ledger

Search the contents by subsystem before proposing a mechanism, tune or retry,
then open the entries the index points to.
Use the stable IDs in commit messages and `PLAN.md` when a prior result changes
a future decision. Do not copy the tables into `PLAN.md`.

### Result and evidence vocabulary

| Term | Meaning in this document |
|---|---|
| **Accepted** | Passed the registered gate and entered an accepted baseline. |
| **Retained** | Kept for correctness, infrastructure or structural value; any Elo figure may be unresolved. |
| **Rejected** | Failed its registered gate or had a clear adverse measurement and was reverted. |
| **Neutral/inconclusive** | Evidence did not distinguish a useful effect at the tested resolution. |
| **Observation** | Diagnostic evidence, not an acceptance verdict. |
| **Imported prior** | Evidence from Rarog; useful for ordering or designing a Basilisk test, never for accepting it. |

Unless a row says otherwise, historical strength tests used paired UHO games at
fast time control. Results before the pinned-harness repair of 2026-07-21 may
carry a persistent scheduler-placement offset of roughly ±10 Elo per run. Fast
TC deltas are non-additive and may compress or reverse at longer TC.

### Recording contract

Register the entry before result exposure, then update the same entry when the
experiment reaches a verdict. The prospective section is frozen at exposure;
only an explicitly labelled clerical correction may alter it. Historical
entries without preregistration remain without it: never manufacture a
prediction after the fact.

Record baseline/candidate/dirty-diff and binary/compiler/PGO identity; research
question, mechanism, interacting consumers and competing hypotheses; the
cheapest prior falsifier and whether implementation remained justified; full
book/corpus/split/seed/tablebase/TC/thread/hash/concurrency/affinity/
adjudication provenance; and a registered gate/stop rule.

Before exposure, freeze expected diagnostic movement, a defensible Elo
sign/range (or `not defensible`), probability the candidate is positive/useful,
confidence, most likely failure mode and falsification criteria. After exposure,
record diagnostics separately from the deciding result, disposition, prediction
calibration, postmortem, conditional lesson, objective retry trigger and
artifacts/commits.

Use dispositions `accepted`, `retained`, `rejected`, `neutral/inconclusive`,
`observation`, `no-change` or `deferred`. Useful calibration categories include
search/selectivity, evaluation/HCE, endgames, TT/cache, SMP/time,
board/performance, tooling/instrumentation, data/tuning and NNUE.

Use cautious language: “under these conditions this suggests …”, not “feature
X is good/bad”. If conditions or artifacts are unknown, say so.

## 2. Measurement, harness and tuning

| ID | Title | Disposition |
|---|---|---|
| [BAS-M01](experiments/BAS-M01.md) | Historical unpinned fastchess runs were compared with fixed explicit physical-core placement on | Real scheduler offsets up to about ±10 Elo/run |
| [BAS-M02](experiments/BAS-M02.md) | Identical-binary null testing after harness changes. | The old symmetric `[-3,+3]` setup had zero expected |
| [BAS-M03](experiments/BAS-M03.md) | Opening-book migration to `UHO_Lichess_4852_v1.epd`. | Retained as the common SPRT/SPSA/gauntlet book because it |
| [BAS-M04](experiments/BAS-M04.md) | SPSA schedule audit: iteration/game units, PowerShell `$A`/`$a` collision and perturbation resoluti… | Several schedule defects were repaired; the old runs |
| [BAS-M05](experiments/BAS-M05.md) | Resignation threshold replay against historical score streams. | `400/3` one-sided was too aggressive for the engine's |
| [BAS-M06](experiments/BAS-M06.md) | Behaviour-neutral performance measurements with single builds/runs versus pooled PGO and identical-… | An apparent −0.5% regression was retracted; pooled measurem… |
| [BAS-M07](experiments/BAS-M07.md) | Fast-TC release gains compared with longer gauntlets. | The 1.8.0 cycle measured about +93 fast-TC but |
| [BAS-M08](experiments/BAS-M08.md) | A.7.1 local replay of the Super Rating Tournament PGN: 42-engine Colosseum round | 15-26-159 (14.00%, -315.35 logistic Elo) |
| [BAS-M09](experiments/BAS-M09.md) | A.7.2 4T Colosseum null, withdrawn before exposure by maintainer decision 2026-10-01. | No games run; no null result exists. |
| [BAS-M10](experiments/BAS-M10.md) | Frozen before exposure, A.7.2 4T baseline gauntlet. | VOID: Houdini 3 crashed twice at 659 of 2,000 games; re-run as BAS-M11 |
| [BAS-M11](experiments/BAS-M11.md) | Frozen before its first game, A.7.2 4T baseline re-run after BAS-M10's void. | COMPLETE: 4T performance 3040.4 [3026.4, 3054.3] |
| [BAS-M12](experiments/BAS-M12.md) | Houdini 3 crashes at 4T: diagnosis (observation, 2026-10-05). | A race in Houdini 3's multi-thread start-up, triggered |
| [BAS-M13](experiments/BAS-M13.md) | Frozen before any game, the 1.10.2 verification match against 1.10.1 with tablebases. | WITHDRAWN unplayed |
| [BAS-M14](experiments/BAS-M14.md) | Loss analysis by cell: stored games judged by Stockfish 19, worst errors re-searched (B.16.3). | Withdrawn unplayed: instrument built, the read moves to D.1 |
| [BAS-M15](experiments/BAS-M15.md) | "Dev Test": the head after Clusters 1 to 3 in a twelve-engine 1T round robin. | Observation: pool +314.2 over 1.10.2, +74.6 over Rarog 2.5.0 |
| [BAS-M16](experiments/BAS-M16.md) | B.11.1 1T pool gauntlet: the head against the four targets, Rarog 2.6.0 beside it. | COMPLETE: performance 3416.3 [3395.5, 3437.1]; Rarog 2.6.0 −35.7 ± 23.2; no Basilisk fault; conversion 10.6 / 0.6 per 1,000 |
| [BAS-M17](experiments/BAS-M17.md) | B.11.1 head-to-head against Rarog 2.7.0, Rarog's latest release, beside BAS-M16's 2.6.0 match. | COMPLETE: −30.5 ± 25.5 (111-143-146); no Basilisk fault |
| [BAS-M18](experiments/BAS-M18.md) | B.11.5 HCE frontier field: a rated 14-engine round robin, nine contenders and five anchors. | COMPLETE: head 3403, 9th of 14; Stockfish 16 HCE leads at 3605 (+193 head to head); no faults or time losses; the scale-transfer falsifier fired (±50) |
| [BAS-M19](experiments/BAS-M19.md) | B.11.4 direction checks: the 1.11.0 candidate against 1.10.2 at `10+0.1` 1T and at 4T sibling-free. | COMPLETE: `ltc` +371.3 [+348.8, +396.4], `4t` +386.6 [+363.7, +412.1], 1,000 games each, zero faults; both pass |
| [BAS-M20](experiments/BAS-M20.md) | B.11.4 4T pool read: the 1.11.0 candidate against the four targets, sibling-free. | WITHDRAWN unplayed (maintainer 2026-11-18): the 4T pool read left the release rule |
| [BAS-M21](experiments/BAS-M21.md) | The HCE frontier field on the MacBook Air M4: BAS-M18's field rebuilt natively, a 12-engine round robin. | OBSERVATION, stopped at 7,896 of 13,200 games: head 3340, 10th of 12, 203 below Stockfish 16 HCE; BAS-M18's gaps reproduce to within 16; no faults |
| [BAS-M22](experiments/BAS-M22.md) | The HCE frontier field on Windows arm64 (Snapdragon X Plus): a 9-engine round robin, seven engines native arm64 and Komodo 14.1 and Dragon 3.3 as x64 under emulation. | OBSERVATION, stopped at 9,495 of 14,400 games: head 3338, 8th of 9 and last of the native engines, 197 below Stockfish 16 HCE; native engines reproduce BAS-M21's gaps to within 20; emulated Dragon 3.3 reads 37–52 low; no faults |
| [BAS-M23](experiments/BAS-M23.md) | The HCE frontier field at `3+0.03` with Rarog's compact-kernel head, the C.1 head and Basilisk 1.11.0: a 12-engine round robin, 52,800 games. | OBSERVATION, read from the GUI's standings: the C.1 head and 1.11.0 level at 3415; Rarog's head 3509, 94 above; Stockfish 16 HCE 190 above; no forfeits |
| [BAS-M25](experiments/BAS-M25.md) | C.3.4 seed read: the evaluation rebuilt in classical Stockfish's form, at the reference's converted values, against the head; a fixed match of 3,000 games at `3+0.03`. | COMPLETE 2026-11-25: +99.8 [+91.5, +108.3] (1351-1137-512), 0 faults; pooled NPS −4.47%; clears +30 return line, proceeds to fit |
| [BAS-M26](experiments/BAS-M26.md) | C.3.5 LTC check: baked `k-phase` rebuilt evaluation against the head, 1,000 games at `10+0.1` 1T. | COMPLETE 2026-11-26: +95.1 [+82.3, +108.1] (425-417-158), 0 faults; scales positively from 3+0.03 |
| [BAS-M27](experiments/BAS-M27.md) | C.3.5 frontier pair: baked `k-phase` rebuilt evaluation against Stockfish 16 HCE, 3,000 games at `3+0.03`. | COMPLETE 2026-11-26: −39.8 [−48.0, −31.6] (737-1184-1079), 0 faults; closes 80.2 Elo of BAS-M24's −120.0 gap |
| [BAS-M28](experiments/BAS-M28.md) | "Frontier HCE" at `3+0.03`: the head after C.3's rebuild with Rarog's head, Stockfish 16 HCE, Stockfish 11, Rarog 2.7.0 and Basilisk 1.11.0, a 6-engine round robin. | OBSERVATION, stopped at 9,331 of 15,000 games, read from the GUI's standings: head 3578, 2nd of 6, 27 below Stockfish 16 HCE (−25.2 head to head) and 163 above 1.11.0; past Stockfish 11 and Rarog's head; no forfeits |
| [BAS-M29](experiments/BAS-M29.md) | "Frontier HCE" on the MacBook Air M4 at `3+0.03`: the head after C.3's rebuild with Rarog's head, Stockfish 16 HCE and Stockfish 11, all native arm64, a 4-engine round robin. | OBSERVATION, complete at 2,400 games: head 3534, 2nd of 4, 11 below Stockfish 16 HCE (−13.9 [−36.1, +8.2] head to head), +43.7 against Stockfish 11 and +75.0 against Rarog's head; BAS-M28 reproduces; no forfeits |
| [BAS-M30](experiments/BAS-M30.md) | "Frontier HCE" on the Snapdragon X Plus at `3+0.03`: the head after C.3's rebuild with Rarog's head, Stockfish 16 HCE and Stockfish 11, all native Windows ARM64, a 4-engine round robin on `SuperGM_4mvs.pgn`. | OBSERVATION, complete at 2,400 games: head 3534, 2nd of 4, 2 below Stockfish 16 HCE (−2.6 [−24.8, +19.5] head to head), +63.2 against Stockfish 11 and +64.1 against Rarog's head; same order as BAS-M28 and BAS-M29, but another book; no forfeits |
| [BAS-M31](experiments/BAS-M31.md) | C.5.1.1 frontier pair on the head against Stockfish 16 HCE: 3,000 games at `3+0.03` and 3,000 with Stockfish's clock divided by 1.388. | COMPLETE 2026-11-27: −28.4 [−36.5, −20.4] at equal time and +33.2 [+25.3, +41.2] at equal nodes a move; the gain +61.7 ± 11.3, about 129 Elo a doubling; 0 faults; the frontier deficit is throughput |
| [BAS-M32](experiments/BAS-M32.md) | C.4.4 frontier pair after the speed pass: the pass against Stockfish 16 HCE, 3,000 games at `3+0.03`. | −12.9 ± 7.9 Elo, from −28.4; the pass 3.6% faster against Stockfish in the games |
| [BAS-M33](experiments/BAS-M33.md) | C.4.4: the same pair at `10+0.1`, 3,000 games. | −18.9 ± 7.2 Elo; the throughput deficit costs as much at the longer clock |
| [BAS-M34](experiments/BAS-M34.md) | C.4.4: time by phase on the frontier pair's games at both clocks, zero games. | Opening share 43% against Stockfish's 48–49% at both clocks; two plies behind there |
| [BAS-M35](experiments/BAS-M35.md) | "Frontier HCE" at `3+0.03` after the speed pass: the head with Rarog's head, Stockfish 16 HCE, Stockfish 11, Berserk 4.7.0 HCE and Houdini 6.03, a 6-engine round robin. | OBSERVATION, complete at 12,000 games, read from the GUI's standings: head 3593, 2nd of 6, 12 below Stockfish 16 HCE (−23.9 head to head; BAS-M32 stays the meter); +32.2 against Berserk 4.7.0 HCE, +123.5 against Houdini 6.03; no forfeits |
| [BAS-M36](experiments/BAS-M36.md) | C.9 frontier pair: the frozen head against Stockfish 16 HCE, 3,000 games at `3+0.03`. | COMPLETE: −15.6 ± 8.0 Elo, below the predicted band; the audit's triggers read, no hold |
| [BAS-M37](experiments/BAS-M37.md) | C.9: BAS-M18's frontier field re-read with the frozen head, a gauntlet of 7,200 games. | COMPLETE: 3602.5 [3596.6, 3609.2], +199 on BAS-M18; second, 2.5 below Stockfish 16 HCE |
| [BAS-M38](experiments/BAS-M38.md) | C.9 1T pool gauntlet: the frozen head against the four targets, BAS-M16 re-read. | COMPLETE: 3607.0 [3584.2, 3630.1], +191 on BAS-M16; 6.3 thrown per 1,000 |
| [BAS-M39](experiments/BAS-M39.md) | C.9: the frozen head against Rarog 2.8.0, 400 games. | COMPLETE: +86.0 ± 21.9 Elo |
| [BAS-M40](experiments/BAS-M40.md) | C.10.12 direction checks: the 1.12.0 candidate against 1.11.0 at `10+0.1` 1T and at 4T sibling-free, 400 games each. | COMPLETE 2026-12-13: `ltc` +223.7 [+200.3, +249.0], `4t` +208.7 [+184.9, +234.3], zero faults; both pass |
| [BAS-M41](experiments/BAS-M41.md) | D.1: the clock census on the frozen head's games, zero games. | OBSERVATION, complete 2026-12-14: 27.8% of the time past the optimum, 1.8% of moves at three times it; 0.71 of the base clock spent in twenty moves against Stockfish 16's 0.81 |
| [BAS-M42](experiments/BAS-M42.md) | D.1: where the frozen head loses, by clock, class and material; Stockfish 19 judges 4,600 stored games. | WITHDRAWN unrun (maintainer 2026-12-14): one clock is built, so nothing is left to order |
| [BAS-M43](experiments/BAS-M43.md) | D.1: the reads beside the adopted clock, against the head's at `10+0.1` and, for time losses, at `40/1`; the runs against Stockfish 16, at 4T and at `40/10` cut. | COMPLETE 2026-12-19, amended twice: nothing holds the adoption. +12.2 ± 7.9 Elo at `10+0.1` (2,000 games), no time loss at `40/1` (1,000 games), zero faults |
| [BAS-M44](experiments/BAS-M44.md) | The hand-crafted field with Sirius, Weiss, Lynx and Clockwork added: a GUI round robin of twelve, 20,369 games, stopped. | OBSERVATION 2026-12-19: Rarog first, Basilisk 1.12.0 second (−6.2 [−17.2, +4.2]), Stockfish 16 HCE third (Basilisk +11.3 [+0.9, +22.4]); the other nine beaten head to head |
| [BAS-M45](experiments/BAS-M45.md) | D.2: Basilisk's four threads in its own doublings of time against Stockfish 18's and Reckless's (BAS-X41), and the new clock's time losses at four threads. | DEFICIENT 2026-12-22 at the rule's edge: D 1.27 [1.07, 1.47] against 1.54 and 1.49, a gap of −0.247 ± 0.247; G4 +141.0 ± 17.8, G2 +111.0 ± 10.8, R 4.13, no time loss; no registered cause fits. Closed the same day, the control not played and the verdict not acted on (maintainer); H.7 reads it again on the network |
| [BAS-M46](experiments/BAS-M46.md) | 1.13.0 against Stockfish 16 HCE, 2,000 games at `3+0.03`: where the last classical release stands. | COMPLETE 2026-12-22: +28.0 ± 9.3, beaten at this control; no fault |
| [BAS-M47](experiments/BAS-M47.md) | 1.13.0 against Rarog's head `fb617de`, 2,000 games at `3+0.03`: first or second among hand-crafted engines at this control. | COMPLETE 2026-12-22: −5.0 ± 9.5, level within the read; no fault. Settled since by RAR-M103's 20,000 games: −10.0 ± 3.0 |
| [BAS-M48](experiments/BAS-M48.md) | 1.13.0's reads left unplayed at its release: with tablebases against 1.12.0, against Stockfish 16 HCE at `10+0.1`, `40+0.4` and four threads, and against `SF_classical`. | COMPLETE 2026-12-24: tablebases passed, 456 of 456 wins converted; +54.3 ± 10.0 over `SF_classical`; over Stockfish 16 HCE +18.4 ± 12.5 at `10+0.1`, +19.1 ± 12.0 at `40+0.4`, +12.9 ± 8.9 on four threads: beaten everywhere, no fault or time loss; Rarog leads it there by 36 ± 16 at `40+0.4` and 42 ± 12 on four threads |
| [BAS-M49](experiments/BAS-M49.md) | 1.13.0 among the hand-crafted engines and the first two networks: a GUI round robin of twelve, 51,480 games at `3+0.03`. | OBSERVATION 2026-12-25: second of the ten hand-crafted, Rarog 2.9.0 ahead (−10.5 [−17.6, −2.3]) and Stockfish 16 HCE behind (+26.2 [+19.0, +33.4]), the other seven beaten head to head; Dragon 1 is 39.8 above and Stockfish 12 100.5; no fault or time loss |
| [BAS-M24](experiments/BAS-M24.md) | C.2.10 frontier pair baseline: the refitted head against Stockfish 16 HCE, a fixed match of 3,000 games at `3+0.03`. | COMPLETE 2026-11-25: the head trails by 120.0 [111.0, 129.2] over 3,000 games, inside the predicted band; BAS-M18 read 193 on 1.11.0 |
| [BAS-D25](experiments/BAS-D25.md) | C.5.2: where the head's games lose half points in tablebase endings (a game audit of 15,788 kept games), tree occurrence by root and the scale by ending class; zero games. | OBSERVATION, exploratory: the head discards 40 half points to Stockfish 16 HCE's 50 at `3+0.03` and 13 to 12 at `10+0.1`; 79% of its discards at one- or two-move nodes, 54% in rook endings with pawns; V6's families 3 in 254 games. 2026-12-04, maintainer: C.5.3, C.5.4 and C.5.5 (numbered after that day's renumber) closed no-change on it (candidates A and B dropped, V3 to V6 kept), retry triggers in the entry |
| [BAS-D26](experiments/BAS-D26.md) | C.5.6: rook-ending only-move precision on BAS-E53's 841 frozen nodes at 64,000 nodes: the head beside Stockfish 16 HCE, and two throwaway arms (the mate drive shut in rook endings with pawns; the Lucena lift held under KQ-KR's score); zero games. | COMPLETE 2026-12-04, NO_CHANGE: the head and Stockfish 16 HCE each keep 156 of 161 narrow nodes (z 0.00); `drive` 155 (z −0.38), `lucena` 156; C.5.6 closed |
| [BAS-D24](experiments/BAS-D24.md) | C.2.8.3, Amendment 2: the KQ-K and KR-K conversion grid on the top-tier repair, 40k to 120k nodes, head and A2 baked over it. | COMPLETE: 24/24 for both families at every budget on both builds; identical ply lists; bench 4,392,040 |
| [BAS-D23](experiments/BAS-D23.md) | C.2.7.3: deployed nodes per search at the gate's conditions (3+0.03, 15 games at once), and the three endgame veto budgets they set. | COMPLETE (run 2; run 1 discarded, busy host): median 121,819 nodes a search, 63,876 with 3–6 men; bracket 21,000, 64,000, 190,000; no forfeits |

## 3. Search and selectivity

### Search-oracle observations (Basilisk's own)

These size Phase 5's two tracks. They are **observations**, not acceptance
verdicts: they identify where strength is available and in what order to
pursue it, and they credit no individual mechanism with any Elo. Elo below is
the ordinary logistic estimate from the score with a trinomial CI, not the
project's paired-pentanomial SPRT estimator.

Shared conditions for BAS-O01–O03 — Colosseum "Basilisk Oracle", 2026-08-12,
round robin ×200, **2,400 games**, 400 per pair, `3+0.03`, 1T, Hash 64, paired
`UHO_Lichess_4852_v1.epd`, concurrency 14, ponder/tablebases off, and **every
adjudication off** (max-moves, draw and resign). Terminations were entirely
natural: 1,919 checkmates, 316 threefold, 89 insufficient material, 74
fifty-move, 2 stalemate. **Zero forfeits.** Instrument: branch `hybrid`
`01df815`, binary SHA-256 `7E2433C3…5B99B06C`, Basilisk rev `39f1563` with
`src/` clean, Stockfish `9587eeeb`, Clang 22.1.8.

| ID | Title | Disposition |
|---|---|---|
| [BAS-O01](experiments/BAS-O01.md) | Search isolated. | 302-88-10, 86.5%, ≈ +322.7 ±36 Elo. |
| [BAS-O02](experiments/BAS-O02.md) | Evaluation isolated. | 264-106-30, 79.2%, ≈ +232.8 ±32 Elo. |
| [BAS-O03](experiments/BAS-O03.md) | Mechanism. | Basilisk 15.6 / 2.20 |

- [BAS-O04](experiments/BAS-O04.md) — Width attribution. — 20.80
- [BAS-O05](experiments/BAS-O05.md) — Frozen before any game, A.7.3 search deficit meter G(0) on 1.10.1. — COMPLETE (2026-10-05): G(0) = +312.6 ± 17.8
- [BAS-O06](experiments/BAS-O06.md) — B.11.1 G(0) on the head at equal time, BAS-O05's protocol. — COMPLETE: G(0) −70.7 [−78.4, −63.0], 383 recovered from +312.6
- [BAS-O07](experiments/BAS-O07.md) — B.11.1 G(0) at the bridge's measured time odds, RAR-O08's conditions. — COMPLETE: bridge 2.07% (×1.021); G(0) −53.5 ± 7.6
- [BAS-O08](experiments/BAS-O08.md) — C.0 same-search evaluation deficit E(0) on the 1.11.0 head, BAS-O02 re-read. — COMPLETE: E(0) = +217.3 [+207.1, +228.0] over 3,000 games
- [BAS-O09](experiments/BAS-O09.md) — C.0 evaluation donor: `9587eeeb`'s and `sf_16`'s classical evaluations, each in both searches. — COMPLETE: equal within about 8 Elo in either search (`sf_16`'s −3.7 and −1.6); `sf_16` stays the donor
- [BAS-O10](experiments/BAS-O10.md) — C.2.2's H-distribution read: three static evaluations against Stockfish 19 on game positions and one move off the game line. — COMPLETE: NOT SUPPORTED (valid; delta d16 −0.013, d95 +0.003, neither above 0); corpus A takes no off-line starts
- [BAS-O11](experiments/BAS-O11.md) — C.2.4's tablebase label audit of corpus A: the local Syzygy relabel (corpus B) and whole-game adjudication. — COMPLETE: B changes 0.28% of rows, symmetrically; whole-game would change 2.58%; no whole-game arm now (power), retry trigger recorded
- [BAS-O12](experiments/BAS-O12.md) — C.2.5's initialization control: four PST starts fitted at frozen K on corpus A, and the scale that converts a Stockfish 16 table. — COMPLETE (Correction 1): the start's effect is below one linear stage's resolution (2.1e-5 on the model, 1e-7 realized); no single slope converts a table, so C.2.8 seeds at 0.35 by the frozen rule; only the king tables are unidentified; the tables re-level by up to 179 cp
- [BAS-O13](experiments/BAS-O13.md) — C.2.8's matched whole-surface fits of corpora A and B from Stockfish 16's tables at one frozen K. — RUN 2: A 0.09612 (−3.04% on the header), every amended prediction hit; the KR-K floor failed until the top-tier repair (BAS-D24); run 1 not baked
- [BAS-O14](experiments/BAS-O14.md) — C.2.10 matched evaluation ablation by family and cluster on the refitted head, eleven reads of 3,000 games. — COMPLETE 2026-11-25: the donor's evaluation leads by +146.2; the passers explain +125.4 and the king +43.1, while mobility (−46.0), the piece terms (−37.7) and pawn structure (−33.2) read below zero; all seven together +162.8; the order becomes pawns and passers, king safety, material and pieces, mobility and space; 4 of 11 predictions inside their bands
- [BAS-O15](experiments/BAS-O15.md) — C.3.1 transplant read: the donor's passers and king safety on Basilisk's evaluation in the oracle, three reads of 3,000 games at matched cost. — COMPLETE 2026-11-25: gain −1.6, the donor over it +122.1, the donor over the control +172.9; the control failed and the falsifier fired, so the reads show nothing about a two-family port; 0 of 3 predictions inside their bands
- [BAS-O16](experiments/BAS-O16.md) — C.3.4 oracle check: the donor's evaluation against the rebuilt one at its seed values in `9587eeeb`'s search, 3,000 games. — COMPLETE 2026-11-25: +42.4 [+35.1, +49.7] (989-1386-625), 0 faults; speed-flagged (1.129×); 41 vs 2 clamped draws; below +50 return line
- [BAS-O17](experiments/BAS-O17.md) — C.3.4 matched static fits of the rebuilt evaluation on corpus A (`one-k` and `k-phase`) — COMPLETE 2026-11-26 (Run 2): both arms converged with zero artificial bound hits (`one-k` −3.58%, `k-phase` −2.03%), exact played-hash identity and `24/24` conversion floors; `one-k` missed its loss and middlegame R and Q bands, `k-phase` landed inside every band; proceeded to BAS-E63 and BAS-E64
- [BAS-O18](experiments/BAS-O18.md) — C.3.6 own-forms screen: twenty of Basilisk's displaced forms, each fitted on corpus A against a null refit of the shipped evaluation, with two positive controls — COMPLETE 2026-11-27: on label `A3` (R8's `linear,polish`) gate 1 and both controls pass; one marginal pass, b00 `OWN_PHASE` +5.78e-5 [+1.4e-7, +1.19e-4], which does not repeat on corpus C; the rest fail as registered
- [BAS-O19](experiments/BAS-O19.md) — C.5.2's first cycle in C.3.6: the shipped evaluation refitted on corpus C, the rebuilt engine's own games — COMPLETE 2026-11-27: corpus C has A's audit kind; R −1.19e-4 (−0.134%) on C's validation, piece values within ±3%, no fitted knob on a bound, 59 knobs frozen by R8; `bench 13` 3,525,148; went to BAS-E66
- [BAS-O20](experiments/BAS-O20.md) — C.3.6 own-forms screen repeated on corpus C from the refit vector — COMPLETE 2026-11-27: gates pass; one marginal pass, b12 `PAWN_CLASS` +4.10e-5 [+3.4e-6, +8.1e-5], −3.07e-5 on A (pooled z 0.1); `ROOK_CLOSED_FILE` and `ISLANDS` small and positive on both corpora, below δ
- [BAS-O21](experiments/BAS-O21.md) — C.5.1.1 same-search meter on the head: the donor's evaluation against the head's in `9587eeeb`'s search, 3,000 games at equal time and 3,000 on a node clock. — COMPLETE 2026-11-27: +51.0 [+43.0, +59.0] at equal time and +28.0 [+19.9, +36.1] at equal nodes (+20.5 with clamped draws rescored); the head's evaluation costs 23.0 ± 11.4 by speed; the lead is all at phase 18–24; 5 of 5 predictions held
- [BAS-O22](experiments/BAS-O22.md) — C.5.1.1 second stage: the matched evaluation ablation by cluster on the node clock, five reads of 3,000 games against BAS-O21's equal-node meter. — COMPLETE 2026-11-28: all seven families off, level (−6.0 [−16.3, +4.3]); the king +30.1 ± 12.1 and pawns and passers +38.5 ± 12.0 are named; space, mobility and threats −26.6 and the piece terms −34.7; C.2.10's signs at half the size; 2 of 9 predictions held
- [BAS-O23](experiments/BAS-O23.md) — C.5.1.1: the single families of the pawn cluster on the node clock, the passers and pawn structure, 3,000 games each. — COMPLETE 2026-11-28: the passers +66.8 ± 12.3 are named and pawn structure reads −23.8 ± 11.8; with the passers off on both sides the head's evaluation leads the donor's by 46; 4 of 5 predictions held
- [BAS-O24](experiments/BAS-O24.md) — C.7.1's second cycle: corpus D played by C.6's head, and the whole surface refitted on it — COMPLETE 2026-12-07: 1,000,000 games, no fault; a stale constant in the tuner's model repaired before the fit; the refit lowers D's validation loss by 0.057% and passes the pre-game check; not kept (BAS-E71); D's test split unclaimed
- [BAS-O25](experiments/BAS-O25.md) — C.7.4: the network read, the head's evaluation against Stockfish 19's expected score by relational family on 200,000 train rows, with a label column on 1,000,000; locating only, zero games — COMPLETE 2026-12-08: the live controls pass; pawn pairs and the king with its own pawns explain most, the thirteen families together 1.28% of the difference; the order agrees with BAS-O26 at 0.83; no family is label-limited
- [BAS-O26](experiments/BAS-O26.md) — C.7.4: the relational forms' static screen, fifteen families fitted as corrections to the head on corpora C and D in the tools alone, each read on its net over the slots it overlaps, with a frozen admission rule; zero games — COMPLETE 2026-12-08: the gates pass; nine of thirteen families pass; a cluster of five (F6, F10, F11, F12, F15) is admitted, joint net +4.28e-4, bound +4.14e-4, against 8.0e-5
- [BAS-O27](experiments/BAS-O27.md) — C.9: the same-search evaluation deficit on the frozen head, at equal time and at equal nodes, 3,000 games each. — COMPLETE: +52.9 ± 8.0 at equal time, overstated by the oracle's bridge since the speed pass; +27.7 ± 8.0 at equal nodes, unmoved since BAS-O21
- [BAS-O28](experiments/BAS-O28.md) — C.9: the head's evaluation alone against Stockfish 19's expected score by material class, and the pawn races; zero games. — OBSERVATION: the head reads the reference better than Stockfish 11's, Stockfish 16's classical and the C.0 head's evaluation; no pawn-race defect shown
- [BAS-D22](experiments/BAS-D22.md) — B.11.1 fixed-node meters: depth at 300k nodes, branching, endgame truth cohort. — observation: 3.3-ply gap (was 12.2), 458/480 converted

**Internal consistency.** Measured directly, full Stockfish beat Basilisk 1.9.3
by 364-33-3, ≈ **+516.1 ±59**. Composing the two isolated legs gives
+232.8 + 322.7 = +555.5. The 39-Elo shortfall sits inside the combined
interval and is the expected direction for non-additive Elo, so the two legs
and the whole measure the same thing. A large disagreement here would have
meant the isolation was leaking; it did not.

**Also recorded.** Basilisk 1.9.3 − Rarog 2.3.2 measured 137-143-120,
≈ **+14.8 ±27** — consistent with, but weaker than, the +30.4 from Rarog's run,
and not distinguishable from zero at this sample. Do not treat the two engines
as separated at STC on this evidence.

### Differential-harness observations

Conditions for BAS-D01–D02 — `tools/diag/suite_v1.epd` (107 positions: 40 UHO
openings, 40 WAC tactics, 17 endgames, 6 zugzwang, 4 in-check), Basilisk
`development` with the 5.2 counters, 1T, `Diag` on, driven by
`tools/diag/run_suite.py`. Internal counters at fixed **depth 12**;
differential at fixed **300,000 nodes** against the 5.1 oracle (`hybrid`
`01df815`, `Use Basilisk HCE=true`, so the evaluator is ours and only the
search differs). Baseline artifact `tools/diag/baseline_v1.json`.

| ID | Title | Disposition |
|---|---|---|
| [BAS-D01](experiments/BAS-D01.md) | Where the width is not. | First-move cutoffs 89.10% |
| [BAS-D02](experiments/BAS-D02.md) | Where the width is. | 36.1% |

- [BAS-E08](experiments/BAS-E08.md) — 5.9.4 joint Texel refit of the enlarged surface — see entry

- [BAS-E09](experiments/BAS-E09.md) — the +31% bench does not buy a proportional depth loss — see entry

- [BAS-E10](experiments/BAS-E10.md) — 5.9.5 king-safety coordinate descent; the table reshape breaks mating and is deferred — see entry

- [BAS-E11](experiments/BAS-E11.md) — 5.9.6 REJECTED at −77.92 Elo; no measured mechanism explains it — REJECTED

- [BAS-E12](experiments/BAS-E12.md) — recovering the NPS the new terms cost — see entry

- [BAS-E13](experiments/BAS-E13.md) — the revert is provably the 1.9.3 engine — see entry



- [BAS-E14](experiments/BAS-E14.md) — the resign threshold is why the corpus had no mating material — see entry

- [BAS-E15](experiments/BAS-E15.md) — rounds above book size buy nothing; deterministic self-play repeats verbatim — see entry

- [BAS-E16](experiments/BAS-E16.md) — Beast positions as STARTS with self-play labels; adopting Manta's design after wrongly rejecting it — see entry

- [BAS-E17](experiments/BAS-E17.md) — 5.9.11 label-source experiment, REGISTERED BEFORE RUNNING — see entry

- [BAS-E18](experiments/BAS-E18.md) — 5.9.11 results: the labels were the defect, and the scalar surface is saturated — see entry

- [BAS-E19](experiments/BAS-E19.md) — 5.9.15 LTC probe: no depth story — see entry

- [BAS-E20](experiments/BAS-E20.md) — 5.9.14 king-safety refit on game-result labels; the reshape is real but far milder than the distill… — see entry

- [BAS-E21](experiments/BAS-E21.md) — 5.9.14 ACCEPTED: +2.64 Elo, the first gain of Phase 5.9 — ACCEPTED

- [BAS-E22](experiments/BAS-E22.md) — 5.9.12 full-surface fit: the PSTs move, and the added terms are refuted — see entry

- [BAS-E23](experiments/BAS-E23.md) — 5.9.13 ACCEPTED: +9.52 Elo from unfreezing the piece-square tables — ACCEPTED

- [BAS-E24](experiments/BAS-E24.md) — removing the refuted terms; the expected NPS recovery did not appear — PASS

- [BAS-E25](experiments/BAS-E25.md) — term removal ACCEPTED as a non-regression; Phase 5.9 closes — ACCEPTED

---

## Phase 5.9 closing summary

| step | change | verdict |
|---|---|---|
| 5.9.1–5.9.6 | 16 new evaluation terms, fitted on a distilled corpus | **−77.92 Elo, reverted** |
| 5.9.11 | corpus rebuilt on-policy; three label sources | none passed |
| 5.9.15 | LTC probe at `10+0.1` | no depth story |
| **5.9.14** | **king-safety funnel refit** | **ACCEPTED +2.64** |
| **5.9.13** | **full-surface refit, 768 PSTs unfrozen** | **ACCEPTED +9.52** |
| cleanup | the 16 added parameters removed | accepted, neutral |

**Net ≈ +12 Elo, and not one point of it came from a new feature.** Both gains
came from fitting surfaces the engine already had:

- the **capped non-linear king-danger funnel**, reachable only by coordinate
  descent — a linear fit had nothing to say about it;
- the **768 piece-square tables**, frozen since **Phase 4.7** and untouched by
  every fit in this phase until 5.9.12.

The sixteen terms added at 5.9.1/5.9.2 were measured inert three times and then
deleted. **The evaluation was mis-calibrated, not under-featured.**

**Durable lessons from the phase:**

1. **Verify what a data file contains before fitting it.** The −77.92 came from
   fitting Stockfish *evaluations* believing they were game results, because a
   summary said so and nobody checked. `parse_target` now aborts on any target
   that is not 0, 0.5 or 1.
2. **Holdout loss does not predict Elo — it has now inverted twice** (−6.2% →
   −77.92; −0.43% → +9.52). Never rank or justify a candidate by it.
3. **Check which parameters a fit actually reaches.** `--audit-coverage` exists
   because 348 of 1,190 were fitted while the number was reported as if it were
   the surface.
4. **A hovering LLR means neutral; a drifting one means real.** Visible in every
   run here long before it finished, and a better early signal than the Elo
   estimate.
5. **A candidate withdrawn over a canary deserves re-examination once the
   canary's cause is understood.** 5.9.14's +2.64 was blocked since 5.9.5 by a
   corpus artifact, not by evidence.
6. **A stronger engine is not a better labeller.** Stockfish outcomes lost 7.30
   Elo to our own; an evaluation belongs to the search that consumes it.

- [BAS-D09](experiments/BAS-D09.md) — search diagnostics re-measured after Phase 5.9; one is stale — see entry

- [BAS-D03](experiments/BAS-D03.md) — is superseded. — see entry

- [BAS-D10](experiments/BAS-D10.md) — `singularQuietLMR` implemented; the reference's magnitude is wrong for us by 8× — see entry

- [BAS-D11](experiments/BAS-D11.md) — 5.7.3 REFUTED: the reference's extension exclusivity fails our tactical floor — REFUTED

- [BAS-D12](experiments/BAS-D12.md) — 5.7.2 reading, not a verdict — see entry

- [BAS-D13](experiments/BAS-D13.md) — 5.7.4 REFUTED: the reference's verification search is neutral, and its apparent gain was an outlier… — REFUTED

- [BAS-D14](experiments/BAS-D14.md) — 5.7.5 singular gate depth: the two instruments measure the same trade-off from opposite ends, and W… — see entry

- [BAS-D15](experiments/BAS-D15.md) — 5.7.6 dead-code removal, behaviour-neutral — REJECTED

- [BAS-D16](experiments/BAS-D16.md) — 5.8.2 aspiration instrumentation, and 5.8.3/5.8.4 REFUTED — REFUTED

- [BAS-D17](experiments/BAS-D17.md) — 5.8.5 fail-high depth reduction REFUTED, fails the floor — REFUTED

## Cluster 5.8 closing summary

| step | outcome |
|---|---|
| 5.8.1 inventory | done — all divergences are in the aspiration window |
| 5.8.2 instrumentation | done — 1.37 re-searches per root iteration |
| 5.8.3 fail-low narrows beta | **REFUTED** — more re-searches, no direction |
| 5.8.4 delta growth | **REFUTED** — −0.243 ply, 20/33 |
| 5.8.5 fail-high depth reduction | **REFUTED** — WAC 119, fails floor |
| 5.8.6 documentation | done — `reported_score`/`score` split stated in place |
| 5.8.7 clock | not opened; PLAN's precondition never met |

**No candidate survived. No games were spent.** Combined with 5.7 — one
reading kept, three refuted, one undecided — **seven of the eight
reference-derived search candidates across both clusters do not transfer.**

That is the cluster's actual finding, and it is consistent: `9587eeeb` is the
last pure-HCE master and is **older than large parts of our search**. Where we
diverge, we are frequently the later idiom, not the deficient one. Both audits
independently reached "blend of eras, not behind", and the measurements bore it
out.

*Retained:* the five aspiration counters and the singular probes. Everything
future work needs to re-open either cluster is now counted rather than guessed.

- [BAS-D18](experiments/BAS-D18.md) — 5.7.2 ACCEPTED BY MAINTAINER DECISION, not by a gate — ACCEPTED

- [BAS-D19](experiments/BAS-D19.md) — A.2.3 parameter liveness probe: observation — see entry

- [BAS-E26](experiments/BAS-E26.md) — 5.9.7 endgame recogniser inventory: rook endings dominate, and PLAN's own ordering under-ranked them — see entry

- [BAS-E27](experiments/BAS-E27.md) — frequency was the wrong target: our endgame evaluation is fine almost everywhere, and badly wrong i… — see entry

- [BAS-E28](experiments/BAS-E28.md) — 5.9.17: KBNK conversion measured directly, and nearly doubled — see entry

- [BAS-E29](experiments/BAS-E29.md) — 5.9.17 continued: KBNK conversion 13.0% → 54.5%, and WHY the old drive failed — see entry

- [BAS-E30](experiments/BAS-E30.md) — which forced-win endings actually need work, and why KBBK is worse than KBNK — see entry

- [BAS-E31](experiments/BAS-E31.md) — 5.9.18: randomised conversion floors added to CTest — see entry

- [BAS-E32](experiments/BAS-E32.md) — CORRECTION to BAS-E27: the per-class mean hid a systematic error on the drawn subset — see entry

- [BAS-E33](experiments/BAS-E33.md) — the reference's endgame table against ours — see entry

- [BAS-E34](experiments/BAS-E34.md) — 5.9.19, the generic bare-king mate drive — see entry

- [BAS-E35](experiments/BAS-E35.md) — 5.9.21 closes empty: the KBNK stalemates are not a defect — see entry

- [BAS-E36](experiments/BAS-E36.md) — 5.9.22: the KBNK failures are STUCK, not slow; two remedies refuted — REFUTED

- [BAS-E37](experiments/BAS-E37.md) — 6.1.c: KBNK diagonal dominance screen selects `1000,0,220,0` — see entry

- [BAS-E38](experiments/BAS-E38.md) — corrected 6.1.c refinement improves 26/60 -> 47/60, but the boundary leaders fail live truth — see entry

- [BAS-E39](experiments/BAS-E39.md) — 6.1.c upper-range screen selects `15600,1750,0,340,0`; the plateau, not the peak, is the finding — see entry

- [BAS-E41](experiments/BAS-E41.md) — 6.1.e: the held-out set rejects the 6.1.c winner and confirms the plateau probe — REJECTED

- [BAS-E42](experiments/BAS-E42.md) — 6.1.f: the accepted KBNK vector is provably isolated, and the mate-band bound is exact — see entry

- [BAS-E43](experiments/BAS-E43.md) — 6.0.g census: KBNK does not occur in search trees from real positions — see entry

- [BAS-E44](experiments/BAS-E44.md) — 6.2.a: the 6.1 KBNK change is indistinguishable in play; stopped undecided at 7,720 games — see entry

- [BAS-E45](experiments/BAS-E45.md) — the 6.1 mechanism transfers across a 10x node budget, but the 6.1.e rejection does not — REJECTED

- [BAS-E46](experiments/BAS-E46.md) — 8,000-node datagen mislabels a fifth of won endings, concentrated in the Group B families — see entry

- [BAS-E47](experiments/BAS-E47.md) — the endgame instrument aborted correct pawn play; 6.0.b corrected — see entry

- [BAS-E48](experiments/BAS-E48.md) — 6.3.a: no king-to-passed-pawn approach signature exists in Basilisk's own failures — see entry

- [BAS-E49](experiments/BAS-E49.md) — the current head on the corrected 6.0.b cohort, and an unexpected KBNK/KBP-K interaction — see entry

- [BAS-E50](experiments/BAS-E50.md) — 6.0.c ceilings regenerated; the hard residue is 13 positions, not 75 — see entry

- [BAS-E51](experiments/BAS-E51.md) — 6.1.f redone: the KBNK vector reaches every bishop-plus-pawn family, and the original test could no… — see entry

- [BAS-E52](experiments/BAS-E52.md) — 6.4.a: the pruning-margin hypothesis is refuted, and refuted backwards — see entry

- [BAS-X08](experiments/BAS-X08.md) — `ca89031` include-what-you-use verified on Windows — see entry

- [BAS-E53](experiments/BAS-E53.md) — current 6.8.a: the narrow-window rook failure IS resolvable, and not by depth — see entry

- [BAS-E54](experiments/BAS-E54.md) — 6.5.a: the reference's rook-ending scaling ports, but only with a floor on the discount — see entry

- [BAS-E55](experiments/BAS-E55.md) — 15.1.a release gate: the SEE-repaired dev head against the 1.9.3 release binary - CLOSED, BOTH LEGS… — CLOSED

- [BAS-E55](experiments/BAS-E55.md) — CLOSED 2026-09-10: BOTH LEGS PASS. — CLOSED

- [BAS-E56](experiments/BAS-E56.md) — 15.0.a isolated cost gate: the SEE king-legality repair against its own parent - CLOSED, REPAIR KEPT — CLOSED

- [BAS-E57](experiments/BAS-E57.md) — 15.0.b harness reserve sweep: `Move Overhead` 40 against 10 on the same binary - RUN 2026-09-10, RE… — REJECTED

- [BAS-E58](experiments/BAS-E58.md) — C.0 static screens: the head's evaluation against the two donor candidates on its own games — COMPLETE: 0.68% behind `9587eeeb` on regular rows, equal in the middlegame; a bounded refit closes 56% of the static gap
- [BAS-E59](experiments/BAS-E59.md) — C.2.8.4: the whole-surface refit on corpus A against the head, SPRT `[0,3]`. — ACCEPTED (maintainer, over the bracket veto): +85.2 ± 14.9 Elo at 1,110 games; the veto's 8 endgame discards go to C.7
- [BAS-E60](experiments/BAS-E60.md) — C.2.8.4: the Syzygy label contract, B's fit against A's, a conditional SPRT `[0,3]`. — CLOSED, CONDITION FAILED on run 2 (label-specific advantage +1.7e-6 against 2e-5); no games
- [BAS-E61](experiments/BAS-E61.md) — C.2.8.4 companion: the refit against the head before the top-tier repair, SPRT `[0,3]`. — COMPLETE: H1 at 1,164 games, +74.6 ± 13.3 Elo against the old head (BAS-E59 read +85.2 against the repaired one)
- [BAS-E62](experiments/BAS-E62.md) — C.2.10 family screen both ways on the refitted head, both donors. — COMPLETE: on corpus A king safety leads (16.2 at phase 18–24) and space reads 3.4; the control shows that is the sample, not the refit: on C.0's gate games space still adds 40.4 with the head (50.8 before); three of four predictions missed
- [BAS-E63](experiments/BAS-E63.md) — C.3.4: `one-k` Run 2 fitted rebuilt evaluation against the rebuilt seed, 2,000 paired games at `3+0.03` — COMPLETE 2026-11-26: −25.8 [−35.7, −15.9] (512-828-660), 0 faults; trails BAS-E64 by 16.2 Elo — rejected
- [BAS-E64](experiments/BAS-E64.md) — C.3.4: `k-phase` Run 2 fitted rebuilt evaluation against the rebuilt seed, 2,000 paired games at `3+0.03` — COMPLETE 2026-11-26: −9.6 [−19.6, +0.4] (564-817-619), 0 faults; clears −10 threshold, baked for C.3.5 — accepted
- [BAS-E65](experiments/BAS-E65.md) — C.3.5 gate: baked `k-phase` rebuilt evaluation against the head, SPRT `[0,3]` at `3+0.03` and C.2.7 endgame bracket veto — ACCEPTED 2026-11-26 (maintainer override on veto): H1 at 1,034 games (517 pairs, LLR +2.953), +85.3 [+71.9, +99.0] (434-415-185), 0 faults; veto 441/448/457 vs base 434/445/458 (7 discards vs base, 5 vs c274/head); flipped EVAL_REBUILD=ON (`e60aa45`)
- [BAS-E66](experiments/BAS-E66.md) — C.5.2's first cycle in C.3.6: the refit on corpus C against the shipped evaluation, SPRT `[0,3]`, cap 10,000 pairs — ACCEPTED 2026-11-27: H1 at 5,162 games (2,581 pairs, LLR +2.97), +14.3 [+8.8, +19.8] (1500-2374-1288, first-crossing), 0 faults; bracket 443/448/457 vs base 441/448/457, one clean-win discard (KR-KN/EG0350), no hard failure; kept under the run's ruling, `bench 13` 3,525,148
- [BAS-E68](experiments/BAS-E68.md) — C.5.1.1: the head with the king's and the passers' slots at the reference's seed values against the head, three reads of 3,000 games in Basilisk's own search; diagnostic arms, never shipped. — COMPLETE 2026-11-28: both −5.2 [−12.8, +2.4], the passers −5.1 [−12.2, +2.0], the king −4.9 [−12.5, +2.8]; the falsifier fired, the seed's values gain nothing in this search and both candidates close; 1 of 3 predictions held
- [BAS-E67](experiments/BAS-E67.md) — C.3.6: Basilisk's own forms, the screen's candidate against the base, one cluster SPRT `[0,3]`, cap 20,000 pairs — withdrawn before any game (maintainer, 2026-11-27)
- [BAS-E69](experiments/BAS-E69.md) — C.6: the nonlinear HCE surface, its activation read and curvature sweep, then one rule-7c tune — COMPLETE 2026-12-06: all 53 coordinates live; the sweep decides nothing; STOP_QUIET at 2,000 (60,000 games), 46 of 53 moved and none by a whole step; theta baked whole, `bench 13` 3,781,256, kept by BAS-E70; the 53 labelled fitted
- [BAS-E70](experiments/BAS-E70.md) — C.6.4's gate: C.6's baked theta against the head, SPRT `[0,3]`, release against release, cap 20,000 pairs — ACCEPTED 2026-12-06: H1 at 8,162 pairs (16,324 games, LLR +2.95), +4.9 ± 3.0 Elo (4374-7808-4142, first-crossing), one host-stall time loss; bracket 440/456/459 vs base 443/448/457, no hard failure; the audit's KRPP-KR line (17 against 14) and C.5.3's retry trigger read by research and holding nothing; theta kept, `bench 13` 3,781,256
- [BAS-E71](experiments/BAS-E71.md) — C.7.1's gate: the second cycle's refit against the head, SPRT `[0,3]`, release against release, cap 20,000 pairs — NEUTRAL/INCONCLUSIVE 2026-12-07: the cap unresolved (40,000 games, LLR −2.30), −0.5 ± 1.9 Elo (10426-19095-10479), no fault; the audit flags no family; the refit is reverted and the head stays at `bench 13` 3,781,256
- [BAS-E72](experiments/BAS-E72.md) — C.7.6's gate: the head with the admitted relational forms against the head, release against release; a fixed 8,000 pairs, the maintainer's choice of three — NEUTRAL/INCONCLUSIVE 2026-12-08, not kept: +1.5 ± 3.1 Elo (4330-7411-4259, 16,000 games), one-sided 95% bound −1.06, no fault; the tables cost 2.07% in nodes a second; the audit flags no family; `EVAL_RELATIONAL` stays off and the head at `bench 13` 3,781,256
- [BAS-E73](experiments/BAS-E73.md) — C.9: the low-information screen, every evaluation term zeroed and its held-out loss read; zero games — OBSERVATION: three of 63 terms carry nothing (`BadOutpost`, `WeakLever`, `KdBlockers`); kept, since their removal gains no speed

- [BAS-X11](experiments/BAS-X11.md) — current standing, 12,000-game Colosseum round robin — see entry

- [BAS-E40](experiments/BAS-E40.md) — 6.1.d: both bishop-dependent KBNK remedies stay closed, and the reason is now stronger than their r… — REFUTED

- [BAS-E39](experiments/BAS-E39.md) — removes their motivation. — see entry

- [BAS-D08](experiments/BAS-D08.md) — per-iteration cost; there is no shallow target — see entry

- [BAS-D07](experiments/BAS-D07.md) — deep-segment branching; corrects BAS-D05 and BAS-O04 — see entry

- [BAS-D06](experiments/BAS-D06.md) — shallow-depth node cost, step 5.14 — see entry

- [BAS-D05](experiments/BAS-D05.md) — consecutive-depth branching; the leading diagnosis is overturned — see entry

- [BAS-D04](experiments/BAS-D04.md) — history-pruning reachability — see entry

- [BAS-D03](experiments/BAS-D03.md) — qsearch share, all three arms — see entry

### Cluster 5.4.3 — reduction hypotheses, all refuted before games

Three attempts to act on the 5.3 inventory's item 1 ("reduction modulation is
nearly inert — raise it"). All were measured on `tools/diag/suite_v1.epd` and
all moved the target metric the **wrong way**, so none reached an SPRT. Target
metric is mean depth at a fixed 300,000-node budget, where the 5.2 baseline is
20.80 against the oracle's 32.87.

| ID | Title | Disposition |
|---|---|---|
| [BAS-S13](experiments/BAS-S13.md) | Fractional history response: `(stat/div)*1024` → `stat*1024/div`, removing the whole-ply quantisati… | Worse. |
| [BAS-S14](experiments/BAS-S14.md) | Raise the context magnitudes toward reference scale via the TUNE knobs: `LmrCutNodeAdj` | Worse or flat. |
| [BAS-S15](experiments/BAS-S15.md) | Hypothesis that the `new_depth - 1` ceiling caps mean reduction, making modulation | Refuted. |

**Disposition.** Cluster 5.4.3 has **no supported candidate**. Nothing was
handed to an SPRT, because our own harness predicts all three arms are worse
than the accepted head — spending games to confirm that would be waste.

Applying PLAN's negative-result triage: preconditions were healthy (BAS-D01
ordering, live histories), the changes were small and self-contained rather
than incomplete clusters, and reference constants were used only as targets to
validate — which is what showed they do not transfer. That leaves reason 4: for
**reduction magnitude specifically**, the mechanism does not transfer to
Basilisk. The 12-ply gap at equal nodes is real and unexplained, but it is not
explained by how much each late move is reduced.

**Where this points.** The untested lever in this cluster with a large measured
population is 5.4.4: check extensions fire on **15.84% of interior nodes**, each
adding a ply, and those same moves are barred from reduction. That is a direct,
unconditional depth cost that no reduction knob can reach. Cluster 5.5's
qsearch is the other candidate — qsearch is 8.09M of 23.2M total nodes.

### Cluster 5.4.4 — check-move depth policy, REJECTED

- [BAS-S16](experiments/BAS-S16.md) — Cluster 5.4.4 — check-move depth policy, REJECTED — see entry

**Cluster 5.4 is now exhausted and the re-audit trigger has fired.** Its two
hypotheses both failed: 5.4.3 reduction magnitude (BAS-S13/S14/S15, refuted on
the harness before games) and 5.4.4 check-move depth (BAS-S16, refuted by
games). Ordering was already equivalent (BAS-D01). PLAN cluster discipline
requires stopping to re-audit rather than continuing by sunk cost.

**What the cluster established, taken together.** The 12-ply gap at equal nodes
is real, but it is not reachable by pruning harder on the same decisions —
every attempt to narrow the tree either failed to move it or measured worse.
The reference is narrow *and* strong, so its narrowness cannot be aggression;
it must come from making better-informed decisions, which lets it prune safely
where we cannot.

That is a hypothesis, not a result, but it is coherent with BAS-O02: our HCE
measured **−232.8 Elo** against the reference's under an identical search. An
evaluator that is materially worse produces pruning and reduction decisions
that are materially less trustworthy, and a search that cannot trust its own
margins must stay wide to be safe. If that is right, width is a *symptom* and
cluster 5.5 (static eval / TT / qsearch separation) and the 5.9 HCE track carry
the value that 5.4 did not.

### Search programme investigation (B.0)

Zero-game measurements on the 1.10.1 head and two registered game tests,
2026-10-06. The packet is `analysis/search_programme_2026-10-06.md`; every
artifact is under `tools/results/b0-20261006/` with hashes in its §15. The
positions suite is `tools/diag/suite_v2.epd` (suite_v1 minus one illegal
position the 1.10.1 board rejects; 106 positions). Binaries: the A.7.4
release `basilisk-a74-nps-pgo1-pext-pgo.exe` (`3e5294be`, bench 14,978,465),
Tune and Ablate builds of `6c5ee63` (same bench), `oracle-1.10.1.exe`,
`oracle-1.10.1-ablate.exe` (the A.7.3 recipe plus the snapshot's
`oracle-hybrid-ablate.patch`; conformance 471,519 positions, 0 mismatches;
bench 967,078 as the unpatched oracle) and the official Stockfish 19
`x86-64-universal` binary (tag `sf_19`, `edb0d9db`, the pinned donor).

- [BAS-D20](experiments/BAS-D20.md) — the deficit is a constant ×4 node multiplier, not per-ply growth — see entry

- [BAS-D21](experiments/BAS-D21.md) — matched per-family ablation screens: the ×4 is the move-loop pruning family; razoring and LMR cost… — see entry

- [BAS-S21](experiments/BAS-S21.md) — B.2.2: Cluster 1 diagnostics and the unfitted paired run, P1–P6 frozen — +130.9 ± 11.4 (cross-check +136.2 ± 11.0), proceeds; closed

- [BAS-S22](experiments/BAS-S22.md) — B.2.3: Cluster 1 curvature sweep, then SPSA in blocks — two blocks, STOP after block 2; theta baked

- [BAS-S23](experiments/BAS-S23.md) — B.2.4: Cluster 1 gates — (a) +136.2 ± 33.6, (b) +58.7 ± 20.9, both H1; default flipped

- [BAS-S24](experiments/BAS-S24.md) — B.2.3 diagnostic: SPSA block 1's centres against the seeds, 2,000 games — +57.0 ± 9.8

- [BAS-S25](experiments/BAS-S25.md) — programme checkpoint: the current state (block 1's centres) against 1.10.2, 2,000 games — +188.3 ± 17.5

- [BAS-S26](experiments/BAS-S26.md) — B.10: the piece-square table orientation repair, `[-5,5]` — H1, +18.3 ± 12.9; flipped tables default

- [BAS-S27](experiments/BAS-S27.md) — direction reads of the head against 1.10.2 at 10+0.1, 4T and with tablebases — COMPLETE: ltc +241.4, 4t +237.6, tb +221.9; all pass

- [BAS-S28](experiments/BAS-S28.md) — A.11.1: rule-50 damping out of the TT static eval, `[-5,5]` — cap, +1.5 ± 4.8; repair kept

- [BAS-S29](experiments/BAS-S29.md) — A.11.2: a lone excluded move fails the singular search by one, `[-5,5]` — cap, +1.7 ± 4.8; repair kept

- [BAS-S30](experiments/BAS-S30.md) — A.11.6: each node counted once, with the root kept out of the tie rule, `[-5,5]` — H1, +4.3 ± 5.9; both kept

- [BAS-S31](experiments/BAS-S31.md) — A.11.7: the pawnless scaler's winning side taken from the score, `[-5,5]` — H1, +5.9 ± 6.3; repair kept

- [BAS-S32](experiments/BAS-S32.md) — A.11.9: bare-king wins in tiers that rise with material, `[-5,5]` — cap, −0.3 ± 4.0; repair kept

- [BAS-S33](experiments/BAS-S33.md) — A.11.9 follow-up: root underpromotions judged against the queen, `[-5,5]` — H0, −2.7 ± 4.1; reverted, then re-applied after BAS-S34

- [BAS-S34](experiments/BAS-S34.md) — BAS-S33's rule re-tested from the positions where it acts, `[-5,0]` — cap, −0.3 ± 1.1; rule re-applied

- [BAS-S35](experiments/BAS-S35.md) — A.11.10: the rule-50 damping keeps a bare-king tier's base, `[-5,5]` — cap, −1.3 ± 6.7; repair kept

- [BAS-S36](experiments/BAS-S36.md) — A.11.11: fail-soft quiescence in Stockfish's form, `[-5,5]` — H1, +12.1 ± 9.9; repair kept

- [BAS-S37](experiments/BAS-S37.md) — A.13.1: a won KPK scores as a known win, `[-5,5]` — cap, +2.3 ± 5.7; repair kept

- [BAS-S38](experiments/BAS-S38.md) — A.13.2: the pawnless scaler in Stockfish's form, `[-5,5]` — cap, +0.3 ± 4.0; repair kept

- [BAS-S39](experiments/BAS-S39.md) — A.13.4: the tablebase probe after the TT cutoff, `[-5,5]` at `10+0.1` with tables — cap, +0.3 ± 3.2; repair kept

- [BAS-S40](experiments/BAS-S40.md) — B.12: quiescence's gain pruning stands down in a known loss, `[-5,5]` — H1, +3.8 ± 5.2; repair kept

- [BAS-S41](experiments/BAS-S41.md) — B.3.2: Cluster 2 diagnostics, the unfitted paired run and the categoricals — +67.5 ± 9.7, proceeds; no default moved; closed

- [BAS-S42](experiments/BAS-S42.md) — B.3.3: Cluster 2 curvature sweep, then SPSA in blocks — closed: block 1 STOP, baked per arm (ON 5,369,042)

- [BAS-S43](experiments/BAS-S43.md) — B.3.5: the Cluster 2 gates — closed: (a) H1 +92.8 ± 14.1, (b) H1 +17.6 ± 6.4, (c) +84.7 ± 9.1 at 10+0.1; Cluster 2 defaults ON

- [BAS-S44](experiments/BAS-S44.md) — B.14: the evaluator's draw verdicts take no correction, `[-5,5]` — H1, +7.4 ± 6.9; repair kept

- [BAS-S45](experiments/BAS-S45.md) — B.3.4: Basilisk's forms re-read on the fitted arm — closed: the eval gate −6.1 ± 9.7, not adopted; no default moved

- [BAS-S46](experiments/BAS-S46.md) — B.3.6 step 1: the colourless histories' cross-colour reads — read: continuation 16.3%, pawn 11.3%, capture 7.8%, correction 3.1%; closed: step 2 H1 +4.7 ± 3.0 Elo (9,618 pairs); coloured histories default ON (5,361,058)

- [BAS-S47](experiments/BAS-S47.md) — B.16.2: what pruning and reductions hide, each rule's decisions searched again as denied — observation: instrument validated (isolation clean, planted rules higher); most hidden: quiescence futility, reduced fail-lows, reverse futility; razoring 12.4% (25% at cut nodes)

- [BAS-S48](experiments/BAS-S48.md) — B.4.2: SEE scores promoting recaptures, `[-5,5]` — cap, +1.9 ± 4.4; repair kept

- [BAS-S49](experiments/BAS-S49.md) — B.4.2: SEE follows pins opened during the exchange, `[-5,5]` — cap, −3.8 ± 7.6; repair kept

- [BAS-S50](experiments/BAS-S50.md) — B.4.5: Cluster 3 diagnostics, the unfitted paired run and the categoricals — paired +29.3 ± 9.5; every default stands

- [BAS-S51](experiments/BAS-S51.md) — B.4.6: the Cluster 3 curvature sweep, then SPSA in blocks — one block, theta baked per arm, ON `bench 13` 4,144,790

- [BAS-S52](experiments/BAS-S52.md) — B.4.7: the Cluster 3 gates — H1, +31.7 ± 8.6 Elo; `B4_QSEARCH` defaults ON, `bench 13` 4,144,790

- [BAS-S53](experiments/BAS-S53.md) — B.5.3: Cluster 4 diagnostics, M1 and the unfitted paired run — closed: the unfitted arm +3.3 ± 9.3 Elo; the width stays at 1410; both categoricals stay 0 (item 2 rejected, −10.9 ± 9.4)

- [BAS-S54](experiments/BAS-S54.md) — B.5.4: the Cluster 4 curvature sweep, then SPSA in blocks — closed: one block (block 2 withdrawn by the maintainer), theta baked on the arm, ON `bench 13` 4,585,613

- [BAS-S55](experiments/BAS-S55.md) — B.5.5: the Cluster 4 gates — H1, +15.6 ± 5.9 Elo on the arm at `B5NegExtMax` 1 (+20.3 ± 8.9 at `10+0.1`); L1 waived by the maintainer, (e) not owed; `B5_ROOT` defaults ON, `bench 13` 3,783,135

- [BAS-S56](experiments/BAS-S56.md) — B.5.4 diagnostic: SPSA block 1's centres (theta) against the seeds — +10.8 ± 5.3 Elo over 6,000 games; gate (b) retired by its rule

- [BAS-S57](experiments/BAS-S57.md) — B.5.6: two zero-game reads for the SPSA method (steps by effect; the doubled perturbation) — CLOSED 2026-11-12: steps by tree effect not adopted (pooled rank correlation +0.24 against +0.40); two-step perturbations run clean; rule 7c's range exception graded by room

- [BAS-S58](experiments/BAS-S58.md) — B.5.7: 28 or 30 one-thread games on SMT siblings against 15 on 15 cores, at `3+0.03` (a speed read and two direction replays) — CLOSED 2026-11-12, NOT_WORTH_PURSUING: g28 +10.8 ± 6.1 against (a)'s +15.6 ± 5.9 at 1.87× the games an hour, but 1.6 plies shallower and an SPRT about ×0.84 as fast; g30 two time forfeits; gates keep 15 on 15 cores

- [BAS-S59](experiments/BAS-S59.md) — B.6.6: the donor-form paired runs (TT-cutoff cap at two controls, razoring, rule-50 key, kings in the non-pawn key) — CLOSED 2026-11-13: razoring +10.6 ± 9.4 and kings +11.6 ± 9.3 adopted by their rule, then not confirmed together (BAS-S60); the TT cap and rule-50 key stay; all four to H.6

- [BAS-S60](experiments/BAS-S60.md) — B.6.6: razoring and the kings key, the two adopted donor forms, against the head, SPRT `[0,3]` — CLOSED 2026-11-13: cap reached, +2.2 ± 4.2 Elo over 10,000 games, LLR +0.52; neither adopted

- [BAS-S61](experiments/BAS-S61.md) — B.6.7: the literal screen and the relevance read, the curvature sweep, then the joint search SPSA — reads done 2026-11-13 (42 of 74 coordinates and 60 of 118 literals pass; two flat dropped); the SPSA run 2026-11-13 to 14 over 170 coordinates (amendment 2): STOP_QUIET at 2,000, 60,000 games, no fault; baked, `bench 13` 4,278,307 — CLOSED 2026-11-14: accepted by BAS-S62

- [BAS-S62](experiments/BAS-S62.md) — B.6's gate: the B.6.7 bake against the head before it, SPRT `[0,3]` — CLOSED 2026-11-14: H1 at 2,620 games, first-crossing +28.2 ± 7.9 Elo; the bake accepted

- [BAS-S64](experiments/BAS-S64.md) — B.8.7's repair gate: nodes counted as Stockfish counts them, once per move made, `[-5,5]` — CLOSED 2026-11-15: the cap, 8,000 games, −0.8 ± 4.5 Elo, LLR −0.92; the count stays, `bench 13` 4,688,537
- [BAS-S65](experiments/BAS-S65.md) — B.8's delivery gate: the cleanup and speed pass against B.7's head, `[0,3]` — CLOSED 2026-11-16: H1 accepted at 3,938 games, +19.1 ± 6.5 Elo (first-crossing), zero faults
- [BAS-S66](experiments/BAS-S66.md) — B.9.5's repair gate: the lifecycle, protocol and verdict repairs, `[-5,5]` — CLOSED 2026-11-17: the cap, 8,000 games, −0.8 ± 3.4 Elo, LLR −1.22; the repairs stay, `bench 13` 4,777,412
- [BAS-S63](experiments/BAS-S63.md) — B.7.1's repair gate: a return to the root counts as a repetition only when it recurs, `[-5,5]` — CLOSED 2026-11-14: the cap, 8,000 games, +1.9 ± 4.1 Elo, LLR +2.29; the repair stays, `bench 13` 4,247,965
- [BAS-S67](experiments/BAS-S67.md) — B.11.4: the 1.11.0 candidate against 1.10.2, SPRT `[0,3]`, the release licence — COMPLETE: H1 at 536 games, +406.9 ± 39.2 Elo, zero faults
- [BAS-S68](experiments/BAS-S68.md) — C.8.3's count and C.8.4's gate: a refutation stage ahead of quiet generation against the head, release against release, SPRT `[0,3]` — COMPLETE 2026-12-08, NO_CHANGE: the shadow count reads 10.0 ns a node (2.65%) for two killers and a countermove, under its line of 11.4; no build and no game
- [BAS-S69](experiments/BAS-S69.md) — C.8.5 and C.8.6: the joint search tune on the new evaluation, 177 coordinates, its reads and its run — STOP_QUIET at 4,000 iterations (120,000 games, 0 faults; window 0–2,000 LIVE +2.6 SD, 2,000–4,000 quiet +0.3 SD; internal gain +23.4 Elo, null SD 9.3); baked (`bench 13` 3,450,032) — CLOSED 2026-12-10: accepted by BAS-S70
- [BAS-S70](experiments/BAS-S70.md) — C.8.6's gate: the C.8.6 joint search bake against the head before it, SPRT `[0,3]`, release against release — CLOSED 2026-12-10: H1 at 5,510 games, first-crossing +13.1 ± 5.2 Elo (+23.1 ± 9.2 nElo), standing endgame audit clean (98 vs. 109 half points); bake accepted (`bench 13` 3,450,032)
- [BAS-S71](experiments/BAS-S71.md) — C.10.11's gate: the new board and Stockfish's move order against the old board, SPRT `[0,3]`, release against release — CLOSED 2026-12-13: H1 at 6,064 games, first-crossing +11.9 ± 4.9 Elo (+21.1 ± 8.7 nElo), standing endgame audit clean (114 against 127 half points); the board and the order stay (`bench 13` 3,175,461)
- [BAS-S72](experiments/BAS-S72.md) — C.10.12's release licence: the 1.12.0 candidate against 1.11.0, SPRT `[0,3]` — COMPLETE 2026-12-13: H1 at 674 games, first-crossing +207.0 ± 20.7 Elo, zero faults
- [BAS-S73](experiments/BAS-S73.md) — D.1: the second clock (`TmForm` 1), unfitted, against the head's, a fixed match of 2,000 games at `3+0.03` — COMPLETE 2026-12-14: +5.7 [−2.9, +14.4] Elo, zero faults; cleared by its rule, accepts nothing
- [BAS-S74](experiments/BAS-S74.md) — D.1: the clock's tune, seven coordinates of the second clock in self-play, one run under rule 7c — COMPLETE 2026-12-19: STOP_QUIET at 2,000 iterations (60,000 games, 0 faults); own gain read +0.2 Elo, null SD 1.1; no coordinate moved a full step
- [BAS-S75](experiments/BAS-S75.md) — D.1's gate: the second clock with BAS-S74's theta against the head's clock, SPRT `[−10, 0]`, and the seeds' leg after an H0 — COMPLETE 2026-12-19: H1 at 1,208 games, first-crossing +13.8 ± 10.7 Elo, zero faults; theta adopted, not held by BAS-M43

| ID | Title | Disposition |
|---|---|---|
| [BAS-S17](experiments/BAS-S17.md) | Razoring depth reach in Elo (B.0.1, maintainer). | +2.4 ± 9.9; interval holds 0, the cluster decides the cap |
| [BAS-S18](experiments/BAS-S18.md) | Oracle move-loop pruning family in Elo (B.0.2, maintainer). | G(32) = +102.3 ± 15.9; family explains 210 of 312.6 |
| [BAS-S19](experiments/BAS-S19.md) | Frozen before any game, PLAN A.8.15: the tablebase band and probes with tables configured. | ACCEPTED: +31.7 ± 13.4 with tables |
| [BAS-S20](experiments/BAS-S20.md) | Frozen before any game, PLAN A.8.18: the won-endgame time-sink repair. | KEPT by maintainer decision: −0.7 ± 4.5 at the cap |

### Accepted or retained

| ID | Title | Disposition |
|---|---|---|
| [BAS-S01](experiments/BAS-S01.md) | TT-bound-aware pruning evaluation used a proving TT bound for RFP, razoring, NMP, | Accepted, +7.18 Elo |
| [BAS-S02](experiments/BAS-S02.md) | A jointly exposed search bundle after several knobs had landed inert at | Accepted, +9.14 Elo |
| [BAS-S03](experiments/BAS-S03.md) | Exact/PV-node best-move quiet-history reward, without sibling maluses. | Accepted, +4.90 Elo |
| [BAS-S04](experiments/BAS-S04.md) | Static-eval-surprise scaling of history. | Accepted, +2.50 Elo |
| [BAS-S05](experiments/BAS-S05.md) | Denser 32-byte partial-key TT cluster and replacement changes. | Accepted, +4.27 Elo |
| [BAS-S06](experiments/BAS-S06.md) | SEE excluded absolutely pinned attackers through a shared exchange-occupancy pin scan. | Retained for correctness; +0.65 Elo claim unverified |

### Rejected, neutral or deferred

| ID | Title | Disposition |
|---|---|---|
| [BAS-S07](experiments/BAS-S07.md) | Added a 6-ply continuation-history channel to the then-current history stack. | Rejected, −7.70 Elo. |
| [BAS-S08](experiments/BAS-S08.md) | Blanket removal of the check extension against the `hcefinal`-tuned head. | Rejected, −10.17 ± 6.52 over 4,682 games; reverted. |
| [BAS-S09](experiments/BAS-S09.md) | Corrected an LMR reduction gate that consumed `gives_check` after making the move. | Standalone rejected, about −20 Elo; reverted/deferred. |
| [BAS-S10](experiments/BAS-S10.md) | Exact-node history update reused cutoff-style sibling maluses. | Rejected, −84.21 ± 18.85 over 652 games. |
| [BAS-S11](experiments/BAS-S11.md) | Cutoff-count LMR was considered after Rarog tested a full LMR-family retune. | Not implemented standalone; imported Rarog result was −7.78… |
| [BAS-S12](experiments/BAS-S12.md) | Cuckoo repetition and post-LMR history candidates were tested on the old unpinned | Rejected/closed for the old state; measurements carried har… |

## 4. Root search, time management and SMP

| ID | Title | Disposition |
|---|---|---|
| [BAS-R01](experiments/BAS-R01.md) | Start the move clock at receipt of `go`, including GUI-to-worker dispatch latency. | Retained non-regression, +2.95 ± 6.74 Elo |
| [BAS-R02](experiments/BAS-R02.md) | SPSA of nine time-management constants on the old root model. | Neutral, +0.88 ± 4.03 over 12,262 games; reverted. |
| [BAS-R03](experiments/BAS-R03.md) | Best-move-instability time extension using a decaying root-change signal. | Accepted; +10.79 pre-affinity, +6.46 ± 4.12 on fixed harnes… |
| [BAS-R04](experiments/BAS-R04.md) | Phase-9 helper clock/node/thread safety bundle at 4T. | Accepted, +30.42 ± 8.77 at 4T, zero forfeits in 2,450 games. |
| [BAS-R05](experiments/BAS-R05.md) | Shared-node batching/scaling change. | Retained: |
| [BAS-R06](experiments/BAS-R06.md) | Extra helper coordination, aspiration sharing, diversification, TT variants and HCE refit during | Rejected or removed; not shipped. |
| [BAS-R07](experiments/BAS-R07.md) | Fail-high clock stop sink probes: B.10 ended rec1's sink by a mate proof; cascade and the stop's hole remain. | Observation |
| [BAS-R08](experiments/BAS-R08.md) | Wall-clock overhead read against Stockfish 19 at Threads 1 and 4. | Observation: 1T passes (gaps ≤ +0.77 ms); 4T movetime overshoot +1.08 to +1.14 ms over the line, a repair finding |
| [BAS-R09](experiments/BAS-R09.md) | Helpers read the stop flag at every node (4T stop latency). | Retained: cap 3,000 games at 4T, −2.2 ± 7.1 Elo, LLR −0.96; 4T stop latency −0.25 ms |
| [BAS-R10](experiments/BAS-R10.md) | B.5.3: M1, the fail-high stop's firing read, on the arm. | Closed: 2× against 1× (1× ends 23.42% of searches), played before B.5.4's fit as BAS-S55 (c), which read H1 (+9.3 ± 4.4 Elo), so the arm's stop is at 2×; the hole 6.28%, a D.1 research card |
| [BAS-R11](experiments/BAS-R11.md) | C.10.6: the clock under `movestogo`, 400 games at `40/1` and 1,000 at `40/10` on fastchess. | Closed: no time loss; at `40/10` the budget spends 1.4 times the even share and ends each period on the reserve (26 ms); evening it lost (BAS-R13) |
| [BAS-R12](experiments/BAS-R12.md) | C.10.7: the even share's profile and time losses at `40/1` and `40/10`. | No time loss; at `40/10` 1.00 to 0.83 of the even share through the period, ends a median 94 ms; BAS-R13 runs |
| [BAS-R13](experiments/BAS-R13.md) | C.10.7: the even share's gate, SPRT `[0,3]` at `40/3` on fastchess. | H0 at 2,882 pairs, −10.1 ± 4.7 Elo; the old share's early spending is worth keeping |
| [BAS-R14](experiments/BAS-R14.md) | D.1: the wall-clock overhead read again, on the engine with the new clock. | COMPLETE 2026-12-19: the slowest trial costs 1.76 ms against a reserve of 20; every median under 1 ms, four threads 0.23 to 0.31 ms faster than BAS-R08 |
| [BAS-R15](experiments/BAS-R15.md) | D.2: what four threads do to the main thread without games: time to depth against Stockfish 18's, its tree and hit rate, and the pool's choice of answer. | COMPLETE 2026-12-22: four threads reach a depth 1.48 [1.27, 1.73] times as fast, Stockfish 18's 0.92; the main thread's tree 0.70 of its own alone; the pool passes over a deeper helper by its label in 52% of searches |
| [BAS-R16](experiments/BAS-R16.md) | D.3: what the root's tablebase ranking costs in simple wins, and what the probes cost the search; zero games. | OBSERVATION 2026-12-22, exploratory: mates ran up to 38 plies over the shortest, now none beyond DTZ's rounding (A-59 repaired); warm reads take 13 to 25% of the time in endings and cost no depth |

## 5. Evaluation and data experiments

The rows below preserve the historical decision to freeze HCE and route the
remaining gap to NNUE. That scheduling conclusion is superseded by the current
Plan 8.0-8.12: Rarog's later controlled HCE/data evidence now justifies a
bounded whole-surface audit, matched label experiment and iterative Texel
cycles. The old results remain binding priors and retry constraints; they do
not accept any new feature, vector or label policy by themselves.

- [BAS-E07](experiments/BAS-E07.md) — HCE maturity audit, 2026-08-13 — see entry

| ID | Title | Disposition |
|---|---|---|
| [BAS-E01](experiments/BAS-E01.md) | Staged Texel scalar/structural fits against successive accepted heads. | Material +29.05, mobility +8.77, passed pawns +16.57 and |
| [BAS-E02](experiments/BAS-E02.md) | Larger staged HCE campaign with king safety, threats, positional, imbalance, mobility/PST and | Each stage accepted; cumulative +280.74 versus the early |
| [BAS-E03](experiments/BAS-E03.md) | Stockfish-at-60k quiet-position distillation, with material scale pinned. | Accepted, +6.75 Elo. |
| [BAS-E04](experiments/BAS-E04.md) | Successive on-policy self-play refresh cycles with phase balancing and joint linear/king-safety ref… | Accepted: |
| [BAS-E05](experiments/BAS-E05.md) | `hcefinal` joint history/eval SPSA. | Accepted, +35.94 ± 9.42. |
| [BAS-E06](experiments/BAS-E06.md) | Five-phase corpus/tooling upgrade and attempted Phase-9 HCE refit. | +1.52 ± 5.77 Elo |
| [BAS-E08](experiments/BAS-E08.md) | Frozen 770-position Syzygy truth baseline: accepted head `294a3e2` versus Stockfish `dev-20260716-e… | Baseline observation: |

## 6. Throughput, build and platforms

| ID | Title | Disposition |
|---|---|---|
| [BAS-P01](experiments/BAS-P01.md) | Phase-8.7 profile-guided, bench-identical optimization wave. | Accepted, +4.34% pooled-PGO NPS; batch result +8.69 ± 6.63… |
| [BAS-P02](experiments/BAS-P02.md) | Continuation-history row/index hoists in move scoring. | Accepted, +3.03% NPS |
| [BAS-P03](experiments/BAS-P03.md) | SEE memoization/classification reuse. | Accepted, about +0.36% NPS |
| [BAS-P04](experiments/BAS-P04.md) | Per-node `CheckInfo`, check-hinted `make_move`, and pin-sharing candidates. | Rejected: |
| [BAS-P05](experiments/BAS-P05.md) | Pawn-cache resize at observed 89–99% hit rate. | Closed as dead. |
| [BAS-P06](experiments/BAS-P06.md) | Enrich PGO training beyond the expanded bench suite. | Rejected/retired; bench-only PGO retained. |
| [BAS-P07](experiments/BAS-P07.md) | `origin/arm_fix` aligned the TT allocation to 64-byte cache lines. | Rejected hypothesis: |
| [BAS-P08](experiments/BAS-P08.md) | Windows ARM64 Clang PGO selected `llvm-profdata` from global `PATH`. | Correctness/tooling repair in 1.9.3; search unchanged, benc… |
| [BAS-P09](experiments/BAS-P09.md) | Windows x64 PEXT+PGO compiler comparison at `5b92458`, dirty build-support patch `33b60cc9`: MSVC | MSVC rejected as the Windows production default; build supp… |
| [BAS-P10](experiments/BAS-P10.md) | GCC PGO advertised `-fprofile-generate/-use`, but the orchestrator always searched for Clang `.prof… | Tooling repair accepted; search unchanged. |
| [BAS-P11](experiments/BAS-P11.md) | Main CI ran only after pushes to `master` or manual dispatch, while | Delivery repair accepted; search unchanged. |
| [BAS-P12](experiments/BAS-P12.md) | Frozen before the run, A.7.4 pooled-PGO NPS baseline of 1.10.1. | COMPLETE (2026-10-05, 23:16–23:30): baseline 4.127M NPS |
| [BAS-P13](experiments/BAS-P13.md) | Frozen before the run, PLAN A.8.9's pooled-PGO NPS read against 1.10.1. | ACCEPTED: +1.13%, unexplained |
| [BAS-P14](experiments/BAS-P14.md) | Frozen before the run, PLAN A.8.12's pooled-PGO NPS read against the head before it. | ACCEPTED: −0.11%, neutral |
| [BAS-P15](experiments/BAS-P15.md) | Frozen before the run, PLAN A.8.20's pooled-PGO NPS baseline of the A.8 head. | COMPLETE: 4.189M NPS |
| [BAS-P16](experiments/BAS-P16.md) | Frozen before the run, PLAN B.1's pooled-PGO NPS gate against the A.8 head. | PASSED: +1.21%, unexplained |
| [BAS-P17](experiments/BAS-P17.md) | Frozen before the run, PLAN B.2.0's pooled-PGO NPS pool against the B.1 builds. | PASSED: 0.00% |
| [BAS-P18](experiments/BAS-P18.md) | The pooled-build NPS read's null: two independent pools of the head. | COMPLETE: −0.19% [−0.66, +0.27], NO_CHANGE; instrument validated |
| [BAS-P19](experiments/BAS-P19.md) | MSYS2 clang 22.1.8 to 23.1.3 at identical source, a no-regression NPS read. | COMPLETE: +0.89% [+0.23, +1.54], no regression |
| [BAS-P20](experiments/BAS-P20.md) | The universal x86-64 binary against the pext asset, and the ISA tier ladder. | COMPLETE: universal −0.58% [−0.82, −0.33], FAIL (per-tier assets stay); ladder avx2 +5.04%, pext +2.82%, pext/portable +8.49% |
| [BAS-P21](experiments/BAS-P21.md) | The universal x86-64 binary with 64-byte function alignment, against the pext asset. | COMPLETE: universal +0.00% at step 1, PASS (−0.29% [−0.73, +0.16] at six cycles); relink −0.13%, alignment −0.16%, both NO_CHANGE |
| [BAS-P22](experiments/BAS-P22.md) | The native release build, GCC and MSVC, against Clang, the universal binary and the pext asset. | COMPLETE, read twice: native −1.0% against pext (A.15.8 returned); universal −0.14% PASS; GCC −2.7%, MSVC −14.4% against Clang |
| [BAS-P23](experiments/BAS-P23.md) | BAS-P22's read on an Intel host: native, the universal binary and GCC. | INCONCLUSIVE: host never idle, both reads REPEAT (±2%); every sign matches BAS-P22; bench exact on Intel |
| [BAS-P24](experiments/BAS-P24.md) | The universal binary on Stockfish's assembly route, for Clang and GCC. | COMPLETE: route +0.33% PASS, hot +0.04% PASS, gcchot +0.41% PASS; GCC −3.47% against Clang (universal), −3.70% (pext) |
| [BAS-P25](experiments/BAS-P25.md) | The zero-weight evaluation terms no longer computed. | COMPLETE: +2.35% [+2.01, +2.70], kept |
| [BAS-P26](experiments/BAS-P26.md) | Instruction-specific speed: compressed PEXT tables and code generation. | COMPLETE: nothing faster; compressed −0.98%, znver3 tuning −0.95%, v3 +0.02%; native's −1.04% is its tuning |
| [BAS-P27](experiments/BAS-P27.md) | Clang for Microsoft's ABI from winget against the MSYS2 build. | COMPLETE: −5.10% [−5.28, −4.92], FAIL (Windows stays on MSYS2) |
| [BAS-P28](experiments/BAS-P28.md) | Speed at an identical tree from hardware counters, validated on BAS-P25 (B.16.4). | NOT ACCEPTED: P25 −2.23% [−2.80, −1.67] meets its NPS read, but the null's half-width 0.76% exceeds 0.5% |
| [BAS-P29](experiments/BAS-P29.md) | The evaluation's material, SEE's exchange and the quiet stage made cheaper (B.4.5). | COMPLETE: arm +3.99% [+3.84, +4.14], OFF +4.16% [+4.00, +4.33], kept |
| [BAS-P30](experiments/BAS-P30.md) | The board rebuild's set in the whole engine, pooled-PGO NPS (B.7.6). | COMPLETE: +3.21% [+2.90, +3.52], kept |
| [BAS-P31](experiments/BAS-P31.md) | The board's second round: six candidates on the replay and the engine screen (B.7.7). | COMPLETE: none kept (best +0.22%, keys by table; all six together −7.76%), NO_CHANGE |
| [BAS-P32](experiments/BAS-P32.md) | The final board beside the donors (contract v3), and B.7.6's speed in hardware counters (B.7.9). | COMPLETE: Basilisk cheapest, 60.7 ns per node against classical Stockfish 61.9, Rarog 69.8, Stockfish 19 76.6; counter read not counted (BAS-P28, BAS-P33) |
| [BAS-P33](experiments/BAS-P33.md) | The counter read's null redesigned: copies of every base build, decided over builds (B.7.9). | NOT ACCEPTED: identical builds read −0.56% [−1.10, −0.02] and +0.49%; the counters resolve about ±1% at three cycles |
| [BAS-P34](experiments/BAS-P34.md) | B.8.2's deletions and idioms in the whole engine, pooled-PGO NPS, no-regression form (B.8.2). | COMPLETE: +1.89% [+1.47, +2.31], no-regression PASS; kept |
| [BAS-P35](experiments/BAS-P35.md) | B.8.4's large pages, on against off, pooled-PGO NPS (B.8.4). | COMPLETE: +0.91% [+0.62, +1.20], ACCEPT; the default stays on |
| [BAS-P36](experiments/BAS-P36.md) | The four-thread pooled NPS read's null pair (B.8.5). | FAILED: cycles disturbed twice (the clock's drift, 2.1% and 1.05%), builds spread about 2.7%; B.8.9 reads one thread |
| [BAS-P37](experiments/BAS-P37.md) | The loaded cohort read's null pair and its liveness (B.8.9). | COMPLETE: null −0.13% [−0.35, +0.10], liveness +2.38% [+1.89, +2.87]; admitted |
| [BAS-P38](experiments/BAS-P38.md) | The table prefetch from a predicted key (B.8.9 A1). | COMPLETE: bench −0.62% [−0.83, −0.41] FAIL, loaded +1.38% [+1.00, +1.76], cohort alone +0.71%; reverted (Return 1) |
| [BAS-P39](experiments/BAS-P39.md) | The continuation-correction cells prefetched before the make (B.8.9 A2). | COMPLETE: bench −0.93% FAIL, loaded −0.87%; reverted |
| [BAS-P40](experiments/BAS-P40.md) | The head's own pool, and A1 and A2 read again against it (B.8.9). | COMPLETE: head −0.03% [−0.24, +0.18], base valid; not owed, verdicts unchanged (A1 −0.43% bench, +1.54% loaded; A2 −0.82%, −1.09%) |
| [BAS-P41](experiments/BAS-P41.md) | The structure-correction entries prefetched after the make (B.8.9 A3). | COMPLETE: bench −0.31%, loaded −0.44% [−1.55, +0.68]; reverted |
| [BAS-P42](experiments/BAS-P42.md) | The correction computed before the table probe (B.8.9 A4). | COMPLETE: bench −0.15%, loaded −0.16%; reverted |
| [BAS-P43](experiments/BAS-P43.md) | The build: full LTO, IR-level PGO, both (B.8.9 C). | COMPLETE: full LTO +3.23% [+2.94, +3.52] bench, +2.56% cohort; kept. IR PGO −0.70% |
| [BAS-P44](experiments/BAS-P44.md) | The build's second read: inline threshold 500 and ext-tsp placement (B.8.9 C). | COMPLETE: +0.92% [+0.63, +1.21] bench, +0.66% cohort; kept |
| [BAS-P45](experiments/BAS-P45.md) | LMR's window division hoisted, LMP's halving (B.8.9 B1). | COMPLETE: +0.23% [−0.01, +0.46]; kept under the bar, then reverted with the bundle (BAS-P52) |
| [BAS-P46](experiments/BAS-P46.md) | Search parameters as constants outside Tune (B.8.9 B2). | COMPLETE: +0.94% [+0.49, +1.39], ACCEPT; kept |
| [BAS-P47](experiments/BAS-P47.md) | The picker's stages fall through (B.8.9 B3). | COMPLETE: +0.81% [+0.60, +1.02], ACCEPT; kept |
| [BAS-P48](experiments/BAS-P48.md) | The sort's insertion pass by rank (AVX2) (B.8.9 B4). | COMPLETE: −1.57% [−1.95, −1.19]; reverted |
| [BAS-P49](experiments/BAS-P49.md) | Quiet scoring's rows hoisted per piece type (B.8.9 B5). | COMPLETE: −1.41% [−1.60, −1.22]; reverted |
| [BAS-P50](experiments/BAS-P50.md) | The draw verdict from the node's own evaluation (B.8.9 S1). | COMPLETE: −0.28% [−0.62, +0.07]; reverted |
| [BAS-P51](experiments/BAS-P51.md) | Root_ordering tested once per stage (B.8.9 S2). | COMPLETE: +0.09% [−0.16, +0.34]; kept under the bar, then reverted with the bundle (BAS-P52) |
| [BAS-P52](experiments/BAS-P52.md) | The sub-bar bundle under D-17: B1 and S2 together (B.8.9). | COMPLETE: +0.05% [−0.11, +0.21]; both reverted |
| [BAS-P53](experiments/BAS-P53.md) | The speed pass whole, against B.8.5's head; D-9; the profile again (B.8.9). | COMPLETE: +6.05% [+5.55, +6.55] bench, +4.66% [+4.49, +4.83] loaded; D-9 4.0x |
| [BAS-P54](experiments/BAS-P54.md) | The one-engine cohort read's null (B.8.10). | COMPLETE: −0.02% [−0.24, +0.20]; admitted |
| [BAS-P55](experiments/BAS-P55.md) | B.8.10's arms on `bench`: the cost and the ceiling (B.8.10). | COMPLETE: X0 −0.80%, X2 −0.09%, X1 +0.16%; every ceiling held |
| [BAS-P56](experiments/BAS-P56.md) | B.8.10's arms at one engine on the cohort: the guard (B.8.10). | COMPLETE: X0 +0.56%, X2 +0.31%, X1 +0.24%; every guard held |
| [BAS-P57](experiments/BAS-P57.md) | B.8.10's arms under load: the decider (B.8.10). | COMPLETE: X0 +1.32% [+1.00, +1.64] kept; X2 +0.57%, X1 +0.26% not |
| [BAS-P58](experiments/BAS-P58.md) | X0 at one engine, Hash 1 and Hash 256: the model's falsifier (B.8.10). | COMPLETE: −1.02% at Hash 1, +1.13% at Hash 256; the falsifier did not fire |
| [BAS-P59](experiments/BAS-P59.md) | The universal binary with full LTO, against the pext asset (B.8 delivery). | COMPLETE: +0.30% [+0.19, +0.42], PASS; the universal binary keeps B.8's gain |
| [BAS-P60](experiments/BAS-P60.md) | B.11.1 pooled-PGO NPS: the head against 1.10.1, both on clang 23.1.5. | COMPLETE: −37.36% [−38.02, −36.71] (2.521M against 4.024M); prediction missed, build verified |
| [BAS-P61](experiments/BAS-P61.md) | chess-library's board beside Basilisk's on contract v3, a screen at the maintainer's question. | COMPLETE, NO_CHANGE: chess-library slower on every comparable column (`legal_gen` +28.6%, `make_unmake` +7.9%, `gives_check` +12.1%, `board_perft` +12.3%) |
| [BAS-P62](experiments/BAS-P62.md) | C.4.3 E1, material and the tables kept by the board: the pooled `bench` read. | COMPLETE: ACCEPT, +1.20% [+0.61, +1.80] at attempt 3 (two disturbed attempts voided); E1 kept |
| [BAS-P63](experiments/BAS-P63.md) | C.4.3 E1 at one engine on the game cohort: the guard. | COMPLETE: GUARD_HELD, +0.74% [−0.39, +1.87] |
| [BAS-P64](experiments/BAS-P64.md) | C.4.3 E2, the material entry holds what the counts decide: the pooled `bench` read. | COMPLETE: ACCEPT, +2.34% [+1.87, +2.82]; E2 kept |
| [BAS-P65](experiments/BAS-P65.md) | C.4.4: the speed pass whole against the head it started from, the pooled `bench` read. | COMPLETE: ACCEPT, +3.71% [+3.29, +4.13] |
| [BAS-P66](experiments/BAS-P66.md) | C.4.4: the speed pass under load on the game cohort. | COMPLETE: +2.79% [+2.59, +2.98], reported |
| [BAS-P67](experiments/BAS-P67.md) | C.4.4: the speed pass at one engine on the game cohort. | COMPLETE: +2.78% [+2.60, +2.95], reported |
| [BAS-P68](experiments/BAS-P68.md) | C.4.4: the speed pass's gate against the head it started from, SPRT `[0,3]`. | H1 at 4,894 pairs, +6.9 ± 3.5 Elo; the pass delivered |
| [BAS-P69](experiments/BAS-P69.md) | C.4.5: the node beside Stockfish 16's, split by one attribution rule. | CLOSED: H2 stands, the search side holds 80% of the gap outside the evaluation; the tree's shape nil, mechanisms 19.9 ns, the remainder 68.0 ns; the stop rule does not fire |
| [BAS-P70](experiments/BAS-P70.md) | C.9: pooled-PGO NPS, the frozen head against 1.11.0. | COMPLETE: −1.09% [−1.44, −0.74] (2.507M against 2.535M) |
| [BAS-P71](experiments/BAS-P71.md) | C.10.11: the new board in the engine, pooled-PGO NPS against the old one. | COMPLETE: ACCEPT, +12.27% [+11.68, +12.86] (2.812M against 2.505M), the trees differing; about +9% at an identical tree |
| [BAS-P72](experiments/BAS-P72.md) | C.10.11: the new board on one tree, under load on the game cohort and alone on `bench`. | COMPLETE: ACCEPT, +7.16% [+6.79, +7.52] under load, +9.20% [+8.98, +9.42] alone |
| [BAS-P73](experiments/BAS-P73.md) | D.5: the loaded speed read of colosseum-cli 0.7.0 against the cohort reader it replaces, large pages on against off. | COMPLETE: ACCEPTED by the maintainer, +2.72% against +2.77%, then +2.69% against +2.55%; recorded after the reads |
| [BAS-P74](experiments/BAS-P74.md) | The Linux ARM64 download on musl, which Android can run, against the published one on glibc: speed. | COMPLETE 2026-12-27: −1.56%, inside the −3% limit; musl alone ships |

## 7. Correctness and protocol lessons

| ID | Title | Disposition |
|---|---|---|
| [BAS-C01](experiments/BAS-C01.md) | Brittle fixed-depth endgame conversion canaries rejected benign eval/search/TT changes. | Replaced with eval recognition, tolerant conversion floors… |
| [BAS-C02](experiments/BAS-C02.md) | Rule-50/mate precedence, null-move halfmove preservation and legal-EP hashing defects. | Fixed and covered by board/search invariants. |
| [BAS-C03](experiments/BAS-C03.md) | TT, parser, PV and SMP could expose stale or illegal moves. | Pseudo-legality validation, PV truncation, differential per… |
| [BAS-C04](experiments/BAS-C04.md) | Helper/private clocks and fixed-depth inheritance did not match deployed multi-thread semantics. | Repaired in 1.9.2 with aggregate accounting and zero-forfeit |
| [BAS-C05](experiments/BAS-C05.md) | A TT slot published its 64-bit payload separately from a plain 16-bit | CLOSED 2026-09-07: the defect is real, BOTH repairs were re… |
| [BAS-C06](experiments/BAS-C06.md) | Positive Syzygy tests depended on `D:\\chess\\Syzygy345`; when that private directory was absent | Test-instrument repair accepted; search unchanged. |
| [BAS-C07](experiments/BAS-C07.md) | `Board` exposed writable bitboards, occupancies, mailbox, king/check caches, incremental keys and u… | API containment accepted; search unchanged. |
| [BAS-C08](experiments/BAS-C08.md) | SEE king legality (15.0.a). | Repaired and closed 2026-09-09. |
| [BAS-C09](experiments/BAS-C09.md) | Created pins and recapture promotions (15.0.c). | Approximation closed 2026-09-10; both repaired 2026-11-05 in B.4.2 (BAS-S48, BAS-S49) |
| [BAS-C10](experiments/BAS-C10.md) | Lost `ponderhit` after an instant opponent reply (1.10.1). | Fixed in 1.10.1; bench unchanged at 14,978,465. |
| [BAS-C11](experiments/BAS-C11.md) | Setup work charged to the clock (1.10.1). | Repaired 2026-09-27; bench unchanged at 14,978,465. |
| [BAS-C12](experiments/BAS-C12.md) | Rejected `position` searched the previous board (1.10.1). | Policy flipped by maintainer decision 2026-09-27; bench unc… |
| [BAS-C13](experiments/BAS-C13.md) | Tablebase PV lines restored the Stockfish way (1.10.1). | Implemented 2026-09-27; bench unchanged at 14,978,465. |
| [BAS-C14](experiments/BAS-C14.md) | Displayed-score normalisation (A.8.19). | SUPERSEDED by BAS-C16; was NO_CHANGE by maintainer decision |
| [BAS-C15](experiments/BAS-C15.md) | Frozen before any game, the 1.10.2 ponder-on, Threads 4 smoke run against 1.10.1. | ACCEPTED on judgement at 121 games: 1.10.2 zero failures |
| [BAS-C16](experiments/BAS-C16.md) | C.10.1: the printed score's scale and the win rates, fitted on the frozen head's games. | ACCEPTED on BAS-S70's games; the first fit, on a match lost by 15.6 Elo, was refused. Fitted again for 1.13.0's clock on 2026-12-22 |

## 8. Cross-engine evidence imported from Rarog

These are ideas, warnings or ordering priors already incorporated where useful
in Basilisk's forward plan. Listing an item here does not by itself create a
roadmap item.

The 2026-09-07 refresh audited Rarog `dev` at `881c821` (clean and matching
`origin/dev`), including PLAN Phase 4, GUIDE, EXPERIMENTS, PROCESS,
SPSA_IMPROVEMENTS and the linked board/endgame/SEE/Texel analyses. Later donor
changes require a new import record rather than silently updating these claims.

**BAS-X09/X10 and BAS-X16 are the exceptions.** X09/X10 changed Phase 5's
purpose from bounded pre-NNUE hardening to a search and evaluation acceleration
program. X16 contains measurements of Basilisk itself made by Rarog's
cross-engine harness. Even there, the host/build/protocol limits remain and the
result cannot accept a Basilisk change.

Note what they do **not** license. They establish that a mature search is worth
roughly 200 Elo to us and that a mature HCE is worth more again. They say
nothing about which specific mechanism earns it, and they are not permission to
transcribe Stockfish. Basilisk remains an independent engine; the reference is
an idea source and an oracle. See PLAN's operating contract.

| ID | Title | Disposition |
|---|---|---|
| [BAS-X01](experiments/BAS-X01.md) | Check-extension removal was +30.75 Elo in Rarog but −10.17 ± 6.52 in | import |
| [BAS-X02](experiments/BAS-X02.md) | Stockfish distillation improved holdout loss by 4.9% yet lost −17.11 Elo in | import |
| [BAS-X03](experiments/BAS-X03.md) | Rarog's full `cutoffCnt`/LMR-family candidate lost −7.78 ± 8.00 despite its tuning trajectory. | import |
| [BAS-X04](experiments/BAS-X04.md) | Rarog gained +22.13 from history bonus/malus work and +6.01 from a broader | import |
| [BAS-X05](experiments/BAS-X05.md) | Rarog's accepted SMP rework was +102.78 ± 16.38 at 4T. Historical Rarog | import |
| [BAS-X06](experiments/BAS-X06.md) | Rarog's bench-identical speed wave gained +10.35% NPS and +20.31 ± 7.13 Elo | import |
| [BAS-X07](experiments/BAS-X07.md) | Rarog's AArch64 TT prefetch later measured +1.42% NPS on M4 with 12/12 | import |
| [BAS-X08](experiments/BAS-X08.md) | Rarog's parity audit emphasizes shared `MoveEvidence`, prospective depth and correction attribution. | import |
| [BAS-X09](experiments/BAS-X09.md) | Rarog RAR-O02 (no adjudication, 1,238 games, 982 natural mates, `3+0.03`, 1T): Stockfish | import |
| [BAS-X10](experiments/BAS-X10.md) | In the same run, the exact-revision Stockfish HCE beat that hybrid by | import |
| [BAS-X15](experiments/BAS-X15.md) | Rarog `4aea0c7`/RAR-E10 replaced its coarse KBNK corner metric with a bishop-colour-selected weak-k… | import |
| [BAS-X16](experiments/BAS-X16.md) | Rarog RAR-M20 directly benchmarked Basilisk `d734766` against Rarog `ca03a46` and Reckless `91b56c2` | import |
| [BAS-X17](experiments/BAS-X17.md) | Rarog RAR-M21 reran one fixed cohort at 60k/200k/600k nodes: its net reference | import |
| [BAS-X18](experiments/BAS-X18.md) | Rarog's 36,400-game occurrence census corrected prior zeroes, found KRPPKRP in 5.40% of | import |
| [BAS-X19](experiments/BAS-X19.md) | Rarog RAR-M22 found raw first-clean-win contradictions in 4.39% of `hce-v2` games and | import |
| [BAS-X20](experiments/BAS-X20.md) | Rarog 4.10 found a material-shed termination bug, zero-overlap cohorts compared as if | import |
| [BAS-X21](experiments/BAS-X21.md) | Rarog RAR-M25's board-v2 corpus covers canonical FEN/legal/capture identities, checks/evasions, pin… | import |
| [BAS-X22](experiments/BAS-X22.md) | Rarog RAR-M27/M28 found three SEE defects (selected-king legality, created pins, recapture promotio… | import |
| [BAS-X23](experiments/BAS-X23.md) | Rarog's complete HCE refit RAR-E06 accepted +22.04 ±7.51 Elo; matched TB relabel | import |
| [BAS-X24](experiments/BAS-X24.md) | Rarog's fitting handbook records why phase-balanced starts were inefficient: only opening starts | import |
| [BAS-X25](experiments/BAS-X25.md) | Rarog canceled a prepared 320k-game broad SPSA after expected-value review; its durable | import |
| [BAS-X26](experiments/BAS-X26.md) | Rarog's Phase-4 subsystem audit contract requires producer/state/consumer/invalidation inventories,… | import |
| [BAS-X27](experiments/BAS-X27.md) | Rarog `881c821` adds exact board-call/work counters for its pending 4.11b.7 HCE-search profile, | import |
| [BAS-X28](experiments/BAS-X28.md) | Independent review of the 2026-09-07 fix stack (`bdb828a`..`6dd9ada`) from a session that | import |
| [BAS-X29](experiments/BAS-X29.md) | Rarog's 2026-09-09 review of the shared SEE lineage: Basilisk's `see_ge` has no | import |

The 2026-09-07 re-audit supersedes the earlier conclusion that no additional
high-value Rarog item was missing. Rarog's newer Phase-4 work added substantial
instrument, board, endgame-ranking, HCE-cycle, subsystem-audit and delivery
knowledge after the original cross-review. BAS-X16–X27 record that delta. Each
is an imported prior or method unless it explicitly measured Basilisk; none is
an acceptance verdict for a future Basilisk change.

**2026-09-28 import: Rarog's search programme** (Rarog `dev` at `08c3a23`,
snapshotted verbatim at `015bccae`, which differs only in RAR-M63's note on
Basilisk 1.10.1;
PLAN, GUIDE, AGENTS, PROCESS, the B-phase ledger rows and
`analysis/search_programme_2026-09-13.md`). The rewritten Basilisk roadmap
adopts Rarog's method and order; these rows are the evidence it cites. They
are priors and methods, never acceptance: Rarog's donor was Reckless, its
evaluator is weaker than Basilisk's, and its verdicts do not transfer
(BAS-X01).

| ID | Title | Disposition |
|---|---|---|
| [BAS-X30](experiments/BAS-X30.md) | Donor-shaped search clusters, fitted, then gated. | import |
| [BAS-X31](experiments/BAS-X31.md) | Tunes in blocks. | import |
| [BAS-X32](experiments/BAS-X32.md) | Harness for the programme. | import |
| [BAS-X33](experiments/BAS-X33.md) | What Rarog's B.0 found by measuring before designing | import |
| [BAS-X34](experiments/BAS-X34.md) | Rarog's measurements of Basilisk and of the target pool | import |
| [BAS-X35](experiments/BAS-X35.md) | Rarog 2.4.0→2.5.0, the final import | import |
| [BAS-X36](experiments/BAS-X36.md) | One longer tune near an optimum (rule 7c's amendment) | import |
| [BAS-X41](experiments/BAS-X41.md) | Self-relative thread scaling, sibling-free: Stockfish 18 and Reckless as D.2's references | import |
| [BAS-X42](experiments/BAS-X42.md) | The cyclic control against a field (RAR-R40): Basilisk's Δ +14.7 [+4.1, +25.2] from `3+0.03` to `40/3`, no time loss | import |

## 8b. Cross-engine evidence imported from Manta

Manta is a Zig engine by the same maintainer, developed against the same
reference snapshot. These are **imported priors**: they order and warn, and they
never accept a Basilisk change.

| ID | Title | Disposition |
|---|---|---|
| [BAS-X11](experiments/BAS-X11.md) | `MAN-E05` (endgame conversion grading, −16.32 Elo) and `MAN-E07` (nonlinear material imbalance, −7.… | import |
| [BAS-X12](experiments/BAS-X12.md) | `MAN-S18` and `MAN-S20`: two selectivity clusters, 12,000 games each, that grew the | import |
| [BAS-X13](experiments/BAS-X13.md) | `MAN-S23`: a registered pre-gate branching filter refuted a candidate "in minutes of | import |
| [BAS-X14](experiments/BAS-X14.md) | Manta's fit catalogue classifies coefficients free / fixed / excluded, excluding nonlinear | import |

Manta also supplied the **method** that produced BAS-D05, which is recorded
there rather than here because it is our own measurement.

## 8c. Cross-engine evidence imported from Triumviratus

Triumviratus is Basilisk's third donor (maintainer decision 2026-11-03), read
for mechanisms: a GPL-3 engine whose search was rebuilt on Stockfish 19's base
and whose every change is measured in its development logs, first on CCRL
40/15 on 2026-10-30. These are **imported priors** from
`analysis/triumviratus_review_2026-11-03.md`: self-play on one machine,
often early-stopped, on a search tuned around a network. They order, warn
and refuse; they never accept a Basilisk change.

| ID | Title | Disposition |
|---|---|---|
| [BAS-X37](experiments/BAS-X37.md) | Search priors on a Stockfish-19-shaped search | import |
| [BAS-X38](experiments/BAS-X38.md) | Measurement and tuning failure modes it found in itself | import |
| [BAS-X39](experiments/BAS-X39.md) | Clock, protocol and time-management findings | import |
| [BAS-X40](experiments/BAS-X40.md) | NNUE architecture, inference and training | import |

## 9. Open retry map

| Prior IDs | Retry condition | PLAN destination |
|---|---|---|
| BAS-R02, BAS-R03 | Root-confidence inputs or evaluator score scale materially change. | F.6 |
| BAS-P04, BAS-P05, BAS-P06 | A new profile demonstrates changed reuse, cache pressure or PGO coverage. | H.4 for the evaluation's caches, H.7 for the TT |
| BAS-C05 (both encodings) | A measured strength fault at several threads traced to TT publication, OR a TT redesign that widens the slot for an independent reason. Dropped as a repair by the maintainer on 2026-12-22, on its count, so a coherent layout at no cost in speed no longer reopens it by itself. Reasoning alone does not either: both prior repairs were correct and both lost Elo. | None: kept (PLAN §2 *Known defects*) |
| BAS-P07, BAS-X07 | Production ARM64 artifacts show missing prefetch or measured hot-state contention; isolate one valid variant per target-native A/B. | G.2 |
| BAS-E03, BAS-E04, BAS-E06 | NNUE data/teacher experiment, not another unchanged-surface HCE constant fit; frozen teacher and holdout are available. | F.2 for teacher data; H.1 for a refit on a changed surface |
| BAS-E36 Arm B (bishop proximity) | A current instrument run shows bishop shuffling remains the dominant residual failure mode and the candidate clears promotion closure and all mate floors. | H.1 only if re-ranked |
| BAS-E36 Arm C (escape-square count) | The stalemate-adjacency hypothesis is tested directly, shown to reinforce rather than compete with the corner drive, and clears deterministic KBN-K/promotion-closure floors. | H.1 only if re-ranked |

Anything not meeting its trigger stays closed. A retry is a new experiment with
a new ID and manifest; it does not overwrite the historical row. Fired and
consumed, so no longer open: BAS-S07 and BAS-S10 at B.2 (BAS-S23), and
BAS-S08, BAS-S09, BAS-S11 and BAS-S12's cuckoo repetition at B.3 (BAS-S43). Destinations
were remapped to the lettered roadmap on 2026-09-28; the retired destinations
resolve through HISTORY's number map.

## 10. Prediction calibration review

Periodically review only experiments that actually froze a prospective
prediction. Do not score older records by reconstructing what somebody "must
have believed." Keep the review lightweight:

| Question | Review |
|---|---|
| Sign | Was the predicted direction usually correct? |
| Magnitude | Are intervals systematically too optimistic or too narrow? |
| Confidence | Are high-confidence predictions more reliable than low-confidence ones? |
| Mechanism | Which categories repeatedly surprise, and which interaction is repeatedly missed? |
| Retry discipline | Was any rejected mechanism retried before its objective trigger fired? |

Summarize patterns and changed forecasting rules; never rewrite the frozen
prediction. A good retrospective story is not proof that the result was
predicted. After a surprise ask: **which part of the original causal model was
wrong?**

## 11. Template for a new experiment

Save a new entry as `experiments/BAS-<area><number>.md` and, before any game,
add one index line to the section that owns it: a bullet whose link text is the
ID and whose target is the file, then ` — <short name> — registered`, as the
other bullets read. When the verdict lands, append it to the entry and change
the line's last word to the disposition.

```markdown
# BAS-<area><number>

**BAS-<area><number> — <short name>**

- Date / owner / calibration category:
- Baseline source revision / candidate source revision / dirty-diff identity:
- Binary / compiler / flags / PGO identity and hashes:
- Research question:
- Hypothesis / proposed mechanism:
- Interacting mechanisms / consumers:
- Credible competing hypotheses:

#### PRE-REGISTERED PREDICTION — freeze before exposure

- Expected diagnostic movement:
- Expected Elo sign/range, or `not defensible`:
- Probability candidate is positive/useful:
- Confidence and basis:
- Most likely failure mode:
- Falsification criteria:
- Cheapest prior falsifier: test / result / did implementation remain justified?
- Registered gate / stop rule:
- Full conditions / provenance: book or corpus and hash, split, seed, tablebases,
  TC or node budget, threads, hash, concurrency, affinity, adjudication:

#### RESULT — append after exposure

- Diagnostics (not the verdict): nodes, EBF, NPS, depth, counters, suites:
- Deciding result: games, W-D-L, Elo/nElo and CI, LLR, or relevant proof/gate:
- Disposition: accepted / retained / rejected / neutral-inconclusive /
  observation / no-change / deferred:

#### PREDICTION CALIBRATION — preserve the original prediction above

- Original prediction summary:
- Observed result:
- Sign correct? / magnitude reasonable?:
- Proposed causal mechanism supported?:
- Important missed interaction?:
- Confidence over- or under-calibrated?:
- Postmortem: causal assumption changed / what did not change / alternatives:
- Conditional lesson:
- Objective retry trigger or `CLOSED`:
- Artifacts / commits:
```
