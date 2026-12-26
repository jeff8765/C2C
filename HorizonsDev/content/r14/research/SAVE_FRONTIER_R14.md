# Round 14: the player's save frontier (SAVE_FRONTIER_R14)

Agent `r14-census`, 2026-12-05 (evening). Offline, read only; nothing under `My Games` written. Scripts and copies in
`research\_work_census\` (round 13's scripts copied unchanged).

## 1. No newer player save - cut-off stays 34, round-14 content from column 35

- `Saves\single\`: newest file is still `jeffr July 1, BC-4580.CivBeyondSwordSave` (3,198,497 bytes, 2026-12-04
  15:11:52) - the save round 13 read (turn 1887, frontier column 32, complete through column 29). Nothing later.
- `Saves\single\auto\`: one file newer than that, `AutoSave_Initial_BC-200000.CivBeyondSwordSave` (780,645 bytes,
  2026-12-05 20:17:54). **Not the player's**: read offline from a copy (`_work_census\save\autosave_initial_20261205...`,
  `init_core.py`): game name `bench`, `GAMESPEED_NORMAL` (the player plays Snail), world size 0 (Duel; the player's
  game is Giant), turn 0, max turns 2,000 (player: 12,000), civs Rome + Scandinavia only. It is the "throw-away Duel
  game" every bench run starts before it loads its save: `HZ\bench\control.txt` / `state.json` were written 20:16:21-22
  for round 13's run `r13_R2Xa3` (game pid 38560), 1.5 minutes before the autosave. Every other `auto\` file is older
  (2026-11-18).
- So: frontier column 32, cut-off **34**, content from **35** (DECISIONS_R14 3 confirmed). Round 13's pace caveat stands:
  ~3,000 beakers per turn, a beeline could reach column 37 in ~50 turns and 42 in ~100 (SAVE_FRONTIER_R13 3).
  Re-read before the plan is final and before the install (`read_save.py` + `frontier.py`, ~10 s).

## 2. Pack technologies of rounds 7, 8, 11, 12 at columns 33-40 (the neighbourhood round 14 joins)

Live tech XML + `content\r12\TECH_PLAN_R12.tsv` (round / thread of all 540 pack techs). Column 35 holds only the core
gate TECH_CLASSICAL_LIFESTYLE; columns 36-38 are core-only (10 techs each, full); 33-34 and 40 are pack-only.

| col | Type | name | round | thread |
|---|---|---|---|---|
| 33 | TECH_HZ_FISH_SALTING | Fish Salting | 11 | RN the Net |
| 33 | TECH_HZ_EPIC_POETRY | Epic Poetry | 8 | CT the Tale |
| 33 | TECH_HZ_PERFUMERY | Perfumery | 8 | CF the Flask |
| 33 | TECH_HZ_GOLDSMITHING | Goldsmithing | 11 | RJ the Jewel |
| 33 | TECH_HZ_FORTIFICATION | Fortification | 8 | CR the Wall |
| 33 | TECH_HZ_MENAGERIES | Menageries | 8 | CZ the Beast |
| 33 | TECH_HZ_CENSUS | Census | 8 | CD the Seal |
| 33 | TECH_HZ_ASCETICISM | Asceticism | 8 | CP the Altar |
| 33 | TECH_HZ_CAMEL_SADDLES | Camel Saddles | 11 | RH the Saddle |
| 34 | TECH_HZ_NEW_YEAR_FESTIVALS | New Year Festivals | 11 | RE the Feast |
| 34 | TECH_HZ_EARTHEN_DAMS | Earthen Dams | 12 | KT Earthworks |
| 34 | TECH_HZ_DAUGHTER_COLONIES | Daughter Colonies | 11 | RM the Trek |
| 34 | TECH_HZ_PASTORAL_NOMADISM | Pastoral Nomadism | 11 | RH the Saddle |
| 39 | TECH_HZ_WIND_ROSE | Wind Rose | 8 | CC the Cloud |
| 39 | TECH_HZ_GEOGRAPHY | Geography | 7 | TC the Chart |
| 39 | TECH_HZ_QANATS | Qanats | 7 | TA the Arch |
| 40 | TECH_HZ_STAR_CATALOGUES | Star Catalogues | 11 | RZ the Dome |
| 40 | TECH_HZ_HISTORIOGRAPHY | Historiography | 8 | CT the Tale |
| 40 | TECH_HZ_MONSOON_SAILING | Monsoon Sailing | 7 | TQ the Keel |
| 40 | TECH_HZ_THE_CODEX | The Codex | 7 | TW the Word |
| 40 | TECH_HZ_ACADEMIES | Academies | 7 | TU the Lamp |

Room near the cut-off (techs per column, the tree's columns hold at most 10 in this era): 35 = 1, 39 = 10, 40 = 5,
41 = 7, 42 = 9, 43 = 9, 45 = 9, 46 = 4. Round 14's earliest new techs fit best in 40 (5 free rows), 41 (3), 46 (6);
column 35 (the gate) should stay a single gate technology. Full list: `_work_census\out\techs_live_r14.tsv`.
