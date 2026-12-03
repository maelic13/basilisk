# BAS-M35

**BAS-M35 — "Frontier HCE" at `3+0.03` after the speed pass: the head with Rarog's head, Stockfish 16 HCE, Stockfish 11, Berserk 4.7.0 HCE and Houdini 6.03; a 6-engine round robin of 12,000 games**

- Date / owner / calibration category: created 2026-12-03 20:16 (the
  GUI's clock), 2 h 18 min of play, maintainer-run in the Colosseum GUI
  (1.2.1) on the Ryzen 9 5950X, complete; agent-noted 2026-12-03;
  measurement, observation. Not registered before exposure.
- Why: the maintainer's dev test of the head after C.4's speed pass and
  C.4.5's close, in the short frontier field of BAS-M28 with its two
  older releases replaced by the two strongest non-Stockfish engines of
  BAS-M18's field.
- Engines:
  - Basilisk `dev-20261203-76dd5f9e`: `master` at `76dd5f9`.
    `D:\chess\engines\basilisk\basilisk-dev-20261203-76dd5f9e-windows-x64-pext.exe`,
    SHA-256
    `24C49B6DB9F9C9BFBCCA0836615F7ACA3E74B311A201755163FED50E7257B4EB`,
    `bench 13` = `3,525,148`, run on that file when this was noted:
    GUIDE's fingerprint.
  - Rarog `dev-20261203-f7ee4617`: Rarog's own build, as registered in
    the GUI. Not inspected.
  - Stockfish 16 HCE, Stockfish 11, Berserk 4.7.0 HCE and Houdini 6.03:
    the GUI's library entries, as in BAS-M18 and BAS-M23.
- Conditions, as the GUI shows them:
  - a round robin ×400, 2 games per opening, 800 games per pairing;
  - `3+0.03`, 1 thread, concurrency 14, no ponder, no tablebases, no
    adjudication, no move cap;
  - UHO `UHO_Lichess_4852_v1.epd`;
  - ratings followed for the Basilisk head and Rarog's head, the other
    four fixed at their library ratings.
- **Source of the numbers: the GUI's standings and head-to-head screen**,
  read from the maintainer's screenshot. No PGN and no database snapshot
  were read. The transcription was checked by script: every engine's
  head-to-head row sums to its W-D-L and points, each pairing mirrors
  and has 800 games, and the points and the terminations each sum to
  12,000. The head-to-head Elo below is the logistic estimate from those
  counts with a trinomial 95% interval; the games are paired, so the
  interval is approximate.

#### RESULT — appended after exposure

| # | Engine | Elo | Perf | Points | Games | W-D-L | NPS | Depth |
|---|---|---|---|---|---|---|---|---|
| 1 | Stockfish 16 HCE | 3605 | 3608 | 2,423.5 | 4,000 | 1675-1497-828 | 2.0M | 24.1 |
| 2 | **Basilisk `dev-20261203-76dd5f9e`** | **3593** | 3593 | 2,330.5 | 4,000 | 1595-1471-934 | 1.6M | 18.9 |
| 3 | Stockfish 11 | 3532 | 3551 | 2,020.0 | 4,000 | 1320-1400-1280 | 2.1M | 20.7 |
| 4 | Berserk 4.7.0 HCE | 3545 | 3545 | 2,001.5 | 4,000 | 1308-1387-1305 | 2.2M | 19.3 |
| 5 | Rarog `dev-20261203-f7ee4617` | 3493 | 3493 | 1,650.0 | 4,000 | 977-1346-1677 | 1.5M | 15.1 |
| 6 | Houdini 6.03 | 3499 | 3478 | 1,574.5 | 4,000 | 895-1359-1746 | 2.2M | 13.7 |

- Terminations, all natural: 7,770 checkmates, 2,321 threefold
  repetitions, 1,262 insufficient material, 578 fifty-move draws and 69
  stalemates. No forfeits.
- Head to head, 800 games each, from the side of the Basilisk head and
  of Stockfish 16 HCE against the same opponents:

  | Opponent | Head's W-D-L | Head | Stockfish 16 HCE |
  |---|---|---|---|
  | Stockfish 16 HCE | 206-333-261 | −23.9 [−42.4, −5.6] | — |
  | Stockfish 11 | 321-295-184 | +60.1 [+41.0, +79.5] | +61.4 [+42.9, +80.4] |
  | Berserk 4.7.0 HCE | 292-290-218 | +32.2 [+13.1, +51.6] | +60.1 [+41.0, +79.5] |
  | Rarog `dev-20261203-f7ee4617` | 378-276-146 | +103.7 [+84.2, +124.0] | +107.1 [+87.6, +127.2] |
  | Houdini 6.03 | 398-277-125 | +123.5 [+103.9, +143.9] | +125.0 [+105.2, +145.6] |

- Rarog's head against Stockfish 16 HCE: 141-279-380, −107.1
  [−127.2, −87.6].

#### Reading

- **Nothing here is new to the meter.** Head to head the head reads
  −23.9 [−42.4, −5.6] against Stockfish 16 HCE; BAS-M32's −12.9 ± 7.9
  over 3,000 games lies inside that interval and stays the meter's value.
- **The field moved by less than the pair.** The head rates 12 below
  Stockfish 16 HCE, against 27 in BAS-M28. Between the two heads lie
  C.3.6's refit (`b5b8817`) and the speed pass (`d74d917`), which moved
  the frontier pair by 26.9 (−39.8 in BAS-M27, −28.4 in BAS-M31, −12.9
  in BAS-M32); the field reads 15, and head to head −25.2 then and
  −23.9 now. The GUI's ratings carry no interval, the two fields differ
  and the head-to-head intervals are ±19, so this neither contradicts
  the pair nor measures it.
- **Against the common opponents the head scores as Stockfish 16 HCE
  does,** except Berserk 4.7.0 HCE: equal within 3.4 Elo against
  Stockfish 11, Rarog's head and Houdini 6.03, and 27.9 behind against
  Berserk. Each difference carries about ±27 of its own, so this is not
  a finding: it is the reason the field gap (12) reads smaller than the
  head-to-head one (24).
- **First read against Berserk 4.7.0 HCE and Houdini 6.03 since the
  rebuild.** In BAS-M18 the 1.11.0-era head trailed them by 145.1 and
  44.8; now it leads them by 32.2 and 123.5. Of BAS-M18's field, only
  Stockfish 16 HCE remains above the head.
- **Rarog's head of the day** rates 3493 (−7 from its followed rating)
  and trails the head by 103.7, against 77.2 for the head of 2026-11-26
  in BAS-M28.
- **Depth and speed** read 18.9 at 1.6M nps, against 18.3 at 1.4M in
  BAS-M28: loaded, rounded GUI figures under concurrency 14, consistent
  with the speed pass. No Elo is attributed to either figure.
- Limits:
  - a field of six, read from the GUI, with no PGN read;
  - the anchors sit near their fixed ratings except Stockfish 11, which
    performs at 3551 against 3532 here and 3553 in BAS-M28, so its
    library rating reads about 20 low in this field.
- Nothing here changes a PLAN step. C.8 still owes the registered
  re-read of BAS-M18's full field; this short field does not stand in
  for it.

- Evidence (not committed): the maintainer's screenshot of the finished
  tournament's standings; the games are in the GUI's database.
- Disposition: OBSERVATION, complete at 12,000 games. The head rates
  3593, second of six, 12 below Stockfish 16 HCE (−23.9 head to head,
  800 games) and ahead of Stockfish 11, Berserk 4.7.0 HCE, Rarog's head
  and Houdini 6.03; no forfeits.
