# BAS-M44

**BAS-M44 — the hand-crafted field with Sirius, Weiss, Lynx and Clockwork added:
the "HCE Frontier" Colosseum GUI round robin, 20,369 of 26,400 games, stopped**

- Date / owner / category: played by the maintainer in the Colosseum GUI 1.2.2
  on 2026-12-18 (15:06 to 16:30 and 18:30 to 21:08) and 2026-12-19 (14:57 to
  14:59); recorded by the agent on 2026-12-19 from the GUI's database, opened
  read-only.
- **An observation.** Nothing was registered or predicted, and the stop was not
  fixed beforehand, so it accepts nothing.
- Tournament `884ff6d0-4b77-42c8-8a54-e2ae170876d4`; exported by
  `tools/diag/export_tournament_pgn.py` to `tools/results/hce-frontier-20261219/`,
  `games.pgn` SHA-256 `9BED8C04…`, with the rating script beside it.

#### CONDITIONS

`3+0.03`, 1T, Hash 128, 14 games at once, `UHO_Lichess_4852_v1.epd` in random
order, eight plies, seed 20261218, colour-reversed pairs; no adjudication,
pondering or tablebases. 10,183 whole pairs, 154 or 155 a pairing. Every game
ended by the rules, with no fault and no time loss by any engine. No build, test
or match of Basilisk's ran beside it.

Basilisk is the 1.12.0 release, `pext` (`009755EC…`, `bench 13` 3,175,461), with
the old clock. Rarog is its master at `0ba0402` (`736CDE33…`), the rebuilt engine
with its fitted clock. Stockfish 16 is BAS-M18's file (`041396A4…`,
`Use NNUE` false). Move overhead 10 ms where an engine has the option; Clockwork
keeps a fixed 50 ms.

#### RESULT

Bradley–Terry on the game scores, Stockfish 16 HCE fixed at BAS-M18's 3605;
intervals from 300 resamples of the pairs.

| # | Engine | Rating | Score | Basilisk less it, in the fit | Basilisk head to head |
|---:|---|---:|---:|---|---|
| 1 | Rarog `0ba0402` | 3622.5 | 64.2% | −6.2 [−17.2, +4.2] | 97-123-88, +10.2 [−13.8, +34.2] |
| 2 | **Basilisk 1.12.0** | **3616.3** | 63.3% | – | – |
| 3 | Stockfish 16 HCE | 3605 | 61.7% | +11.3 [+0.9, +22.4] | 102-129-77, +28.3 [+3.6, +53.2] |
| 4 | Sirius `c2abbc57` | 3563.7 | 55.6% | +52.6 [+41.1, +65.0] | 130-94-84, +52.3 [+27.4, +77.7] |
| 5 | Stockfish 11 | 3556.9 | 54.6% | +59.5 [+49.3, +70.9] | 132-108-68, +73.3 [+47.1, +100.3] |
| 6 | Berserk 4.7.0 HCE | 3541.1 | 52.2% | +75.3 [+63.8, +85.6] | 129-114-65, +73.3 [+46.7, +100.7] |
| 7 | Weiss 2.1-dev `c735b8f` | 3490.8 | 44.5% | +125.5 [+113.6, +137.0] | 147-119-42, +123.4 [+97.1, +151.1] |
| 8 | Houdini 6.03 | 3485.2 | 43.7% | +131.2 [+119.1, +142.3] | 157-105-46, +131.1 [+102.3, +161.7] |
| 9 | Ethereal 14.40 HCE | 3484.9 | 43.7% | +131.4 [+119.9, +141.7] | 142-105-63, +90.5 [+62.1, +120.2] |
| 10 | Komodo 14.1 | 3479.6 | 42.9% | +136.8 [+123.9, +146.8] | 171-97-40, +157.8 [+128.9, +188.9] |
| 11 | Lynx 1.11.0-dev `85f0be30` | 3466.7 | 40.9% | +149.7 [+138.8, +160.5] | 159-120-31, +152.6 [+128.5, +178.0] |
| 12 | Clockwork `4194bd68` | 3409.7 | 32.8% | +206.6 [+193.5, +218.6] | 178-97-35, +173.4 [+143.9, +205.3] |

Rarog is first in 264 of the 300 resamples, Basilisk in 36. Rarog's own record of
the same games (RAR-M100, read live at `132f42b`) has the same differences.

- **Three engines stand apart,** and the other nine are beaten: Basilisk's
  interval lies above zero against each, head to head and in the fit. The
  closest, Sirius, is 41 below the third.
- **First place is between Rarog and Basilisk, and this run does not settle it.**
  The longer direct match does: Rarog read **+20.0 ± 9.6** over 1.12.0 in 2,000
  games (RAR-M99, 2026-12-18, the same conditions but Basilisk's universal
  build). So Rarog leads 1.12.0. The head, which has D.1's clock, has not
  played it.
- **Basilisk over Stockfish 16 HCE is likely and not established.** BAS-M36
  read −15.6 ± 8.0 over 3,000 games before C.10.9's board, and BAS-M37 −4.1 ± 17.
  No long match has been played since. Rarog's are +28.6 ± 6.4 at `3+0.03` and
  +37.3 ± 11.2 at `10+0.1` (RAR-M99).
- **What a claim of first place still lacks:** Rarog resolved; Stockfish 16 HCE
  in a long match; `10+0.1` and four threads, both unread here; and the last
  classical Stockfish master (tag `SF_classical`, `9587eeeb`, this project's
  evaluation reference), which has played in no field as an engine. Rarog places
  it about level with the third by its CCRL era, inferred from no game. No rating
  list names a first hand-crafted engine, so the claim rests on these fields.
- **The standing endgame audit** (Basilisk's 3,394 games): no family flagged; 24
  half points discarded, its opponents 36 between them.
- **Conversion:** 54 draws and 7 losses a piece up, 15.9 and 2.1 per 1,000.
  BAS-M37's 8.3 and 0.7 were against a weaker field.

**Retry trigger.** The nine are played again only for a newer hand-crafted
version shown to stand near the first three, or on the maintainer's word.
