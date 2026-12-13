# BAS-E73

**BAS-E73 — C.9: the low-information screen, every evaluation term zeroed and its held-out loss read; zero games**

- Date / owner / category: registered 2026-12-12, before any arm is scored;
  agent-run, agent-read; evaluation/HCE, observation.
- Why: C.9 carries "ablate low-information mechanisms" (archived 8.11.b:
  "on held-out data and registered playing tests where needed"). The families
  were ablated in games in BAS-O22 and BAS-O23; no read has asked it of the
  single terms since the rebuild.
- Instrument: `tools/diag/term_ablation.py` with the head's tuner
  (`806BB4C6…`). One term at a time, both phase halves together, is zeroed in
  the head's vector and the validation rows of corpora C and D (394,578 rows)
  are scored again at the frozen K pair of BAS-O26 (`K_eg` 3.035776, `K_mg`
  1.140313). Material and the piece-square tables are the gauge and are not
  terms. Nothing is refitted, so a cost is an upper bound of what the term
  knows on these rows.
- Bootstrap over start positions, 2,000 draws, seed 900001.
- Controls: the unchanged vector moves no row; `KingProtector`, BAS-O25's
  live control, costs more than the line.

#### PRE-REGISTERED PREDICTION — frozen 2026-12-12

- Terms flagged: 6, 80% band 2 to 12. The king's small knobs and the
  one-slot threats are the likeliest.
- The flagged terms zeroed together stay under the line: 0.35.
- A removal is built: 0.05.

#### Registered rule

- **Low-information:** the upper end of the cost's 95% interval is at most
  5.0e-6, a quarter of the line C.7 asked of a new family (2.0e-5, BAS-O26).
- The flagged terms are zeroed together and read once. Only a set whose joint
  cost is also under the line is a removal candidate.
- **A candidate set is removed only for speed.** Terms that cost nothing and
  gain nothing are kept: their removal would move the fingerprint, the tests
  and every figure of this checkpoint for no strength. The set is built
  without its code only if it can reach +1.0% in the pooled NPS read; it then
  owes that read and an SPRT `[-5,0]` before the freeze.
- Otherwise the list is recorded for whoever next refits the surface, and the
  evaluation freezes as it stands.
- Limit: the rows are quiet positions. A term that acts in sharp ones (king
  danger) can read cheap here and matter in play.

#### RESULT — append after exposure

Read 2026-12-12 (`tools/results/c9/terms/report.json`, `terms.txt` beside
it): 394,578 rows of 49,727 starts, the head's loss 0.08833974.

- **The controls pass.** The unchanged vector moves no row; `KingProtector`
  costs 266e-6 [217e-6, 316e-6].
- **Three of 63 terms are flagged**, in units of 1e-6:

  | Term | Cost | 95% interval | Rows moved |
  |---|---:|---|---:|
  | `BadOutpost` | −0.94 | [−3.06, +1.22] | 2,832 |
  | `WeakLever` | −0.31 | [−0.88, +0.21] | 120 |
  | `KdBlockers` | −0.12 | [−0.47, +0.21] | 9,390 |
  | the three together | −1.38 | [−3.60, +0.79] | 12,243 |

  No term is dead. The next are `RookOnQueenFile` +2.0 [−3.8, +7.9] and
  `QueenInfiltration` +5.9 [−0.8, +12.3], whose intervals pass the line.
- `BadOutpost`'s arm drops its value and keeps its branch, so the knight
  still gets no outpost bonus there.
- **Nothing is removed.** The three are a candidate set, and the rule builds
  one only if it can reach +1.0% in nodes a second. Their code is one
  popcount and product on a value already computed (`src/eval_rb_king.h`),
  one branch on a pawn-hash miss (`src/eval_rb_pawns.h`) and one branch a
  knight (`src/eval_rb_pieces.h`). That they cannot reach 1% is a judgement
  from the code, not a read.
- Disposition: OBSERVATION. The evaluation freezes with every term.

#### PREDICTION CALIBRATION

- Terms flagged, 6 (band 2 to 12): held, 3. Under the line together (0.35):
  it is. A removal built (0.05): none.
- The likeliest terms were named as the king's small knobs and the one-slot
  threats: one knob is there, no threat is. The cheap terms are the rare
  ones.
- Objective retry trigger: the next refit of the classical surface, which
  would start without these three.
