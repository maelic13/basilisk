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
