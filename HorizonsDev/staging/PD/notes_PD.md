# Batch PD - notes on the Solar System guide (12 Civilopedia pages, 30 hints)

Author: author-PD. State: revision 3, built 2026-11-10 22:51 and installed into the mod by the coordinator a few minutes
later (the three installed files are byte-identical to the ones here). Nothing was run in the game; every statement was read
in the mod's XML, in the map script that ships, or in the DLL source, and is re-read by a checker that can be re-run at any
time.

## 1. Files, and how to rebuild them

| file | content |
|---|---|
| `Modules\Horizons\Horizons_PD_CIV4NewConceptInfos.xml` | 12 `NewConceptInfo` entries, Types `CONCEPT_HZ_SOL_*` |
| `Modules\Horizons\Horizons_PD_CIV4Hints.xml` | 30 `HintInfo` entries, `TXT_KEY_HZ_HINT_1` .. `_30` |
| `XML\GameText\Modules\Horizons\Horizons_PD_CIV4GameText.xml` | 54 keys: 12 titles, 12 page bodies, 30 hints |
| `_work\pd_build.py` | the only source of the texts; writes the three XML files |
| `_work\pd_check.py` | re-verifies links, markup and word counts and re-reads every quoted fact from the live XML, the map script and the DLL source (2,610 assertions) |
| `_work\pd_lib.py`, `pd_q.py`, `pd_bonus.py`, `pd_sources.py`, `pd_render.py` | research helpers (building query, bonus providers, link sources, plain-text rendering) |
| `_work\review\` | the independent fact check (`FACTCHECK_REPORT.md`, its scripts and outputs), the revision scripts and backups of earlier revisions |

    cd staging\PD\_work
    python pd_build.py      (regenerates the three XML files; prints word counts)
    python pd_check.py      (last run, against the mod with the pack installed: assertions passed: 2610   FAILED: 0; 256 links)
    python ..\..\..\tools\hz_validate.py ..\..\PD     (last run: ERRORS: 0   WARNINGS: 0, 3 files, 54 text keys)

The three XML files are generated. A hand edit is lost at the next build; change `pd_build.py` instead.

Page Types and titles (the title prefix makes them sort in reading order, after every existing C2C concept, whose titles start
with a digit):

| Type | title | words |
|---|---|---|
| CONCEPT_HZ_SOL_OVERVIEW | Sol 01 - The Road to the Dyson Swarm | 266 |
| CONCEPT_HZ_SOL_VICTORY | Sol 02 - The Dyson Swarm Victory | 347 |
| CONCEPT_HZ_SOL_CITIES | Sol 03 - Space Cities and Colony Cores | 343 |
| CONCEPT_HZ_SOL_FOOD | Sol 04 - Feeding a Space City | 276 |
| CONCEPT_HZ_SOL_INDUSTRY | Sol 05 - Industry Off-Earth | 270 |
| CONCEPT_HZ_SOL_CISLUNAR_LUNA | Sol 06 - Cislunar Space and Luna | 280 |
| CONCEPT_HZ_SOL_MARS_VENUS | Sol 07 - Mars and Venus | 242 |
| CONCEPT_HZ_SOL_BELT_JUPITER | Sol 08 - Mercury, the Belt and Jupiter | 278 |
| CONCEPT_HZ_SOL_TITAN_OUTER | Sol 09 - Titan and the Outer System | 312 |
| CONCEPT_HZ_SOL_RESEARCH | Sol 10 - Research and the Swarm Economy | 304 |
| CONCEPT_HZ_SOL_WONDERS_CIVICS | Sol 11 - Wonders and Civics of the Stellar Era | 287 |
| CONCEPT_HZ_SOL_MAP | Sol 12 - The Sol Map | 348 |

Word counts ignore markup; counting each yield icon as a word adds at most five.

**Appending a page.** The next free title is "Sol 13 - ...", Type `CONCEPT_HZ_SOL_<NAME>` (no STRATEGY or SHORTCUTS in it), keys
`TXT_KEY_CONCEPT_HZ_SOL_<NAME>` and `..._PEDIA`. The coordinator's catalogue pages ("Horizons 1" to "Horizons 7", batch XX)
sort before "Sol" and link to `CONCEPT_HZ_SOL_OVERVIEW` and `CONCEPT_HZ_SOL_MAP`, so those two Types must keep their names.
Sol 01 ends with a list of pages 02 to 12; a thirteenth page needs one more entry there.

## 2. What the text depends on

1. **The installer's megastructure fix.** Sol 02 and hint 6 say the Coordinator needs five McKendree Cylinders "whatever the
   size of the map" and the Dyson Sphere three. Both counts scaled with world size (2, 2, 3, 5, 7, 9, 11, 13 from Duel to
   Gigantic for the Coordinator) in the XML as it was before the pack. `tools\integrate.py install` adds
   `bForceNoPrereqScaling` to BUILDING_DYSON_SWARM_COORDINATOR and BUILDING_SOLAR_DYSON_SPHERE (`SCALING_FIXES`); the tag is in
   the installed XML now, and an uninstall removes it again (and the guide with it). The checker accepts either the tag in
   the XML or that entry in `integrate.py`.
2. **The map script.** Sol 12, the last paragraph of Sol 09, the orbit sentences in Sol 06 and hints 16 and 29 describe
   `final\PrivateMaps\C2C_Sol.py` (byte-identical to `mapfix\v2\C2C_Sol.py` of 22:23 and to the script now installed in
   `PrivateMaps`). If that script is changed or replaced, those texts must be re-checked. The checker looks for the script
   in `final\PrivateMaps`, then `mapfix\v2`, then the mod, and prints which one it used.
3. **The Ascension Gate.** Sol 12 says the Scientific victory cannot be won. That is true of the live XML (section 7, item 1).
   If the coordinator repairs or hides the gate, that clause has to follow.
4. **The DLL snapshots.** Rules not visible in XML were read in `mapfix\c2c_src\at_2024_09\*.cpp` (the date of the installed
   DLL) and `dllsrc\*.cpp`. They agree wherever used, but they are source, not the installed binary.
5. **Numbers that a later balance pass may change.** The guide quotes these values from the XML, and the checker fails as soon
   as one of them moves, naming the value: Kardashev Ascension 6,000,000 and "more than thirty times" (Sol 10, hint 10; the
   coordinator has suggested lowering this cost); Coordinator 160,000 production and population 100 (Sol 02, Sol 10, hint
   5); five and three McKendree Cylinders (Sol 02, Sol 08, hint 6); the food ladder 600 / 375 / 625 / 1,500 / 3,000 / 7,500
   and "about 15,800" (Sol 04, hint 9); Collector 2,000, Relay 3,000 and 50 percent, Dyson Sphere 25,000 / 1,000 / 100,
   Matrioshka Brain 50,000 (Sol 10, hints 12 and 13); the chain percentages 100 / 200 / 300 and the lunar 200 / 300 (Sol 05,
   Sol 06, hint 21); Jovian Magnetosphere Power Plant 500 and Grand Unified Accelerator 1,000 (Sol 11); two trade routes
   for the Clarke Ring and Kraken Mare Port (Sol 09, Sol 11, hint 27).

## 3. Rules taken from the DLL source

| rule | where |
|---|---|
| A percentage yield modifier multiplies plot, trade and free yields only; a building's flat yield is added afterwards. Building commerce (research, gold) is part of the base and is multiplied. | `CvCity::getYieldRate100`, `changeBuildingExtraYield100` |
| Building `TechYieldChanges` are stored in hundredths (the food ladder values in the XML are 100 times the food shown). | `CvBuildingInfo`, `CvCity` |
| Food eaten: per citizen x100 = 400 + (population x100 - 200) x 20 / 100, from FOOD_CONSUMPTION_PER_POPULATION 4 and ..._PERCENT 20. Size 50 eats 680, size 100 eats 2,360, size 200 eats 8,720. | `CvCity::getFoodConsumedByPopulation`; `GlobalDefines.xml`, `A_New_Dawn_GlobalDefines.xml` |
| `bAutoBuild` buildings are granted when the city could construct them, so the owner needs the technology. | `CvCity::doAutobuild` |
| `PrereqAmountBuildings` counts scale with `WorldInfo.iBuildingPrereqModifier` unless `bForceNoPrereqScaling` is set or the prerequisite is a limited wonder; never less than 1. | `CvPlayer::getBuildingPrereqBuilding` |
| `PrereqOrTerrain` is satisfied by a plot the city owns inside its own work area. | `CvCity::isValidTerrainForBuildings` |
| A building is allowed where its map categories and the plot's share one. | `isMapCategory` |
| A city holds only as many World Wonders (and National Wonders) as its culture level allows, unless GAMEOPTION_NO_WONDER_LIMIT or One City Challenge. | `CvCity::isWorldWondersMaxed`, `canConstructInternal`; `CIV4CultureLevelInfo.xml` |
| Hurry cost is multiplied by (100 + `iHurryCostModifier`) / 100. | `CvCity::getHurryCostModifier` |
| A building with `VictoryPrereq` cannot be built unless that victory is enabled; `VictoryThresholds` decide building victories. | `CvPlayer::canConstructInternal`, `CvGame::testVictory` |
| With Mastery (the victory with `bTotalVictory`) enabled, all other winners are discarded. | `CvGame::testVictory` ("no winners today by usual means") |
| A turn limit exists only when Time (`bEndScore`) or Mastery is enabled; at the limit the top score wins the Time victory. | `CvGame::init`, `CvGame::testVictory` |
| Units need a matching map category to enter a plot; impassable terrain stops units without `bCanMoveImpassable`; water stops land units without `bCanMoveAllTerrain`. | `CvUnit::canEnterPlot` |
| A city can be founded where the terrain has `bFound`, or `bFoundCoast` beside water, or `bFoundFreshWater` beside fresh water. | `CvPlayer::canFound` |
| Negative building gold counts as maintenance (TREAT_NEGATIVE_GOLD_AS_MAINTENANCE 1). | `A_New_Dawn_GlobalDefines.xml` |

## 4. Page by page: what was verified, and where

File abbreviations: **P2K-B** = `Assets\Modules\Pepper2000\P2K_CIV4BuildingInfos.xml`; **P2K-U**, **P2K-I**, **P2K-T**, **P2K-F**,
**P2K-M** = the same folder's UnitInfos, ImprovementInfos, TerrainInfos, FeatureInfos, MissionInfos; **FBn** =
`Assets\Modules\FutureBuildings\FutureBuildingsN_CIV4BuildingInfos.xml`; **TECH** = `Assets\XML\Technologies\CIV4TechInfos.xml`;
**CIVIC** = `Assets\XML\Civilizations\CIV4CivicInfos.xml`; **VICT**, **WORLD**, **PROJ**, **CULT** =
`Assets\XML\GameInfo\CIV4VictoryInfo.xml`, `CIV4WorldInfo.xml`, `CIV4ProjectInfo.xml`, `CIV4CultureLevelInfo.xml`; **MAP** = the
map script named in section 2. Types are written without their BUILDING_, TECH_, UNIT_, IMPROVEMENT_, CIVIC_ prefix where the
file makes the kind clear. Every link target was checked to exist, to be live (enabled technology) and, for buildings, to be
buildable or auto-built; `python _work\pd_sources.py` prints each page's link targets with the file that defines them.

### Sol 01 - The Road to the Dyson Swarm
- The tree ends in the Stellar era: TECH, no enabled technology in C2C_ERA_COSMIC, _TRANSCENDENT or _FUTURE; era name
  "Stellar" is TXT_KEY_ERA_GALACTIC. KARDASHEV_ASCENSION is in the last enabled column (iGridX 137).
- Eras of the opening technologies (TECH, `Era`): ADVANCED_ENVIRONMENTAL_SYSTEMS, LUNAR_COLONIZATION, PLANETARY_COLONIZATION
  are Nanotech; DEEP_SPACE_COLONIES, ABYSS_COLONIZATION, ORBITAL_MEGASTRUCTURES are Transhuman.
- What each opens: `PrereqTech` of the six colony cores (P2K-B SPACE_COLONY_*) and of the settlers (P2K-U).
- Kardashev is "by far the most expensive": TECH `iCost` 6,000,000 against 186,934 for the dearest other Stellar technology.
- Coordinator in the Dyson Sphere city: P2K-B DYSON_SWARM_COORDINATOR `PrereqInCityBuildings` SOLAR_DYSON_SPHERE.
- Space Race can be won a whole era earlier: PROJ, every PROJECT_SS_* has `VictoryPrereq` VICTORY_SPACE_RACE and an enabled
  Transhuman `TechPrereq` (iGridX 118 to 122).
- The Sol map: MAP (all starts on Earth, `findStartingPlot` uses the Earth start zone).

### Sol 02 - The Dyson Swarm Victory
- P2K-B DYSON_SWARM_COORDINATOR: `VictoryPrereq` VICTORY_DYSON_SWARM, `VictoryThresholds` 1, `PrereqTech`
  KARDASHEV_ASCENSION, `iCost` 160000, `iHurryCostModifier` 10000, `iPrereqPopulation` 100, `PrereqInCityBuildings`
  SOLAR_DYSON_SPHERE, `PrereqAmountBuildings` SOLAR_MATRIOSHKA_BRAIN 1 and DEEP_SPACE_MCKENDREE_CYLINDER 5, category
  SOLAR_SYSTEM, `iMaxGlobalInstances` 1.
- Mastery overrides: VICT VICTORY_TOTAL `bTotalVictory` 1 (text "Mastery"), DLL rule in section 3.
- P2K-B CISLUNAR_ECONOMY: National Wonder (`iMaxPlayerInstances` 1), category EARTH, `FreeBuilding` EFFECT_CISLUNAR_ECONOMY,
  `PrereqAmountBuildings` include several SPACE_COLONY_CISLUNAR and SPACE_COLONY_LUNAR_BASE plus Earth and lunar buildings
  (Commercial Spaceports, Maglev Launchers, Solar Power Satellites, Asteroid Mine, Cislunar Factory, Lunar Space Port, Lunar
  Assembly Plant). The page says "a list ... read its entry early" instead of printing the list.
- Ladder (P2K-B): DEEP_SPACE_ONEILL_CYLINDER (ORBITAL_MEGASTRUCTURES; in city EFFECT_CISLUNAR_ECONOMY and
  SPACE_COLONY_DEEP_SPACE; no resource), DEEP_SPACE_BISHOP_RING (COLONY_ARCOLOGY; in city the O'Neill; `Bonus`
  BONUS_NANOTUBES plus a `ConstructCondition` on three manufactured bonuses), DEEP_SPACE_MCKENDREE_CYLINDER
  (PLANET_ENGINEERING; in city the Bishop Ring; `Bonus` BONUS_NANOMORPHIC_HABITATS and `PrereqBonuses`
  BONUS_ADVANCED_REPLICATORS). All three are SOLAR_SYSTEM only. "Mostly from other deep-space buildings": every one of the
  six bonuses has a live SOLAR_SYSTEM maker, and five have no other (Nanotubes also come from Earth buildings and
  VENUS_CARBONWORKS).
- SOLAR_DYSON_SPHERE: World Wonder, ASTROENGINEERING, in city Bishop Ring, 3 McKendree. SOLAR_MATRIOSHKA_BRAIN: World Wonder,
  STELLAR_COMPUTING, in city McKendree, `PrereqAmountBuildings` SOLAR_DYSON_SPHERE 1.
- "One cylinder per city": the cylinders are ordinary buildings, so a city holds one of each.
- Wonder slots: CULT `iMaxWorldWonders` 1 (None, Poor), 2 (Fledgling, Developing), 4 (Refined); game option text
  "Disable - Wonder Limits" (TXT_KEY_GAMEOPTION_NO_WONDER_LIMIT); Sphere, Brain and Coordinator have no `bNoLimit`.
- "It can be conquered": SOLAR_DYSON_SPHERE `iConquestProb` 100.

### Sol 03 - Space Cities and Colony Cores
- No food, no production: P2K-T, `Yields` of all 37 space terrains the map script names are 0 food and 0 production.
- "Almost every Earth building may exist only on Earth plots": more than 99 percent of live buildings that list
  MAPCATEGORY_EARTH list nothing else.
- Every body and every kind of open space has `bFound` 1 in P2K-T (Mercury, asteroid surface, the four giants, all their
  moons, Kuiper belt objects, Titan, the three open-space terrains); the Sun has not and is impassable.
- Plot kinds: `Assets\XML\Terrain\CIV4MapCategoryInfos.xml` and the TXT_KEY_MAPCATEGORY_* texts (Cislunar, Lunar, Martian,
  Venusian, Jovian, Titanic, Solar System). P2K-T `MapCategoryTypes`: MERCURY, ASTEROID_SURFACE, JUPITER, IO, EUROPA,
  GANYMEDE, CALLISTO, SATURN, ENCELADUS, URANUS, UMBRIEL, NEPTUNE, TRITON and KUIPER_BELT_OBJECT are JOVIAN and SOLAR_SYSTEM;
  TITAN is TITANIC only; INNER_SOLAR_SYSTEM, OUTER_SOLAR_SYSTEM and TRANSNEPTUNIAN_SPACE are SOLAR_SYSTEM only.
- Settlers (P2K-U): CISLUNARSETTLER `PrereqOrBuildings` CISLUNAR_FACTORY or SPACE_STATION (an EARTH building in
  `Regular_CIV4BuildingInfos.xml`); LUNARSETTLER and PLANETARYSETTLER the same plus `BonusType` BONUS_ROCKET_FUEL;
  ONEILLSETTLER ("Deep Space Settler") `PrereqOrBuildings` CISLUNAR_SPACEPORT or DEEP_SPACE_DOCKING_BAY, its Land outcome
  tests only `canFound`; MARSSETTLER and VENUS_SETTLER `PrereqAndBuildings` MARTIAN_FACTORY / VENUS_CARBONWORKS, `bFound` 1.
- The Land button: the first four settlers have `bFound` 0 and an `Actions` entry with MISSION_PLANET_LAND; P2K-M
  MISSION_PLANET_LAND `Description` text is "Land".
- Cores (P2K-B SPACE_COLONY_CISLUNAR, _LUNAR_BASE, _MARTIAN, _VENUS, _TITAN_BASE, _DEEP_SPACE): `bAutoBuild` 1, one map
  category each, `PrereqTech` as in Sol 01. Production in `YieldChanges` for five of six (Lunar Base has none), research in
  `CommerceChanges` for five of six (Deep Space has none): hence "most". 10 to 14 distinct technologies in each core's
  `TechYieldChanges`, `TechHappinessChanges` and `TechHealthChanges`. Gold: Lunar Base -1000, Martian and Venus -50,
  Cislunar -20, Titan Base -10, Deep Space none ("most cores"). Martian core `iHealth` -30. 114 live buildings require a
  core in the city.

### Sol 04 - Feeding a Space City
- Ladder totals per core 15,775 to 15,800 ("about 15,800"). Nanotech: VERTICAL_FARMING 250 and ACCELERATED_GERMINATION 350 on
  the cislunar, lunar, Martian and Venus cores (the cislunar core has 9 more at Augmented Consumables). Transhuman: 2,175 to
  2,800 from four or five technologies ("roughly 2,200 to 2,800"). Stellar: COLONY_ARCOLOGY 375, ECOSYNTHESIS 625,
  STAR_LIFTING 1,500, STELLAR_ENGINE 3,000, KARDASHEV_ASCENSION 7,500 on all six = 13,000, more than four fifths.
- The same Stellar technologies appear in every core's happiness and health ladders (totals 315 and 360; not quoted).
- Consumption: section 3; twice the population eats 3.5 times (50 to 100) to 3.7 times (100 to 200) as much.
- Food buildings (flat food in `YieldChanges`): P2K-B CISLUNAR_ENHANCED_ALGAE_FARM, LUNAR_GREENHOUSE_COMPLEX, VENUS_AGRODOME,
  TITAN_BIOFACTORY, DEEP_SPACE_FARM; FB6 FB6_STACKED_HYDROPONIC_TIERS (all seven space categories). Five of the six have
  `TechYieldChanges` ("most of them").
- Improvements (P2K-I): COLONY_HYDROPONICS (lunar and Martian terrains, 12 technology steps), MARTIAN_FARM,
  VENUS_AERIAL_FARM, PARATERRAFORMED_ASTEROID, each with food in `TechYieldChanges`. The best fully upgraded food
  improvement on Sol-map terrain gives 35 food; a citizen of a size-100 city eats 23.6.
- Percentage food: section 3.

### Sol 05 - Industry Off-Earth
- Hurry: `iHurryCostModifier` 10000 on 652 of the 666 buildable space-only buildings (pack installed) and on all six
  settlers; most Earth buildings carry 100 or nothing, so the ratio is 50.5 or 101 ("dozens of times ... up to a hundred").
- Improvements and their terrains (P2K-I `TerrainMakesValids`): COLONY_MANUFACTORY and COLONY_SOLAR_ARRAY (lunar mare,
  Martian plains), LUNAR_MINE (lunar highland), MARTIAN_MINE (Martian rocky), SPACE_SOLAR_ARRAY (cislunar space),
  SOLAR_CONCENTRATOR (inner and outer Solar System), ARCOLOGY_MOON, MERCURY_SOLAR_ARRAY (Mercury), JOVIAN_SCOOP (Jupiter,
  Saturn, Uranus, Neptune), SUN_SCOOP (the Sun only; `PrereqTech` STAR_LIFTING). All ten have `TechYieldChanges`.
- Workers (P2K-U `Builds`): CONSTRUCTION_SHIP (manufactory, solar array, hydroponics, Martian mine), LUNAR_WORKER (lunar
  mine), MARTIAN_WORKER (Martian mine), MAGSAIL_WORKER and NANOWORKER (space solar array, concentrator, arcology moon,
  Mercury array, Jovian scoop, floating city, Jovian lunar base, paraterraformed asteroid, Sun scoop).
- Chains (FB7, `YieldModifiers` production 100 / 200 / 300, each step requires the one before, third has `bPrereqPower`):
  cislunar FB7_CISLUNAR_MELT_FOUNDRY, _HULL_YARDS, _ALLOY_MEGAWORKS; Mars FB7_MARTIAN_ELECTROWINNING,
  _FABRICATION_COMPLEX, _CRUSTAL_MEGAWORKS; Venus FB7_VENUS_SOLAR_CRACKING, _ACID_REACTOR_HALLS,
  _DEEP_ATMOSPHERE_REFINERY; Titan FB7_TITAN_FEEDSTOCK_REFINERY, _POLYMER_COMBINE, _CARBON_MEGAWORKS; deep space two
  chains (Sol 08).
- Luna: P2K-B LUNAR_ROCK_QUARRY 200 and LUNAR_CONCRETE_MILL 300 percent.

### Sol 06 - Cislunar Space and Luna
- Research (P2K-B `CommerceChanges`): CISLUNAR_LABS 400, CISLUNAR_TELESCOPE 600, CISLUNAR_BIG_BANG_OBSERVATORY 1,000,
  CISLUNAR_PARTICLE_ACCELERATOR 1,600 ("several thousand between them").
- CISLUNAR_SOLAR_ARRAY: `bPower` 1 and listed in SWARM_COLLECTOR `PrereqOrBuildings`. CISLUNAR_ONEILL_CYLINDER
  `iWorkableRadius` 3. CONSTRUCTION_SHIP needs SPACE_COLONY_CISLUNAR in its city; ONEILLSETTLER accepts CISLUNAR_SPACEPORT.
- Leaving Earth: P2K-T TERRAIN_ORBIT `bImpassable` 1; MAP puts a ring of it between the ocean rim and cislunar space; the
  Cislunar, Lunar, Planetary and Deep Space Settlers, the Construction Ship and the Solar Sail, Magsail and Nano workers
  are DOMAIN_LAND with `bCanMoveAllTerrain` 1, `bCanMoveImpassable` 1 and map categories that include EARTH and CISLUNAR.
- Classes and categories of the named wonders: FB10_SKYHOOK_TERMINUS, FB10_CLARKE_ORBITAL_RING, L5_COLONY (cislunar World
  Wonders); FB10_HALO_ORBIT_OBSERVATORY, FB10_VAN_ALLEN_SANCTUARY (cislunar National Wonders); LUNAR_SOLAR_ARRAY, LUNA_RING,
  TERRAFORMED_LUNA (lunar World Wonders); FB6_LUNAR_MASS_DRIVER_GRID (lunar National Wonder, `iGlobalTradeRoutes` 1).
- Lunar Base: `ExtraFreeBonuses` BONUS_MOON_ROCKS, `SpecialistCounts` SPECIALIST_SCIENTIST, gold -1000.
- LUNAR_ROCK_QUARRY / LUNAR_CONCRETE_MILL: `iCost` at most 100, `iMilitaryProductionModifier` -200 / -300;
  FB7_LUNAR_CRATER_MEGAFOUNDRY 40 and FB7_LUNAR_CASTING_HALLS 60 percent (not quoted).
- LUNAR_GREENHOUSE_COMPLEX requires LUNAR_HYDROPONICS_FARM. LUNAR_SOLAR_ARRAY is the only LUNAR building in the Collector's
  list.

### Sol 07 - Mars and Venus
- PLANETARYSETTLER `PrereqTech` PLANETARY_COLONIZATION; MARSSETTLER / MARTIAN_WORKER need MARTIAN_FACTORY, VENUS_SETTLER /
  VENUS_WORKER need VENUS_CARBONWORKS.
- Founding terrains: P2K-T `bFound` 1 on MARTIAN_BARREN, _PLAINS, _ROCKY, _PERMAFROST; MARTIAN_ICE, _DESERT and _DUNES have
  only `bFoundCoast` / `bFoundFreshWater`, and MAP leaves no water or river on Mars.
- FB4 FB4_CHRYSE_AQUIFER_BORE, FB4_MARTIAN_AEROPONIC_TERRACE, FB4_PERCHLORATE_REMEDIATION_WORKS,
  FB4_MARTIAN_MICROBIOME_VATS: MARTIAN, at least 10 flat food each.
- City ladder (P2K-B): MARTIAN_CITY, _METROPOLIS, _MEGACITY, _ARCOLOGY each require the one before and add research and
  culture.
- Wonders: PHOBOS_INDUSTRIAL_COMPLEX, RING_OF_MARS, TERRAFORMED_MARS, TERRAFORMED_VENUS, ARTIFICIAL_VENUS_ROTATION (World
  Wonders); FB6_MARTIAN_ECOPOIESIS_BUREAU `iGlobalHealth` 2, FB6_VENUSIAN_AEROSTAT_CAPITOL `iGlobalHappiness` 2 (National).
- VENUS_CARBONWORKS `ExtraFreeBonuses` BONUS_NANOTUBES. Power: VENUS_VERTICAL_WIND_FARM, FB4_SUPERROTATION_WIND_FARM,
  VENUS_FUSION_PLANT (`bPower`). VENUS_SURFACE_PROBE at least 1,000 research.
- "Venusian colonies begin in the clouds; surface cities and factories come later": the core is at column 102; the
  cloud-level buildings FB4_VENUS_AEROSOL_SEPARATOR, FB4_AEROSTAT_ENVELOPE_WORKS and FB4_CLOUDPORT_FERRY_TERMINUS follow at
  103 to 108; VENUS_SURFACE_CITY and VENUS_SURFACE_FACTORY are Transhuman (column 115). A reading of names and technology
  columns, not of a tag.

### Sol 08 - Mercury, the Belt and Jupiter
- One settler and one core for deep space: ONEILLSETTLER, SPACE_COLONY_DEEP_SPACE (SOLAR_SYSTEM).
- SOLAR_SYSTEM buildings with a terrain gate (`PrereqOrTerrain`): FB4_MERCURY_PHOTOVOLTAIC_BARRENS, MERCURY_COLONY,
  MERCURY_ANTIMATTER_FACTORY (Mercury; the factory is a World Wonder); FB4_RUBBLE_PILE_SWARM_MINERS,
  ASTEROID_EPITAXY_FACTORY (asteroid surface); JOVIAN_MAGNETOSPHERE_POWER_PLANT, JOVIAN_CORE_PROBE (Jupiter; World Wonders).
  FB6_BELT_LOGISTICS_DIRECTORATE is a SOLAR_SYSTEM National Wonder without a terrain gate; the page lists it under the Belt
  by theme and claims no requirement for it.
- JOVIAN-only buildings: FB5_AEROSTAT_ANCHORAGE, FB5_HELIUM_THREE_SCOOP, FB5_GREAT_RED_SPOT_OBSERVATORY (Jupiter),
  FB5_IO_SULFUR_WORKS (Io), FB5_EUROPA_OCEAN_DRILL (Europa), FB6_JOVIAN_VOLATILES_CONSORTIUM (National Wonder, no terrain
  gate). 15 of the 23 live JOVIAN-only buildings have a terrain gate ("most of them").
- Improvements: JOVIAN_SCOOP and JOVIAN_FLOATING_CITY (gas giants), JOVIAN_LUNAR_BASE (Io, Europa, Ganymede, Callisto),
  PARATERRAFORMED_ASTEROID (asteroid surface), MERCURY_SOLAR_ARRAY.
- Two chains: FB7_JOVIAN_HELIUM_SEPARATION (JOVIAN, no terrain gate) and FB7_DEEP_FABRICATOR_SWARM (SOLAR_SYSTEM, needs
  inner, outer or transneptunian space) name each other in `PrereqNotInCityBuildings`.
- "At least five such cities": five McKendree Cylinders, one per city.

### Sol 09 - Titan and the Outer System
- ONEILLSETTLER `TerrainImpassableTypes` / `TerrainPassableTechs`: TITAN with ABYSS_COLONIZATION, TRANSNEPTUNIAN_SPACE with
  SOLAR_ORDNANCE. SPACE_COLONY_TITAN_BASE `bPower` 1.
- Titan buildings (TITANIC): TITAN_BIOFACTORY, TITAN_AIRPORT, TITAN_ARCOLOGY (requires the airport),
  FB5_CRYOGENIC_CHEMISTRY_INSTITUTE, FB5_TITAN_CRYOVOLCANIC_TAP; FB5_KRAKEN_MARE_PORT (`PrereqOrTerrain`
  TERRAIN_METHANE_OCEAN, `iTradeRoutes` 2) and FB5_TITAN_SHORELINE_PROMENADE (same terrain, requires the port); MAP places
  up to three single-plot methane seas on Titan. Wonders TERRAFORMED_TITAN, COMPUTRONIUM_TITAN;
  FB6_TITAN_CRYOCHEMICAL_CONSERVATORY (National).
- Limits: the megastructure ladder is SOLAR_SYSTEM only; none of the nine buildings in SWARM_COLLECTOR `PrereqOrBuildings`
  can exist on a TITANIC plot.
- Saturn: FB5_AEROSTAT_ANCHORAGE and FB5_HELIUM_THREE_SCOOP also accept TERRAIN_SATURN; SATURN_CLOUD_CITY (Saturn) is
  required by TERRAFORMED_SATURN.
- Kuiper: FB5_KUIPER_ICE_TERMINAL and KUIPER_BELT_OUTPOST (`ExtraFreeBonuses` BONUS_ROCKET_FUEL, Kuiper belt object);
  FB5_LONG_BASELINE_ARRAY (flat research and a research percentage; requires FB5_SUNWARD_RELAY_MAST);
  PLUTO_RESEARCH_BASE, ERIS_COLONY, HAUMEA_COLONY, MAKEMAKE_COLONY each list the other three in
  `PrereqNotInCityBuildings`.
- Ice giants: JOVIAN_SCOOP and FB5_AEROSTAT_ANCHORAGE accept URANUS and NEPTUNE; URANUS_HELIUM_3_MINE, NEPTUNE_WIND_TURBINE
  and TRITON_COLONY gate on those terrains; MAP places Uranus with Umbriel and Neptune with Triton. The 24 buildings batch
  IG adds for these worlds are described on the coordinator's "Horizons 5" page, not here.

### Sol 10 - Research and the Swarm Economy
- KARDASHEV_ASCENSION `iCost` 6000000, `bTrade` 0.
- SWARM_COLLECTOR: ASTROENGINEERING, research 2,000, `bPower`, `PrereqOrBuildings` CISLUNAR_SOLAR_ARRAY,
  LUNAR_SOLAR_ARRAY, MARTIAN_SOLAR_ARRAY, VENUS_SOLAR_ARRAY, VENUS_ORBITAL_SOLAR_ARRAY, three DEEP_SPACE_SOLAR_ARRAY_*
  and OORT_CLOUD_SOLAR_ARRAY. SWARM_RELAY: STELLAR_COMPUTING, research 3,000, `CommerceModifiers` research 50, requires the
  Collector. SOLAR_DYSON_SPHERE `CommerceChanges` 1,000 gold and 25,000 research, `FreeBuilding`
  EFFECT_SOLAR_DYSON_SPHERE (100 production; listed for Earth and every space category). SOLAR_MATRIOSHKA_BRAIN 50,000
  research, `iFreeTechs` 1.
- Who can join: CISLUNAR_SOLAR_ARRAY has no prerequisite beyond a cislunar city; MARTIAN_SOLAR_ARRAY and VENUS_SOLAR_ARRAY
  need only the core. The three Deep Space arrays need the core and, between them, any open-space terrain, Mercury, asteroid
  surface, a giant planet, Europa or a Kuiper belt object in the work area - not the other moons alone, hence "nearly
  all". The only LUNAR entry is the World Wonder; there is no TITANIC entry.
- Multipliers (FB6, any space category): FB6_EMULATED_FACULTY_HALL 15, FB6_ORBITAL_LYCEUM 10, FB6_HABITAT_QUANTUM_ANNEX 10
  percent research. Research is multiplied, food and production are not: section 3.

### Sol 11 - Wonders and Civics of the Stellar Era
- FB10: FB10_CLARKE_ORBITAL_RING (`iGlobalTradeRoutes` 2, `iGlobalHappiness` 3, `iGlobalMaintenanceModifier` -15),
  FB10_LAGRANGE_CONCORD (happiness 3, maintenance -15, war weariness -15; CISLUNAR or SOLAR_SYSTEM),
  FB10_INTERPLANETARY_CLEARING_HOUSE (trade routes 2, maintenance -10), FB10_FREE_FALL_OLYMPIAD (happiness 3, great people
  10 percent) - both in any space category - and FB10_KESSLER_RECLAMATION (`iGlobalHealth` 3).
- P2K-B JOVIAN_MAGNETOSPHERE_POWER_PLANT (500 production, requires DEEP_SPACE_BISHOP_RING and Jupiter terrain),
  GRAND_UNIFIED_ACCELERATOR (1,000 research, requires DEEP_SPACE_MCKENDREE_CYLINDER).
- FB6 National Wonders, one per category: FB6_CISLUNAR_SHIPWRIGHT_ASSEMBLY, FB6_LUNAR_MASS_DRIVER_GRID,
  FB6_MARTIAN_ECOPOIESIS_BUREAU, FB6_VENUSIAN_AEROSTAT_CAPITOL, FB6_BELT_LOGISTICS_DIRECTORATE,
  FB6_JOVIAN_VOLATILES_CONSORTIUM, FB6_TITAN_CRYOCHEMICAL_CONSERVATORY.
- Civics (CIVIC; all on Stellar-era technologies, `Upkeep` HIGH or EXTREME; every civic category has at least one):
  GALACTIC_FEDERATION "Sol Federation" and UNIVERSAL_EMPIRE "Sol Imperium" (Government); AUTARKY "Habitat Autarky"
  (`bNoForeignTrade`) and PANDIMENSIONAL "Swarm Economics" (Economy); EMULATED_LABOR (Workforce, free
  SPECIALIST_ANDROID_WORKER, worker speed); ECOSYNTHETIC (Agriculture, food and health); ASCENDANCY (Power, `TechPrereq`
  KARDASHEV_ASCENSION); CLOSED_LOOP (Garbage), TOTAL_ARCHIVE (Education), ADAPTED_LINEAGES (Society), AUTONOMOUS_SWARMS
  (Military). The effects named are the signs of the tags, not their sizes.

### Sol 12 - The Sol Map
- Setup: the file is `C2C_Sol.py`; no other of the mod's map scripts contains TERRAIN_CISLUNAR_SPACE (the scenario
  C2C-UEM-ByPit2015-V5.5 has space terrain, but it is a scenario, not a script). Victories: section 3 for Mastery and Time;
  Sol 01 for Space Race; section 7, item 1 for Scientific.
- MAP: `getWrapX` / `getWrapY` False, eight square grids, `isClimateMap` and `isSeaLevelMap` 1, rivers removed and lakes
  made on Earth only (`addLakes`), all starts in Earth's start zone.
- Layout constants: K_ORBIT ring of TERRAIN_ORBIT; MOON_ANGLE 50 (north-east; craters placed); SUN_ANGLE 200 and Mercury 172
  (west), Venus 250 (south; south-south-west on a finer compass), Mars 15 (east); near-Earth asteroid band; asteroid belt
  with at least six TERRAIN_ASTEROID_SURFACE plots (`bFound` 1); giants on the diagonals: Jupiter 135 (north-west; Io,
  Europa, Ganymede, Callisto; no ring), Saturn 315 (south-east; ring; Titan, Enceladus), Uranus 225 (south-west; ring;
  Umbriel), Neptune 45 (north-east; Triton; no ring); Kuiper belt objects, sednoids and the Oort cloud beyond.
- Option: name and three values from `getCustomMapOptionName` / `getCustomMapOptionDescAt`. Earth's disc against a normal
  map of the same world size: 0.98 to 1.00 for the eight sizes (recomputed from the script constants and WORLD grid sizes).
  Standard Sol map 152 x 152 = 23,104 plots against 96 x 64 = 6,144: 3.76 times.
- What varies: the fractal and the map random number generator are used for Earth, for the order in which a body's fixed
  terrain shares are dealt out (Moon, Venus, Mars), for the scatter of asteroids, craters, sednoids, asteroid-surface rocks
  and Kuiper belt objects, and by the DLL's own bonus placement.
- Features: the script places FEATURE_ASTEROIDS, _PLANETARY_RING, _SMALL_MOON, _OORT_CLOUD, _SEDNOID and
  _CRATER_SMALL / _MEDIUM / _LARGE; P2K-F `TerrainBooleans` allow each on the terrain it is put on; buildings with
  `PrereqOrFeature` on them exist.
- The page passes the staleness test in `tools\apply_sol12.py --if-stale`, so the assembly keeps it.

## 5. Hints: where each one comes from

| hint | source |
|---|---|
| 1, 2 | Sol 03 (auto-built cores; terrain yields) and Sol 04 (the core's food ladder) |
| 3 | Sol 05 (`iHurryCostModifier` 10000) |
| 4 | `VictoryPrereq` on the Coordinator; Mastery rule in section 3 |
| 5, 6 | Coordinator prerequisites (Sol 02); hint 6 depends on the installer fix |
| 7 | P2K-T categories of Jupiter, Saturn and their moons; Titan is TITANIC only |
| 8 | DEEP_SPACE_ONEILL_CYLINDER requires EFFECT_CISLUNAR_ECONOMY |
| 9 | Stellar food 13,000 of about 15,800 on every core |
| 10 | Kardashev `iCost` and `bTrade` |
| 11, 12, 15 | SWARM_COLLECTOR and SWARM_RELAY (Sol 10) |
| 13, 14 | EFFECT_SOLAR_DYSON_SPHERE; SOLAR_MATRIOSHKA_BRAIN `iFreeTechs`, `PrereqAmountBuildings` |
| 16 | TERRAIN_ORBIT, unit flags and DLL movement rule (Sol 06) |
| 17, 18, 19 | settler prerequisites and passable technologies (Sol 03, Sol 09) |
| 20 | section 3 |
| 21, 22 | FB7 chains (Sol 05, Sol 08) |
| 23 | core `CommerceChanges` gold |
| 24 | IMPROVEMENT_SUN_SCOOP terrains and technology; `Builds` of the two workers (the Cosmic Worker lists it too, so the hint does not say "only") |
| 25 | wonder slots (Sol 02) |
| 26 | VENUS_CARBONWORKS; Bishop Ring `Bonus` |
| 27 | FB10_CLARKE_ORBITAL_RING |
| 28 | PROJ spaceship parts |
| 29 | MAP |
| 30 | food consumption formula |

## 6. Not verifiable, and what was done about it

Left out:
- **Defaults of the victory tick boxes.** The text says what to switch on and off, not what the default is.
- **"Not offered under Play Now".** The script returns `isAdvancedMap` 1, but what the game's menus do with that is not in
  the XML or the DLL source; the sentence was removed and the page simply says to use Custom Game.
- **Whether manufactured resources reach cities on other bodies.** The trade-network rules across space were not read. The
  guide says which buildings make a resource, never that it arrives.
- **Whether the Matrioshka Brain's free technology may be spent on Kardashev Ascension.** The page says "a free technology".
- **How long a game takes, turn times on the larger map, whether the Time limit falls before the Stellar era.** Only the
  rule is stated (Time ends the game on a fixed last turn).
- **What the AI does in space.** Nothing is said about rivals colonising or racing for the swarm.
- **Final costs.** Costs are quoted as base values ("before speed and difficulty modifiers"); improvement yields are
  described as growing with technology, without totals.
- **Missions other than founding** (asteroid capture, exploration landings, satellite launches), space combat units,
  space-station terrain levels and the resources the map places in space: not covered.

Kept, with the caveat stated here:
- **On-screen labels.** "Land" is the mission's text key; "C2C_Sol" is the file name. Neither was seen on a screen.
- **Wonder slots.** One, two and four are the XML values for None/Poor, Fledgling/Developing and Refined. The level between
  (Prominent, three slots) exists only with realistic culture spread and is not mentioned.
- **"Nearly every deep-space city can host a Collector".** Reasoned from terrain gates and the map layout, not counted.
- **The link handler.** The Civilopedia's link code accepts the six prefixes used (BUILDING, TECH, UNIT, IMPROVEMENT,
  CIVIC, CONCEPT) according to `Assets\Python\Screens\Pedia\Pedia.py`; a jump to a concept defined in a module was not
  exercised.
- **The map script itself has not been run in the game** (see `mapfix\v2\CHANGES.md`); Sol 12 describes what its code does.

## 7. Found in the mod while checking (for the coordinator)

1. **The Scientific victory cannot be won.** P2K-B BUILDING_ASCENSION_GATE (re-homed to TECH_KARDASHEV_ASCENSION,
   `VictoryThresholds` VICTORY_SCIENTIFIC 1, the only building with that threshold) still has `PrereqAmountBuildings`
   BUILDING_INTERSTELLAR_UNOBTAINIUM_SOURCE and BUILDING_OMNIVERSE, both on disabled technologies and granted by nothing.
2. **Titan cities can never host a Swarm Collector Station**, although the Collector lists MAPCATEGORY_TITANIC: none of its
   nine `PrereqOrBuildings` can exist on Titan. On Luna only the World Wonder Lunar Solar Array qualifies.
3. **Percentage yield bonuses do not multiply building yields.** The FB7 chains (100 / 200 / 300 percent production) and the
   percentage food buildings act only on tile and trade yields, which are zero in space until improvements are built.
4. **Space Race is still live** an era before the swarm, and **Mastery discards every other winner**; **Time** sets a last
   turn. The guide tells players to switch them off.
5. **World Wonder slots** can lock the Coordinator out of the Sphere city: that city must hold the Sphere and the
   Coordinator, so it needs two World Wonder slots (culture level Fledgling or better), three if the Brain is built there.
6. **World-size scaling of the cylinder counts** - fixed by the installer (section 2).
7. **Martian ice, desert and dunes** can hold a city only beside water, which the Sol map never provides.
8. Names seen in passing that sit oddly with a Solar-System-only endgame, not checked further: live buildings
   DEEP_SPACE_ALIEN_SIGNAL_DECODER, BRACEWELL_PROBES and LASER_STARWAY (all require a deep-space megastructure), and the
   Space Race engine text that sends the ship to Alpha Centauri.

## 8. Revision history

- **Revision 1**: first staging; validated; written against the map script then installed.
- **Revision 2**: after the independent fact check (`_work\review\FACTCHECK_REPORT.md`) and the coordinator's decisions:
  Space Race and Mastery advice, wonder slots, flat-yield rule, Jovian-only buildings, work-area wording, core upkeep, Land
  button, fixed cylinder counts, Sol 12 rewritten for the rebuilt script, Uranus and Neptune. The reviewer's removal of the
  disclaimer sentence in Sol 01 was adopted in the generator.
- **Revision 3**: Sol 12 re-read line by line against the staged script and made to pass the assembly's staleness test;
  Time and Scientific added to the setup advice; orbit ring and how spacecraft leave Earth (Sol 06, hint 16, which replaces
  the lunar Collector hint - that fact stays on Sol 06 and Sol 10); Titan's methane-sea buildings (Sol 09); the ladder
  sentence in Sol 02 corrected (the O'Neill Cylinder needs no resource, Nanotubes are also made elsewhere).
