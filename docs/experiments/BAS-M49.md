# BAS-M49

**BAS-M49 — 1.13.0 among the hand-crafted engines and the first two networks: the
"HCE and first NNUE 2026-12" Colosseum GUI round robin, twelve engines, 51,480 games
at `3+0.03`**

- Date / owner / category: played by the maintainer in the Colosseum GUI 1.2.2 in
  one piece, 2026-12-24 22:08 to 2026-12-25 08:11 UTC; recorded by the agent on
  2026-12-25 from the GUI's database, opened read-only; measurement.
- **An observation at a length fixed beforehand,** 390 cycles. Nothing was
  registered or predicted here, so it accepts nothing. That the host was idle
  throughout is not established.
- **Why** (maintainer, 2026-12-25): the frontier of the hand-crafted engines with
  the first engines to play a network, for good standings: where the release
  stands in its field, and how far the first networks are above it.
- Tournament `2b6486ad-cedc-45da-8f72-ec202f1e9c50`; exported by
  `tools/diag/export_tournament_pgn.py` to `tools/results/hce-nnue-20261225/`,
  `games.pgn` SHA-256 `A45FFE8C…`, with `read_db.py` and `rating.py` beside it.
  Rarog's record of the same games is RAR-M105.

#### CONDITIONS

`3+0.03`, 1T, Hash 128, 14 games at once, `UHO_Lichess_4852_v1.epd` in random
order, eight plies, seed 20261224, colour-reversed pairs; no adjudication, move
cap, pondering or tablebases. 25,740 whole pairs, 390 a pairing, so 780 games a
pairing and 8,580 an engine. Every game ended by the rules: 33,818 mates, 9,803
repetitions, 4,017 by insufficient material, 3,378 by the fifty-move rule and 464
stalemates. No crash and no loss on time by any engine.

The files are those in `D:\chess\engines`, hashed after the games:

- **Basilisk** is the 1.13.0 release build, `basilisk\basilisk-1.13.0-windows-x64-pext.exe`
  (`540021C6…53F7`, `bench 13` 3,175,461), at its defaults. It was not compared
  with the published download.
- **Rarog** is 2.9.0, its release build of 2026-12-24 (`EDD4076D…AEFA`), at its
  defaults.
- **Stockfish 16** is BAS-M18's file (`041396A4…`, `Use NNUE` false).
- **The two networks** are the first Stockfish and the first Komodo to play one:
  Stockfish 12 (`CDA39B37…8AE0`, built here from its release tag with its own
  network, by Rarog's record) and Dragon 1 (`672E2EC4…48B5`).
- The other seven are BAS-M44's files. Its Lynx and Clockwork are out.
- Move overhead 10 ms where an engine has the option; `OwnBook` off for Komodo
  and Dragon.

#### RESULT

Bradley–Terry on the game scores, Stockfish 11 fixed at the GUI's 3532;
intervals from 300 resamples of the pairs inside each pairing. The fit agrees
with the GUI's ratings within one point.

| # | Engine | Rating | Score | Basilisk less it, in the fit | Basilisk head to head |
|---:|---|---:|---:|---|---|
| 1 | Stockfish 12, network | 3716.7 | 72.4% | −100.5 [−107.8, −93.2] | 151-274-355, −93.0 [−111.3, −75.2] |
| 2 | Dragon 1, network | 3656.1 | 64.4% | −39.8 [−46.7, −32.7] | 226-226-328, −45.7 [−63.3, −28.3] |
| 3 | Rarog 2.9.0 | 3626.7 | 60.3% | −10.5 [−17.6, −2.3] | 204-323-253, −21.9 [−38.4, −5.4] |
| 4 | **Basilisk 1.13.0** | **3616.3** | 58.8% | – | – |
| 5 | Stockfish 16 HCE | 3590.1 | 55.0% | +26.2 [+19.0, +33.4] | 283-312-185, +43.9 [+27.7, +60.3] |
| 6 | Sirius `c2abbc57` | 3564.2 | 51.1% | +52.1 [+44.9, +59.6] | 295-330-155, +63.0 [+47.9, +78.4] |
| 7 | Berserk 4.7.0 HCE | 3532.2 | 46.4% | +84.1 [+77.2, +91.2] | 343-276-161, +82.6 [+66.2, +99.3] |
| 8 | Stockfish 11 | 3532 | 46.3% | +84.3 [+77.5, +92.1] | 332-290-158, +78.8 [+61.9, +96.1] |
| 9 | Weiss 2.1-dev `c735b8f` | 3474.9 | 38.0% | +141.4 [+133.8, +149.5] | 387-290-103, +132.6 [+116.2, +149.6] |
| 10 | Ethereal 14.40 HCE | 3463.6 | 36.4% | +152.7 [+146.3, +160.4] | 409-269-102, +144.5 [+127.0, +162.8] |
| 11 | Houdini 6.03 | 3459.4 | 35.8% | +156.8 [+149.8, +164.9] | 442-251-87, +170.6 [+151.9, +190.4] |
| 12 | Komodo 14.1 | 3453.4 | 35.0% | +162.8 [+155.8, +170.1] | 421-261-98, +153.1 [+134.7, +172.3] |

Basilisk is fourth in 299 of the 300 resamples and third in one. Its games:
3,493 won, 3,102 drawn, 1,985 lost. RAR-M105 has the same differences.

- **Second of the ten hand-crafted engines, as before.** Rarog is resolved above
  and Stockfish 16 HCE below, each with its whole interval on one side.
- **Rarog's lead is repeated:** −10.5 [−17.6, −2.3] through this field, beside
  −10.0 ± 3.0 over 20,000 direct games (RAR-M103). The pair's own 780 games here
  read wider, and their interval holds both figures.
- **Stockfish 16 HCE:** +26.2 [+19.0, +33.4] in the fit, beside the direct match's
  +28.0 ± 9.3 (BAS-M46).
- **The other seven are beaten,** head to head and in the fit, the nearest,
  Sirius, by 52.
- **The first networks are ahead: Dragon 1 by 40 and Stockfish 12 by 100.** That
  is how far the engines of autumn 2020 stand above the last classical release,
  on this machine, at one thread and `3+0.03`. For Phase F it is a distance, not
  a forecast.
- **It is not differenced against BAS-M44.** That field had Lynx and Clockwork,
  no network and another fixed engine, and 1.12.0 played there.
- **Conversion:** 151 draws and 34 losses a piece up in 8,580 games, 17.6 and 4.0
  per 1,000 (`conversion_audit.py`, `conversion.json` beside the games). BAS-M44
  read 15.9 and 2.1 for 1.12.0 in a field without the two networks, so the rise
  is not laid on the release.
- **Speed,** the GUI's means, leads and not measurements: Basilisk 2.29 M nodes a
  second and 68.6 ms a move, Rarog 2.50 M and 70.1, Stockfish 16 HCE 2.79 M and
  72.0, Stockfish 12 2.50 M and 67.8, Dragon 1 2.00 M and 66.9.
- The standing endgame audit was not run: nothing is gated here.

**Retry trigger.** Closed as an observation. The field is played again for a
release whose search or evaluation changed, or on the maintainer's word; the rule
that only Rarog and Stockfish 16 HCE are played for first place stands.
