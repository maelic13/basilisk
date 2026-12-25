# BAS-M47

**BAS-M47 — 1.13.0 against Rarog's head, 2,000 games at `3+0.03`: first or second among
hand-crafted engines at this control**

- Date / owner / category: registered 2026-12-22, before any game; maintainer-run;
  measurement. 1.13.0 is released whatever it reads.
- **Basilisk:** BAS-M46's build, `tools/test_engines/basilisk-1.13.0-rc-pext-pgo.exe`,
  `42dbb32`, `bench 13` 3,175,461, `51EFE0B0…`.
- **Rarog:** `D:/chess/engines/rarog/rarog-dev-20261222-fb617dee-windows-x64-pext.exe`,
  `610D1C99D55D55293686EC6D7338651285ADA3BA7052C4BE2A45938C8B82BEBD`. Verified the same
  day: the same bytes as Rarog's own `target/dist` file; built from `fb617de`, the head of
  its working branch, with nothing uncommitted in its name; PEXT with PGO, by its naming;
  `bench 13` 1,951,663, the fingerprint its PLAN declares for the head.
- **It is Rarog's strongest build today.** Its evaluation fits and relational tables since
  the last release build were all rejected (RAR-E84 to RAR-E89), and it carries the
  +5.01% speed pass that BAS-M44's build lacked (RAR-P83). Its next tune, RAR-E90, has not
  run.
- Research question: which of the two leads, now that Basilisk has its new clock?

#### CONDITIONS

- BAS-M46's: 2,000 games, about 22 minutes, `3+0.03`, one thread, Hash 64, margin 20 ms,
  UHO in random order, paired, no adjudication, tablebases off, colosseum-cli 0.7.0, idle
  host, seed 511002, so the same openings. Rarog's `Move Overhead` 10, its default.
- About ±9.5. One run, never extended or replaced; stopped, it resumes by the same
  command. The dry run passed (`tools/results/colosseum_match_e-rarog_20261222_183018`).

```powershell
.venv\Scripts\python.exe tools/colosseum.py match tools/test_engines/basilisk-1.13.0-rc-pext-pgo.exe D:/chess/engines/rarog/rarog-dev-20261222-fb617dee-windows-x64-pext.exe --name-a "Basilisk 1.13.0" --name-b "Rarog fb617de" --bench-a 3175461 --expect-revision 42dbb327cb578602d82bcb13859992aeb0519541 --foreign-b 610D1C99D55D55293686EC6D7338651285ADA3BA7052C4BE2A45938C8B82BEBD --option-b "Move Overhead=10" --games 2000 --seed 511002 --dir tools/results/e-rarog
```

#### PRE-REGISTERED PREDICTION — frozen 2026-12-22, before any game

- Elo, Basilisk less Rarog: **−10**, 80% band −21 to +1. Basis: Rarog's +20.0 ± 9.6 over
  1.12.0 (RAR-M99) and about +7 for its speed pass, less about +12 for Basilisk's clock;
  and the two reads against Stockfish 16 HCE, Rarog's +28.6 ± 6.4 before that pass and
  Basilisk's +28.0 ± 9.3.
- The interval wholly below 0: 0.52. Holding 0: 0.47. Wholly above: 0.01.
- No fault or time loss by either: 0.96.

#### Registered rule

- The interval below 0: Rarog is first and Basilisk second at this control. Above 0: the
  other way round. Holding 0: the two are level within the read, and neither is called
  first.
- It says nothing about `10+0.1` or four threads, where Rarog also leads Stockfish 16 HCE
  (+37.3 ± 11.2 at `10+0.1`) and Basilisk is unread.

#### RESULT — append after exposure

2026-12-22, 18:32 to 18:52, maintainer-run in one piece (`tools/results/e-rarog/`,
`games.pgn` `DC620F3D…`): 2,000 games on BAS-M46's 1,000 openings, no fault, no time
loss. The pentanomial and the Elo were counted again from the games and agree.

- **1.13.0 less Rarog's head: −5.0 ± 9.5 Elo** [−14.6, +4.5], −8.1 ± 15.2 nElo,
  552-867-581, pentanomial [32, 266, 445, 213, 44]. **Level within the read,** by the
  registered rule: neither is called first.
- It agrees with the two engines' reads against Stockfish 16 HCE: +28.0 ± 9.3 for Basilisk
  (BAS-M46), +28.6 ± 6.4 for Rarog before its last speed pass (RAR-M99).
- **Speeds:** Rarog searches 1.066 times Basilisk's nodes a second by the engines' own
  time, level over the fifths (1.064 to 1.068). Each counts its own nodes.
- **The standing endgame audit:** no family flagged; 28 half points discarded by
  Basilisk, 36 by Rarog. A piece up, Basilisk throws 45 games (39 draws, 6 losses), Rarog
  59 (56 and 3).
- **What would settle it:** a true gap of 5 Elo needs about 7,500 games for an interval
  clear of zero. Not planned.
- *Added 2026-12-24:* Rarog's project played it, 20,000 games on Rarog's head of
  2026-12-23 (RAR-M103, read 6): **1.13.0 stands −10.0 ± 3.0,** 5,439-8,546-6,015. Rarog is
  first of the two at `3+0.03`.

#### PREDICTION CALIBRATION — preserve the original prediction above

- −10, 80% band −21 to +1: hit, 5 above the point. The interval holding 0 (0.47): hit;
  wholly below (0.52): missed. No fault (0.96): hit.
- Disposition: COMPLETE.
