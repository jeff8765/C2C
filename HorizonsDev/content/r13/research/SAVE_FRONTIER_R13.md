# Round 13: where the player's running game stands (SAVE_FRONTIER_R13)

Agent `r13-census`, 2026-12-05. Read OFFLINE from a copy of the save; the game was not started, nothing under
`My Games` was written. Scripts in `research\_work_census\` (round 12's `read_save.py` + `frontier.py` reused;
new: `init_core.py` = settings from the save head, `world_facts.py` = cities, `earth_tally.py` = Earth plots,
`frontier_extra.py` = era table / best AI). Tables: `research\save_techs_r13.tsv` (all 1,484 techs: column, row,
era, pack, disabled, known, researchable now, estimated cost, first-discovery turn), `research\earth_plots_r13.tsv`
(Earth terrain x feature counts, with the player's share). Raw outputs in `_work_census\out\`.

## 0. Proposed cut-off: COLUMN 34 (frontier 32 + 2, round 12's rule); round-13 content from column 35

- Highest column with any known tech: **32** (TECH_CLOUD_PATTERNS, TECH_HZ_TREATIES). Complete through column
  **29**; column 30 lacks only TECH_MAGIC, 31 has 6/10, 32 has 2/10, 33-34 nothing.
- Round 12 used frontier + 2 (DECISIONS_R12 6: frontier 24 -> cut-off 26). Same rule now: **34**. It is also a
  clean boundary: 34 is the last Ancient column; 35 holds one tech, TECH_CLASSICAL_LIFESTYLE (the Classical gate).
- The margin is thin in turns: the pace has grown five-fold since round 12 (section 3). At today's pace the
  player completes column 32-33 within ~100 turns breadth-first, and a beeline could touch column 35-37 in
  ~50-60 turns. The player played 400 turns between 2026-11-30 and 2026-12-04. Re-read before each act's install
  (`read_save.py` + `frontier.py`, about 10 s).
- Round 12 itself put content at columns 27-34 (cut-off 26); the player now HAS columns 27-29 and part of 30-32,
  so round 12's early Earthworks are live in the running game (worldwright state in the save lists 11 works
  switched to auto for player 0).

## 1. The save and the game

Newest file (checked 2026-12-05): `single\jeffr July 1, BC-4580.CivBeyondSwordSave`, 3,198,497 bytes, written
2026-12-04 15:11:52, sha1 a86dada15ba7a5230bda321ec64092104002228d. Nothing newer in `single\` or `single\auto\`
(newest autosave `AutoSave_July 1, BC-4580`, 15:11:26, the same turn). Copy:
`research\save_copy_r13\newest.CivBeyondSwordSave` (same sha1). Earlier saves of 2026-12-04: BC-8011 (09:53),
BC-7400 (11:19).

| fact | value | source |
|---|---|---|
| game id | `18-11-2026 08:33:57` (the same game as rounds 11 and 12) | CvGame::m_gameId |
| game turn | **1887** (round 12 read 1487; max turns 12,000) | CvGame::m_iElapsedGameTurns, CvInitCore::m_iMaxTurns |
| date | July 1, BC-4580 (start year -200,000) | file name, CvGame::m_iStartYear |
| speed | GAMESPEED_SNAIL | CvInitCore::m_eGameSpeed |
| map | script `C2C_Sol`, world size 6 = WORLDSIZE_GIANT, grid 164 x 164, no wrap | CvInitCore, CvMap |
| climate / sea level / start era | index 0 / 0 / 0 (map-script values; Sol ignores them) | CvInitCore |
| handicap | player Chieftain (1); every AI Noble (3) | CvInitCore::m_aeHandicap |
| sessions | 29 | CvGame::m_iNumSessions |
| cities / world population | 59 / 398 | CvGame |
| the player (0, America) | 26 cities, population 274 (city sum), era index 1 = Ancient, 210 techs | CvCity, CvPlayer |
| researching | TECH_JUDAISM (col 32), no beakers in it yet | CvPlayer::m_pabResearchingTech |

## 2. Game options on (CvInitCore::m_abOptions, 20 of 96)

BARBARIAN_CIV, LEADER_DEVELOPING, LEADER_START_NO_POSITIVE_TRAITS, LEADER_PURE_TRAITS, LEADER_NO_NEGATIVE_TRAITS,
LEADER_COMPLEX_TRAITS, NO_WONDER_LIMIT, NO_NATIONAL_UNIT_LIMIT, NO_TECH_BROKERING, NO_TECH_TRADING,
CULTURE_REALISTIC_SPREAD, EXP_LARGER_CITIES, MAP_MORE_RIVERS, MAP_MORE_RESOURCES, ANIMAL_STAY_OUT,
ANIMAL_TELEPORT_AWARDS, UNIT_XP_FROM_SPECIALISTS, UNIT_INFINITE_XP, ADVANCED_DIPLOMACY, MAP_MULTIPLE_IMPROVEMENTS.

- Climate: the 96 options of the live mod hold NO global-warming / climate / natural-disaster option (searched the
  save's option class map for WARM, CLIMATE, FLOOD, DISAST, WEATHER, GLOBAL, ICE). Global warming in C2C is not
  an option; CENSUS_R13 B says what exists.
- Barbarians: BARBARIAN_CIV on (barbarian cities can become civs); NONE, RAGING, WORLD, NEANDERTHAL_CITIES,
  ALWAYS_RAZE off. Player 50 (barbarians) holds 6 cities.
- Animals: ANIMAL_STAY_OUT (animals keep out of cultural borders) and ANIMAL_TELEPORT_AWARDS on; RECKLESS,
  DANGEROUS, PEACE_AMONG_NPCS off.

## 3. Research pace (estimate = XML iCost x era factor, as round 12; Snail, Chieftain)

| last N turns (to 1887) | techs gained | beakers (est.) | per turn | columns reached |
|---|---|---|---|---|
| 50 | 13 | 168,930 | 3,380 | 29-32 |
| 100 | 25 | 301,860 | 3,020 | 27-32 |
| 200 | 45 | 491,130 | 2,460 | 25-32 |
| 400 | 75 | 704,520 | 1,760 | 21-32 |

Round 12 measured ~670 per turn at turn 1487: five times less. What a budget buys from today:

| beakers | breadth-first (cheapest column first) | beeline (furthest column) |
|---|---|---|
| 170,000 (~50 turns) | complete through 31, furthest 32 | 37 (TECH_ASATRU, 7 techs) |
| 340,000 (~100 turns) | complete through 32, furthest 33 | 42 (TECH_HZ_PARADISE_GARDENS, 12 techs) |
| 500,000 | complete through 35, furthest 36 | 42 |
| 700,000 | complete through 35, furthest 36 | 46 (TECH_HZ_CATACOMB_BURIAL) |
| 1,000,000 | complete through 36, furthest 37 | 46 |

The player researches breadth-first (columns 1-29 complete). Researchable now: TECH_MAGIC (30),
TECH_CENTRAL_HEATING (31), TECH_LINGUISTICS, TECH_JUDAISM, TECH_MONARCHY (32), TECH_HZ_FISH_SALTING (33).

## 4. Columns at the frontier (enabled techs / known)

| col | era | techs | known | missing |
|---|---|---|---|---|
| 29 | Ancient | 10 | 10 | - |
| 30 | Ancient | 10 | 9 | TECH_MAGIC* |
| 31 | Ancient | 10 | 6 | TECH_CENTRAL_HEATING*, TECH_KARMA, TECH_CANAANISM, TECH_ASTROLOGY |
| 32 | Ancient | 10 | 2 | TECH_LINGUISTICS*, TECH_GLASS_BLOWING, TECH_HINDUISM, TECH_JUDAISM*, TECH_MONARCHY*, TECH_REINCARNATION, TECH_HZ_BON, TECH_HZ_WATER_CLOCKS |
| 33 | Ancient | 9 | 0 | all 9 are pack techs (TECH_HZ_FISH_SALTING* ...) |
| 34 | Ancient | 4 | 0 | TECH_HZ_NEW_YEAR_FESTIVALS, TECH_HZ_EARTHEN_DAMS, TECH_HZ_DAUGHTER_COLONIES, TECH_HZ_PASTORAL_NOMADISM |
| 35 | Classical | 1 | 0 | TECH_CLASSICAL_LIFESTYLE |
| 36 | Classical | 10 | 0 | TECH_SHIP_BUILDING ... TECH_IRON_WORKING ... TECH_MATHEMATICS ... |

(* = researchable now.) Known techs of columns 27-32 with their discovery turns: `_work_census\out\frontier.txt`.

## 5. The AIs (cities from CvCity objects, techs from CvTeam::m_pabHasTech)

Player: civ cities / population / techs / highest column - 1 Maya 1/4/63/13; 2 Inca 1/8/95/18; 3 Netherlands
1/2/53/12; 4 Japan 1/7/84/18; 5 France 2/7/83/18; 6 Jivaro 1/8/97/18; 8 Celts 4/11/95/18; 9 Zulu 1/9/97/**19**;
10 Ottomans 1/6/75/16; 11 Siam 4/11/91/18; 13 Egypt 2/9/95/18; 14 Nubia (pack) 1/4/70/13; 15 Hungary (pack)
1/7/91/18; 16 Gran Colombia (pack) 1/8/79/17; 17 Carthage 3/7/90/18; 18 Tibet (pack) 1/5/77/17; 19 Mongols
1/5/74/14; 50 barbarians 6 cities / 6 population.

Players 7 (Polynesia) and 12 (Holy Roman) are not alive (their slots are closed in the init core). Best AI: Zulu,
97 techs, complete through col 13, the furthest TECH_SEDENTARY_LIFESTYLE (19, the Ancient gate), then
TECH_MEGALITH_CONSTRUCTION and TECH_MEGAFAUNA_DOMESTICATION (18), TECH_ANIMAL_RIDING, TECH_MYSTICISM (17), the five
domestications of column 16. Full list: `_work_census\out\best_ai_team9.txt`. Every AI is still Prehistoric
(era index 0) except the Zulu (1). The AIs are 13 columns behind the player: Act II content keyed to the player's
progress reaches the AIs very late; content keyed to "the world's progress" should say whose progress.

## 6. Era -> tech-tree columns (live tech XML, 1,364 enabled techs, every column is single-era)

| era (XML) | first col | last col | enabled techs |
|---|---|---|---|
| C2C_ERA_PREHISTORIC | 1 | 18 | 105 |
| C2C_ERA_ANCIENT | 19 | 34 | 131 |
| C2C_ERA_CLASSICAL | 35 | 46 | 94 |
| C2C_ERA_MEDIEVAL | 47 | 60 | 115 |
| C2C_ERA_RENAISSANCE | 61 | 77 | 139 |
| C2C_ERA_INDUSTRIAL | 78 | 95 | 150 |
| C2C_ERA_ATOMIC | 96 | 119 | 186 |
| C2C_ERA_INFORMATION | 120 | 137 | 127 |
| C2C_ERA_NANOTECH | 138 | 151 | 120 |
| C2C_ERA_TRANSHUMAN | 152 | 166 | 116 |
| C2C_ERA_GALACTIC (round 12's papers call it Stellar) | 167 | 181 | 81 |

No column mixes two eras. (The pack has 1,484 techs in the save's class map; 119 + TECH_DUMMY are disabled.)

## 7. Earth today (plots read from the save: CvPlot m_eTerrainType / m_eFeatureType / m_ePlotType)

Earth = the plots inside the orbit ring (x, y 30-133) that carry no space or Moon terrain: 8,516 plots, 4,604
land (198 peaks, 803 hills, 3,603 flat) and 3,912 water. 1,048 land plots are owned, 508 by the player.

| land terrain | plots | | land terrain | plots |
|---|---|---|---|---|
| GRASSLAND | 2,488 | | SCRUB | 130 |
| **ICE** | **577** | | ROCKY | 93 |
| PLAINS | 446 | | BARREN | 91 |
| **PERMAFROST** | **227** | | **DESERT** | **58** |
| **TUNDRA** | **150** | | LUSH | 44 |
| TAIGA | 142 | | MUDDY | 41 |
| JAGGED | 37 | | **DUNES** | **30** |
| LAKE_SHORE | 19 | | MARSH | 13 |
| SALT_FLATS | 9 | | BADLAND | 9 |

- Cold: ice 577 + permafrost 227 + tundra 150 = 954 plots (21 percent of Earth land); with taiga 1,096.
- Dry: desert 58 + dunes 30 + salt flats 9 = 97 plots (2 percent); with scrub, barren and badland 327. The
  Holocene map the script made is a green world: grassland is 54 percent of Earth land.
- Water: no sea-ice feature on any Earth water plot (the water features are sea grass 83, coral reef 56, kelp 41,
  reef 34, 5 natural wonders). Polar water: OCEAN_POLAR 347, SEA_POLAR 274, COAST_POLAR 313.
- Land features: forest 1,246, ancient forest 405, jungle 356, savanna 272, caves 128, very tall grass 122,
  flood plains 118, young forest 50, burnt forest 39, swamp 25, crater 20, bamboo 19, polar rock forms 32, tar pit
  13, cactus 12, peat bog 8, oasis 7, volcanoes 9 (6 dormant, 3 active).

## UNVERIFIED / open

- The research costs are estimates (iCost x era factor of round 11's dump); the game also applies diffusion and
  handicap discounts. They set only the margin, not the frontier.
- "Earth" is cut by box and terrain name; a stray asteroid ROCKY plot inside the box would be counted (ROCKY 93).
- Per-player population is the sum over cities (CvCity::m_iPopulation), not a player field.
