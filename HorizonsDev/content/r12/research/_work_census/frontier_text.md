# Round 12: where the player's running game stands (SAVE_FRONTIER_R12)

Agent `r12-census`, 2026-12-01. Read OFFLINE from a copy of the save; the game was not started, nothing under
`My Games` was written. Scripts: `content\r12\research\_work_census\` (`read_save.py`, `frontier.py`,
`tables_frontier.py`); full per-technology table `research\save_techs_r12.tsv` (all 1,462 technologies with column,
row, era, pack, disabled, known, researchable-now, progress, estimated research cost, first-discovery turn).

## 0. Proposed cut-off: COLUMN 34 (the last column of the Ancient era)

**Nothing of round 12 at column 34 or earlier.** The earliest new round-12 technology or content sits at column 35
(TECH_CLASSICAL_LIFESTYLE, the Classical era gate) or later.

- Known today: everything through column 20; columns 21-24 partly (9/10, 8/9, 7/10, 1/10); nothing at 25 or later.
  Highest known column **24** (TECH_HZ_OIL_PRESSING).
- About 100 more turns at the player's pace: breadth-first (the player's habit: columns 1-20 are complete) reaches
  column 24-25 complete with ~70,000-100,000 beakers; a pure beeline with the same budget reaches column 29-30;
  with a x1.5-2 safety margin on the budget (150,000 beakers) a beeline reaches column **33**
  (TECH_HZ_ASCETICISM). Even 400,000 beakers (about 4-5 x the expected 100-turn budget) beeline no further than
  column 34. Column 34 therefore holds with a wide margin, and it is a clean boundary: the whole Ancient era
  (columns 19-34) is out of round 12's reach, the Classical era (35-46) is open.
- Consequence for Act I: the live mod's early water techs are already behind the line: TECH_IRRIGATION (27),
  TECH_HZ_TERRACE_FARMING (28), TECH_PLUMBING (30), TECH_HYDRAULIC_MINING (31), TECH_HZ_WATER_CLOCKS (32). A
  "first irrigation ditch" channel build cannot hang on Irrigation; it must sit on a technology at column 35+ (or
  a new technology there). See CENSUS_R12, `tech_hydro.tsv`.
- Round 11's cut-off was 24 (DECISIONS_R11 3); round 11 content starts at column 25. Nothing changed for that:
  the player is still at column 24 (see 2).

## 1. Which save, and the timeline

Newest file in `Saves` (by write time, 2026-12-01 check): `single\jeffr November 1, BC-8727.CivBeyondSwordSave`
(2,682,828 bytes, written 2026-11-30 11:51, sha1 B61B5AA74BC53756B2794A9FFD2770957CEC1202). Its autosave twin
`single\auto\AutoSave_November 1, BC-8727` was written one minute earlier. Copy:
`research\save_copy\newest.CivBeyondSwordSave` (same sha1).

| fact | value | source in the save |
|---|---|---|
| game id | `18-11-2026 08:33:57` (the same game round 11 read) | CvGame::m_gameId |
| game turn | **1487** (start turn 0) | CvGame::m_iElapsedGameTurns, m_iStartTurn |
| date | November 1, BC-8727 (from the file name; start year -200000) | file name, CvGame::m_iStartYear |
| sessions | 26 | CvGame::m_iNumSessions |
| cities in the game / world population | 35 / 133 | CvGame::m_iNumCities, m_iTotalPopulation |
| human (player 0, team 0) | population 56, era index 1 (Ancient) | CvPlayer |
| technologies in the save's class map | 1,462 (round 11 installed) | head class map 10 |
| researching | TECH_ANCESTOR_WORSHIP (no progress yet) | CvPlayer::m_pabResearchingTech, CvTeam::m_paiResearchProgress |

**The player went back in time.** Round 11 read the autosave "August 7, BC-8592" = turn 1500, written
2026-11-28 03:10, with 1,260 technologies (before round 11). The saves written on 2026-11-30 are of the same game
(same game id) but at EARLIER turns: manual saves BC-8903 (09:03), BC-8882 (09:49), BC-8789 (10:30), autosaves
BC-8768 ... BC-8727 (11:45-11:50, one per turn, about a minute per turn), the last one turn 1487. So after round
11 was installed (2026-11-29) the player resumed from an older point of the same game (turn ~1460) and is
replaying. Copy of the turn-1500 save for comparison: `research\save_copy\r11_turn1500.CivBeyondSwordSave`.

- At turn 1500 (old timeline) the team had 136 techs incl. TECH_ANCESTOR_WORSHIP and TECH_STARGAZING (col 24)
  and 1,035 beakers into TECH_HZ_SPINNING; at turn 1487 (now) 135 techs, without those two, plus
  TECH_FUNGICULTURE (col 22). The union of both timelines still ends at column 24.
- `WorldBuilder\WBQuickSave.CivBeyondSwordWBSave` was written 2026-11-30 11:43 (between the autosaves): someone
  opened World Builder in this session. Not read; it does not change the frontier.

Whether the player continues this timeline or reloads the turn-1500 one, the frontier is the same (column 24).

## 2. How the technologies were read (offline - it works)

The save body is zlib + our rebuilt10 LZ packing; `engine\savetools\c2csave.py` (`raw_body`) and `save_rows.py`
(`objects`, `elements`) walk the tagged stream. `CvTeam::write` holds `CvTeam::m_pabHasTech`, a class bool array
(type 34) tagged with class type 10 = technologies; the save's head carries the class map for type 10 (1,462
Type names in save order), so index -> TECH_ type needs no assumption about load order. The 51 CvTeam objects come
in team order (team 0 = the human, cross-checked: 135 techs, the only team past column 17). Same reading on the
turn-1500 copy gives exactly the 136 techs round 11 got from the running game (`content\r11\research\save_techs.tsv`)
- the offline reader is validated against the in-game dump. No game run needed.

Also read: `CvTeam::m_paiResearchProgress` (beakers per tech; on known techs it is the cost paid),
`CvGame::m_paiTechGameTurnDiscovered` (turn of the FIRST discovery by anyone - CvGame::makeTechDiscovered,
CvGame.cpp 5194-5202; for the leader's techs of the last ~400 turns that is the player's own turn).

Fallback if a later save ever defeats the reader: bench scenario `bench\scenarios\r11_save_frontier.py`
(`ctl:loadfile=<COPY> ctl:autoplay=0 ctl:scenario=...r11_save_frontier.py ctl:scn_out=<folder>`, then
`content\r11\research\build_frontier.py`), run only by the coordinator's bench agent.

## 3. Research pace and the 100-turn margin

Research cost estimate = XML iCost x the era factor measured in round 11's in-game dump (cost / iCost:
Prehistoric 30, Ancient 45, Classical 60, Medieval 75, Renaissance 90, Industrial 105, Atomic 120, Information
135, Nanotech 150, Transhuman 165, Stellar 180) - Snail speed, Chieftain. Checked against the paid costs in
`m_paiResearchProgress` (e.g. Mining 4,950 estimated, 5,192 paid incl. overflow).

| last N turns (to 1487) | techs gained | beakers (estimated) | per turn |
|---|---|---|---|
| 50 | 7 | 35,640 | 713 |
| 100 | 13 | 66,870 | 669 |
| 200 | 23 | 114,300 | 572 |
| 400 | 46 | 162,840 | 407 |

Round 11 measured 681 beakers per turn at turn 1500. The rate grew about 40 % per 100 turns; the next 100 turns
should bring ~80,000-100,000 beakers. What a budget buys from today's position:

| beakers | breadth-first (cheapest column first) | beeline (furthest column whose prerequisites fit) |
|---|---|---|
| 68,100 (100 turns at today's rate) | 11 techs, complete through col 23, furthest 24 | col 29 (TECH_NGAIISM, 9 techs) |
| 100,000 | 16 techs, complete through 24, furthest 25 | col 30 (TECH_MAGIC, 12 techs) |
| 150,000 | 22 techs, complete through 24, furthest 25 | col 33 (TECH_HZ_ASCETICISM, 16 techs) |
| 250,000 | 35 techs, complete through 26, furthest 27 | col 33 (TECH_HZ_FISH_SALTING, 26 techs) |
| 400,000 | 50 techs, complete through 28, furthest 29 | col 34 (TECH_HZ_NEW_YEAR_FESTIVALS, 38 techs) |
| 1,000,000 | 94 techs, complete through 32, furthest 33 | - |

(The beeline closure picks, at each OR, the cheaper branch; a cheaper path found by hand would only move it a
column.) Column 35 (TECH_CLASSICAL_LIFESTYLE) needs more than 400,000 beakers from here even by beeline.

The AIs: best team 9 at column 17 (79 techs); all others at 9-15. The same cut-off is safe for them.

## 4. Technologies one step away (researchable now)

| col | Type | name | est. cost |
|---|---|---|---|
| 21 | TECH_HZ_SPINNING | Spinning (pack) | 4,320 |
| 22 | TECH_ANCESTOR_WORSHIP | Ancestor Worship (being researched) | 4,950 |
| 23 | TECH_STANDARDIZATION | Standardization | 5,670 |
| 24 | TECH_FERMENTATION | Fermentation | 6,480 |
| 24 | TECH_NEGOTIATION | Negotiation | 6,480 |

## 5. Columns around the frontier

{COLUMNS}

Era column ranges of the live grid (majority era per column; 1,342 enabled techs in columns 1-181; detail in
CENSUS_R12): Prehistoric 1-18, Ancient 19-34, Classical 35-46, Medieval 47-60, Renaissance 61-77, Industrial
78-95, Atomic 96-119, Information 120-137, Nanotech 138-151, Transhuman 152-166, Stellar 167-181.

## 6. The 135 known technologies (team 0, turn 1487)

{KNOWN}

## What I would build

Nothing for this paper; the coordinator writes the cut-off into DECISIONS_R12 (proposal: column 34, so the
earliest round-12 technology or content is at column 35). If the player is re-read before install (the replay
moves fast: about a turn a minute on 2026-11-30), rerun, offline, from `_work_census`:
`python -I read_save.py <copy> save.json` then `python -I frontier.py <copy> save.json out` (4 s; needs lxml).

## UNVERIFIED

- The research costs are estimates (iCost x era factor); the game also applies tech-diffusion / known-by-others
  discounts and the handicap; exact costs would need the game. They decide only the margin, not the frontier.
- Whether the player will continue the turn-1487 timeline or go back to turn 1500 is not known; both end at
  column 24.
- The World Builder quick save of 2026-11-30 11:43 was not opened.
