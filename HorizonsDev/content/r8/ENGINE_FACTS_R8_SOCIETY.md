# Round 8 - engine facts: the info-class map, properties, specialists, traits, espionage, game rules

Research agent `r8-res-society`, 2026-11-14. Read-only research; helper scripts and tables in
`HZ\content\r8\research\r8-res-society\` (`classmap.py` -> `classmap.tsv`, `propsum.py`, `propbuild_cats.py`,
`font_rows.py` -> `font_rows_10_14.png`). `DLL` = `HZ\engine\c2c\Sources`. Evidence marks: READ (seen in source or
XML), RUN (seen in an earlier real game run, file named), GUESS.

## 0. Verdict

1. **Map**: 112 classes load (100 from the mod), the pack touched 29; all accept module files (`HeritageInfos` only as
   a file named exactly `HeritageInfos.xml`). Untouched and plausible: properties, specialists, traits, espionage,
   game options, heritages, spawns, promotions / unit combats, religions / corporations, vote sources.
2. **Properties** - SAFE (pure XML, untested): a new city-only property loads from a module, is save-safe (remapped,
   starts at 0), shown generically (city table, hover, help lines) and valued by the AI through `iAIWeight`. Musts:
   `bSourceDrain` 1, `GameObjectType` on every global manipulator, a font glyph (row 12 cells 16-24 are empty; a core
   font patch like round 7), no plot propagators (cost). Solver today ~1 % of the turn (RUN).
   **Finding: all 188 existing threshold buildings are `MAPCATEGORY_EARTH` only - no space city ever gets a crime,
   disease, pollution, education or tourism level** (READ). Adding space / higher rungs is SAFE via one PropertyInfo
   merge entry per property, with two traps: restate the WHOLE `PropertyBuildings` list, never restate
   `PropertyManipulators` (they would run twice).
3. **Specialists** - SAFE: no fixed slots (dynamic button grid; 2-3 more visible fit without a new row), AI / governor
   generic, saves remapped. Slots only from new buildings / new civics / building merges (civics never merge).
4. **Traits** - RISKY for the running game: traits are assigned at game start; mid-game only through Developing
   Leaders (culture level-ups, Thunderbrd tiers 1-3). A leader merge entry unites trait lists but helps new games
   only. No event or Python way to grant a trait.
5. **Espionage** - SAFE but THIN: missions are bundles of fixed effect fields; new ones re-combine them; AI scores
   them generically.
6. **Game rules**: handicap / speed / size / era / climate / sea level are useless in a running game. A new GAME OPTION
   is SAFE (old save takes its `bDefault`); "only with option X" is proven on buildings, units, techs, events,
   triggers, promotions, traits, culture levels, espionage and any BoolExpr (GOM_OPTION).
7. **IMPOSSIBLE without the engine**: new yield / commerce kinds, new espionage effect kinds, granting a trait by event
   or Python. **Ranking** (section 8): space / higher threshold rungs, a new city property, specialists, a round-8
   option, espionage missions. Templates: section 9; tests: section 10.

---

## 1. The map of info classes

### 1.1 How a class is loaded (READ)

`DLL CvXMLLoadUtilitySet.cpp :: LoadGlobalClassInfo` (1793-1904) loads every class the same way: first the core files
in `Assets\XML\<dir>\` whose name ends in `<root>.xml` (so `Regular_CIV4BuildingInfos.xml` counts), then - this mod
runs MLF loading - every file in every switched-on module folder whose name, cut at its LAST `_civ4`, equals
`<root>.xml` (`CvXMLLoadUtilitySetMod.cpp :: MLFEnumerateFiles` 288-321). So **every class below accepts module
files** (`Horizons_XX_CIV4SpecialistInfos.xml` etc.). Two exceptions:

* `HeritageInfos` has no `CIV4` in its root name, so a module file is matched only if it is called exactly
  `HeritageInfos.xml` (the cut at `_civ4` never happens; READ `MLFEnumerateFiles` 296-318). One such file per module
  folder; untested.
* `CIV4DiplomacyInfos` goes through `LoadDiplomacyInfo` (CvXMLLoadUtilitySet.cpp 1046, 1907) - not checked further.

Switched-on modules (`Assets\Modules\MLF_CIV4ModularLoadingControls.xml` and the MLF files below it, READ):
Alt_Timelines (only Lara_Croft, Megafauna), Cultures, Pepper2000, FutureBuildings, Horizons, Thunderbrd (Traits),
NotSoGood. OFF: zWIP, P2K_Multimaps_Test, every Bad_Karma sub-module, the eleven *punk timelines.

### 1.2 The table (READ, comment-stripped counts, `classmap.tsv`)

"core" = live entries in `Assets\XML`; "modules" = entries in switched-on modules other than Horizons (new Types);
"Horizons" = entries in `Modules\Horizons` (new / merge). **bold = never touched by the Horizons pack.**
"Core edited" = earlier, pre-Horizons work by this project edited the core file (the `.bak` files beside it).

| class (file root) | core | modules | Horizons | note |
|---|---:|---:|---:|---|
| CIV4BuildingInfos | 3866 | 1602 (FutureBuildings 409, P2K, Cultures) | 776 / 82 | pack's main class |
| CIV4UnitInfos | 1067 | 942 | 44 new (+ merges) | |
| CIV4EventInfos / CIV4EventTriggerInfos | 830 / 489 | 2 / 1 | 1118 / 364 | |
| CIV4TechInfos | 944 | 0 | 141 | core edited (119 disabled) |
| CIV4CivicInfos / CivicOptionInfos | 183 / 15 | 0 / 0 (3 merges) | 70 / 2 | core edited (18 civics) |
| CIV4BonusInfos | 481 | 411 | 34 / 5 | |
| CIV4ImprovementInfos / CIV4BuildInfos | 117 / 145 | 144 / 153 | 4+13 merges / 4 | |
| CIV4FeatureInfos | 76 | 25 | 46 | natural wonders |
| CIV4LeaderHeadInfos / CivilizationInfos | 119 / 54 | 0 | 29 / 20 (+8 merges) | |
| CIV4ProjectInfo | 25 | 0 | 10 | |
| CIV4OutcomeInfos / CIV4MissionInfos | 104 / 134 | 29 / 39 | 3 / 3 | |
| CIV4AutomateInfos | 19 | 0 | 0 / 1 merge | needs engine `rebuilt6` |
| CIV4NewConceptInfos / CIV4Hints | 140 / 361 | 0 | 95 / 175 | |
| CIV4ColorVals / PlayerColorInfos | 115 / 61 | 0 | 20 / 20 | |
| ArtDefines Building/Unit/Bonus/Feature/Improvement/Civilization/Leaderhead/Movie | | | yes | support classes |
| **CIV4SpecialistInfos** | 39 | 0 | 0 | section 3 |
| **CIV4PropertyInfos** | 7 | 0 (zWIP NomadDemo has 4, OFF) | 0 | section 2 |
| **CIV4TraitInfos** | 87 | 240 new + 64 merges (Thunderbrd) | 0 | section 4 |
| **CIV4EspionageMissionInfo** | 29 | 0 | 0 | section 5 |
| **CIV4GameOptionInfos** | 95 | 0 | 0 | section 6 |
| **CIV4HandicapInfo / GameSpeedInfo / WorldInfo / EraInfos / ClimateInfo / SeaLevelInfo** | 10 / 9 / 8 / 14 / 5 / 4 | 0 | 0 | section 6 |
| **CIV4PromotionInfos / PromotionLineInfos / UnitCombatInfos** | 1106 / 262 / 730 | 97 / 72 / 338 | 0 | units agent's field |
| **CIV4ReligionInfo / CIV4CorporationInfo** | 29 / 23 | 0 | 0 | faith agent's field |
| **CIV4VictoryInfo** | 11 | 0 | 0 | core edited (Dyson Swarm) |
| **HeritageInfos** | 113 | 0 | 0 | section 7 |
| **CIV4SpawnInfos** | 286 | 1 | 0 | section 7 |
| **CIV4CategoryInfos** | 59 | 0 | 0 | section 7 |
| **CIV4MapCategoryInfos** | 17 | 0 | 0 | section 7 |
| **CIV4InvisibleInfos** | 14 | 0 (zWIP 2, OFF) | 0 | section 7 |
| **CIV4BonusClassInfos** | 11 | 0 (zWIP 1, OFF) | 0 | section 7 |
| **CIV4IdeaClassInfos / CIV4IdeaInfos** | 2 / 2 | 0 | 0 | section 7 (dead stub) |
| **CIV4TerrainInfos** | 42 | 60 (P2K space terrains) | 0 | |
| **CIV4RouteInfos** | 12 | 9 (P2K) | 0 | |
| **CIV4SpecialBuildingInfos** | 36 | 0 | 0 | |
| **CIV4VoteSourceInfos / CIV4VoteInfo** | 3 / 30 | 0 | 0 | |
| **CIV4GoodyInfo** | 56 | 0 | 0 | |
| **CIV4ProcessInfo** | 13 | 0 | 0 | |
| **CIV4HurryInfo** | 2 | 0 | 0 | |
| **CIV4UpkeepInfo** | 4 | 0 | 0 | |
| **CIV4CultureLevelInfo** | 19 | 0 | 0 | |
| **CIV4EmphasizeInfo** | 8 | 0 | 0 | |
| **CIV4UnitArtStyleTypeInfos** | 35 | 176 merges | 0 | |
| **CIV4EffectInfos / AttachableInfos / FormationInfos / RouteModelInfos** | 345 / 72 / 276 / 840 | | 0 | art support |
| **CIV4BasicInfos (Concepts), CityTabInfos, Calendar/Season/Month, Denial, Domain, Attitude, Memory, Advisor, YieldInfos (3), CommerceInfo (4), MapInfo (17), TurnTimer, MPOption, ForceControl, PlayerOption, GraphicOption, MainMenus, WorldPicker, Control, Command, InterfaceMode, TerrainSettings, ArtDefines Interface/Misc/Terrain** | | | 0 | engine / UI plumbing |
| Animation, AnimationPath, Cursor, EntityEvent, SlideShow, SpaceShip, ThroneRoom*, RiverModel, WaterPlane | 0 | | 0 | read from the base game, no file in the mod |

### 1.3 One line per untouched class

Plausible = new entries could carry player-facing content.

| class | what it is | new entries plausible? |
|---|---|---|
| SpecialistInfos | city specialists (13 visible, 26 hidden: great-person settlers, settled slaves, android worker) | **yes** (section 3) |
| PropertyInfos | crime, flammability, water / air pollution, disease, education, tourism | **yes** (section 2) |
| TraitInfos | leader traits (87 core + 240 Thunderbrd) | yes, but only felt with new leaders (section 4) |
| EspionageMissionInfo | spy missions | yes for flavour, AI weak (section 5) |
| GameOptionInfos | game options | only as a switch for other content (section 6) |
| Handicap / GameSpeed / World / Climate / SeaLevel | game set-up rules | no (player's game fixed at start) |
| EraInfos | 14 eras | no (count is wired into many lists; `EraRanges_GlobalDefines.xml`) |
| PromotionInfos / PromotionLineInfos / UnitCombatInfos | unit promotions, their lines, combat classes | yes (units agent) |
| ReligionInfo / CorporationInfo | religions, corporations | yes (faith agent) - corporations never touched by the pack |
| VictoryInfo | victory conditions (fixed tags) | only with Python / DLL support |
| HeritageInfos | player-wide permanent perks bought by "heritage" units | yes, pure XML, file-name trap (section 7) |
| SpawnInfos | animal / barbarian spawn rules | yes, pure XML (section 7) |
| CategoryInfos | C2C grouping tags | support only |
| MapCategoryInfos | map layers (Earth, Lunar, Jovian ...) | no (memory: JOVIAN is not Jupiter; terrain-bound) |
| InvisibleInfos | invisibility kinds (+ glyph) | only with new units; low value |
| BonusClassInfos | resource classes | support only |
| Idea / IdeaClass | dead stub: 2 + 2 entries, nothing in the DLL reads them (Python bindings commented out, READ `CvPythonGlobalContextLoader.cpp` 126-130) | no |
| TerrainInfos | terrains (P2K space terrains) | risky: map scripts, art, map categories |
| RouteInfos | roads, rails, P2K space routes | possible, needs art; low value |
| SpecialBuildingInfos | building groups (one per city etc.) | support only |
| VoteSourceInfos / VoteInfo | UN, Apostolic Palace + 30 resolutions | possible ("Sol council"); not researched here |
| GoodyInfo | tribal-village results | possible, early game only |
| ProcessInfo | "build wealth / research / culture" processes | possible, not researched here |
| HurryInfo / UpkeepInfo / CultureLevelInfo / EmphasizeInfo | hurry kinds, civic upkeep kinds, culture levels, governor emphasis | low value, UI hard-wiring likely |
| everything in the plumbing row | UI, diplomacy, map, art | no |

---

## 2. Properties

### 2.1 The seven live properties (READ `Assets\XML\GameInfo\CIV4PropertyInfos.xml`, comment-stripped; `propsum.py`)

| property | AIWeight | op. range | glyph idx | global manipulators (on the PropertyInfo) | threshold buildings |
|---|---:|---|---:|---|---|
| CRIME | -150 | -3000..3000 | 0 | city decay 6 %; city->plot diffuse 5 %; plot->city 10 %; plot->plot 4 % (owned); plot decay 6 % | 86, all max 100000, min 1..2500 |
| FLAMMABILITY | -50 | 0..1000 | 1 | none; `ChangePropagators` city->player 100 % | 0 |
| WATER_POLLUTION | -50 | -1000..3000 | 2 | city decay 6 %, +1 per citizen (ATTRIBUTE_CONSTANT), diffusion like crime | 12 (450..1800) |
| AIR_POLLUTION | -50 | -2000..3000 | 3 | same pattern | 12 (400..1950) |
| DISEASE | -150 | -1000..1000 | 4 | city decay 5 %, +1 per citizen, diffusion; `bOAType` | 16 (10..900) |
| EDUCATION | +50 | -2000000..2000000 | 12 | city decay 4 % only; `TargetLevelbyEraTypes` (110 .. per era) | 52 = 13 good + 13 bad + 13 "Argumentative Awareness" + 13 "Blissful Ignorance" |
| TOURISM | +1 | 0..10000 | 14 | city decay 3 % only | 10 (10..3000) |

Other live sources of property change (READ `CvGameObject.cpp :: foreachManipulator` 626-746): per player - civics,
state religion, traits, heritages, handicap (crime / education per citizen by difficulty, see `staging\OH\notes_OH.md`
25-29); per city - every active building, every religion and corporation present, every specialist (once PER
specialist); per unit - unit type and each promotion; per plot - terrain, feature, improvement, route, bonus. Plus
static `<Properties>` / `PropertiesAllCities` on buildings and events (one-time additions), `PropertySpawnUnit` on
26 crime buildings.

### 2.2 How a property works (READ)

* **Value**: a plain `int` per object (game, team, player, city, unit, plot), stored sparsely (`CvProperties`). There is
  NO clamp: `iOperationalRangeMin/Max` are read only by the AI (`CvCityAI.cpp :: getPropertySourceValue` 14145-14202,
  `AI_choosePropertyControlUnit` 14317) and by the building help text (`CvGameTextMgr.cpp` 23198).
* **`bSourceDrain`** decides what a modifier recalculation does: values of properties WITHOUT it are erased
  (`CvProperties::clearForRecalculate`, CvProperties.cpp 280-288, called from `CvGame::recalculateModifiers`
  11351-11379 and CvPlot.cpp 320) and rebuilt from static `<Properties>` only (flammability works that way); values of
  properties WITH it are kept. A property fed by per-turn sources MUST have `bSourceDrain` 1, or the "recalculate
  modifiers?" answer after every asset change wipes it.
* **Solver**: `CvPropertySolver::doTurn` (CvPropertySolver.cpp 447-458) once per game turn: the manipulators of every
  PropertyInfo are "global" and are tried on EVERY game object of every type (`gatherActiveManipulators` 312-319,
  `instantiateManipulators` 246-288); a source / propagator becomes active only if its `GameObjectType` matches the
  object (or is unset!) and its `Active` expression holds (`CvPropertySource::isActive` 65-76). Order per turn:
  propagators, then interactions, then sources, each predict-then-correct.
* **Source kinds** (CvEnums.h 3344-3369): `PROPERTYSOURCE_CONSTANT` (iAmountPerTurn, may be an IntExpr such as
  `<Mult><AttributeType>ATTRIBUTE_POPULATION</AttributeType><Constant>-1</Constant></Mult>` - RUN, round 3),
  `_CONSTANT_LIMITED` (iLimit), `_DECAY` (iPercent, iNoDecayAmount; decays toward 0 from both sides,
  CvPropertySource.cpp 318-335), `_ATTRIBUTE_CONSTANT` (AttributeType x iAmountPerTurn). Interactions:
  `CONVERT_CONSTANT`, `INHIBITED_GROWTH`, `CONVERT_PERCENT` (one property feeds / eats another). Propagators: `SPREAD`,
  `GATHER`, `DIFFUSE` between related objects (`RELATION_NEAR` + distance, `SAME_PLOT`, `ASSOCIATED`, `TRADE`,
  `WORKING`).
* **Threshold buildings** (`PropertyBuildings`): `CvCity::checkPropertyBuildings` (CvCity.cpp 1520-1554), called every
  city turn from `doAutobuild` (1478-1485, not for NPC players): for each entry, value in [iMinValue, iMaxValue] AND
  `canConstruct(b, false, false, true, true)` (tech, obsolete tech, replacement buildings, map category, PrereqMin/Max
  properties ... all count; cost and "already has" do not) -> the building is given; otherwise taken away. Ranges may
  overlap, so levels stack (crime: all 86 are cumulative, max 100000). Under the game option "Outbreaks and
  Afflictions" properties with `bOAType` (disease) skip this.
* **Promotions tied to a property** (`PropertyPromotions`): a unit gets / loses the promotion when ITS OWN value of the
  property enters / leaves the range (`CvGameObjectUnit::eventPropertyChanged`, CvGameObject.cpp 753-790). No live
  property uses it.
* **Other hooks**: buildings `PrereqMinProperties` / `PrereqMaxProperties` (city) and `PrereqPlayerMin/MaxProperties`
  (construction gate, CvCity.cpp 2788-2789; no live building uses them); event triggers have the same four prereqs
  (CvCity.cpp 18481-18484; used in core `CIV4EventTriggerInfos.xml`); events change properties (`Properties`, `PropertiesAllCities`); BoolExpr /
  IntExpr can read a property (`<PropertyType>` literal, IntExpr.cpp 292-298) - usable in `ConstructCondition`,
  `Active`, outcome conditions.

### 2.3 Can a NEW property be added in a module? YES - SAFE for a city-only property (READ; untested in game)

Evidence chain:
* the class loads from modules like every other (section 1.1); the switched-off WIP module
  `Modules\zWIP\NomadDemo\NomadDemo_CIV4PropertyInfos.xml` is a C2C-authored precedent with four module properties
  (FontButtonIndex 5-8) - never loaded here, so it proves the authors' intent, not a working run;
* **no fixed property count anywhere**: every DLL loop runs to `GC.getNumPropertyInfos()`; the only hard-coded
  property names are the seven build-list filters / two sort entries (`CvBuildingFilters.cpp` 320-326,
  `CvBuildingSort.cpp` 224-225) - a new property simply has no filter button;
* **saves**: property values, per-city aid arrays and unit aid entries are saved through
  `REMAPPED_CLASS_TYPE_PROPERTIES` with ALLOW_MISSING (CvProperties.cpp 310-344, CvCity.cpp 17171-17178,
  CvUnit.cpp 22735) - an old save loads, the new property starts at 0 everywhere;
* **UI is generic**: city screen property table loops `CyCity.getProperties()` (CvMainInterface.py 3131-3149; shows
  only properties with a value); plot / city / unit / player hover use `CvProperties::buildDisplayString` (glyph +
  value); building, civic, specialist, trait, unit, promotion, terrain, feature, bonus, heritage help texts print
  their manipulators generically; the Domestic Advisor builds a column per property (CvDomesticAdvisor.py 264-270) but
  its default "Property Watch" page lists the seven by name (1527-1539); there is NO property page in the Pedia;
* **AI is generic** but numeric: a building's property sources are valued through `getPropertySourceValue` (iAIWeight
  x normalized change inside the operational range, scaled by `AIScaleType`); specialists' property sources too
  (CvCityAI.cpp 741-766); with `bSourceDrain` 1 and `iAIWeight` != 0 the AI also orders "property control" units
  (`AI_choosePropertyControlUnit` 14295-14340) - harmless if no unit can lower the property. The AI does NOT know what
  a threshold building does; it only sees the property number (memory note: the AI cannot see property effects, use
  iAIWeight).

**The glyph is the real cost.** Every help line prints a property only as its glyph and a number
(`CvPropertySource.cpp` 186, 264, 367, 433: `"%c: %+d per turn"`). Character = 8775 + FontButtonIndex
(`CvGameTextMgr::assignFontIds` 34867-34875; 8775 from ENGINE_FACTS_R7_BONUS 3.2), i.e. row 12 of
`Assets\res\Fonts\GameFont.tga` / `GameFont_75.tga`, column = index (READ, picture
`research\r8-res-society\font_rows_10_14.png`):

| index | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16-24 | 25-49 | 50-56 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| picture | handcuffs (crime) | flame (flamm.) | poisoned drop (water) | skull cloud (air) | biohazard (disease) | blank white | green blob | radiation | gold eagle | thinker statue | praying hands | medal | red book (education) | blue diamond | gold helmet (tourism) | red star | EMPTY | row 13 EMPTY | row 14: 7 other icons |

The pedia font test screen assumes three symbol rows for properties (CvGameTextMgr.cpp 34769-34775). So: reuse an
unused painted cell (5-11, 13, 15; whether the exe prints any of them elsewhere is unknown - GUESS: no) or paint a new
one in cells 16-24 with the round-7 tool (`HZ\content\r7\bonus_probe\font_patch.py`, which patched bonus cells
233-249 the same way; the font files are core files outside the module - ENGINE_FACTS_R7_BONUS trap T9).

**Per-turn cost (161 cities).** RUN: in the profile of the player's game the whole property solver costs about 1 % of
the end-turn time, mostly propagator contexts (`bench\out\prof_rebuilt\profile.txt` 208-221, 275-276,
`bench\out\bp250\profile.txt` 195-202). Every global manipulator of a property is type-checked once against every
plot, unit, city, player, team (cheap compare); real work is done only for matching objects. A city-only property with
one decay source adds about 1/25 of the live global manipulators (crime 5, pollutions 6+6, disease 6, education 1,
tourism 1) and no plot propagation - GUESS: well under 0.1 s a turn. Plot-diffusing properties (crime pattern) are the
expensive kind: avoid propagators. Specialist manipulators are instantiated once PER specialist (CvGameObject.cpp
692-700): 340 engineers with a property source = 340 contexts per city per turn - keep property sources off
specialists that megacities hire by the hundred.

**Old save behaviour**: the property starts at 0 in every city and grows from its sources from the first turn; after
the asset change C2C asks "Should the modifiers be recalculated?" on load (RUN, memory `epics-round`,
`tapestry-bench-findings`).

### 2.4 Threshold buildings of the EXISTING properties - a second option, and a real gap in space

All 188 threshold buildings live in `Assets\XML\Buildings\SpecialBuildings_CIV4BuildingInfos.xml`, have no `iCost`, art
`ART_DEF_BUILDING_PROPERTY<NAME>`, and EVERY ONE carries `<MapCategoryTypes><MapCategoryType>MAPCATEGORY_EARTH` (READ,
`propbuild_cats.py`). `canConstruct` refuses a building whose map categories do not meet the city plot's terrain
categories (`CvCity::isValidBuildingLocation` 18289-18318 -> `isMapCategory`, CvGameCoreUtils.h 385-404; called from
`canConstructInternal` 2685), and every space terrain of Pepper2000 has only space categories (CISLUNAR, LUNAR,
MARTIAN, SOLAR_SYSTEM ...; READ `P2K_CIV4TerrainInfos.xml`). **Consequence (READ, not yet seen in a game): no city
in space ever gets a crime, disease, pollution, education or tourism level building** - space megacities are immune to
every property penalty and miss every education and tourism bonus, although their values grow (round 3 measured +754
crime, -450 education, +315 disease per turn in a city of 300, `staging\OH\notes_OH.md` 49-51). The round-3 design
note ("every plague building in the game", OH notes 21-22) assumed otherwise.

Naming / levels: crime = 86 named crimes, each its own threshold (1 .. 2500); water and air pollution = 12 named
states each, minor -> moderate -> major per kind, 400 .. 1950; disease = 16 named diseases 10 .. 900, most obsolete
with medical techs; education = 13 positive levels (`INTUITIVE` 100 ... `OMNISCIENCE` 35000, YieldModifiers +5..+65,
GP rate, growth) each paired with a palace-only `ARGUMENTATIVE_AWARENESS_n` (anarchy modifier), mirrored by 13 negative
levels (`UNAWARE` -100 ... `MINDLESS` -35000) + `BLISSFUL_IGNORANCE_n`; tourism = `LEVEL_1..10` (10 .. 3000, last at
TECH_GALACTIC_LIFESTYLE). Facts on their effects: `staging\PJ\notes_PJ.md` 266-279.

Two ways to add threshold buildings for an existing property:
1. **PropertyInfo merge entry** (module file with `<Type>PROPERTY_EDUCATION</Type>` + `<PropertyBuildings>`): READ
   `CvPropertyInfo::copyNonDefaults` (CvInfos.cpp 25718-25784): a NON-empty `PropertyBuildings` list in the merge
   entry REPLACES the live list (it is copied only when the new list is empty, 25753-25762) -> the entry must restate
   all live rows plus the new ones. Do NOT restate `PropertyManipulators`: `CvPropertyManipulators::copyNonDefaults`
   (CvPropertyManipulators.cpp 217-247) APPENDS the live sources and propagators to the entry's own, so a restated
   block runs twice. Scalars left at their defaults are taken over; `TargetLevelbyEraTypes` is copied back pairwise by
   index (25775-25781 - correct only while the live list names eras 0..13 in order, which education does). A merge
   cannot remove a live row except by restating the list without it.
2. **No PropertyInfo change**: an ordinary building with a construction gate on the property value
   (`PrereqMinProperties`, or `ConstructCondition` with an IntExpr `<PropertyType>`) is a one-time gate, not a
   threshold that comes and goes - fine for "unlock when education reaches X".

Space threshold sets are pure XML through way 1: new buildings with space `MapCategoryTypes` added as extra rows.
They would appear in EVERY space city of every player in an old save on the next city turn (they are recomputed every
turn) - a strong, immediate balance change; size them with the round-3 numbers above.

---

## 3. Specialists

### 3.1 Live list (READ `CIV4SpecialistInfos.xml`, 39 entries, index order)

* **Visible (`bVisible` 1, assignable in the city screen) - 13**: CITIZEN (default specialist, `DEFAULT_SPECIALIST` in
  GlobalDefines.xml 148), SLAVES, PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, NOBLE, DOCTOR, SPY, INVESTIGATOR,
  LAWYER, CELEBRITY.
* **Hidden - 26**: the settled great people (GREAT_STATESMAN, _PROPHET, _ARTIST, _SCIENTIST, _MERCHANT, _ENGINEER,
  _MILITARY_INSTRUCTOR, _ADMIRAL, _HUNTER, _SPY, _DOCTOR, _SLEUTH), ANDROID_WORKER, MILITARY_INSTRUCTOR,
  SETTLED_CITIZEN, SETTLED_GLADIATOR, and nine SETTLED_SLAVE variants (Python-placed by
  `DancingHoskuld\CaptureSlaves.py` 129-136 and `CvOutcomeInterface.py` 39-41).
* Tags in use: Yields (3), Commerces (4), GreatPeopleUnitType + iGreatPeopleRateChange, iHealthPercent /
  iHappinessPercent (per 100 = one point), UnitCombatExperienceTypes, PropertyManipulators (16 of 39), Categories
  (`CATEGORY_ASSIGNABLE_SPECIALISTS`, `CATEGORY_SPECIALIST_GROUP_*`), iInvestigation, TechHappinessTypes, bSlave.

### 3.2 What a new SpecialistInfo needs (READ)

* **Slots**: a city may use a specialist if the player has it "valid" (only the default Citizen, or a civic's
  `SpecialistValids`, CvPlayer.cpp 14293-14296 / 18174) or the city has a max count from buildings' `SpecialistCounts`
  (CvCity.cpp 13883-13901). Live: 23 civic `SpecialistValids` blocks; building slots Scientist 237, Priest 131,
  Engineer 118, Artist 114 ... Celebrity 5. Civics never merge (memory `c2c-merge-entry-losses`), so a new specialist
  cannot be added to a live civic; it gets slots from NEW buildings / civics, or from a building merge entry (building
  `SpecialistCounts` are merged per specialist, CvBuildingInfo.cpp 3577-3590; mind the four building tags a sparse
  merge loses). Free specialists: building `FreeSpecialistCounts` / civic `FreeSpecialistCounts` - the way the settled
  great people work, no slot needed.
* **City screen** (CvMainInterface.py 1057-1105, 5015-5060): NOT fixed slots. Every VISIBLE specialist gets a
  button + up/down arrows in a grid in the right quarter of the screen; columns = (xRes/4 + a - 1) / a with
  a = 2.5 x icon + 46; rows grow upward and shrink the property / resource table above them. With 13 visible today:
  1920 px wide (icon 28) -> 5 columns, 3 rows, room for 2 more without a 4th row; 1600-1700 px (icon 24) and below
  1400 px (icon 20) -> 4 columns, 4 rows, room for 3 more; 2560 px -> 6 columns, room for 5. Hidden specialists only
  appear in the "free specialists" strip (a scroll panel) when the city has some. Icon = `<Texture>` (a DDS button),
  not a font glyph. Domestic Advisor: its specialist icon table stops at index 8 (CvDomesticAdvisor.py 282-292) - new
  ones (like Doctor .. Celebrity today) are just not drawn there. Pedia: generic list (`SevoPediaSpecialist`).
* **Effects** (`CvCity::processSpecialist`, CvCity.cpp 5229-5300): yields, commerces (+ player percent changes),
  great-people points to `GreatPeopleUnitType`, health / happiness percent, free XP, insidiousness / investigation,
  unit-combat XP; plus `PropertyManipulators` per specialist (section 2.3 cost note).
* **Governor / AI** (`CvCityAI::AI_specialistValue`, CvCityAI.cpp 566-780): values player-level yields and commerces,
  GP points (more with GP emphasis), XP, health, happiness, CONSTANT property sources on the city (steady-state
  formula), investigation. It does NOT see `LocalSpecialist*Changes` on buildings (memory `c2c-megacity-engine-facts`:
  a megacity governor hired 338 engineers). A new specialist is used by the governor if its plain yields beat the
  engineer's (round-3 lesson).
* **Great people**: any existing GP unit can be named; points of all specialists pool in the city and the unit type is
  drawn by weight (`changeGreatPeopleUnitRate`).
* **Old saves**: all six per-city specialist arrays are saved through `REMAPPED_CLASS_TYPE_SPECIALISTS`
  (CvCity.cpp 16900-16904, 17114) - a module specialist appended at the end loads into old saves; no city has one until
  slots appear. Hard-coded names: only ARTIST / CELEBRITY in `CvUnitAI.cpp` 14822-14823 (great-artist AI) and the
  slave Python above - nothing that blocks a new type.

**Verdict**: SAFE in pure XML (module `*_CIV4SpecialistInfos.xml` + new buildings / civics giving slots, + text +
button art). Two or three new VISIBLE specialists fit the city screen; more add a button row. Hidden ones given free by
buildings (the settled-great-person pattern) cost no screen space at all. Risk: balance against the engineer (the
governor picks the best plain yield), and per-specialist property sources in megacities (cost).

---

## 4. Traits

### 4.1 Live state (READ)

* Core `CIV4TraitInfos.xml`: 87 traits - 55 with no line priority, 19 with `iLinePriority` 1, 13 with -1; 26 negative,
  22 `bCivilizationTrait`; 33 `PromotionLine`s (trait lines are PromotionLine Types).
* `Modules\Thunderbrd\Traits\C2C_TB_CIV4TraitInfos.xml` (switched on): 304 entries = 240 new + 64 that redefine core
  Types through `ReplacementID` + `ReplacementCondition` = `Has GOM_OPTION GAMEOPTION_LEADER_COMPLEX_TRAITS`; tiers
  0..3 / -1..-3 in 76 lines, tier 2 needs TECH_RENAISSANCE_LIFESTYLE, tier 3 TECH_INFORMATION_LIFESTYLE; 241 carry
  `OnGameOptions` = LEADER_COMPLEX_TRAITS; `TraitPrereq` = the tier below; `DisallowedTraitTypes`.
* Trait options: `GAMEOPTION_LEADER_DEVELOPING` (leaders level up by culture and pick traits),
  `LEADER_COMPLEX_TRAITS` (Thunderbrd set), `LEADER_PURE_TRAITS`, `LEADER_NO_NEGATIVE_TRAITS`,
  `LEADER_START_NO_POSITIVE_TRAITS`, `LEADER_UNRESTRICTED`.

### 4.2 How a leader gets traits (READ)

* **Only at game start** (`CvPlayer::initMore`, CvPlayer.cpp 413-453): `DefaultComplexTraits` if Complex Traits is on and
  the list is non-empty, else `DefaultTraits`, else every `Traits` row that passes `CvTraitInfo::isValidTrait(true)`
  (CvTraitInfo.cpp 1842-1886: OnGameOptions / NotOnGameOptions, negative / positive rules, and line priority 0 only
  WITHOUT Developing Leaders, != 0 only WITH it - hence every live leader lists each trait and its `<name>1` twin,
  `staging\LD\notes_LD.md` 64-75).
* **During the game only with Developing Leaders**: on each culture level-up the human gets a choose-trait popup, the AI
  picks by leader flavour x trait flavour x tier (`CvPlayer::doPromoteLeader` 29546-29680); `canLearnTrait`
  (29300-29410) needs the trait's `PrereqTech`, the line's PromotionLine `PrereqTech`, the tier below in the same line,
  no `DisallowedTraitTypes`; every second level also offers removing / taking a negative trait.
* No other way: no event tag grants a trait (CvEventInfo / CvEventTriggerInfo read code, CvInfos.cpp 21900-24500, has
  none), and Python can only read (`CyPlayer::hasTrait`, CyPlayer.cpp 143; `setHasTrait` is not exposed).
* **Module merge entry on a live leader**: the `Traits` list is UNITED (CvLeaderHeadInfo::copyNonDefaults,
  CvInfos.cpp 15707-15717), `DefaultTraits` / `DefaultComplexTraits` too (15832-15833) - so a sparse merge entry CAN
  add a trait to an existing leader (the scalars the function lists are taken over; not checked line by line for a
  sparse leader merge - validate with the re-home tooling first). It matters only for NEW games.
* **Old saves**: `m_pabHasTrait` is saved through `REMAPPED_CLASS_TYPE_TRAITS` (CvPlayer.cpp 19359) - a new trait
  loads as "not owned" for every player; in a running game it can only arrive by Developing Leaders.
* UI / AI: help, pedia and the trait popup are generic; the AI values traits only by `Flavors` when it picks one
  (doPromoteLeader) and plays their effects through the ordinary city / player numbers.

**Verdict**: RISKY as player-facing content in the user's running game: a new trait reaches it only if the game runs
with Developing Leaders, and then through the Thunderbrd tier system (a tier-4 rung per line with a Stellar
`PrereqTech`, `TraitPrereq` = tier 3, `OnGameOptions` LEADER_COMPLEX_TRAITS if it extends a complex line). New
leaders (rounds 5/6 style) can carry new traits for new games. Which leader options the user's game has is unknown -
first test below.

---

## 5. Espionage missions

### 5.1 Live list (READ `CIV4EspionageMissionInfo.xml`, 29 entries)

Passive (5): SEE_DEMOGRAPHICS, CITY_VISIBILITY, INVESTIGATE_CITY, SEE_RESEARCH, NO_ACTIVE_MISSIONS. Active, base (15):
DESTROY_IMPROVEMENT, DESTROY_BUILDING, DESTROY_PROJECT, DESTROY_PRODUCTION, STEAL_TREASURY, CITY_INSERT_CULTURE,
CITY_POISON_WATER, CITY_UNHAPPINESS, CITY_REVOLT, BUY_TECH, SWITCH_CIVIC, SWITCH_RELIGION, COUNTERESPIONAGE,
ASSASSINATE, BRIBE. Gated by `PrereqGameOption` GAMEOPTION_ADVANCED_ESPIONAGE (9): NUKE, DISABLE_POWER, REVOLT,
ANARCHY (also TECH_CODE_OF_LAWS), WAR_WEARINESS, BRIBE_CITY, SABATOGE_RESEARCH, REMOVE_RELIGION, REMOVE_CORPORATION.

### 5.2 What is data-driven (READ)

A mission is a bundle of fixed effect fields: `iCost`, `bIsPassive`, `bIsTwoPhases`, `bTargetsCity`, `bSelectPlot`,
`TechPrereq`, `PrereqGameOption`, `iDifficultyMod`, and one or more effect magnitudes (`iDestroy*CostFactor`,
`iBuyUnitCostFactor`, `iBuyCityCostFactor`, `iStealTreasuryTypes`, `iCityInsertCulture*`, `iCityPoisonWaterCounter`,
`iCityUnhappinessCounter`, `iCityRevoltCounter`, `iBuyTechCostFactor`, `iSwitchCivic/ReligionCostFactor`,
`iPlayerAnarchyCounter`, `iCounterespionage*`, `bNuke`, `bRevolt`, `bDisablePower`, `iWarWearinessCounter`,
`iSabatogeResearchCostFactor`, `iRemoveReligions/CorporationsCostFactor`, visibility flags). Nothing else exists: a
new mission can only recombine these effects with new costs, tech gates and text.
* UI: the spy's mission popup, the Espionage Advisor and the info screen loop over all missions
  (CvDLLButtonPopup.cpp 1766-1770, CvEspionageAdvisor.py 117/427/535, CvInfoScreen.py 157) - generic.
* AI: `CvPlayerAI::AI_espionageVal` (CvPlayerAI.cpp 15901-16260) scores a mission by its effect fields, mission by
  mission - a new combination is scored automatically.
* Saves: missions are not saved by index (no class remap, no per-mission array found) - GUESS: a unit mid-mission in
  a save keeps a raw index, which stays valid because module entries are appended after the core 29.

**Verdict**: SAFE but THIN: pure XML, AI-aware, but only re-skins of existing effects (for example a late, costly
"Orbital sabotage" with a large `iDestroyProductionCostFactor` and a Stellar `TechPrereq`). Low content value.

---

## 6. Game-rule classes and game options

### 6.1 Handicaps, speeds, sizes, eras, climates, sea levels (READ)

All are chosen once when a game is set up (the user's game has fixed ones); a new entry is useless for the running
game. `EraInfos`: the 14 eras are wired into many per-era lists (TargetLevelbyEraTypes, heritage era commerce, music,
`EraRanges_GlobalDefines.xml`) - adding an era is a mod-wide change, not content. Handicap, GameSpeed, World, Era use
replacement lists (`&GC.m_*InfoReplacements` in the loader), i.e. values can switch with a condition - not needed.

### 6.2 A new game option (READ)

* `GameOptionTypes` in CvEnums.h 781-881 must match the XML order for the 95 live options ("Ordering here must match
  CIV4GameOptionInfos.xml"); a module option is appended after them, so no live index moves. The DLL never names it;
  XML refers to it by Type string; Python reads it with
  `CyGame().isOption(GC.getInfoTypeForString("GAMEOPTION_HZ_X"))`.
* **Old save**: `CvInitCore::read` (CvInitCore.cpp 1764-1768) first sets every option to its XML `bDefault`, then reads
  the saved ones ALLOW_MISSING - **a new option in an old save takes its `bDefault`**.
* **Switching mid-game**: `CyGame.setOption` is exposed (CyGameInterface.cpp 174) and the mod's A New Dawn BUG tabs
  already flip game options from the options screen on load and on change (`Assets\Python\Afforess\
  DiplomacySettings.py` 10-46, `ANewDawnSettings.py`) - a proven Python pattern. Caveat: anything cached at game start
  (culture levels `cacheGameSpecificValues`, CvGlobals.cpp 3170-3185; replacements `updateReplacements` at start /
  load, CvGame.cpp 228, 1060, 11321; traits at init) does not follow a mid-game flip until the next load.
* Whether the exe's Custom Game screen lists an appended option: GUESS yes (it lists the options it gets from the
  info list; the exe hard-codes only options 0 and 7, CvEnums.h 786, 793) - test.

### 6.3 "Content that only exists with option X" - proven tags (READ, live uses in brackets)

(Brackets = number of lines carrying such a tag in the live core / Thunderbrd files, not entries.)

| class | tag | enforced in |
|---|---|---|
| Building | `PrereqGameOption`, `NotGameOption` (1 core) | `CvGame::canEverConstruct` 11152-11187 |
| Unit | `PrereqGameOption`, `NotGameOption` (14) | `CvGame::canEverTrain` 11189-11210 |
| Tech | `PrereqGameOption` | `CvGame::canEverResearch` 11066 |
| Corporation | `PrereqGameOption` | CvGame.cpp 11229 |
| Event | `PrereqGameOption` | CvInfos.cpp 23924 |
| Event trigger | `OnGameOptions` / `NotOnGameOptions` (5) | CvInfos.cpp 22764 |
| Promotion, PromotionLine, UnitCombat, Trait | `OnGameOptions` / `NotOnGameOptions` (225 + 23 + 123 + 241) | `isValidTrait` etc. |
| CultureLevel | `PrereqGameOption` (8) | CvGlobals.cpp 3176 |
| EspionageMission | `PrereqGameOption` (9) | |
| anything with a BoolExpr (ConstructCondition, Active on manipulators, outcome conditions, NewCityFree, ReplacementCondition) | `<Has><GOMType>GOM_OPTION</GOMType><ID>GAMEOPTION_X</ID></Has>` | CvGameObject.cpp 1004 / 1082 / 1163 / 1251 |
| Trait, Building, Unit, Tech ... (29 classes with replacement lists) | `ReplacementID` + `ReplacementCondition` GOM_OPTION (64 Thunderbrd traits) | `updateReplacements` |

Civics, specialists, properties and religions have no option gate of their own (a property's manipulators can still
carry an `Active` expression with GOM_OPTION).

**Verdict**: a round-8 on/off switch is SAFE as XML + one GameText key; old saves get its `bDefault`. Make it
default ON if the content should reach the user's game, and gate buildings / units / events with the tags above.

---

## 7. C2C-specific classes

* **Outcomes / outcome missions** (`CIV4OutcomeInfos`, `CIV4MissionInfos`): already used by the pack (AX, QP, OU);
  rules in memory `c2c-outcome-mission-python` and `staging\PJ\notes_PJ.md` 14-20. Can carry more content (unit
  actions with yields, bonuses, buildings, Python).
* **Heritage** (`HeritageInfos.xml`, 113, all `HERITAGE_FOLKLORE_<ANIMAL>`): permanent player-wide perks "added" by a
  unit whose `Heritage` list names them (the subdued animals in `U_Animals_Subdued_CIV4UnitInfos.xml`, about 100) - effects: `EraCommerceChanges` (centi-commerce per era,
  CvPlayer.cpp 30839-30870), player `PropertyManipulators`; gates: `PrereqTech`, `PrereqOrHeritage`, `bNeedLanguage`;
  units and buildings can require heritages (`PrereqOrHeritage` / `PrereqAndHeritage`); BoolExpr `GOM_HERITAGE`. The AI
  uses heritage units (`CvUnitAI.cpp` 14098, 14384). Saved by remap (REMAPPED_CLASS_TYPE_HERITAGE). New content possible
  in XML, but the effect palette is narrow and the module file must be named exactly `HeritageInfos.xml` (section 1.1).
* **Ideas / idea classes**: dead stub (2 + 2 entries, unused by the DLL). Nothing to carry.
* **Invisibles** (14): kinds of invisibility (submarine, stealth, criminals ...), each with a glyph at character
  8752 + FontButtonIndex (CvGameTextMgr.cpp 34881-34887; row 11 cells 2-15 painted, 16-24 empty). Only useful with new
  stealth units; low value.
* **UnitCombat** (730 core + 338 Cultures): in C2C a unit combat is a generic tag carrying modifiers (free XP from
  buildings and specialists, promotions, property manipulators, game-option gates). The units agent's field; new
  entries are pure XML.
* **Map categories** (17): layer tags on terrains and buildings (`isMapCategory`, section 2.4). New ones only with new
  terrains; JOVIAN is not "Jupiter" (memory). Not content by itself - but see the space gap in 2.4.
* **Bonus classes** (11): resource groups (unique-range, AI). Support only.
* **Categories** (59): grouping tags (`CATEGORY_ASSIGNABLE_SPECIALISTS` ...) for pedia and filters. Support only.
* **Spawn infos** (286): animal / barbarian spawn rules per NPC player (`CvGame::doSpawns` 6079): unit, terrain /
  feature / bonus lists, latitude, start date, prereq / obsolete tech, density limits. Pure XML; could put fauna on
  space terrains, but spawned NPC units in space are a gameplay risk (and a per-turn scan cost) - not researched
  further.
* **Promotion lines** (262 + 72): also used as trait lines (section 4); afflictions under Outbreaks and Afflictions.

---

## 8. Ranking (content value for the player x safety)

| rank | system | value | safety | why |
|---:|---|---|---|---|
| 1 | **Threshold buildings for the existing properties in space** (education / tourism levels, optionally crime / disease / pollution states) and higher Earth rungs (education > 35000, tourism > 3000) | high: every space city of the running game is affected next turn; closes a real gap | medium-high: pure XML, one PropertyInfo merge entry per property; two traps (full list restated, manipulators NOT restated) | 2.4 |
| 2 | **A new city-only property** with its own threshold buildings and sources in buildings / civics / events | high: a visible new system in the city screen and help texts | medium-high: save-safe, generic UI / AI; needs a font glyph (core font files) and `bSourceDrain` 1; untested in game | 2.3 |
| 3 | **New specialists** (2-3 visible, or hidden free ones from buildings) | medium | high: pure XML, remapped saves, dynamic UI grid | 3 |
| 4 | **A round-8 game option** as the on/off switch | enabler | high: pure XML; old save takes `bDefault` | 6 |
| 5 | **Espionage missions** (re-combined effects, late tech) | low-medium | high: pure XML, AI scores them | 5 |
| 6 | Traits (tier-4 rungs) | medium only under Developing Leaders, else zero | risky: reach the running game only with that option | 4 |
| 7 | Heritages | low (narrow effects) | medium: file-name trap | 7 |
| 8 | Spawn infos in space | low | risky (NPC units in space, scan cost) | 7 |

---

## 9. Author checklist / templates

Shared rules: module files in `Assets\Modules\Horizons\`, name ending `_CIV4<Class>.xml` (cut at the last `_civ4`),
header `xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml"` (buildings: `C2C_CIV4BuildingsSchema.xml`;
x-schema files are not validated by the loader, memory `horizons-pack`, but keep the live tag order anyway); texts in
`Assets\XML\GameText\Modules\Horizons`; comment-blank before counting; run `hz_validate.py` on staging.

### 9.1 Threshold rows for an existing property (rank 1)

`Horizons_XX_CIV4PropertyInfos.xml` - ONE merge entry per property, nothing else in it:

```xml
<Civ4PropertyInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">
	<PropertyInfos>
		<PropertyInfo>
			<Type>PROPERTY_TOURISM</Type>
			<PropertyBuildings>
				<!-- ALL 10 live rows copied verbatim from CIV4PropertyInfos.xml (LEVEL_1 .. LEVEL_10) -->
				<PropertyBuilding>
					<BuildingType>BUILDING_TOURISM_LEVEL_1</BuildingType>
					<iMinValue>10</iMinValue>
					<iMaxValue>100000</iMaxValue>
				</PropertyBuilding>
				<!-- ... LEVEL_2 .. LEVEL_10 ... -->
				<PropertyBuilding>
					<BuildingType>BUILDING_HZ_TOURISM_ORBITAL_1</BuildingType>
					<iMinValue>10</iMinValue>
					<iMaxValue>100000</iMaxValue>
				</PropertyBuilding>
			</PropertyBuildings>
			<!-- NO PropertyManipulators (would run twice), NO other tags -->
		</PropertyInfo>
	</PropertyInfos>
</Civ4PropertyInfos>
```

Easy to get wrong: a missing live row removes that level from every city next turn; a restated
`PropertyManipulators` doubles decay / per-citizen sources; `iMaxValue` must stay above any value the city can reach
(crime and pollution use 100000, education 2000000). Education has paired negative rows (`iMinValue -2000000`,
`iMaxValue -X`). The threshold building itself (`Horizons_XX_CIV4BuildingInfos.xml`), copied from
`BUILDING_TOURISM_LEVEL_1` (SpecialBuildings_CIV4BuildingInfos.xml):

```xml
<BuildingInfo>
	<Type>BUILDING_HZ_TOURISM_ORBITAL_1</Type>
	<MapCategoryTypes>
		<MapCategoryType>MAPCATEGORY_CISLUNAR</MapCategoryType>
		<MapCategoryType>MAPCATEGORY_LUNAR</MapCategoryType>
		<MapCategoryType>MAPCATEGORY_MARTIAN</MapCategoryType>
		<MapCategoryType>MAPCATEGORY_VENUSIAN</MapCategoryType>
		<MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM</MapCategoryType>
		<MapCategoryType>MAPCATEGORY_TITANIC</MapCategoryType>
	</MapCategoryTypes>
	<Description>TXT_KEY_BUILDING_HZ_TOURISM_ORBITAL_1</Description>
	<Civilopedia>TXT_KEY_BUILDING_TOURISM_PEDIA</Civilopedia>
	<PrereqTech>TECH_...</PrereqTech>           <!-- enabled tech; canConstruct is asked every turn -->
	<iHappiness>1</iHappiness>
	<CommerceChanges><iCommerce>10</iCommerce><iCommerce>0</iCommerce><iCommerce>10</iCommerce></CommerceChanges>
	<iConquestProb>100</iConquestProb>
	<bNukeImmune>1</bNukeImmune>
	<ArtDefineTag>ART_DEF_BUILDING_PROPERTYTOURISM</ArtDefineTag>
</BuildingInfo>
```

No `iCost` (never buildable by hand); map categories are OR-ed against the city plot's terrain categories (check the
real space-city terrains first, test T1); per-citizen effects (`YieldPerPopChanges` etc., memory
`c2c-megacity-engine-facts`) scale with megacities.

### 9.2 A new city-only property (rank 2) - complete small example

```xml
<Civ4PropertyInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">
	<PropertyInfos>
		<PropertyInfo>
			<Type>PROPERTY_HZ_PRESTIGE</Type>
			<Description>TXT_KEY_PROPERTY_HZ_PRESTIGE</Description>
			<ValueDisplayText>TXT_KEY_PROPERTY_HZ_PRESTIGE_DISPLAY</ValueDisplayText>
			<ChangeDisplayText>TXT_KEY_PROPERTY_HZ_PRESTIGE_CHANGE</ChangeDisplayText>
			<ChangeAllCitiesDisplayText>TXT_KEY_PROPERTY_HZ_PRESTIGE_CHANGE_ALL_CITIES</ChangeAllCitiesDisplayText>
			<PrereqMinDisplayText>TXT_KEY_PROPERTY_HZ_PRESTIGE_PREREQ_MIN</PrereqMinDisplayText>
			<PrereqMaxDisplayText>TXT_KEY_PROPERTY_HZ_PRESTIGE_PREREQ_MAX</PrereqMaxDisplayText>
			<bSourceDrain>1</bSourceDrain>            <!-- REQUIRED for a source-fed property (2.2) -->
			<iAIWeight>50</iAIWeight>                 <!-- >0 = good; the AI's only knowledge of it -->
			<AIScaleType>AISCALE_CITY</AIScaleType>
			<iOperationalRangeMin>0</iOperationalRangeMin>
			<iOperationalRangeMax>5000</iOperationalRangeMax>  <!-- AI normalization only, no clamp -->
			<FontButtonIndex>9</FontButtonIndex>      <!-- painted, unused cell (2.3) or a new cell 16-24 -->
			<PropertyManipulators>
				<PropertySource>
					<PropertySourceType>PROPERTYSOURCE_DECAY</PropertySourceType>
					<PropertyType>PROPERTY_HZ_PRESTIGE</PropertyType>
					<GameObjectType>GAMEOBJECT_CITY</GameObjectType>   <!-- never omit: unset = every object incl. plots -->
					<iPercent>5</iPercent>
				</PropertySource>
			</PropertyManipulators>
			<PropertyBuildings>
				<PropertyBuilding>
					<BuildingType>BUILDING_HZ_PRESTIGE_1</BuildingType>
					<iMinValue>100</iMinValue>
					<iMaxValue>2000000</iMaxValue>
				</PropertyBuilding>
				<PropertyBuilding>
					<BuildingType>BUILDING_HZ_PRESTIGE_2</BuildingType>
					<iMinValue>500</iMinValue>
					<iMaxValue>2000000</iMaxValue>
				</PropertyBuilding>
			</PropertyBuildings>
		</PropertyInfo>
	</PropertyInfos>
</Civ4PropertyInfos>
```

Sources then go on buildings / civics / wonders exactly like live ones:
`<PropertyManipulators><PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>PROPERTY_HZ_PRESTIGE</PropertyType><iAmountPerTurn>5</iAmountPerTurn></PropertySource></PropertyManipulators>`
(no GameObjectType inside a building = the city itself), or per citizen with the `Mult ATTRIBUTE_POPULATION` form.
Equilibrium = sources x 100 / decay percent (5 %: +5 a turn settles at 100). Threshold buildings: 9.1 pattern
(decide Earth and / or space map categories). Text keys: `PrereqMin/MaxDisplayText` take `%D1`
(CvProperties.cpp 505, 519). Checklist: glyph cell decided and, if new, patched in BOTH `GameFont.tga` and
`GameFont_75.tga` with backups; no propagators (cost); no property sources on mass specialists; the Domestic Advisor's
default page will not show it (optional Python line in CvDomesticAdvisor.py 1527-1539).

### 9.3 A new specialist (rank 3) - copied from SPECIALIST_DOCTOR

```xml
<Civ4SpecialistInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">
	<SpecialistInfos>
		<SpecialistInfo>
			<Type>SPECIALIST_HZ_X</Type>
			<Description>TXT_KEY_SPECIALIST_HZ_X</Description>
			<Civilopedia>TXT_KEY_SPECIALIST_HZ_X_PEDIA</Civilopedia>
			<Texture>Art/Interface/Buttons/Specialists/hz_x.dds</Texture>
			<bVisible>1</bVisible>                     <!-- 0 = only as free specialist from buildings -->
			<Categories>
				<Category>CATEGORY_ASSIGNABLE_SPECIALISTS</Category>
			</Categories>
			<GreatPeopleUnitType>UNIT_GREAT_ENGINEER</GreatPeopleUnitType>
			<iGreatPeopleRateChange>3</iGreatPeopleRateChange>
			<Yields><iYield>0</iYield><iYield>1</iYield><iYield>0</iYield></Yields>
			<Commerces><iCommerce>0</iCommerce><iCommerce>2</iCommerce><iCommerce>0</iCommerce><iCommerce>0</iCommerce></Commerces>
			<Button>Art/Interface/Buttons/Specialists/hz_x.dds</Button>
		</SpecialistInfo>
	</SpecialistInfos>
</Civ4SpecialistInfos>
```

Slots: new buildings with `<SpecialistCounts><SpecialistCount><SpecialistType>SPECIALIST_HZ_X</SpecialistType><iSpecialistCount>2</iSpecialistCount></SpecialistCount></SpecialistCounts>`
(tag names as in live `Regular_CIV4BuildingInfos.xml`; free ones: `<FreeSpecialistCounts><FreeSpecialistCount><SpecialistType>..</SpecialistType><iFreeSpecialistCount>1</iFreeSpecialistCount>`),
or a new civic's `SpecialistValids` (`<SpecialistValid><SpecialistType>..</SpecialistType><bValid>1</bValid>`). Never
a merge entry on a live civic. Balance against the Engineer (2 hammers + 3 GP points) - the governor takes whichever
plain yield is larger.

### 9.4 A round-8 game option (rank 4)

```xml
<Civ4GameOptionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">
	<GameOptionInfos>
		<GameOptionInfo>
			<Type>GAMEOPTION_HZ_ROUND8</Type>
			<Description>TXT_KEY_GAMEOPTION_HZ_ROUND8</Description>
			<Help>TXT_KEY_GAMEOPTION_HZ_ROUND8_HELP</Help>
			<bDefault>1</bDefault>      <!-- what an OLD save gets -->
			<bVisible>1</bVisible>
		</GameOptionInfo>
	</GameOptionInfos>
</Civ4GameOptionInfos>
```

Gate content with `<PrereqGameOption>GAMEOPTION_HZ_ROUND8</PrereqGameOption>` (buildings, units, techs, events),
`<OnGameOptions><OnGameOption>...` (event triggers, promotions, traits), or `<Has><GOMType>GOM_OPTION</GOMType><ID>GAMEOPTION_HZ_ROUND8</ID></Has>`
in any BoolExpr. Python: `CyGame().isOption(CyGlobalContext().getInfoTypeForString("GAMEOPTION_HZ_ROUND8"))`. A
mid-game switch needs Python (`CyGame().setOption`, A New Dawn pattern) and is only fully applied after a reload.

### 9.5 An espionage mission (rank 5) - copy a live entry and change numbers

Copy `ESPIONAGEMISSION_DESTROY_PRODUCTION` (all 31 base fields; the 9 advanced ones add `PrereqGameOption`,
`bNuke`, `bRevolt`, `bDisablePower`, `iWarWearinessCounter` - write every field the live entries write), give it a
new `Type`, `Description`, a Stellar `TechPrereq`, `iCost`, `iDifficultyMod` and the effect magnitude. Only the listed
effects exist (5.2).

---

## 10. Tests needed in the game

| id | what to do | what to look at |
|---|---|---|
| T1 | In the player's save, open a space city (orbital, lunar, Martian) | its crime / disease / pollution / education / tourism values in the city-screen property table, and that NO crime / disease / pollution / education / tourism building is in its building list (confirms 2.4); note the terrain under the city (its map categories for 9.1) |
| T2 | Read the save's game options (`CyGame().isOption(i)` for all 95) | Developing Leaders, Complex Traits, Advanced Espionage, Outbreaks and Afflictions - decides sections 4 and 5 and whether disease thresholds run at all |
| T3 | Load a game with a test module property (9.2) and a glyph index | property row in the city table with glyph and name, building help line "glyph: +5 per turn", threshold building appears at the value, old save loads, recalculation keeps the value (`bSourceDrain` 1) |
| T4 | A test merge entry for PROPERTY_TOURISM with one extra row | all 10 live levels still granted in an Earth city; decay unchanged (no doubled manipulators): same tourism change per turn as before |
| T5 | Two new visible specialists at the player's screen resolution | the citizen button grid (rows, overlap with the property table), governor assignment in a megacity |
| T6 | A module game option with `bDefault` 1 | listed on the Custom Game screen; in an old save `isOption` returns True |
| T7 | A new espionage mission | listed in the spy's mission popup and the Espionage Advisor; AI spies use it (log or watch) |


