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
11 was installed (2026-11-29) the player resumed from an older point of the same game (BC-8903 = about turn 1470, at ~10.4 years per turn) and is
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

| column | era | enabled techs | known | missing (* = researchable now) |
|---|---|---|---|---|
| 14 | PREHISTORIC | 9 | 9 | - |
| 15 | PREHISTORIC | 5 | 5 | - |
| 16 | PREHISTORIC | 6 | 6 | - |
| 17 | PREHISTORIC | 3 | 3 | - |
| 18 | PREHISTORIC | 2 | 2 | - |
| 19 | ANCIENT | 1 | 1 | - |
| 20 | ANCIENT | 4 | 4 | - |
| 21 | ANCIENT | 10 | 9 | TECH_HZ_SPINNING* |
| 22 | ANCIENT | 9 | 8 | TECH_ANCESTOR_WORSHIP* |
| 23 | ANCIENT | 10 | 7 | TECH_STANDARDIZATION*, TECH_HERITAGE, TECH_MUMMIFICATION |
| 24 | ANCIENT | 10 | 1 | 9 techs: TECH_FERMENTATION*, TECH_STARGAZING, TECH_NEGOTIATION*, TECH_COPPER_WORKING, TECH_PULLEY, TECH_MASONRY, TECH_LEAD_WORKING, TECH_BOARD_GAMES, TECH_KEMETISM |
| 25 | ANCIENT | 10 | 0 | 10 techs: TECH_FOLK_MEDICINE, TECH_OIL_LAMPS, TECH_TRADE, TECH_PLOUGH, TECH_METAL_CASTING, TECH_TEXTILE_LOOM, TECH_HZ_LIME_MORTAR, TECH_SALT_PROCESSING, TECH_CEREMONY, TECH_HZ_FIRE_SETTING |
| 26 | ANCIENT | 4 | 0 | TECH_HZ_TOKENS_AND_SEALS, TECH_HZ_CARAVAN_TRADE, TECH_HZ_GLAZING, TECH_HZ_DYEING |
| 27 | ANCIENT | 10 | 0 | 10 techs: TECH_SOAP_MAKING, TECH_HZ_ABACUS, TECH_PIRACY, TECH_IRRIGATION, TECH_HZ_FRESCO_PAINTING, TECH_SERICULTURE, TECH_SCULPTURE, TECH_YORUBA, TECH_PRIESTHOOD, TECH_FALCONRY |
| 28 | ANCIENT | 10 | 0 | 10 techs: TECH_HZ_SURGERY, TECH_HZ_TERRACE_FARMING, TECH_GARDENING, TECH_LEISURE, TECH_HZ_THE_ARCH, TECH_ORNAMENTATION, TECH_DUALISM, TECH_ORATORY, TECH_DIVINATION, TECH_CANDLE_MAKING |
| 29 | ANCIENT | 10 | 0 | 10 techs: TECH_HZ_PUBLIC_BATHS, TECH_SHINTO, TECH_SPECIALIZATION, TECH_SUNDIAL, TECH_FURNITURE_MAKING, TECH_WRITING, TECH_NGAIISM, TECH_MATRIARCHY, TECH_ANDEANISM, TECH_RESURRECTION |
| 30 | ANCIENT | 10 | 0 | 10 techs: TECH_LOCKS, TECH_BRONZE_WORKING, TECH_PLUMBING, TECH_GEARS, TECH_CUISINE, TECH_MONOTHEISM, TECH_VETERINARY_MEDICINE, TECH_PATRIARCHY, TECH_MAGIC, TECH_HZ_BALL_GAMES |
| 31 | ANCIENT | 10 | 0 | 10 techs: TECH_SEAFARING, TECH_BRASS_WORKING, TECH_CENTRAL_HEATING, TECH_HYDRAULIC_MINING, TECH_SCRIPTURES, TECH_HZ_SCRIBAL_SCHOOLS, TECH_ZOROASTRIANISM, TECH_KARMA, TECH_CANAANISM, TECH_ASTROLOGY |
| 32 | ANCIENT | 10 | 0 | 10 techs: TECH_CLOUD_PATTERNS, TECH_LINGUISTICS, TECH_GLASS_BLOWING, TECH_HINDUISM, TECH_JUDAISM, TECH_MONARCHY, TECH_HZ_TREATIES, TECH_REINCARNATION, TECH_HZ_BON, TECH_HZ_WATER_CLOCKS |
| 33 | ANCIENT | 9 | 0 | 9 techs: TECH_HZ_FISH_SALTING, TECH_HZ_EPIC_POETRY, TECH_HZ_PERFUMERY, TECH_HZ_GOLDSMITHING, TECH_HZ_FORTIFICATION, TECH_HZ_MENAGERIES, TECH_HZ_CENSUS, TECH_HZ_ASCETICISM, TECH_HZ_CAMEL_SADDLES |
| 34 | ANCIENT | 3 | 0 | TECH_HZ_NEW_YEAR_FESTIVALS, TECH_HZ_DAUGHTER_COLONIES, TECH_HZ_PASTORAL_NOMADISM |
| 35 | CLASSICAL | 1 | 0 | TECH_CLASSICAL_LIFESTYLE |
| 36 | CLASSICAL | 10 | 0 | 10 techs: TECH_SHIP_BUILDING, TECH_ARISTOCRACY, TECH_MILITARY_TRAINING, TECH_IRON_WORKING, TECH_MATHEMATICS, TECH_CURRENCY, TECH_MAIL, TECH_ALPHABET, TECH_RODNOVERA, TECH_MEDITATION |

Era column ranges of the live grid (majority era per column; 1,342 enabled techs in columns 1-181; detail in
CENSUS_R12): Prehistoric 1-18, Ancient 19-34, Classical 35-46, Medieval 47-60, Renaissance 61-77, Industrial
78-95, Atomic 96-119, Information 120-137, Nanotech 138-151, Transhuman 152-166, Stellar 167-181.

## 6. The 135 known technologies (team 0, turn 1487)

| col | row | Type | era | name | pack | first discovered (game turn) |
|---|---|---|---|---|---|---|
| 1 | 1 | TECH_CAVE_DWELLING | PREHISTORIC | Cave Dwelling |  | 0 |
| 1 | 9 | TECH_NOMADISM | PREHISTORIC | Nomadism |  | 0 |
| 1 | 17 | TECH_LANGUAGE | PREHISTORIC | Language |  | 0 |
| 2 | 5 | TECH_SCAVENGING | PREHISTORIC | Scavenging |  | 0 |
| 2 | 13 | TECH_GATHERING | PREHISTORIC | Gathering |  | 0 |
| 3 | 3 | TECH_TRAILS | PREHISTORIC | Trails |  | 99 |
| 3 | 5 | TECH_DECEPTION | PREHISTORIC | Deception |  | 53 |
| 3 | 7 | TECH_TOOL_MAKING | PREHISTORIC | Tool Making |  | 75 |
| 3 | 11 | TECH_HERBALISM | PREHISTORIC | Herbalism |  | 100 |
| 3 | 13 | TECH_CONTROLLED_FIRE | PREHISTORIC | Controlled Fire |  | 138 |
| 3 | 15 | TECH_WEAVING | PREHISTORIC | Weaving |  | 190 |
| 3 | 17 | TECH_ORAL_TRADITION | PREHISTORIC | Oral Tradition |  | 29 |
| 4 | 1 | TECH_SHELTER_BUILDING | PREHISTORIC | Shelter Building |  | 206 |
| 4 | 5 | TECH_COOPERATION | PREHISTORIC | Cooperation |  | 104 |
| 4 | 7 | TECH_HARD_HAMMER_PERCUSSION | PREHISTORIC | Hard-Hammer Percussion |  | 142 |
| 4 | 9 | TECH_PERSISTENCE_HUNTING | PREHISTORIC | Persistence Hunting |  | 128 |
| 4 | 15 | TECH_BASKETRY | PREHISTORIC | Basketry |  | 315 |
| 4 | 17 | TECH_PREHISTORIC_MUSIC | PREHISTORIC | Prehistoric Music |  | 131 |
| 4 | 19 | TECH_HZ_HONEY_HUNTING | PREHISTORIC | Honey Hunting | HZ | 222 |
| 5 | 1 | TECH_BINDING | PREHISTORIC | Binding |  | 348 |
| 5 | 3 | TECH_COUNTING | PREHISTORIC | Counting |  | 129 |
| 5 | 5 | TECH_SOFT_HAMMER_PERCUSSION | PREHISTORIC | Soft-Hammer Percussion |  | 168 |
| 5 | 7 | TECH_GROUND_STONE | PREHISTORIC | Ground Stone |  | 290 |
| 5 | 11 | TECH_RITUALISM | PREHISTORIC | Ritualism |  | 163 |
| 5 | 13 | TECH_COOKING | PREHISTORIC | Cooking |  | 335 |
| 5 | 17 | TECH_PREHISTORIC_DANCE | PREHISTORIC | Prehistoric Dance |  | 221 |
| 6 | 3 | TECH_SCRAPING | PREHISTORIC | Scraping |  | 204 |
| 6 | 5 | TECH_CHOPPING | PREHISTORIC | Chopping |  | 199 |
| 6 | 7 | TECH_PIERCING | PREHISTORIC | Piercing |  | 296 |
| 6 | 9 | TECH_TRAPPING | PREHISTORIC | Trapping |  | 512 |
| 6 | 11 | TECH_NATURAL_PIGMENTS | PREHISTORIC | Natural Pigments |  | 335 |
| 6 | 17 | TECH_CULTURAL_IDENTITY | PREHISTORIC | Cultural Identity |  | 248 |
| 7 | 1 | TECH_SEWING | PREHISTORIC | Sewing |  | 678 |
| 7 | 3 | TECH_BARK_WORKING | PREHISTORIC | Bark Working |  | 322 |
| 7 | 5 | TECH_SKINNING | PREHISTORIC | Skinning |  | 241 |
| 7 | 7 | TECH_CARVING | PREHISTORIC | Carving |  | 371 |
| 7 | 9 | TECH_SHARPENING | PREHISTORIC | Sharpening |  | 321 |
| 7 | 11 | TECH_POISON_CRAFTING | PREHISTORIC | Poison Crafting |  | 363 |
| 7 | 13 | TECH_DRYING | PREHISTORIC | Drying |  | 372 |
| 7 | 15 | TECH_GAMES | PREHISTORIC | Games |  | 667 |
| 8 | 1 | TECH_TRAP_FISHING | PREHISTORIC | Trap Fishing |  | 878 |
| 8 | 3 | TECH_ADHESIVES | PREHISTORIC | Adhesives |  | 500 |
| 8 | 5 | TECH_BONE_WORKING | PREHISTORIC | Bone Working |  | 413 |
| 8 | 9 | TECH_FLINT_KNAPPING | PREHISTORIC | Flint Knapping |  | 451 |
| 8 | 11 | TECH_TRACKING | PREHISTORIC | Tracking |  | 628 |
| 8 | 17 | TECH_PETROGLYPHS | PREHISTORIC | Petroglyphs |  | 680 |
| 9 | 3 | TECH_PERSONAL_ADORNMENTS | PREHISTORIC | Personal Adornments |  | 703 |
| 9 | 5 | TECH_COMPOSITE_TOOLS | PREHISTORIC | Composite Tools |  | 580 |
| 9 | 7 | TECH_SIMPLE_WOOD_WORKING | PREHISTORIC | Simple Wood Working |  | 501 |
| 9 | 9 | TECH_MICROLITH | PREHISTORIC | Microlith |  | 709 |
| 9 | 13 | TECH_NATUROPATHY | PREHISTORIC | Naturopathy |  | 627 |
| 9 | 15 | TECH_THEFT | PREHISTORIC | Theft |  | 871 |
| 9 | 17 | TECH_CONDUCT | PREHISTORIC | Conduct |  | 694 |
| 9 | 19 | TECH_HZ_FIGURINES | PREHISTORIC | Figurines | HZ | 713 |
| 10 | 1 | TECH_SPEAR_MAKING | PREHISTORIC | Spear Making |  | 896 |
| 10 | 3 | TECH_BEAD_MAKING | PREHISTORIC | Bead Making |  | 720 |
| 10 | 5 | TECH_RAFT_BUILDING | PREHISTORIC | Raft Building |  | 677 |
| 10 | 7 | TECH_FIRE_MAKING | PREHISTORIC | Fire Making |  | 533 |
| 10 | 9 | TECH_AXE_MAKING | PREHISTORIC | Axe Making |  | 747 |
| 10 | 11 | TECH_PORTABLE_SHELTERS | PREHISTORIC | Portable Shelters |  | 657 |
| 10 | 13 | TECH_TATTOOS | PREHISTORIC | Tattoos |  | 947 |
| 10 | 15 | TECH_CEREMONIAL_BURIAL | PREHISTORIC | Ceremonial Burial |  | 933 |
| 11 | 1 | TECH_SPEARFISHING | PREHISTORIC | Spearfishing |  | 1090 |
| 11 | 3 | TECH_HEAT_TREATMENT | PREHISTORIC | Heat Treatment |  | 993 |
| 11 | 5 | TECH_TANNING | PREHISTORIC | Tanning |  | 581 |
| 11 | 7 | TECH_HZ_SIGNALING | PREHISTORIC | Signaling | HZ | 557 |
| 11 | 9 | TECH_WOODWORKING | PREHISTORIC | Woodworking |  | 764 |
| 11 | 11 | TECH_STONE_BUILDING | PREHISTORIC | Stone Building |  | 854 |
| 11 | 17 | TECH_BARTER | PREHISTORIC | Barter |  | 793 |
| 12 | 5 | TECH_SLASH_AND_BURN | PREHISTORIC | Slash-and-Burn |  | 1031 |
| 12 | 7 | TECH_HZ_SLEDGES | PREHISTORIC | Sledges | HZ | 941 |
| 12 | 9 | TECH_CARPENTRY | PREHISTORIC | Carpentry |  | 781 |
| 12 | 11 | TECH_ATLATL_MAKING | PREHISTORIC | Atlatl Making |  | 916 |
| 12 | 17 | TECH_PICTOGRAPHS | PREHISTORIC | Pictographs |  | 907 |
| 13 | 1 | TECH_BOAT_BUILDING | PREHISTORIC | Boat Building |  | 1115 |
| 13 | 3 | TECH_OBSIDIAN_WEAPONS | PREHISTORIC | Obsidian Weapons |  | 1000 |
| 13 | 7 | TECH_ARITHMETIC | PREHISTORIC | Arithmetic |  | 945 |
| 13 | 9 | TECH_TRIBALISM | PREHISTORIC | Tribalism |  | 840 |
| 13 | 11 | TECH_HUNTING | PREHISTORIC | Hunting |  | 926 |
| 13 | 17 | TECH_ANIMISM | PREHISTORIC | Animism |  | 1007 |
| 14 | 1 | TECH_FISHING | PREHISTORIC | Fishing |  | 1146 |
| 14 | 3 | TECH_HZ_OUTRIGGER_CANOES | PREHISTORIC | Outrigger Canoes | HZ | 1151 |
| 14 | 5 | TECH_EARTH_OVEN | PREHISTORIC | Earth Oven |  | 1079 |
| 14 | 7 | TECH_HZ_RITUAL_MASKS | PREHISTORIC | Ritual Masks | HZ | 1016 |
| 14 | 9 | TECH_CHIEFDOM | PREHISTORIC | Chiefdom |  | 976 |
| 14 | 11 | TECH_NOCTURNALISM | PREHISTORIC | Nocturnalism |  | 958 |
| 14 | 13 | TECH_HZ_THE_DREAMING | PREHISTORIC | The Dreaming | HZ | 1156 |
| 14 | 15 | TECH_SHAMANISM | PREHISTORIC | Shamanism |  | 1161 |
| 14 | 19 | TECH_DRUIDIC_TRADITIONS | PREHISTORIC | Druidic Traditions |  | 1165 |
| 15 | 1 | TECH_HARPOON_MAKING | PREHISTORIC | Harpoon Making |  | 1188 |
| 15 | 7 | TECH_WARFARE | PREHISTORIC | Warfare |  | 988 |
| 15 | 9 | TECH_ANIMAL_HUSBANDRY | PREHISTORIC | Animal Husbandry |  | 1040 |
| 15 | 11 | TECH_SLAVERY | PREHISTORIC | Slavery |  | 1025 |
| 15 | 17 | TECH_CELEBRATION | PREHISTORIC | Celebration |  | 1086 |
| 16 | 3 | TECH_CANINE_DOMESTICATION | PREHISTORIC | Canine Domestication |  | 1050 |
| 16 | 5 | TECH_FELINE_DOMESTICATION | PREHISTORIC | Feline Domestication |  | 1171 |
| 16 | 7 | TECH_POULTRY_DOMESTICATION | PREHISTORIC | Poultry Domestication |  | 1072 |
| 16 | 11 | TECH_ELEPHANT_DOMESTICATION | PREHISTORIC | Elephant Domestication |  | 1183 |
| 16 | 13 | TECH_CAMELID_DOMESTICATION | PREHISTORIC | Camelid Domestication |  | 1132 |
| 16 | 15 | TECH_EQUINE_DOMESTICATION | PREHISTORIC | Equine Domestication |  | 1125 |
| 17 | 13 | TECH_ANIMAL_RIDING | PREHISTORIC | Animal Riding |  | 1194 |
| 17 | 15 | TECH_TENGRIISM | PREHISTORIC | Tengriism |  | 1178 |
| 17 | 17 | TECH_MYSTICISM | PREHISTORIC | Mysticism |  | 1097 |
| 18 | 9 | TECH_MEGALITH_CONSTRUCTION | PREHISTORIC | Megalith Construction |  | 1063 |
| 18 | 13 | TECH_MEGAFAUNA_DOMESTICATION | PREHISTORIC | Megafauna Domestication |  | 1201 |
| 19 | 9 | TECH_SEDENTARY_LIFESTYLE | ANCIENT | Sedentary Lifestyle |  | 1117 |
| 20 | 3 | TECH_IDEOGRAMS | ANCIENT | Ideograms |  | 1231 |
| 20 | 5 | TECH_ARCHERY | ANCIENT | Archery |  | 1288 |
| 20 | 9 | TECH_AGRICULTURE | ANCIENT | Agriculture |  | 1117 |
| 20 | 17 | TECH_COMMUNITY | ANCIENT | Community |  | 1298 |
| 21 | 1 | TECH_HZ_DRAUGHT_ANIMALS | ANCIENT | Draught Animals | HZ | 1277 |
| 21 | 3 | TECH_TAXONOMY | ANCIENT | Taxonomy |  | 1370 |
| 21 | 5 | TECH_HZ_BRICKMAKING | ANCIENT | Brickmaking | HZ | 1217 |
| 21 | 9 | TECH_POTTERY | ANCIENT | Pottery |  | 1246 |
| 21 | 11 | TECH_BREAD_MAKING | ANCIENT | Bread Making |  | 1439 |
| 21 | 13 | TECH_CONSCIOUSNESS | ANCIENT | Consciousness |  | 1446 |
| 21 | 15 | TECH_FOLK_MUSIC | ANCIENT | Folk Music |  | 1337 |
| 21 | 17 | TECH_FOLK_DANCE | ANCIENT | Folk Dance |  | 1423 |
| 21 | 19 | TECH_CASTE_SYSTEM | ANCIENT | Caste System |  | 1354 |
| 22 | 1 | TECH_FUNGICULTURE | ANCIENT | Fungiculture |  | 1487 |
| 22 | 3 | TECH_APICULTURE | ANCIENT | Apiculture |  | 1416 |
| 22 | 5 | TECH_HZ_DAIRYING | ANCIENT | Dairying | HZ | 1388 |
| 22 | 7 | TECH_SAILING | ANCIENT | Sailing |  | 1349 |
| 22 | 9 | TECH_MINING | ANCIENT | Mining |  | 1263 |
| 22 | 11 | TECH_THE_WHEEL | ANCIENT | The Wheel |  | 1327 |
| 22 | 13 | TECH_POLYTHEISM | ANCIENT | Polytheism |  | 1473 |
| 22 | 19 | TECH_SACRIFICE_CULT | ANCIENT | Sacrifice Cult |  | 1465 |
| 23 | 1 | TECH_ORCHARDS | ANCIENT | Orchards |  | 1432 |
| 23 | 3 | TECH_HZ_WAYFINDING | ANCIENT | Wayfinding | HZ | 1398 |
| 23 | 5 | TECH_EXPLORATION | ANCIENT | Exploration |  | 1363 |
| 23 | 7 | TECH_NAVAL_WARFARE | ANCIENT | Naval Warfare |  | 1407 |
| 23 | 9 | TECH_HZ_CHARCOAL_BURNING | ANCIENT | Charcoal Burning | HZ | 1314 |
| 23 | 11 | TECH_CHARIOTRY | ANCIENT | Chariotry |  | 1379 |
| 23 | 15 | TECH_MESOPOTAMISM | ANCIENT | Mesopotamism |  | 1481 |
| 24 | 7 | TECH_HZ_OIL_PRESSING | ANCIENT | Oil Pressing | HZ | 1457 |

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
