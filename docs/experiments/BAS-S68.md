# BAS-S68

**BAS-S68 — C.8.3's count and C.8.4's gate: a refutation stage ahead of quiet generation against the head, release against release, SPRT `[0,3]`**

- Date / owner / category: registered 2026-12-08 as a design, before any
  count, build or candidate exists; the count is an agent's read and the
  games are the maintainer's; search/selectivity.
  **The games run only if the shadow count and the qualifying count below
  pass their lines.**
- Base: the head after C.7, `bench 13` 3,781,256, its engine source last
  changed in `dc79813`; `SEARCH_REFUTATIONS` off.
- Candidate: the same revision with `SEARCH_REFUTATIONS` on, the slots
  the count chose (`analysis/c83_quiet_stage_2026-12-08.md` §9 as its
  Amendment 2, A2.11, amends it). Its hash, its slots and its `bench 13`
  on the PGO binary that plays are recorded in the pre-game record.
- Both: clean final-PGO PEXT release builds, one compiler, manifests
  clean, the candidate built through the arm option.
- Research question: does a stage that tries stored quiet moves before
  quiets are generated play better than the head, at the time it saves
  and with the order it changes?
- Mechanism: a killer or countermove that cuts, or that spends the count
  rule's allowance, lets the node skip generating, scoring and sorting
  its quiets. The gain is time; none is expected from the order.
- Interacting mechanisms: the picker's stages; the count rule; futility
  and the quiet exchange rule; late-move reduction by move count; the
  quiet histories and their malus; the table move; singular exclusion,
  whose search stores at the node's own ply.
- Competing hypotheses: the histories already find the cutting move and
  it changes too often for a stored move to hit; the legality test and
  the moves tried in vain eat the saving; the changed order costs what
  the time buys, in a search fitted without it, most of all where the
  stored moves spend the count rule's allowance and a cutoff is lost.

#### THE SHADOW COUNT — this entry's first exposure, read inside C.8.3

- What: on the head's own tree, how many quiet stages two killers and a
  countermove would have answered, by C.4.5's counting patch with shadow
  state that is never delivered. The specification is the packet's
  A2.12, complete in itself.
- Conditions: `tools/run_c45_node.py counts` on
  `tools/diag/game_cohort_v1.epd`, 1,000 positions at 150,000 nodes, one
  thread, Hash 64; a clone of the head plus the two patches, Release,
  PEXT, no PGO. Deterministic; no game. Read once.
- Proofs before the read: `bench 13` 3,781,256 with the made moves equal
  to it; every C.4.5 counter on `bench 13` equal to the port build's; the
  cohort's first five positions equal to the release build in depth,
  nodes and best move. A proof that fails stops the read.
- The figure, for each of five subsets of the slots, in ns a node at
  C.4.5's unit times:
  `net = (15.8 × quiets not scored − 12.4 × legality tests added) /
  made moves − 1.5`.
- **The line: the largest `net` is 11.4 ns or more**, 3.0% of the
  378.7 ns node. At or over it C.8.3 closes with a handoff for the
  subset with the largest `net`; under it C.8.3 closes `NO_CHANGE` and no
  engine code is written. The rule is mechanical.
- A read between about 8.4 and 14.4 ns is decided by the convention of
  the unit times, not by evidence either way; it is ruled as frozen and
  the record says so.

#### CONDITIONS OF THE GAMES

- Colosseum CLI through `tools/colosseum.ps1`, `3+0.03`, margin 20 ms,
  1T, Hash 64, `UHO_Lichess_4852_v1.epd` in random order, paired and
  colour-reversed, no adjudication, no tablebases, seed 830068,
  concurrency by PLAN rule 7, the run file's fault policy. Nothing else
  runs on the host.
- **The instrument that stands** (the director's decision, 2026-12-08,
  on the independent review's finding B3): **SPRT `[0,3]` nElo, cap
  12,070 pairs.** It conforms to PLAN §2 rule 5 and
  `agents/measurement.md` without a grant. The cap is where the drift
  model puts 90% of runs at the expected +5 Elo. Its operating figures,
  by the options tool's own model at this cap
  (`tools/results/c83/gate_s68.txt`):

  | True worth | H1 | H0 | Cap | Mean length |
  |---|---:|---:|---:|---:|
  | 0 | 0.5% | 10% | 90% | 11,774 pairs, 3.9 h |
  | +2 Elo | 15% | 0.3% | 85% | 11,641 pairs, 3.9 h |
  | +3 | 39% | 0 | 61% | 10,820 pairs, 3.6 h |
  | +4 | 69% | 0 | 31% | 9,441 pairs, 3.1 h |
  | +5 | 90% | 0 | 10% | 7,892 pairs, 2.6 h |
  | +8 | 100% | 0 | 0 | 4,712 pairs, 1.6 h |

  Longest 4.0 hours.
- **Departures the maintainer may grant before the first game**, each
  recorded here as an amendment if granted; nothing changes after a game:

  | Departure | Departs from | Longest | True 0 | +3 | +5 |
  |---|---|---:|---:|---:|---:|
  | Fixed 8,000 pairs, kept when the one-sided 95% lower bound is above 0 | rule 5: a strength claim takes the SPRT | 2.7 h | 5% | 62% | 95% |
  | Fixed 6,000 pairs, same rule | the same | 2.0 h | 5% | 52% | 88% |
  | SPRT `[0,5]` nElo, cap 8,000 pairs | rule 5: a widened bracket needs a large prior, and +5 with zero in its band is not one | 2.7 h | 2% | 38% | 83% |

  Research's pick was the fixed 8,000 pairs; it does not stand without
  the grant.
- **Pre-game checks.** The games start only when every one holds; one
  that does not goes to research:
  - the shadow count's largest `net` is 11.4 ns or more;
  - release and sanitizer CTest are green on both arms, the tactical and
    mate floors among them, and `test_endgames --conversion` reads 24 of
    24;
  - the qualifying count on the candidate (the packet's §6.2) reads
    `saved` at four fifths of the shadow figure or more;
  - the cohort's node total at depth 10 rises by less than the
    candidate's own `saved` share of the node (`saved` / 378.7);
  - the independent review has accepted the code.
- The gate's games are read by the standing endgame audit before the
  verdict is recorded, as the evaluation gates' are: a search change can
  move conversions too.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-08, before any read

Research's (the packet's A2.9, which replaces its §7). Bands are 80%.

- **The shadow count:** the largest `net` 12.2 ns, band 4.5 to 20; at or
  over the line, 0.53. Stages answered a node 0.050 (0.027 to 0.074);
  cutoff stages whose cutting move is a stored move that passes, 50% (32
  to 65); count-rule stages answered, 16% (8 to 26); cutoffs the form
  would lose, 8% of cutoff stages (4 to 15). The best subset: all three
  slots 0.45, killer 1 and the countermove 0.35, another 0.20.
- **The build, if the count passes:** quiet generations a node 0.243 to
  0.183 (0.158 to 0.208), quiets scored 4.62 to 3.30 (2.8 to 3.8),
  legality tests 0.19 to 0.46 (0.38 to 0.56), `saved` 16 ns (10 to 24);
  it qualifies with no hold, 0.83.
- **The games, if the build qualifies:** +5 Elo, band 0 to +10; above
  zero, 0.88; H1 under the instrument that stands, 0.66.
- **Before any read:** it reaches a gate 0.44, and is kept 0.29.
- Most likely failure mode: too few stages answered, at the count; at
  the gate, the order costing what the time saves.
- Falsification: the count under its line; a build under four fifths of
  its count; the gate without H1.
- Cheapest prior falsifier: the shadow count.

#### Registered rule

- **SPRT (the instrument that stands, or the granted `[0,5]`):** kept at
  H1 with no hold. H0 or the cap: not kept.
- **A granted fixed match:** kept when the one-sided 95% lower bound of
  the Elo estimate, from the match's own pentanomial, is above 0, with no
  hold. Otherwise not kept.
- **Kept:** the default flips, the old arm and the switch are removed,
  and the candidate's `bench 13` becomes the fingerprint.
- **Not kept:** the head's fingerprint stands; the retry record is the
  packet's §12.
- A hard failure (a crash, an illegal move, a time loss on an idle host)
  or a flagged endgame family goes to research before the verdict is
  recorded.
- One run. Never extended, replaced or re-scored. The estimate at an
  SPRT's stop is a first-crossing estimate, not the effect size.
